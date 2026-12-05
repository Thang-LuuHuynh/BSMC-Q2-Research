#!/usr/bin/env python3
"""Compare recorded command mapping and yaw sensors, without starting ROS nodes.

SQLite bags are opened read-only. Receipt timestamps are used consistently;
these do not establish the camera's image acquisition latency.
"""
import argparse
import hashlib
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import Imu
from std_msgs.msg import Float32MultiArray


TOPICS = {
    '/cmd_vel': Twist, '/cmd_vel_robot': Twist,
    '/robot_state': Float32MultiArray,
    '/imu/data': Imu, '/odom_raw': Odometry, '/odom_camera': Odometry,
}


def integrate_held(times, values, start, end):
    """Integrate last received value over [start, end], with no extrapolated past."""
    times, values = np.asarray(times), np.asarray(values)
    if not len(times) or start < times[0] or end > times[-1] or end <= start:
        raise ValueError('Integration interval must be covered by recorded data')
    edges = np.r_[start, times[(times > start) & (times < end)], end]
    idx = np.searchsorted(times, edges[:-1], side='right') - 1
    return float(np.sum(values[idx] * np.diff(edges)))


def yaw(q):
    return math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))


def nearby_mapping(source, target, scale, tolerance=.075):
    """Match values within 75 ms to allow independent bag subscription queues.

    This checks recorded topic mapping, not UART delivery or STM32 execution.
    It is deliberately separate from the causal last-sample comparison.
    """
    residuals, offsets = [], []
    for row in target:
        lo, hi = np.searchsorted(source[:, 0], [row[0]-tolerance, row[0]+tolerance])
        if lo == hi:
            raise ValueError('No source sample near target')
        difference = source[lo:hi, 1:]*scale-row[1:]
        best = int(np.argmin(np.max(np.abs(difference), axis=1)))
        residuals.append(difference[best])
        offsets.append(source[lo+best, 0]-row[0])
    return dict(max_abs_value_residual=np.max(np.abs(residuals), axis=0).tolist(),
                max_abs_bag_time_offset_s=float(np.max(np.abs(offsets))),
                matching_tolerance_s=tolerance, samples=len(residuals))


def load_bag(root):
    paths = list(root.glob('circle/*/bag/*.db3'))
    if len(paths) != 1:
        raise ValueError('Expected one SQLite bag per run')
    data = {name: [] for name in TOPICS}
    with sqlite3.connect(paths[0].resolve().as_uri()+'?mode=ro', uri=True) as db:
        topics = dict(db.execute('SELECT id, name FROM topics'))
        for topic_id, stamp, blob in db.execute(
                'SELECT topic_id,timestamp,data FROM messages ORDER BY timestamp,id'):
            name = topics[topic_id]
            if name not in TOPICS:
                continue
            m = deserialize_message(blob, TOPICS[name])
            if name in ('/cmd_vel', '/cmd_vel_robot'):
                values = [m.linear.x, m.angular.z]
            elif name == '/robot_state':
                values = list(m.data[:3])
            elif name == '/imu/data':
                values = [m.angular_velocity.z]
            else:
                values = [m.pose.pose.position.x, m.pose.pose.position.y,
                          yaw(m.pose.pose.orientation), m.twist.twist.linear.x,
                          m.twist.twist.angular.z]
            data[name].append([stamp/1e9, *values])
    arrays = {name: np.asarray(rows, dtype=float) for name, rows in data.items()}
    if any(not len(a) for a in arrays.values()):
        raise ValueError('Required diagnostic topic is empty')
    return arrays


def diagnose(root, window):
    data = load_bag(root)
    cmd = data['/cmd_vel']
    start = float(cmd[np.flatnonzero(cmd[:, 1] > .005)[0], 0])
    end = start + window
    if any(a[-1, 0] < end for a in data.values()):
        raise ValueError('Requested common window exceeds a recorded topic')
    command_window = cmd[(cmd[:, 0] >= start) & (cmd[:, 0] < end)]
    if np.any(command_window[:, 1] <= 0):
        raise ValueError('Window includes a stop command; shorten it')
    state = data['/robot_state']
    v_enc = (state[:, 1]+state[:, 2])/10 * math.pi*.063/120
    w_enc = (state[:, 1]-state[:, 2])/10 * math.pi*.063/60/.17
    gyro = data['/imu/data']
    camera = data['/odom_camera']
    camera_yaw = np.unwrap(camera[:, 3])
    i0, i1 = np.searchsorted(camera[:, 0], [start, end], side='right') - 1
    measured_start, measured_end = camera[[i0, i1], 0]
    turning = {
        'command': math.degrees(integrate_held(cmd[:, 0], cmd[:, 2], start, end)),
        'encoder_proxy': math.degrees(integrate_held(state[:, 0], w_enc, start, end)),
        'raw_gyro_proxy': math.degrees(integrate_held(
            state[:, 0], -state[:, 3]/1000, start, end)),
        'published_imu': math.degrees(integrate_held(gyro[:, 0], gyro[:, 1], start, end)),
        'camera': math.degrees(float(camera_yaw[i1]-camera_yaw[i0])),
    }
    # The serial bridge publishes each sent frame after applying scale and
    # decimal quantization. Match to the nearest preceding controller command.
    sent = data['/cmd_vel_robot']
    sent = sent[(sent[:, 0] >= start) & (sent[:, 0] < end)]
    idx = np.searchsorted(cmd[:, 0], sent[:, 0], side='right') - 1
    mapping = sent[:, 1:] - cmd[idx, 1:]*[1, -1]
    sidx = np.searchsorted(state[:, 0], gyro[:, 0], side='right')-1
    valid = (sidx >= 0) & (gyro[:, 0] >= start) & (gyro[:, 0] < end)
    gyro_error = gyro[valid, 1] + state[sidx[valid], 3]/1000
    stationary = state[(state[:, 0] < start) & (state[:, 1] == 0) & (state[:, 2] == 0)]
    sums = root/'SHA256SUMS_ALL.txt'
    hash_ok = all(hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
                  for digest, name in (line.split('  ', 1)
                                      for line in sums.read_text().splitlines()))
    return dict(raw_run=str(root), raw_checksums_valid=hash_ok,
                window_s=window, start_bag_time_s=start,
                integrated_yaw_deg=turning,
                forward_encoder_distance_m=integrate_held(state[:, 0], v_enc, start, end),
                camera_displacement_m=float(np.linalg.norm(camera[i1, 1:3]-camera[i0, 1:3])),
                camera_endpoint_bag_times_s=[float(measured_start), float(measured_end)],
                command_mapping_samples=len(sent),
                command_mapping_max_abs_residual_v_w=np.max(np.abs(mapping), axis=0).tolist(),
                bridge_topic_nearby_mapping=nearby_mapping(cmd, sent, [1, -1]),
                imu_topic_nearby_mapping=nearby_mapping(
                    state[:, [0, 3]], gyro[valid], [-.001]),
                imu_mapping_max_abs_residual_rad_s=float(np.max(np.abs(gyro_error))),
                stationary_raw_gyro_samples=len(stationary),
                stationary_raw_gyro_median_rad_s=(float(np.median(-stationary[:, 3]/1000))
                                                   if len(stationary) else None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', nargs='+', type=Path)
    parser.add_argument('--window', type=float, default=6.0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = dict(runs=[diagnose(root, args.window) for root in args.runs],
                  limitations=[
                      'Offline diagnosis only; no ROS node, serial access or motion command.',
                      'Common startup window, not steady tracking performance.',
                      'Receipt timestamps do not measure camera acquisition latency.',
                      'Encoder proxy uses existing 0.063 m diameter, 0.17 m track and signs.',
                      'Camera feeds EKF and is not independent ground truth.',
                      'No physical cause is proven; firmware source is not a device readback.',
                      'Mapping residuals can include asynchronous topic delivery.'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
