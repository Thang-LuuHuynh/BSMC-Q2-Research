#!/usr/bin/env python3
"""Finite, single-run E1.5 ABSMC Circle pilot supervisor.

- Requires explicit --operator-confirmed flag.
- Refuses to start if /cmd_vel already has any publisher.
- Launches installed ROS2 executables directly (paper_data_logger, ros2 bag, absmc_circle
  remapped to /cmd_vel) so cleanup never leaks wrapper PIDs.
- Waits up to 4.0 s for DDS discovery, verifies fresh /robot_state (RPM=0), /odom_camera,
  /odometry/filtered, and exactly 1 /cmd_vel publisher before arming /absmc_circle/enable.
- Runs ONE finite lap (default 62.0 s) with 0.40 s telemetry watchdog.
- Always disarms, stops absmc_circle so robot_serial_bridge sends STM32 STOP\\r\\n,
  verifies >=5 fresh post-STOP samples at RPM=0, flushes logger & bag, writes manifest + SHA256.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import rclpy
from geometry_msgs.msg import Twist, Point
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from std_srvs.srv import SetBool

INSTALL_BIN = Path('/home/hoang/Paper2/BSMC-Q2-Research/build/ros2_hoang/install/amr_control/lib/amr_control')
DEFAULT_LOG_ROOT = Path.home() / "exp_logs"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def stop_proc(proc: Optional[subprocess.Popen], sig=signal.SIGINT, timeout_s: float = 4.0) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        proc.send_signal(sig)
        proc.wait(timeout=timeout_s)
    except Exception:
        try:
            proc.terminate()
            proc.wait(timeout=2.0)
        except Exception:
            proc.kill()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", default="circle_N_absmc_pilot")
    parser.add_argument(
        "--profile",
        choices=[
            "circle_commissioning",
            "circle_v1_clean_boundary",
            "circle_v2_damped_load",
            "circle_v3_tight_v_smooth_w",
            "circle_v4_servo_matched",
        ],
        default="circle_commissioning",
    )
    parser.add_argument("--duration-s", type=float, default=62.0)
    parser.add_argument("--reset-dashboard", action="store_true")
    parser.add_argument("--log-root", type=Path, default=DEFAULT_LOG_ROOT)
    parser.add_argument("--operator-confirmed", required=True)
    args = parser.parse_args()

    if not args.operator_confirmed.strip():
        raise SystemExit("ERROR: --operator-confirmed must be non-empty")
    if not (5.0 <= args.duration_s <= 135.0):
        raise SystemExit("ERROR: --duration-s must be in [5.0, 135.0]")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = args.log_root / f"{ts}_{args.run_id}"
    os.makedirs(run_dir, exist_ok=False)

    rclpy.init()
    node = Node("circle_pilot_supervisor")
    state = {"rs_t": None, "rs": None, "ekf_t": None, "cam_t": None, "cmd_n": 0, "error": None, "cam_pose": None}
    node.create_subscription(
        Float32MultiArray,
        "/robot_state",
        lambda m: state.update(rs_t=time.monotonic(), rs=list(m.data)),
        50,
    )
    node.create_subscription(
        Odometry, "/odometry/filtered", lambda m: state.update(ekf_t=time.monotonic()), 50
    )
    node.create_subscription(
        Odometry, "/odom_camera", lambda m: state.update(cam_t=time.monotonic(), cam_pose=[m.pose.pose.position.x,m.pose.pose.position.y]), 50
    )
    node.create_subscription(
        Twist, "/cmd_vel", lambda m: state.update(cmd_n=state["cmd_n"] + 1), 50
    )
    node.create_subscription(Point, "/tracking_error",
        lambda m: state.update(error=[m.x,m.y,m.z]), 50)
    enable_cli = node.create_client(SetBool, "/absmc_circle/enable")

    logger_p: Optional[subprocess.Popen] = None
    bag_p: Optional[subprocess.Popen] = None
    absmc_p: Optional[subprocess.Popen] = None

    status = "finished"
    abort_reason: Optional[str] = None
    stop_observed = False
    t_arm = 0.0
    t_stop = 0.0

    def call_enable(val: bool, timeout_s: float = 3.0) -> Optional[SetBool.Response]:
        if not enable_cli.wait_for_service(timeout_sec=timeout_s):
            return None
        req = SetBool.Request()
        req.data = val
        fut = enable_cli.call_async(req)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline and not fut.done():
            rclpy.spin_once(node, timeout_sec=0.05)
        return fut.result() if fut.done() else None

    try:
        # 1. Wait 1.0 s for DDS graph, verify 0 /cmd_vel publishers
        t_d = time.monotonic()
        while time.monotonic() - t_d < 1.0:
            rclpy.spin_once(node, timeout_sec=0.05)
        if node.count_publishers("/cmd_vel") != 0:
            raise RuntimeError(
                f"Refusing to start: /cmd_vel already has {node.count_publishers('/cmd_vel')} publisher(s)."
            )

        # 2. Launch logger, bag, and remapped absmc_circle directly
        logger_log = open(run_dir / "logger.log", "w", encoding="utf-8")
        bag_log = open(run_dir / "bag.log", "w", encoding="utf-8")
        absmc_log = open(run_dir / "absmc_circle.log", "w", encoding="utf-8")

        if args.reset_dashboard:
            subprocess.run(["pkill", "-INT", "-f", "lib/amr_control/paper_dashboard"], check=False)
            time.sleep(0.5)
            subprocess.Popen(
                [
                    str(INSTALL_BIN / "paper_dashboard"),
                    "--ros-args",
                    "-p",
                    "cmd_topic:=/cmd_vel",
                    "-p",
                    "camera_path_point:=base_link",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )

        logger_p = subprocess.Popen(
            [
                str(INSTALL_BIN / "paper_data_logger"),
                "--ros-args",
                "-p",
                f"output_dir:={run_dir}",
                "-p",
                f"controller:=ABSMC_{args.profile}",
                "-p",
                "trajectory:=circle",
                "-p",
                f"run_id:={args.run_id}",
                "-p",
                "cmd_topic:=/cmd_vel",
            ],
            stdout=logger_log,
            stderr=subprocess.STDOUT,
        )
        bag_p = subprocess.Popen(
            [
                "ros2",
                "bag",
                "record",
                "-o",
                str(run_dir / "bag"),
                "/robot_state",
                "/espnow_link",
                "/odom_raw",
                "/odom_camera",
                "/odometry/filtered",
                "/desired_trajectory",
                "/tracking_error",
                "/cmd_vel",
                "/cmd_vel_robot",
                "/absmc/diagnostics",
                "/imu/data",
            ],
            stdout=bag_log,
            stderr=subprocess.STDOUT,
        )
        absmc_p = subprocess.Popen(
            [
                str(INSTALL_BIN / "absmc_circle"),
                "--ros-args",
                "-p",
                f"profile:={args.profile}",
                "-r",
                "/absmc/candidate_cmd:=/cmd_vel",
            ],
            stdout=absmc_log,
            stderr=subprocess.STDOUT,
        )

        # 3. Wait up to 4.5 s for DDS discovery & fresh telemetry on all 3 topics
        t_wait = time.monotonic()
        while time.monotonic() - t_wait < 4.5:
            rclpy.spin_once(node, timeout_sec=0.05)
            now = time.monotonic()
            if (
                state["rs_t"] is not None
                and state["ekf_t"] is not None
                and state["cam_t"] is not None
                and (now - state["rs_t"]) < 0.25
                and (now - state["ekf_t"]) < 0.25
                and (now - state["cam_t"]) < 0.25
                and node.count_publishers("/cmd_vel") == 1
                and enable_cli.service_is_ready()
            ):
                break

        now = time.monotonic()
        pubs = node.count_publishers("/cmd_vel")
        rs_cur = state["rs"]
        if pubs != 1:
            status, abort_reason = "aborted", f"pre_arm_cmd_vel_publishers_{pubs}"
        elif state["rs_t"] is None or (now - state["rs_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_robot_state_stale"
        elif state["ekf_t"] is None or (now - state["ekf_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_ekf_stale"
        elif state["cam_t"] is None or (now - state["cam_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_camera_stale"
        elif rs_cur and (rs_cur[0] != 0 or rs_cur[1] != 0):
            status, abort_reason = "aborted", f"pre_arm_nonzero_rpm_{rs_cur}"

        # 4. Arm controller for ONE finite lap (retry briefly while absmc_circle matches /odometry/filtered)
        if status == "finished":
            resp = None
            for _ in range(8):
                resp = call_enable(True, timeout_s=2.0)
                if resp is not None and resp.success:
                    break
                t_r = time.monotonic()
                while time.monotonic() - t_r < 0.4:
                    rclpy.spin_once(node, timeout_sec=0.05)
            if resp is None or not resp.success:
                status, abort_reason = "aborted", f"arm_failed_{resp}"
            else:
                t_arm = time.monotonic()
                print(f"ARMED OK at {t_arm:.3f}; running {args.duration_s:.1f}s...", flush=True)
                while time.monotonic() - t_arm < args.duration_s:
                    rclpy.spin_once(node, timeout_sec=0.05)
                    now = time.monotonic()
                    if state["rs_t"] is None or (now - state["rs_t"]) > 0.45:
                        status, abort_reason = "aborted", "watchdog_robot_state_stall"
                        break
                    if state["ekf_t"] is None or (now - state["ekf_t"]) > 0.45:
                        status, abort_reason = "aborted", "watchdog_ekf_stall"
                        break
                    if state["cam_t"] is None or now-state["cam_t"] > 0.5:
                        status, abort_reason = "aborted", "watchdog_camera_stall"
                        break
                    if node.count_publishers("/cmd_vel") != 1:
                        status, abort_reason = "aborted", "command_publisher_count_changed"
                        break
                    err = state["error"]
                    if err and (not all(__import__('math').isfinite(v) for v in err) or __import__('math').hypot(err[0],err[1]) > 0.15):
                        status, abort_reason = "aborted", "tracking_error_over_15cm_or_nonfinite"
                        break
                    if int(now-t_arm) != state.get("last_report_second"):
                        state["last_report_second"] = int(now-t_arm)
                        if int(now-t_arm) % 10 == 0:
                            print(json.dumps(dict(stage="running", armed_s=round(now-t_arm,1),
                                camera=state["cam_pose"], error=err, rpm_x10=state["rs"])),flush=True)
                    if absmc_p.poll() is not None:
                        status, abort_reason = "aborted", f"absmc_exited_early_{absmc_p.returncode}"
                        break

    except BaseException as exc:
        status = "aborted"
        abort_reason = f"exception_{type(exc).__name__}_{exc}"
    finally:
        # 5. Disarm + kill absmc_circle so robot_serial_bridge watchdog emits STM32 STOP\r\n
        call_enable(False, timeout_s=2.0)
        stop_proc(absmc_p, sig=signal.SIGINT, timeout_s=3.0)
        t_stop = time.monotonic()

        # 6. Observe 4.0 s fresh post-STOP /robot_state for RPM==0
        zero_streak = 0
        last_rs_t = state["rs_t"] or t_stop
        while time.monotonic() - t_stop < 4.0:
            rclpy.spin_once(node, timeout_sec=0.04)
            if state["rs_t"] and state["rs_t"] > last_rs_t and state["rs_t"] > (t_stop + 0.35):
                last_rs_t = state["rs_t"]
                rs = state["rs"]
                if rs and len(rs) >= 2 and rs[0] == 0 and rs[1] == 0:
                    zero_streak += 1
                    if zero_streak >= 5:
                        stop_observed = True
                else:
                    zero_streak = 0

        if not stop_observed:
            status = "aborted"
            if abort_reason is None:
                abort_reason = "post_stop_rpm_zero_not_confirmed"

        # 7. Flush and stop logger & bag
        stop_proc(logger_p, sig=signal.SIGINT, timeout_s=4.0)
        stop_proc(bag_p, sig=signal.SIGINT, timeout_s=5.0)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "run_dir": str(run_dir),
        "configuration": "E1p3_forward5cm_user_reported",
        "payload_mass_is_approximate": True,
        "payload_placement": "payload center 5cm forward, laterally centered, user reported; not independently surveyed",
        "payload_mass_kg_nominal": 1.3,
        "payload_offset_x_m": 0.05,
        "payload_offset_y_m": None,
        "total_mass_kg_nominal": None,
        "controller": f"ABSMC_{args.profile}",
        "profile": args.profile,
        "limits": {"v_max_mps": 0.18, "w_max_rad_s": 0.80, "prevent_wheel_reversal": True},
        "circle_ref": {"radius_m": 1.0, "w_ref_rad_s": 0.108, "v_ref_mps": 0.108},
        "operator_confirmation": args.operator_confirmed.strip(),
        "gate1_reference": "20261205_102552_hoang_sign_gate_N_ccw: official FAIL; timing issue retained; operator requested Circle after camera/floor confirmation",
        "duration_armed_s": round((t_stop - t_arm) if t_arm > 0 else 0.0, 3),
        "cmd_vel_count": state["cmd_n"],
        "stop_observed": stop_observed,
        "status": status,
        "abort_reason": abort_reason,
        "last_robot_state": state["rs"],
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # Write SHA256SUMS for top-level files
    top_files: List[str] = sorted(
        p.name for p in run_dir.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt"
    )
    sums = [f"{sha256_file(run_dir / fn)}  {fn}\n" for fn in top_files]
    (run_dir / "SHA256SUMS.txt").write_text("".join(sums), encoding="utf-8")

    print(json.dumps(manifest, indent=2), flush=True)
    if not stop_observed:
        print("WARNING: POST-STOP RPM=0 NOT CONFIRMED — OPERATOR CUT MOTOR POWER IMMEDIATELY!")
    return 0 if status == "finished" else 1


if __name__ == "__main__":
    raise SystemExit(main())
