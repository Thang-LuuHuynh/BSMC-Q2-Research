#!/usr/bin/env python3
"""Finite, single-run ROS 2 supervised small signed-turn verification tool.

Safety guarantees:
- Never auto-starts on import; requires explicit --operator-confirmed-sign-test flag.
- Refuses to start if another /cmd_vel publisher already exists.
- Hard bounds for sign test: |v| <= 0.12 m/s, |w_ros| <= 0.40 rad/s, duration <= 2.0 s.
- Checks wheel-reversal safety (v - 0.5 * |w| * L >= 0) so both wheels stay forward.
- Requires 1.5 s stationary baseline with fresh /odom_camera, /odometry/filtered, /robot_state (RPM=0).
- Watchdog aborts immediately if /robot_state or /odometry/filtered stalls > 0.25 s.
- Stops by sending one zero Twist then ceasing /cmd_vel publication so robot_serial_bridge
  triggers its 0.25 s watchdog -> STM32 STOP\\r\\n frame, then verifies >=5 consecutive
  fresh post-STOP samples at RPM=0.
- Writes immutable samples.csv, manifest.json, and SHA256SUMS.txt under ~/exp_logs/.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

WHEEL_BASE_M = 0.17
SIGN_TEST_MAX_V_MPS = 0.12
SIGN_TEST_MAX_W_RAD_S = 0.40
SIGN_TEST_MAX_DURATION_S = 2.0
WATCHDOG_STALL_S = 0.25
DEFAULT_LOG_ROOT = Path.home() / "exp_logs"


def wrap_angle(rad: float) -> float:
    return math.atan2(math.sin(rad), math.cos(rad))


def yaw_from_quat(x: float, y: float, z: float, w: float) -> float:
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def validate_sign_test_params(v_mps: float, w_ros_rad_s: float, duration_s: float) -> dict:
    """Enforce tight low-speed bounds and no-wheel-reversal for the sign test."""
    if not (0.0 <= v_mps <= SIGN_TEST_MAX_V_MPS + 1e-9):
        raise ValueError(f"v_mps={v_mps} must be in [0, {SIGN_TEST_MAX_V_MPS}]")
    if abs(w_ros_rad_s) < 0.05 or abs(w_ros_rad_s) > SIGN_TEST_MAX_W_RAD_S + 1e-9:
        raise ValueError(
            f"|w_ros|={abs(w_ros_rad_s)} must be in [0.05, {SIGN_TEST_MAX_W_RAD_S}]"
        )
    if not (0.5 <= duration_s <= SIGN_TEST_MAX_DURATION_S + 1e-9):
        raise ValueError(f"duration_s={duration_s} must be in [0.5, {SIGN_TEST_MAX_DURATION_S}]")

    v_left = v_mps - 0.5 * w_ros_rad_s * WHEEL_BASE_M
    v_right = v_mps + 0.5 * w_ros_rad_s * WHEEL_BASE_M
    if v_left < 0.0 or v_right < 0.0:
        raise ValueError(
            f"Wheel reversal detected (v_left={v_left:.4f}, v_right={v_right:.4f}); "
            "keep both wheels forward for sign test."
        )
    return {
        "v_mps": v_mps,
        "w_ros_rad_s": w_ros_rad_s,
        "expected_w_serial_rad_s": -w_ros_rad_s,  # bridge angular_scale = -1.0
        "duration_s": duration_s,
        "nominal_arc_m": abs(v_mps) * duration_s,
        "nominal_delta_yaw_rad": w_ros_rad_s * duration_s,
        "nominal_delta_yaw_deg": math.degrees(w_ros_rad_s * duration_s),
        "v_left_mps": v_left,
        "v_right_mps": v_right,
    }


@dataclass
class SignEvaluation:
    passed: bool
    cmd_w_ros_sign: int
    robot_cmd_w_sign: int
    camera_delta_yaw_rad: float
    ekf_delta_yaw_rad: float
    odom_raw_w_mean: float
    bridge_sign_ok: bool
    camera_sign_ok: bool
    ekf_sign_ok: bool
    odom_raw_sign_ok: bool
    stop_observed: bool
    notes: List[str]


def evaluate_sign_agreement(
    *,
    w_ros_cmd: float,
    robot_cmd_w_samples: Sequence[float],
    cam_yaw_start: Optional[float],
    cam_yaw_end: Optional[float],
    ekf_yaw_start: Optional[float],
    ekf_yaw_end: Optional[float],
    odom_raw_w_samples: Sequence[float],
    stop_observed: bool,
    min_yaw_rad: float = 0.08,
) -> SignEvaluation:
    """Verify ROS cmd -> serial bridge -> camera -> EKF -> odom_raw sign consistency."""
    notes: List[str] = []
    cmd_sign = 1 if w_ros_cmd > 0 else -1
    expected_serial_sign = -cmd_sign  # robot_serial_bridge angular_scale = -1.0

    nonzero_rcmd = [w for w in robot_cmd_w_samples if abs(w) > 0.02]
    if nonzero_rcmd:
        rcmd_mean = statistics.fmean(nonzero_rcmd)
        rcmd_sign = 1 if rcmd_mean > 0 else -1
    else:
        rcmd_sign = 0
        notes.append("No non-zero /cmd_vel_robot angular samples observed.")
    bridge_ok = rcmd_sign == expected_serial_sign
    if not bridge_ok:
        notes.append(f"Bridge /cmd_vel_robot sign={rcmd_sign}, expected={expected_serial_sign}.")

    cam_dyaw = (
        wrap_angle(cam_yaw_end - cam_yaw_start)
        if (cam_yaw_start is not None and cam_yaw_end is not None)
        else float("nan")
    )
    cam_ok = (not math.isnan(cam_dyaw)) and (cmd_sign * cam_dyaw >= min_yaw_rad)
    if not cam_ok:
        notes.append(
            f"Camera delta_yaw={cam_dyaw:.4f} rad did not reach sign={cmd_sign} * >= {min_yaw_rad:.2f} rad."
        )

    ekf_dyaw = (
        wrap_angle(ekf_yaw_end - ekf_yaw_start)
        if (ekf_yaw_start is not None and ekf_yaw_end is not None)
        else float("nan")
    )
    ekf_ok = (not math.isnan(ekf_dyaw)) and (cmd_sign * ekf_dyaw >= min_yaw_rad)
    if not ekf_ok:
        notes.append(
            f"EKF delta_yaw={ekf_dyaw:.4f} rad did not reach sign={cmd_sign} * >= {min_yaw_rad:.2f} rad."
        )

    odom_w_mean = statistics.fmean(odom_raw_w_samples) if odom_raw_w_samples else float("nan")
    odom_ok = (not math.isnan(odom_w_mean)) and (cmd_sign * odom_w_mean > 0.03)
    if not odom_ok:
        notes.append(f"/odom_raw angular.z mean={odom_w_mean:.4f} rad/s disagrees with cmd_sign={cmd_sign}.")

    if not stop_observed:
        notes.append("Fresh post-STOP RPM=0 was NOT confirmed.")

    passed = bridge_ok and cam_ok and ekf_ok and odom_ok and stop_observed
    return SignEvaluation(
        passed=passed,
        cmd_w_ros_sign=cmd_sign,
        robot_cmd_w_sign=rcmd_sign,
        camera_delta_yaw_rad=cam_dyaw,
        ekf_delta_yaw_rad=ekf_dyaw,
        odom_raw_w_mean=odom_w_mean,
        bridge_sign_ok=bridge_ok,
        camera_sign_ok=cam_ok,
        ekf_sign_ok=ekf_ok,
        odom_raw_sign_ok=odom_ok,
        stop_observed=stop_observed,
        notes=notes,
    )


def make_unique_run_dir(log_root: Path, run_id: str) -> Path:
    log_root.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe = "".join(c if (c.isalnum() or c in "_-") else "_" for c in run_id)
    run_dir = log_root / f"{ts}_{safe}"
    os.makedirs(run_dir, exist_ok=False)
    return run_dir


def write_sha256sums(run_dir: Path, filenames: Sequence[str]) -> None:
    lines = []
    for name in sorted(filenames):
        h = hashlib.sha256()
        with open(run_dir / name, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        lines.append(f"{h.hexdigest()}  {name}\n")
    with open(run_dir / "SHA256SUMS.txt", "x", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)


def run_live_sign_test(args: argparse.Namespace) -> int:
    import rclpy
    from geometry_msgs.msg import Twist
    from nav_msgs.msg import Odometry
    from rclpy.node import Node
    from std_msgs.msg import Float32MultiArray

    params = validate_sign_test_params(args.v_mps, args.w_ros, args.duration_s)
    if not args.operator_confirmed_sign_test.strip():
        raise SystemExit("ERROR: --operator-confirmed-sign-test must be non-empty")

    run_dir = make_unique_run_dir(args.log_root, args.run_id)
    rclpy.init()

    class SignTestNode(Node):
        def __init__(self) -> None:
            super().__init__("supervised_sign_test")
            self.rstate: Optional[Tuple[float, List[float]]] = None
            self.cam: Optional[Tuple[float, float, float, float]] = None
            self.ekf: Optional[Tuple[float, float, float, float]] = None
            self.odom_raw_w: Optional[Tuple[float, float]] = None
            self.robot_cmd: Optional[Tuple[float, float, float]] = None

            self.create_subscription(Float32MultiArray, "/robot_state", self._rstate_cb, 50)
            self.create_subscription(Odometry, "/odom_camera", self._cam_cb, 50)
            self.create_subscription(Odometry, "/odometry/filtered", self._ekf_cb, 50)
            self.create_subscription(Odometry, "/odom_raw", self._odom_raw_cb, 50)
            self.create_subscription(Twist, "/cmd_vel_robot", self._rcmd_cb, 50)
            self.cmd_pub = None

        def _rstate_cb(self, msg: Float32MultiArray) -> None:
            self.rstate = (time.monotonic(), list(msg.data))

        def _cam_cb(self, msg: Odometry) -> None:
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            self.cam = (time.monotonic(), float(p.x), float(p.y), yaw_from_quat(q.x, q.y, q.z, q.w))

        def _ekf_cb(self, msg: Odometry) -> None:
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            self.ekf = (time.monotonic(), float(p.x), float(p.y), yaw_from_quat(q.x, q.y, q.z, q.w))

        def _odom_raw_cb(self, msg: Odometry) -> None:
            self.odom_raw_w = (time.monotonic(), float(msg.twist.twist.angular.z))

        def _rcmd_cb(self, msg: Twist) -> None:
            self.robot_cmd = (time.monotonic(), float(msg.linear.x), float(msg.angular.z))

    node = SignTestNode()
    status = "finished"
    abort_reason: Optional[str] = None
    stop_observed = False
    cam_yaw_start: Optional[float] = None
    cam_yaw_end: Optional[float] = None
    ekf_yaw_start: Optional[float] = None
    ekf_yaw_end: Optional[float] = None
    robot_cmd_w_samples: List[float] = []
    odom_raw_w_samples: List[float] = []

    try:
        # Allow DDS discovery (1.0 s) before checking existing /cmd_vel publishers
        t_disc = time.monotonic()
        while time.monotonic() - t_disc < 1.0:
            rclpy.spin_once(node, timeout_sec=0.05)

        existing_pubs = node.count_publishers("/cmd_vel")
        if existing_pubs > 0:
            raise RuntimeError(
                f"Refusing to start: /cmd_vel already has {existing_pubs} publisher(s). "
                "Stop other /cmd_vel publishers first."
            )

        node.cmd_pub = node.create_publisher(Twist, "/cmd_vel", 10)
        csv_path = run_dir / "samples.csv"
        header = [
            "monotonic_s",
            "phase",
            "cmd_v_ros",
            "cmd_w_ros",
            "robot_cmd_v",
            "robot_cmd_w",
            "rpm_l_x10",
            "rpm_r_x10",
            "gyro_z_x1000",
            "odom_raw_w",
            "cam_x",
            "cam_y",
            "cam_yaw",
            "ekf_x",
            "ekf_y",
            "ekf_yaw",
            "event",
        ]

        with open(csv_path, "x", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)

            def log_row(phase: str, cv: str, cw: str, event: str = "") -> None:
                now = time.monotonic()
                rc_v = f"{node.robot_cmd[1]:.4f}" if node.robot_cmd else ""
                rc_w = f"{node.robot_cmd[2]:.4f}" if node.robot_cmd else ""
                rs = node.rstate[1] if node.rstate else []
                l = f"{rs[0]:.1f}" if len(rs) >= 1 else ""
                r = f"{rs[1]:.1f}" if len(rs) >= 2 else ""
                g = f"{rs[2]:.1f}" if len(rs) >= 3 else ""
                ow = f"{node.odom_raw_w[1]:.4f}" if node.odom_raw_w else ""
                cx = f"{node.cam[1]:.4f}" if node.cam else ""
                cy = f"{node.cam[2]:.4f}" if node.cam else ""
                cyaw = f"{node.cam[3]:.4f}" if node.cam else ""
                ex = f"{node.ekf[1]:.4f}" if node.ekf else ""
                ey = f"{node.ekf[2]:.4f}" if node.ekf else ""
                eyaw = f"{node.ekf[3]:.4f}" if node.ekf else ""
                w.writerow([f"{now:.6f}", phase, cv, cw, rc_v, rc_w, l, r, g, ow, cx, cy, cyaw, ex, ey, eyaw, event])

            # 1. Stationary baseline (1.5 s)
            t_base = time.monotonic()
            nonzero_base = 0
            while time.monotonic() - t_base < 1.5:
                rclpy.spin_once(node, timeout_sec=0.04)
                if node.rstate and len(node.rstate[1]) >= 2:
                    if node.rstate[1][0] != 0 or node.rstate[1][1] != 0:
                        nonzero_base += 1
                log_row("baseline", "", "")

            now = time.monotonic()
            if node.rstate is None or (now - node.rstate[0]) > WATCHDOG_STALL_S:
                status, abort_reason = "aborted", "baseline_robot_state_stale"
            elif node.cam is None or (now - node.cam[0]) > 0.5:
                status, abort_reason = "aborted", "baseline_camera_stale"
            elif node.ekf is None or (now - node.ekf[0]) > 0.5:
                status, abort_reason = "aborted", "baseline_ekf_stale"
            elif nonzero_base > 0:
                status, abort_reason = "aborted", f"baseline_nonzero_rpm_{nonzero_base}"
            else:
                cam_yaw_start = node.cam[3]
                ekf_yaw_start = node.ekf[3]

            # 2. Motion window (single finite low-speed turn)
            if status == "finished":
                msg = Twist()
                msg.linear.x = float(args.v_mps)
                msg.angular.z = float(args.w_ros)
                t_start = time.monotonic()
                t_next = t_start
                log_row("turn", f"{args.v_mps:.4f}", f"{args.w_ros:.4f}", "TURN_START")
                while True:
                    now = time.monotonic()
                    if now - t_start >= args.duration_s:
                        break
                    if now >= t_next:
                        node.cmd_pub.publish(msg)
                        t_next = now + 0.04  # 25 Hz
                    rclpy.spin_once(node, timeout_sec=0.02)
                    now = time.monotonic()
                    if node.rstate is None or (now - node.rstate[0]) > WATCHDOG_STALL_S:
                        status, abort_reason = "aborted", "watchdog_robot_state_stall"
                        break
                    if node.ekf is None or (now - node.ekf[0]) > WATCHDOG_STALL_S:
                        status, abort_reason = "aborted", "watchdog_ekf_stall"
                        break
                    if node.robot_cmd and (now - node.robot_cmd[0]) < 0.2:
                        robot_cmd_w_samples.append(node.robot_cmd[2])
                    if node.odom_raw_w and (now - node.odom_raw_w[0]) < 0.2:
                        odom_raw_w_samples.append(node.odom_raw_w[1])
                    log_row("turn", f"{args.v_mps:.4f}", f"{args.w_ros:.4f}")

                if node.cam:
                    cam_yaw_end = node.cam[3]
                if node.ekf:
                    ekf_yaw_end = node.ekf[3]

            # 3. STOP sequence: send one zero Twist, then cease /cmd_vel so bridge watchdog sends STM32 STOP\r\n
            zero = Twist()
            if node.cmd_pub is not None:
                node.cmd_pub.publish(zero)
            t_stop = time.monotonic()
            log_row("stop_trigger", "0.0000", "0.0000", "ZERO_CMD_THEN_BRIDGE_STOP_WATCHDOG")

            # Observe 3.0 s fresh post-STOP telemetry
            zero_streak = 0
            last_rstate_ts = node.rstate[0] if node.rstate else t_stop
            while time.monotonic() - t_stop < 3.0:
                rclpy.spin_once(node, timeout_sec=0.04)
                if node.rstate and node.rstate[0] > last_rstate_ts and node.rstate[0] > (t_stop + 0.30):
                    last_rstate_ts = node.rstate[0]
                    rs = node.rstate[1]
                    if len(rs) >= 2 and rs[0] == 0 and rs[1] == 0:
                        zero_streak += 1
                        if zero_streak >= 5:
                            stop_observed = True
                    else:
                        zero_streak = 0
                log_row("after_stop", "", "")

            if not stop_observed:
                status = "aborted"
                if abort_reason is None:
                    abort_reason = "post_stop_rpm_zero_not_confirmed"

    except BaseException as exc:
        status = "aborted"
        abort_reason = f"exception_{type(exc).__name__}_{exc}"
        if node.cmd_pub is not None:
            try:
                node.cmd_pub.publish(Twist())
            except Exception:
                pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    eval_res = evaluate_sign_agreement(
        w_ros_cmd=args.w_ros,
        robot_cmd_w_samples=robot_cmd_w_samples,
        cam_yaw_start=cam_yaw_start,
        cam_yaw_end=cam_yaw_end,
        ekf_yaw_start=ekf_yaw_start,
        ekf_yaw_end=ekf_yaw_end,
        odom_raw_w_samples=odom_raw_w_samples,
        stop_observed=stop_observed,
    )

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "test_type": "supervised_small_signed_turn",
        "configuration": "N_unloaded_1.899kg",
        "operator_confirmation": args.operator_confirmed_sign_test.strip(),
        "command_spec": params,
        "status": status,
        "abort_reason": abort_reason,
        "stop_observed": stop_observed,
        "sign_evaluation": eval_res.__dict__,
    }
    with open(run_dir / "manifest.json", "x", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    write_sha256sums(run_dir, ["samples.csv", "manifest.json"])
    print(json.dumps({"run_dir": str(run_dir), **manifest}, indent=2))
    if not stop_observed:
        print("WARNING: POST-STOP RPM=0 NOT CONFIRMED — OPERATOR CUT MOTOR POWER IMMEDIATELY!")
    return 0 if (status == "finished" and eval_res.passed) else 1


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--v-mps", type=float, default=0.08)
    p.add_argument("--w-ros", type=float, default=0.25)
    p.add_argument("--duration-s", type=float, default=1.5)
    p.add_argument("--run-id", default="sign_test_N_ccw")
    p.add_argument("--log-root", type=Path, default=DEFAULT_LOG_ROOT)
    p.add_argument("--operator-confirmed-sign-test", required=True)
    return p


if __name__ == "__main__":
    raise SystemExit(run_live_sign_test(_build_parser().parse_args()))
