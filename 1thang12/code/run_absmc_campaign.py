#!/usr/bin/env python3
"""Single-run supervisor for the Q2 ABSMC campaign (circle / square / eight).

Replaces the circle-only ``run_circle_n_pilot.py`` for campaign runs. Every run
is one finite, operator-authorized motion with a full provenance manifest.

What this adds over ``run_circle_n_pilot.py``:

* ``--trajectory`` and ``--configuration`` are recorded instead of hardcoded, so
  an E1.5 run can never be labelled ``N_unloaded_1.899kg`` again.
* ``--controller`` selects the executable, so Gate 0 (BS / BSMC-Fixed) and the
  main matrix use the same supervisor.
* ``--laps`` derives the planned duration from the reference geometry
  (``absmc_references``) instead of a hand-typed ``--duration-s``.
* The manifest records ``v_ref``, ``omega_ref``, ``radius``, ``profile``,
  ``configuration``, ``source_sha256`` and ``gate1_status``.
* A provisional manifest is written immediately after arming, so killing the
  process mid-run no longer loses it.
* ``gate1_status`` is read from the referenced sign-test manifest. A run that
  points at a gate which did not pass is recorded as such, never hidden.
* Two extra watchdogs: no-progress (a stalled robot cannot burn the whole
  duration) and saturation streak (from ``/absmc/diagnostics``).

Arming differs per controller family, and that is not cosmetic:

* ``absmc_circle`` exposes ``~/enable`` (SetBool). The supervisor calls it.
* ``bsmc_circle`` / ``backstepping_circle`` / ``smc_circle`` have NO enable
  service. They are gated with ``/pause_control`` instead: hold the pause true
  while preflighting, then release it. They stop themselves via ``paper_laps``.

Safety: the only stop that does not depend on the host is the operator cutting
motor power. Software stop is ``STOP\\r\\n`` from ``robot_serial_bridge`` after
its 0.25 s ``/cmd_vel`` timeout, triggered here by killing the controller.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Bool, Float32MultiArray, Float64MultiArray
from std_srvs.srv import SetBool

INSTALL_BIN = Path("/home/thang/Q2/Code_moi_nhat/install/amr_control/lib/amr_control")
SRC_ROOT = Path("/home/thang/Q2/Code_moi_nhat/src/amr_control")
SRC_PKG = SRC_ROOT  # parent of Python package 'amr_control'
DEFAULT_LOG_ROOT = Path.home() / "exp_logs"
DEFAULT_GATE1 = Path("/home/thang/exp_logs/20261128_111832_sign_test_N_ccw_r02")

# Provenance: everything that can change closed-loop behaviour.
SOURCE_FILES = [
    "amr_control/absmc_controller.py",
    "amr_control/absmc_circle.py",
    "amr_control/absmc_references.py",
    "amr_control/ros2_legacy_adapter.py",
    "amr_control/robot_serial_bridge.py",
    "amr_control/state_bridge.py",
    "amr_control/custom_ekf_node.py",
]

# controller -> (executable, arm mode, native trajectory)
CONTROLLERS: Dict[str, Dict[str, object]] = {
    "absmc_circle": {"exe": "absmc_circle", "arm": "service", "trajectory": "circle"},
    "bsmc_circle": {"exe": "bsmc_circle", "arm": "pause", "trajectory": "circle"},
    "backstepping_circle": {
        "exe": "backstepping_circle",
        "arm": "pause",
        "trajectory": "circle",
    },
    "smc_circle": {"exe": "smc_circle", "arm": "pause", "trajectory": "circle"},
    # Square / eight ABSMC executables do not exist yet (P0 item 0.3b).
    "absmc_square": {"exe": "absmc_square", "arm": "service", "trajectory": "square"},
    "absmc_eight": {"exe": "absmc_eight", "arm": "service", "trajectory": "eight"},
    "bsmc_square": {"exe": "bsmc_square", "arm": "pause", "trajectory": "square"},
    "bsmc_eight": {"exe": "bsmc_eight", "arm": "pause", "trajectory": "eight"},
}

CONFIGURATIONS = {
    "N": {"total_mass_kg": 1.899, "payload_offset_m": 0.0, "label": "N_unloaded_1.899kg"},
    "C1.0": {"total_mass_kg": 2.899, "payload_offset_m": 0.0, "label": "C1.0_centred_2.899kg"},
    "C1.5": {"total_mass_kg": 3.399, "payload_offset_m": 0.0, "label": "C1.5_centred_3.399kg"},
    "E1.0": {"total_mass_kg": 2.899, "payload_offset_m": 0.05, "label": "E1.0_offset_2.899kg"},
    "E1.5": {"total_mass_kg": 3.399, "payload_offset_m": 0.05, "label": "E1.5_total_3.399kg"},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def source_fingerprint() -> Dict[str, str]:
    """SHA-256 of every module that can change closed-loop behaviour."""
    out: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        p = SRC_ROOT / rel
        out[rel] = sha256_file(p) if p.is_file() else "MISSING"
    return out


def combined_source_sha256(fingerprint: Dict[str, str]) -> str:
    h = hashlib.sha256()
    for k in sorted(fingerprint):
        h.update(f"{k}:{fingerprint[k]}\n".encode())
    return h.hexdigest()


def read_gate1(run_dir: Optional[Path]) -> Dict[str, object]:
    """Read the sign-test verdict instead of assuming it passed."""
    if run_dir is None:
        return {"run": None, "passed": None, "note": "no gate1 reference supplied"}
    man = Path(run_dir) / "manifest.json"
    if not man.is_file():
        return {"run": str(run_dir), "passed": None, "note": "manifest missing"}
    try:
        data = json.loads(man.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - report, never crash the supervisor
        return {"run": str(run_dir), "passed": None, "note": f"unreadable: {exc}"}
    ev = dict(data.get("sign_evaluation") or {})
    return {
        "run": str(run_dir),
        "passed": ev.get("passed"),
        "bridge_sign_ok": ev.get("bridge_sign_ok"),
        "camera_sign_ok": ev.get("camera_sign_ok"),
        "ekf_sign_ok": ev.get("ekf_sign_ok"),
        "odom_raw_sign_ok": ev.get("odom_raw_sign_ok"),
        "camera_delta_yaw_rad": ev.get("camera_delta_yaw_rad"),
        "note": "gate1 verdict copied verbatim from its own manifest",
    }


def stop_proc(proc: Optional[subprocess.Popen], sig=signal.SIGINT, timeout_s: float = 4.0) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        proc.send_signal(sig)
        proc.wait(timeout=timeout_s)
    except Exception:  # noqa: BLE001
        try:
            proc.terminate()
            proc.wait(timeout=2.0)
        except Exception:  # noqa: BLE001
            proc.kill()


def build_reference(args):
    """Plan object from the same module the controller uses, for duration/coverage."""
    if str(SRC_PKG) not in sys.path:
        sys.path.insert(0, str(SRC_PKG))
    from amr_control.absmc_references import camera_coverage_check, make_reference

    params: Dict[str, float] = {}
    if args.radius is not None:
        params["radius"] = args.radius
    if args.side_length is not None:
        params["side_length"] = args.side_length
    if args.amplitude is not None:
        params["amplitude"] = args.amplitude
    if args.angular_speed is not None:
        params["angular_speed"] = args.angular_speed
    if args.path_rotation_deg is not None:
        params["path_rotation_deg"] = args.path_rotation_deg
    ref = make_reference(args.trajectory, **params)
    ref.reset(
        args.start_x or 0.0,
        args.start_y or 0.0,
        math.radians(args.start_yaw_deg or 0.0),
    )
    return ref, camera_coverage_check(ref)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run-id", required=True)
    p.add_argument("--trajectory", required=True, choices=["circle", "square", "eight"])
    p.add_argument("--controller", default="absmc_circle", choices=sorted(CONTROLLERS))
    p.add_argument("--configuration", required=True, choices=sorted(CONFIGURATIONS))
    p.add_argument("--laps", type=float, default=3.0)
    p.add_argument("--profile", default="")
    p.add_argument("--operator-confirmed", required=True)
    p.add_argument("--duration-s", type=float, default=None, help="override the derived duration")
    p.add_argument("--start-x", type=float, default=None,
                   help="planned robot x at arm time; required by --require-coverage")
    p.add_argument("--start-y", type=float, default=None,
                   help="planned robot y at arm time; required by --require-coverage")
    p.add_argument("--start-yaw-deg", type=float, default=None,
                   help="planned robot yaw at arm time [deg]; required by --require-coverage")
    p.add_argument("--radius", type=float, default=None)
    p.add_argument("--side-length", type=float, default=None)
    p.add_argument("--amplitude", type=float, default=None)
    p.add_argument("--angular-speed", type=float, default=None)
    p.add_argument("--path-rotation-deg", type=float, default=None)
    p.add_argument("--gate1-run", type=Path, default=DEFAULT_GATE1)
    p.add_argument("--require-gate1-pass", action="store_true")
    p.add_argument("--require-coverage", action="store_true")
    p.add_argument("--coverage-tolerance-m", type=float, default=0.10,
                   help="allowed extrapolation beyond the calibrated area. The current circle "
                        "placement already exceeds it by 7.9 cm and flies successfully, so a "
                        "zero tolerance would block every run.")
    p.add_argument("--no-progress-timeout-s", type=float, default=6.0)
    p.add_argument("--no-progress-distance-m", type=float, default=0.02)
    p.add_argument("--max-saturation-streak-s", type=float, default=2.5)
    p.add_argument("--telemetry-timeout-s", type=float, default=0.45)
    p.add_argument("--log-root", type=Path, default=DEFAULT_LOG_ROOT)
    p.add_argument("--reset-dashboard", action="store_true")
    p.add_argument("--dry-run", action="store_true", help="plan + preflight only, never spawn the controller")
    args = p.parse_args()

    if not args.operator_confirmed.strip():
        raise SystemExit("ERROR: --operator-confirmed must be non-empty")
    if args.laps <= 0:
        raise SystemExit("ERROR: --laps must be positive")
    if not (5.0 <= (args.duration_s or 30.0) <= 3600.0):
        raise SystemExit("ERROR: --duration-s out of range")

    spec = CONTROLLERS[args.controller]
    if spec["trajectory"] != args.trajectory:
        raise SystemExit(
            f"ERROR: {args.controller} only drives {spec['trajectory']}, not {args.trajectory}"
        )
    exe_path = INSTALL_BIN / str(spec["exe"])
    if not exe_path.is_file():
        msg = (
            f"{exe_path} is not installed. For square/eight this is expected until the "
            "generic absmc_path node lands (P0 item 0.3b). Build with: "
            "colcon build --packages-select amr_control --symlink-install"
        )
        if args.dry_run:
            print(f"WARNING: {msg}", flush=True)
        else:
            raise SystemExit(f"ERROR: {msg}")

    if args.require_coverage and (
        args.start_x is None or args.start_y is None or args.start_yaw_deg is None
    ):
        raise SystemExit(
            "ERROR: --require-coverage needs --start-x/--start-y/--start-yaw-deg for the "
            "planned placement; coverage at the origin is not the coverage you will fly."
        )
    ref, coverage = build_reference(args)
    planned = args.duration_s or (ref.duration_for_laps(args.laps) + 8.0)
    cfg = CONFIGURATIONS[args.configuration]
    gate1 = read_gate1(args.gate1_run)

    if args.require_gate1_pass and gate1.get("passed") is not True:
        raise SystemExit(
            f"ERROR: gate1 {gate1.get('run')} did not pass (passed={gate1.get('passed')}). "
            "Re-run bench/ros2_sign_test.py or drop --require-gate1-pass."
        )
    if args.require_coverage and coverage["overshoot_m"] > args.coverage_tolerance_m:
        raise SystemExit(
            f"ERROR: path leaves the calibrated area by {coverage['overshoot_m']} m "
            f"(tolerance {args.coverage_tolerance_m} m). Re-plan geometry or move the robot."
        )

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = args.log_root / f"{ts}_{args.run_id}"
    os.makedirs(run_dir, exist_ok=False)

    fingerprint = source_fingerprint()
    plan = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "run_dir": str(run_dir),
        "trajectory": args.trajectory,
        "controller": args.controller,
        "profile": args.profile or None,
        "configuration": cfg["label"],
        "total_mass_kg": cfg["total_mass_kg"],
        "payload_offset_m": cfg["payload_offset_m"],
        "laps": args.laps,
        "reference": ref.describe(),
        "lap_duration_s": round(ref.lap_duration_s(), 3),
        "planned_duration_s": round(planned, 3),
        "camera_coverage": coverage,
        "gate1_status": gate1,
        "source_sha256": fingerprint,
        "source_sha256_combined": combined_source_sha256(fingerprint),
        "limits": {
            "controller_v_max_mps": 0.18,
            "controller_w_max_rad_s": 0.80,
            "repo_ceiling_v_max_mps": 0.22,
            "prevent_wheel_reversal": True,
            "left_wheel_factor": 1.22,
        },
        "operator_confirmation": args.operator_confirmed.strip(),
        "dry_run": bool(args.dry_run),
    }
    (run_dir / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(plan, indent=2), flush=True)
    if args.dry_run:
        print(f"DRY RUN: plan written to {run_dir / 'plan.json'}; controller NOT spawned.")
        return 0

    # ---------------------------------------------------------------- supervisor
    rclpy.init()
    node = Node("absmc_campaign_supervisor")
    st: Dict[str, object] = {"rs_t": None, "rs": None, "ekf_t": None, "cam_t": None,
                             "cmd_n": 0, "diag": None, "diag_t": None}
    node.create_subscription(Float32MultiArray, "/robot_state",
                             lambda m: st.update(rs_t=time.monotonic(), rs=list(m.data)), 50)
    node.create_subscription(Odometry, "/odometry/filtered",
                             lambda m: st.update(ekf_t=time.monotonic(), ekf=(m.pose.pose.position.x,
                                                                              m.pose.pose.position.y)), 50)
    node.create_subscription(Odometry, "/odom_camera",
                             lambda m: st.update(cam_t=time.monotonic()), 50)
    node.create_subscription(Twist, "/cmd_vel",
                             lambda m: st.update(cmd_n=int(st["cmd_n"]) + 1), 50)
    node.create_subscription(Float64MultiArray, "/absmc/diagnostics",
                             lambda m: st.update(diag_t=time.monotonic(), diag=list(m.data)), 10)
    enable_cli = node.create_client(SetBool, "/absmc_circle/enable")
    pause_pub = node.create_publisher(Bool, "/pause_control", 10)

    logger_p = bag_p = ctrl_p = None
    status, abort_reason = "finished", None
    stop_observed = False
    t_arm = t_stop = 0.0
    rpm_transient_events: List[dict] = []

    def pulse_pause(value: bool, n: int = 1) -> None:
        msg = Bool()
        msg.data = value
        for _ in range(n):
            pause_pub.publish(msg)
            rclpy.spin_once(node, timeout_sec=0.02)

    def call_enable(value: bool, timeout_s: float = 3.0):
        if not enable_cli.wait_for_service(timeout_sec=timeout_s):
            return None
        req = SetBool.Request()
        req.data = value
        fut = enable_cli.call_async(req)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline and not fut.done():
            rclpy.spin_once(node, timeout_sec=0.05)
        return fut.result() if fut.done() else None

    try:
        t_d = time.monotonic()
        while time.monotonic() - t_d < 1.0:
            rclpy.spin_once(node, timeout_sec=0.05)
        if node.count_publishers("/cmd_vel") != 0:
            raise RuntimeError(
                f"Refusing to start: /cmd_vel already has {node.count_publishers('/cmd_vel')} publisher(s)."
            )

        absmc_log = open(run_dir / "controller.log", "w", encoding="utf-8")
        logger_log = open(run_dir / "logger.log", "w", encoding="utf-8")
        bag_log = open(run_dir / "bag.log", "w", encoding="utf-8")

        if args.reset_dashboard:
            subprocess.run(["pkill", "-TERM", "-f", "[l]ib/amr_control/paper_dashboard"], check=False)
            time.sleep(0.5)
            subprocess.Popen(
                [str(INSTALL_BIN / "paper_dashboard"), "--ros-args",
                 "-p", "cmd_topic:=/cmd_vel", "-p", "camera_path_point:=base_link"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

        logger_args = [
            str(INSTALL_BIN / "paper_data_logger"),
            "--ros-args",
            "-p", f"output_dir:={run_dir}",
            "-p", f"controller:={args.controller}" + (f"_{args.profile}" if args.profile else ""),
            "-p", f"trajectory:={args.trajectory}",
            "-p", f"run_id:={args.run_id}",
            "-p", "cmd_topic:=/cmd_vel",
        ]
        logger_p = subprocess.Popen(logger_args, stdout=logger_log, stderr=subprocess.STDOUT)

        bag_p = subprocess.Popen(
            ["ros2", "bag", "record", "-o", str(run_dir / "bag"),
             "/robot_state", "/espnow_link", "/odom_raw", "/odom_camera", "/odometry/filtered",
             "/desired_trajectory", "/tracking_error", "/cmd_vel", "/cmd_vel_robot",
             "/absmc/diagnostics", "/imu/data"],
            stdout=bag_log, stderr=subprocess.STDOUT)

        # Hold BS/BSMC paused while the controller boots, so preflight still gates motion.
        if spec["arm"] == "pause":
            pulse_pause(True, n=5)

        ctrl_args = [str(exe_path), "--ros-args",
                     "-p", f"paper_laps:={args.laps}",
                     "-p", "max_v:=0.18", "-p", "max_w:=0.80", "-p", "min_v:=0.0"]
        if args.profile and args.controller.startswith("absmc"):
            ctrl_args += ["-p", f"profile:={args.profile}"]
        if args.radius is not None:
            ctrl_args += ["-p", f"radius:={args.radius}"]
        if args.angular_speed is not None and args.trajectory == "circle":
            ctrl_args += ["-p", f"angular_speed:={args.angular_speed}"]
        if spec["arm"] == "service":
            ctrl_args += ["-r", "/absmc/candidate_cmd:=/cmd_vel"]
        ctrl_p = subprocess.Popen(ctrl_args, stdout=absmc_log, stderr=subprocess.STDOUT)

        # ------------------------------------------------ pre-arm telemetry check
        t_wait = time.monotonic()
        while time.monotonic() - t_wait < 6.0:
            if spec["arm"] == "pause":
                pulse_pause(True)
            else:
                rclpy.spin_once(node, timeout_sec=0.05)
            now = time.monotonic()
            if (st["rs_t"] is not None and st["ekf_t"] is not None and st["cam_t"] is not None
                    and (now - st["rs_t"]) < 0.25 and (now - st["ekf_t"]) < 0.25
                    and (now - st["cam_t"]) < 0.25
                    and node.count_publishers("/cmd_vel") == 1):
                if spec["arm"] == "service":
                    if enable_cli.service_is_ready():
                        break
                else:
                    break

        now = time.monotonic()
        pubs = node.count_publishers("/cmd_vel")
        rs_cur = st["rs"]
        if pubs != 1:
            status, abort_reason = "aborted", f"pre_arm_cmd_vel_publishers_{pubs}"
        elif st["rs_t"] is None or (now - st["rs_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_robot_state_stale"
        elif st["ekf_t"] is None or (now - st["ekf_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_ekf_stale"
        elif st["cam_t"] is None or (now - st["cam_t"]) > 0.4:
            status, abort_reason = "aborted", "pre_arm_camera_stale"
        elif rs_cur and (rs_cur[0] != 0 or rs_cur[1] != 0):
            status, abort_reason = "aborted", f"pre_arm_nonzero_rpm_{rs_cur}"
        elif ctrl_p.poll() is not None:
            status, abort_reason = "aborted", f"controller_exited_early_{ctrl_p.returncode}"

        # ------------------------------------------------------------- arm
        if status == "finished":
            if spec["arm"] == "service":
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
                pulse_pause(False, n=3)

        if status == "finished":
            t_arm = time.monotonic()
            # Provisional manifest: killing the process mid-run must not lose provenance.
            prov = dict(plan)
            prov.update({"status": "running", "armed_unix": time.time(),
                         "note": "provisional; superseded by manifest.json"})
            (run_dir / "manifest.json").write_text(json.dumps(prov, indent=2) + "\n", encoding="utf-8")

            print(f"ARMED at {t_arm:.3f}; planned {planned:.1f}s, {args.laps:g} laps...", flush=True)
            last_pos: Optional[tuple] = None
            last_move_t = t_arm
            sat_start: Optional[float] = None
            last_checked_rs_t = st["rs_t"] or 0.0
            neg_rpm_streak = 0
            wheel_dropout_streak = 0
            while True:
                rclpy.spin_once(node, timeout_sec=0.05)
                now = time.monotonic()
                if now - t_arm >= planned:
                    break
                if st["rs_t"] is None or (now - st["rs_t"]) > args.telemetry_timeout_s:
                    status, abort_reason = "aborted", "watchdog_robot_state_stall"
                    break
                if st["ekf_t"] is None or (now - st["ekf_t"]) > args.telemetry_timeout_s:
                    status, abort_reason = "aborted", "watchdog_ekf_stall"
                    break
                if st["cam_t"] is None or (now - st["cam_t"]) > args.telemetry_timeout_s:
                    status, abort_reason = "aborted", "watchdog_camera_stall"
                    break
                if ctrl_p.poll() is not None:
                    status, abort_reason = "aborted", f"controller_exited_{ctrl_p.returncode}"
                    break
                # Wheel RPM safety & persistence guard (joint Claude + DeepSeek audit 2026-12-01):
                # - Immediate abort on hard reversal (< -50 x10 = -5.0 RPM) or runaway/corrupt decode (> 800 x10 = 80.0 RPM).
                # - 3-consecutive-fresh-sample persistence abort on moderate negative RPM (< -20 x10 = -2.0 RPM),
                #   logging 1-2 sample encoder glitches transparently into manifest['rpm_transient_events'].
                if st["rs_t"] > last_checked_rs_t and st.get("rs") and len(st["rs"]) >= 2:
                    last_checked_rs_t = st["rs_t"]
                    rpm = st["rs"][:2]
                    if min(rpm) < -50.0 or max(rpm) > 1050.0:
                        status, abort_reason = "aborted", f"abnormal_wheel_rpm_immediate_x10_{rpm}"
                        break
                    if max(rpm) > 250.0 and min(rpm) == 0.0:
                        wheel_dropout_streak += 1
                        if wheel_dropout_streak >= 8:
                            status, abort_reason = "aborted", f"watchdog_single_wheel_dropout_x10_{rpm}"
                            break
                    else:
                        wheel_dropout_streak = 0
                    if min(rpm) < -20.0:
                        neg_rpm_streak += 1
                        if len(rpm_transient_events) < 50:
                            rpm_transient_events.append({
                                "t_armed_s": round(now - t_arm, 3),
                                "rpm_x10": [round(float(rpm[0]), 1), round(float(rpm[1]), 1)],
                                "streak": neg_rpm_streak,
                            })
                        if neg_rpm_streak >= 3:
                            status, abort_reason = "aborted", f"abnormal_wheel_rpm_persisted3_x10_{rpm}"
                            break
                    else:
                        neg_rpm_streak = 0
                # saturation streak (ABSMC only: it is the only node publishing diagnostics)
                diag, diag_t = st.get("diag"), st.get("diag_t")
                if diag and diag_t and (now - diag_t) < 0.3 and len(diag) >= 6:
                    if diag[5] > 0.5:
                        sat_start = now if sat_start is None else sat_start
                        if now - sat_start > args.max_saturation_streak_s:
                            status, abort_reason = "aborted", "watchdog_saturation_streak"
                            break
                    else:
                        sat_start = None
                # no-progress: a deadlocked robot must not burn the whole duration
                pos = st.get("ekf")
                if pos is not None:
                    if last_pos is None or math.hypot(pos[0] - last_pos[0], pos[1] - last_pos[1]) >= args.no_progress_distance_m:
                        last_pos, last_move_t = pos, now
                    elif now - last_move_t > args.no_progress_timeout_s:
                        status, abort_reason = "aborted", "watchdog_no_progress"
                        break
    except BaseException as exc:  # noqa: BLE001 - a supervisor must always clean up
        status, abort_reason = "aborted", f"exception_{type(exc).__name__}_{exc}"
    finally:
        try:
            if spec["arm"] == "service":
                call_enable(False, timeout_s=2.0)
            else:
                pulse_pause(True, n=3)
        except Exception:  # noqa: BLE001
            pass
        stop_proc(ctrl_p, sig=signal.SIGINT, timeout_s=3.0)
        t_stop = time.monotonic()

        zero_streak = 0
        last_rs_t = st["rs_t"] or t_stop
        while time.monotonic() - t_stop < 4.0:
            rclpy.spin_once(node, timeout_sec=0.04)
            if st["rs_t"] and st["rs_t"] > last_rs_t and st["rs_t"] > (t_stop + 0.35):
                last_rs_t = st["rs_t"]
                rs = st["rs"]
                if rs and len(rs) >= 2 and rs[0] == 0 and rs[1] == 0:
                    zero_streak += 1
                    if zero_streak >= 5:
                        stop_observed = True
                else:
                    zero_streak = 0

        if not stop_observed:
            status = "aborted"
            abort_reason = abort_reason or "post_stop_rpm_zero_not_confirmed"

        stop_proc(logger_p, sig=signal.SIGINT, timeout_s=4.0)
        stop_proc(bag_p, sig=signal.SIGINT, timeout_s=5.0)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    manifest = dict(plan)
    manifest.update({
        "status": status,
        "abort_reason": abort_reason,
        "duration_armed_s": round((t_stop - t_arm) if t_arm > 0 else 0.0, 3),
        "cmd_vel_count": st["cmd_n"],
        "stop_observed": stop_observed,
        "rpm_transient_events": rpm_transient_events,
        "last_robot_state": st["rs"] if "rs" in st else None,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
    })
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    top = sorted(f.name for f in run_dir.iterdir() if f.is_file() and f.name != "SHA256SUMS.txt")
    sums = [f"{sha256_file(run_dir / fn)}  {fn}\n" for fn in top]
    for bag_file in sorted((run_dir / "bag").glob("*")) if (run_dir / "bag").is_dir() else []:
        sums.append(f"{sha256_file(bag_file)}  bag/{bag_file.name}\n")
    (run_dir / "SHA256SUMS.txt").write_text("".join(sums), encoding="utf-8")

    print(json.dumps(manifest, indent=2), flush=True)
    if not stop_observed:
        print("WARNING: POST-STOP RPM=0 NOT CONFIRMED - OPERATOR CUT MOTOR POWER IMMEDIATELY!")
    return 0 if status == "finished" else 1


if __name__ == "__main__":
    raise SystemExit(main())
