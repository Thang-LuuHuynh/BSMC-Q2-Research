"""ROS 2 wrapper for the Q2 Circle_Commissioning controller, 25 Hz."""
from collections import deque
import math

from geometry_msgs.msg import Point, Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float64MultiArray, MultiArrayDimension
from std_srvs.srv import SetBool

from .absmc_controller import CommandLimits, get_commissioning_gains
from .ros2_legacy_adapter import LegacyROS2ABSMCAdapter, OdomSample


class ABSMCCircle(Node):
    def __init__(self):
        super().__init__('absmc_circle')
        self.declare_parameter('profile', 'circle_commissioning')
        self.profile_name = str(self.get_parameter('profile').value).strip().lower()
        self.armed = False
        self.sample = None
        self.cmd = self.create_publisher(Twist, '/absmc/candidate_cmd', 1)
        self.error = self.create_publisher(Point, '/tracking_error', 1)
        self.reference = self.create_publisher(Point, '/desired_trajectory', 1)
        self.diagnostics = self.create_publisher(Float64MultiArray, '/absmc/diagnostics', 10)
        self.adapter = LegacyROS2ABSMCAdapter(
            gains=get_commissioning_gains(self.profile_name),
            limits=CommandLimits(v_max=0.18, w_max=0.80),
            prevent_wheel_reversal=True,
            on_cmd=self.publish_cmd,
            on_error=lambda x, y, z: self.error.publish(Point(x=x, y=y, z=z)),
            on_desired=lambda x, y, z: self.reference.publish(Point(x=x, y=y, z=z)),
        )
        self.get_logger().info(f"ABSMCCircle initialized with profile={self.profile_name!r}")
        # The offline harness retains every sample. A long-running node needs only the latest.
        self.adapter.published_cmds = deque(maxlen=1)
        self.paused = False
        self.create_subscription(Odometry, '/odometry/filtered', self.odometry, 1)
        self.create_subscription(Bool, '/pause_control', self.pause, 1)
        self.create_service(SetBool, '~/enable', self.enable)
        self.create_timer(self.adapter.dt_ctrl, self.tick)

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def fresh(self, now):
        return self.sample is not None and (
            0 <= now - self.sample.stamp_s <= self.adapter.bridge_spec.ekf_freshness_stop_s
        )

    def stop(self):
        self.armed = False
        self.publish_cmd(0.0, 0.0)

    def pause(self, msg):
        self.paused = msg.data
        if self.paused:
            self.stop()

    def enable(self, request, response):
        now = self.now()
        if not request.data:
            self.stop()
        elif self.paused or not self.fresh(now):
            self.stop()
            response.message = 'Fresh odometry and released pause required.'
            return response
        elif not self.armed:
            self.adapter.reset()
            self.adapter.on_odom(self.sample)
            self.armed = True
        response.success = True
        response.message = 'enabled' if self.armed else 'stopped'
        return response

    def odometry(self, msg):
        pose = msg.pose.pose
        q = pose.orientation
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        norm = math.hypot(q.x, q.y, q.z, q.w)
        if (not all(math.isfinite(n) for n in (pose.position.x, pose.position.y, norm))
                or norm < 1e-9 or (self.sample and stamp < self.sample.stamp_s)):
            self.sample = None
            self.stop()
            return
        x, y, z, w = (v / norm for v in (q.x, q.y, q.z, q.w))
        yaw = math.atan2(2 * (w*z + x*y), 1 - 2 * (y*y + z*z))
        self.sample = OdomSample(stamp, pose.position.x, pose.position.y, yaw)
        if self.armed:
            self.adapter.on_odom(self.sample)

    def publish_cmd(self, v, w):
        msg = Twist()
        msg.linear.x, msg.angular.z = float(v), float(w)
        self.cmd.publish(msg)

    def tick(self):
        now = self.now()
        if not self.armed:
            return
        if not self.fresh(now):
            self.stop()
            return
        result = self.adapter.control_loop(now)
        if result is not None:
            msg = Float64MultiArray()
            msg.data = [result.Kh1_used, result.Kh2_used, result.eta_th,
                        result.v_raw, result.w_raw, float(result.is_sat)]
            msg.layout.dim = [MultiArrayDimension(
                label='Kh1,Kh2,eta_theta,v_raw,w_raw,controller_saturated', size=6, stride=6)]
            self.diagnostics.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = ABSMCCircle()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.stop()
        node.destroy_node()
        rclpy.try_shutdown()
