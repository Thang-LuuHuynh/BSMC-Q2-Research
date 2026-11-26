#!/usr/bin/env python3
"""Ubuntu 22.04 ROS 2 Operator GUI for Q2 ABSMC / Baseline Hardware Trials.

Features:
  - Correct Circle XY reference plot (raw /desired_trajectory, never square-boxed)
    alongside /odometry/filtered and /odom_camera.
  - Live telemetry: tracking errors (ex, ey, eth + RMSE_p), wheel RPM & gyro
    (/robot_state), ABSMC adaptive gains & saturation (/absmc/diagnostics),
    command velocities (/cmd_vel or /absmc/candidate_cmd + /cmd_vel_robot),
    ESP-NOW link loss, and /cmd_vel publisher conflict detection (>1 = ALARM).
  - Strict operator-gated trial lifecycle (q2_operator_core.TrialStateMachine):
      IDLE -> CASE_SELECTED -> PREPARED -> RECORDING_ARMED -> RUNNING -> COMPLETED/ABORTED
    * Zero auto-motion on Select Case, Prepare Trial, or Start Recording.
    * Legacy auto-start controllers (bsmc/backstepping/smc_circle) are NEVER
      spawned until preflight PASS + recording active + 4 physical interlocks
      + operator typed "robot ready".
    * Always-enabled red PAUSE / E-STOP button (+ Esc hotkey).
  - Separate Lap (k/3) and Repetition (r/5) progress tracking.
  - Unified 25 Hz CSV + `ros2 bag record` + `trial_manifest.json` + SHA-256 validator.

No firmware, safety-limit, or controller-gain modifications are performed.
"""

from __future__ import annotations

import math
import os
import signal
import subprocess
import threading
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import messagebox, ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import rclpy
from geometry_msgs.msg import Point, Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Bool, Float32MultiArray, Float64MultiArray
from std_srvs.srv import SetBool

from .q2_operator_core import (
    CASE_CATALOG,
    CONTROLLER_CATALOG,
    LapProgressTracker,
    PhysicalInterlocks,
    SensorHealth,
    SessionProgressTracker,
    StopEvidence,
    TrialArtifactWriter,
    TrialConfig,
    TrialState,
    TrialStateMachine,
    build_controller_command,
    build_rosbag_command,
    build_unified_csv_row,
    current_git_sha,
    format_age_or_unknown,
    persist_stop_evidence,
    persist_validation_result,
    validate_trial_bundle,
)


def _yaw_from_quat(q) -> float:
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def _stamp_sec(msg) -> float:
    return float(msg.header.stamp.sec) + float(msg.header.stamp.nanosec) * 1e-9


def _terminate_proc(proc: Optional[subprocess.Popen], timeout: float = 2.0) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=timeout)
    except Exception:
        try:
            proc.terminate()
            proc.wait(timeout=1.0)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


class Q2OperatorROSNode(Node):
    """ROS 2 telemetry subscriber, E-STOP publisher, and unified CSV sampler."""

    MAX_XY = 30_000
    MAX_TS = 10_000

    def __init__(self):
        super().__init__("q2_operator_gui")
        self.declare_parameter("camera_topic", "/odom_camera")
        self.declare_parameter("odom_topic", "/odometry/filtered")
        self.declare_parameter("desired_topic", "/desired_trajectory")
        self.declare_parameter("error_topic", "/tracking_error")
        self.declare_parameter("cmd_topic", "/cmd_vel")
        self.declare_parameter("candidate_cmd_topic", "/absmc/candidate_cmd")
        self.declare_parameter("robot_cmd_topic", "/cmd_vel_robot")
        self.declare_parameter("robot_state_topic", "/robot_state")
        self.declare_parameter("espnow_link_topic", "/espnow_link")
        self.declare_parameter("absmc_diag_topic", "/absmc/diagnostics")

        self.lock = threading.Lock()
        self.t0 = time.monotonic()

        # Telemetry histories
        self.desired_x = deque(maxlen=self.MAX_XY)
        self.desired_y = deque(maxlen=self.MAX_XY)
        self.odom_x = deque(maxlen=self.MAX_XY)
        self.odom_y = deque(maxlen=self.MAX_XY)
        self.cam_x = deque(maxlen=self.MAX_XY)
        self.cam_y = deque(maxlen=self.MAX_XY)

        self.err_t = deque(maxlen=self.MAX_TS)
        self.err_ex = deque(maxlen=self.MAX_TS)
        self.err_ey = deque(maxlen=self.MAX_TS)
        self.err_eth = deque(maxlen=self.MAX_TS)

        self.rpm_t = deque(maxlen=self.MAX_TS)
        self.rpm_l = deque(maxlen=self.MAX_TS)
        self.rpm_r = deque(maxlen=self.MAX_TS)
        self.gyro_z = deque(maxlen=self.MAX_TS)

        self.diag_t = deque(maxlen=self.MAX_TS)
        self.kh1_hist = deque(maxlen=self.MAX_TS)
        self.kh2_hist = deque(maxlen=self.MAX_TS)
        self.sat_hist = deque(maxlen=self.MAX_TS)

        # Latest snapshots for CSV & health
        self.latest = {
            "odom": {}, "cam": {}, "desired": {}, "err": {},
            "cmd": {}, "cmd_robot": {}, "state": {}, "link": {}, "diag": {},
        }
        self._cam_rx_times = deque(maxlen=100)
        self._odom_rx_times = deque(maxlen=100)
        self._state_last_rx: Optional[float] = None
        self._link_gaps = deque(maxlen=500)
        self.paused_flag = False

        # Active trial writer & lap tracker (owned by GUI, sampled at 25 Hz)
        self.writer: Optional[TrialArtifactWriter] = None
        self.writer_start_s: float = 0.0
        self.lap_tracker = LapProgressTracker(target_laps=3.0)
        self.active_case_id = ""
        self.active_controller = ""
        self.active_run_id = ""
        self.active_repetition = 1

        # Publishers & service clients for E-STOP / disarm
        self.pause_pub = self.create_publisher(Bool, "/pause_control", 10)
        self.cmd_zero_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.cand_zero_pub = self.create_publisher(Twist, "/absmc/candidate_cmd", 10)
        self.absmc_enable_cli = self.create_client(SetBool, "/absmc_circle/enable")

        # Subscriptions
        self.create_subscription(Odometry, str(self.get_parameter("odom_topic").value), self._odom_cb, 20)
        self.create_subscription(Odometry, str(self.get_parameter("camera_topic").value), self._cam_cb, 20)
        self.create_subscription(Point, str(self.get_parameter("desired_topic").value), self._desired_cb, 20)
        self.create_subscription(Point, str(self.get_parameter("error_topic").value), self._err_cb, 20)
        self.create_subscription(Twist, str(self.get_parameter("cmd_topic").value), self._cmd_cb, 20)
        self.create_subscription(Twist, str(self.get_parameter("candidate_cmd_topic").value), self._cand_cmd_cb, 20)
        self.create_subscription(Twist, str(self.get_parameter("robot_cmd_topic").value), self._robot_cmd_cb, 20)
        self.create_subscription(Float32MultiArray, str(self.get_parameter("robot_state_topic").value), self._state_cb, 50)
        self.create_subscription(Float32MultiArray, str(self.get_parameter("espnow_link_topic").value), self._link_cb, 50)
        self.create_subscription(Float64MultiArray, str(self.get_parameter("absmc_diag_topic").value), self._diag_cb, 20)
        self.create_subscription(Bool, "/pause_control", self._pause_cb, 10)

        # 25 Hz unified CSV sampler
        self.create_timer(0.04, self._sample_csv_tick)

    def _now_ros(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _odom_cb(self, msg: Odometry) -> None:
        now_m = time.monotonic()
        with self.lock:
            self._odom_rx_times.append(now_m)
            x, y = float(msg.pose.pose.position.x), float(msg.pose.pose.position.y)
            self.odom_x.append(x)
            self.odom_y.append(y)
            self.latest["odom"] = {
                "stamp": _stamp_sec(msg), "rx_m": now_m,
                "x": x, "y": y, "yaw": _yaw_from_quat(msg.pose.pose.orientation),
                "v": float(msg.twist.twist.linear.x), "w": float(msg.twist.twist.angular.z),
            }

    def _cam_cb(self, msg: Odometry) -> None:
        now_m = time.monotonic()
        with self.lock:
            self._cam_rx_times.append(now_m)
            x, y = float(msg.pose.pose.position.x), float(msg.pose.pose.position.y)
            self.cam_x.append(x)
            self.cam_y.append(y)
            self.latest["cam"] = {
                "stamp": _stamp_sec(msg), "rx_m": now_m,
                "x": x, "y": y, "yaw": _yaw_from_quat(msg.pose.pose.orientation),
            }

    def _desired_cb(self, msg: Point) -> None:
        with self.lock:
            x, y, yaw = float(msg.x), float(msg.y), float(msg.z)
            self.desired_x.append(x)
            self.desired_y.append(y)
            self.lap_tracker.update(yaw)
            self.latest["desired"] = {"stamp": self._now_ros(), "x": x, "y": y, "yaw": yaw}

    def _err_cb(self, msg: Point) -> None:
        t = time.monotonic() - self.t0
        with self.lock:
            self.err_t.append(t)
            self.err_ex.append(float(msg.x))
            self.err_ey.append(float(msg.y))
            self.err_eth.append(float(msg.z))
            self.latest["err"] = {
                "stamp": self._now_ros(), "ex": float(msg.x), "ey": float(msg.y), "eth": float(msg.z),
            }

    def _cmd_cb(self, msg: Twist) -> None:
        with self.lock:
            self.latest["cmd"] = {
                "stamp": self._now_ros(), "v": float(msg.linear.x), "w": float(msg.angular.z),
            }

    def _cand_cmd_cb(self, msg: Twist) -> None:
        with self.lock:
            if not self.latest["cmd"]:
                self.latest["cmd"] = {
                    "stamp": self._now_ros(), "v": float(msg.linear.x), "w": float(msg.angular.z),
                }

    def _robot_cmd_cb(self, msg: Twist) -> None:
        with self.lock:
            self.latest["cmd_robot"] = {"v": float(msg.linear.x), "w": float(msg.angular.z)}

    def _state_cb(self, msg: Float32MultiArray) -> None:
        now_m = time.monotonic()
        data = list(msg.data)
        rl = float(data[0]) if len(data) > 0 else math.nan
        rr = float(data[1]) if len(data) > 1 else math.nan
        gz = float(data[2]) if len(data) > 2 else math.nan
        with self.lock:
            self._state_last_rx = now_m
            self.rpm_t.append(now_m - self.t0)
            self.rpm_l.append(rl / 10.0)
            self.rpm_r.append(rr / 10.0)
            self.gyro_z.append(gz / 1000.0)
            self.latest["state"] = {
                "stamp": self._now_ros(), "rx_m": now_m,
                "rpm_l_x10": rl, "rpm_r_x10": rr, "gyro_z_x1000": gz,
            }

    def _link_cb(self, msg: Float32MultiArray) -> None:
        data = list(msg.data)
        ia = float(data[3]) if len(data) > 3 else math.nan
        gap = float(data[4]) if len(data) > 4 else math.nan
        with self.lock:
            if math.isfinite(gap):
                self._link_gaps.append(gap)
            self.latest["link"] = {"ia": ia, "gap": gap}

    def _diag_cb(self, msg: Float64MultiArray) -> None:
        now_m = time.monotonic()
        data = list(msg.data)
        t = now_m - self.t0
        kh1 = float(data[0]) if len(data) > 0 else math.nan
        kh2 = float(data[1]) if len(data) > 1 else math.nan
        eta = float(data[2]) if len(data) > 2 else math.nan
        vr = float(data[3]) if len(data) > 3 else math.nan
        wr = float(data[4]) if len(data) > 4 else math.nan
        sat = float(data[5]) if len(data) > 5 else math.nan
        with self.lock:
            self.diag_t.append(t)
            self.kh1_hist.append(kh1)
            self.kh2_hist.append(kh2)
            self.sat_hist.append(sat)
            self.latest["diag"] = {
                "rx_m": now_m,
                "Kh1": kh1, "Kh2": kh2, "eta": eta, "v_raw": vr, "w_raw": wr, "sat": sat,
            }

    def _pause_cb(self, msg: Bool) -> None:
        with self.lock:
            self.paused_flag = bool(msg.data)

    def _rate_hz(self, times: deque, now_m: float, window_s: float = 2.0) -> float:
        recent = [t for t in times if now_m - t <= window_s]
        return len(recent) / window_s

    def compute_health(self) -> SensorHealth:
        now_m = time.monotonic()
        # Subtract 1 for this GUI's own E-STOP zero publisher on /cmd_vel
        try:
            raw_pubs = self.count_publishers("/cmd_vel")
            ext_pubs = max(0, raw_pubs - 1)
        except Exception:
            ext_pubs = 0
        with self.lock:
            cam_rx = self.latest["cam"].get("rx_m")
            odom_rx = self.latest["odom"].get("rx_m")
            cam_age = (now_m - cam_rx) if cam_rx is not None else math.inf
            odom_age = (now_m - odom_rx) if odom_rx is not None else math.inf
            state_age = (now_m - self._state_last_rx) if self._state_last_rx is not None else math.inf
            gaps = list(self._link_gaps)
            loss_pct = 0.0
            if gaps:
                lost = sum(max(0.0, g - 1.0) for g in gaps if g > 1.0)
                total = len(gaps) + lost
                loss_pct = 100.0 * lost / total if total > 0 else 0.0
            return SensorHealth(
                camera_age_s=cam_age,
                odom_age_s=odom_age,
                robot_state_age_s=state_age,
                espnow_loss_pct=loss_pct,
                cmd_vel_publishers=ext_pubs,
                camera_rate_hz=self._rate_hz(self._cam_rx_times, now_m),
                odom_rate_hz=self._rate_hz(self._odom_rx_times, now_m),
            )

    def clear_plot_history(self) -> None:
        with self.lock:
            for d in (
                self.desired_x, self.desired_y, self.odom_x, self.odom_y,
                self.cam_x, self.cam_y, self.err_t, self.err_ex, self.err_ey, self.err_eth,
                self.rpm_t, self.rpm_l, self.rpm_r, self.gyro_z,
                self.diag_t, self.kh1_hist, self.kh2_hist, self.sat_hist,
            ):
                d.clear()
            self.t0 = time.monotonic()

    def send_estop_async(self) -> Tuple[StopEvidence, Optional[object], float, str]:
        """Publish pause/zero/disarm and return initial StopEvidence plus async tracking handle."""
        req_m = time.monotonic()
        req_utc = datetime.now(timezone.utc).isoformat()
        self.pause_pub.publish(Bool(data=True))
        self.cmd_zero_pub.publish(Twist())
        self.cand_zero_pub.publish(Twist())
        disarm_future = None
        if self.absmc_enable_cli.service_is_ready():
            req = SetBool.Request()
            req.data = False
            disarm_future = self.absmc_enable_cli.call_async(req)
        ev, _ = self.observe_stop_evidence(req_m, req_utc, disarm_future)
        return ev, disarm_future, req_m, req_utc

    def observe_stop_evidence(
        self,
        req_m: float,
        req_utc: str,
        disarm_future,
    ) -> Tuple[StopEvidence, bool]:
        """Non-blocking snapshot of disarm ack + strictly post-request RPM sample."""
        disarm_ack: Optional[bool] = None
        if disarm_future is not None and disarm_future.done():
            try:
                disarm_ack = bool(getattr(disarm_future.result(), "success", False))
            except Exception:
                disarm_ack = False
        with self.lock:
            st = self.latest["state"]
            rl = float(st.get("rpm_l_x10", math.nan))
            rr = float(st.get("rpm_r_x10", math.nan))
            sample_rx_m = st.get("rx_m")
        ev = StopEvidence.from_rpm_x10(
            rl,
            rr,
            stop_requested_utc=req_utc,
            disarm_ack_received=disarm_ack,
            stop_requested_m=req_m,
            sample_rx_m=sample_rx_m,
        )
        done = bool(ev.sample_after_stop_request) and (disarm_future is None or disarm_ack is not None)
        return ev, done

    def send_estop(self) -> StopEvidence:
        ev, _, _, _ = self.send_estop_async()
        return ev

    def release_pause(self) -> None:
        """Clear /pause_control=False ONLY inside an authorized start_motion."""
        self.pause_pub.publish(Bool(data=False))

    def call_absmc_enable_future(self, enable: bool):
        """Dispatch SetBool asynchronously and return the ROS Future (or None if service unavailable)."""
        if not self.absmc_enable_cli.service_is_ready():
            if not self.absmc_enable_cli.wait_for_service(timeout_sec=0.5):
                return None
        req = SetBool.Request()
        req.data = bool(enable)
        return self.absmc_enable_cli.call_async(req)

    def _sample_csv_tick(self) -> None:
        with self.lock:
            if self.writer is None:
                return
            row = build_unified_csv_row(
                now_m=time.monotonic(),
                writer_start_s=self.writer_start_s,
                now_ros=self._now_ros(),
                active_case_id=self.active_case_id,
                active_controller=self.active_controller,
                active_run_id=self.active_run_id,
                active_repetition=self.active_repetition,
                lap_progress=self.lap_tracker.lap_progress,
                latest=self.latest,
                paused_flag=self.paused_flag,
            )
            self.writer.write_row(row)


class Q2OperatorApp:
    """Tkinter + Matplotlib Operator GUI with strict safety interlocks."""

    def __init__(self, root: tk.Tk, node: Q2OperatorROSNode):
        self.root = root
        self.node = node
        self.root.title("Q2 ABSMC Hardware Operator GUI (Ubuntu 22.04 ROS 2)")
        self.root.geometry("1480x900")

        self.sm = TrialStateMachine()
        self.session = SessionProgressTracker(target_repetitions=5)
        self.bag_proc: Optional[subprocess.Popen] = None
        self.ctrl_proc: Optional[subprocess.Popen] = None
        self.active_trial_dir: Optional[Path] = None

        self._build_ui()
        # Restore prior validated session progress from persisted manifests on startup
        self.session.load_from_output_root(Path(os.path.expanduser(self.out_var.get())))
        self.rep_var.set(self.session.next_repetition(self.case_var.get(), self.ctrl_var.get()))
        self.root.bind("<Escape>", lambda _e: self.on_estop())
        self._schedule_refresh()

    def _build_ui(self) -> None:
        left = ttk.Frame(self.root, padding=8)
        left.pack(side=tk.LEFT, fill=tk.Y)
        right = ttk.Frame(self.root, padding=4)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- Big Red E-STOP at top ---
        estop_btn = tk.Button(
            left, text="PAUSE / E-STOP  (Esc)", bg="#c62828", fg="white",
            font=("TkDefaultFont", 12, "bold"), height=2, command=self.on_estop,
        )
        estop_btn.pack(fill=tk.X, pady=(0, 8))

        # --- Trial configuration ---
        cfg_box = ttk.LabelFrame(left, text="1. Trial Setup (Zero Motion)", padding=6)
        cfg_box.pack(fill=tk.X, pady=4)

        self.case_var = tk.StringVar(value="N")
        self.ctrl_var = tk.StringVar(value="absmc_circle")
        self.rep_var = tk.IntVar(value=1)
        self.laps_var = tk.DoubleVar(value=3.0)
        self.m0_var = tk.StringVar(value="")
        self.batt_var = tk.StringVar(value="")
        self.out_var = tk.StringVar(value="~/exp_logs")
        self.remap_var = tk.BooleanVar(value=False)
        self.bag_var = tk.BooleanVar(value=True)

        for lbl, widget in (
            ("Payload Case:", ttk.Combobox(cfg_box, textvariable=self.case_var, values=list(CASE_CATALOG.keys()), state="readonly", width=22)),
            ("Controller:", ttk.Combobox(cfg_box, textvariable=self.ctrl_var, values=list(CONTROLLER_CATALOG.keys()), state="readonly", width=22)),
            ("Repetition (rXX):", ttk.Spinbox(cfg_box, from_=1, to=20, textvariable=self.rep_var, width=10)),
            ("Target Laps:", ttk.Spinbox(cfg_box, from_=1, to=10, increment=1, textvariable=self.laps_var, width=10)),
            ("m0_new (kg):", ttk.Entry(cfg_box, textvariable=self.m0_var, width=12)),
            ("Battery (V):", ttk.Entry(cfg_box, textvariable=self.batt_var, width=12)),
            ("Output Dir:", ttk.Entry(cfg_box, textvariable=self.out_var, width=22)),
        ):
            row = ttk.Frame(cfg_box)
            row.pack(fill=tk.X, pady=1)
            ttk.Label(row, text=lbl, width=16).pack(side=tk.LEFT)
            widget.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        ttk.Checkbutton(cfg_box, text="Record ros2 bag (recommended)", variable=self.bag_var).pack(anchor=tk.W)
        ttk.Checkbutton(cfg_box, text="Remap /absmc/candidate_cmd -> /cmd_vel (floor only)", variable=self.remap_var).pack(anchor=tk.W)

        self.ctrl_warn_lbl = ttk.Label(cfg_box, text="", foreground="#b71c1c", wraplength=290)
        self.ctrl_warn_lbl.pack(fill=tk.X, pady=2)
        self.ctrl_var.trace_add("write", lambda *_: self._update_ctrl_warning())
        self._update_ctrl_warning()

        ttk.Button(cfg_box, text="1. Prepare Trial (No Motion)", command=self.on_prepare).pack(fill=tk.X, pady=2)
        ttk.Button(cfg_box, text="2. Start Recording (CSV + Bag)", command=self.on_start_recording).pack(fill=tk.X, pady=2)

        # --- Physical Interlocks & Operator Gate ---
        gate_box = ttk.LabelFrame(left, text="2. Operator Motion Gate", padding=6)
        gate_box.pack(fill=tk.X, pady=4)

        self.il_batt = tk.BooleanVar(value=False)
        self.il_caster = tk.BooleanVar(value=False)
        self.il_floor = tk.BooleanVar(value=False)
        self.il_estop = tk.BooleanVar(value=False)
        ttk.Checkbutton(gate_box, text="Battery checked (>80%)", variable=self.il_batt).pack(anchor=tk.W)
        ttk.Checkbutton(gate_box, text="Caster aligned & pose ±2cm/±2°", variable=self.il_caster).pack(anchor=tk.W)
        ttk.Checkbutton(gate_box, text="Floor clear & AprilTag visible", variable=self.il_floor).pack(anchor=tk.W)
        ttk.Checkbutton(gate_box, text="Physical E-Stop in operator hand", variable=self.il_estop).pack(anchor=tk.W)

        phrase_row = ttk.Frame(gate_box)
        phrase_row.pack(fill=tk.X, pady=2)
        ttk.Label(phrase_row, text="Type 'robot ready':").pack(side=tk.LEFT)
        self.phrase_var = tk.StringVar(value="")
        ttk.Entry(phrase_row, textvariable=self.phrase_var, width=14).pack(side=tk.RIGHT)

        ttk.Button(gate_box, text="3. START MOTION (Operator Gate)", command=self.on_start_motion).pack(fill=tk.X, pady=2)
        ttk.Button(gate_box, text="4. Stop & Validate Bundle", command=self.on_stop_and_validate).pack(fill=tk.X, pady=2)

        # --- Live Status & Separate Lap/Rep Progress ---
        stat_box = ttk.LabelFrame(left, text="3. Live Health & Progress", padding=6)
        stat_box.pack(fill=tk.BOTH, expand=True, pady=4)
        self.status_lbl = tk.Label(stat_box, text="State: IDLE", justify=tk.LEFT, anchor="nw", font=("Courier", 9))
        self.status_lbl.pack(fill=tk.BOTH, expand=True)

        # --- Matplotlib 2x2 Plots ---
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.ax_xy = self.fig.add_subplot(2, 2, 1)
        self.ax_err = self.fig.add_subplot(2, 2, 2)
        self.ax_rpm = self.fig.add_subplot(2, 2, 3)
        self.ax_diag = self.fig.add_subplot(2, 2, 4)
        self.fig.tight_layout(pad=2.5)

        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _update_ctrl_warning(self) -> None:
        spec = CONTROLLER_CATALOG[self.ctrl_var.get()]
        if spec.auto_starts_on_launch:
            self.ctrl_warn_lbl.config(text="WARNING: Legacy auto-start controller! Launches ONLY on Step 3 (START MOTION).")
        else:
            self.ctrl_warn_lbl.config(text=f"Safe disarmed start. Topic: {spec.default_cmd_topic}")

    def _current_config(self) -> TrialConfig:
        def _opt_float(s: str) -> Optional[float]:
            s = s.strip()
            return float(s) if s else None
        return TrialConfig(
            case_id=self.case_var.get(),
            controller=self.ctrl_var.get(),
            repetition=int(self.rep_var.get()),
            target_laps=float(self.laps_var.get()),
            m0_new_kg=_opt_float(self.m0_var.get()),
            battery_v=_opt_float(self.batt_var.get()),
            output_root=self.out_var.get(),
            remap_absmc_to_cmd_vel=bool(self.remap_var.get()),
            record_rosbag=bool(self.bag_var.get()),
        )

    def on_prepare(self) -> None:
        try:
            cfg = self._current_config()
            self.sm.select_case(cfg)
            run_id = self.sm.prepare_trial()
            out_root = Path(os.path.expanduser(cfg.output_root))
            # Do not pre-create active_trial_dir; TrialArtifactWriter creates it exclusively (exist_ok=False)
            self.active_trial_dir = out_root / cfg.case_id.replace(".", "p") / run_id
            self.node.clear_plot_history()
            self.node.lap_tracker.reset(cfg.target_laps)
            self.phrase_var.set("")
        except Exception as exc:
            messagebox.showerror("Prepare Failed", str(exc))

    def on_start_recording(self) -> None:
        if self.sm.state != TrialState.PREPARED or self.active_trial_dir is None or self.sm.config is None:
            messagebox.showwarning("Order Error", "Run Step 1 (Prepare Trial) first.")
            return
        cfg = self.sm.config
        run_id = self.sm.active_run_id or cfg.run_id()
        writer = TrialArtifactWriter(self.active_trial_dir, cfg, run_id, git_sha=current_git_sha())
        if cfg.record_rosbag:
            bag_cmd = build_rosbag_command(writer.bag_dir)
            self.bag_proc = subprocess.Popen(bag_cmd)
        with self.node.lock:
            self.node.writer = writer
            self.node.writer_start_s = time.monotonic()
            self.node.active_case_id = cfg.case_id
            self.node.active_controller = cfg.controller
            self.node.active_run_id = run_id
            self.node.active_repetition = cfg.repetition
        self.sm.mark_recording_started()

    def _recorder_alive(self) -> bool:
        with self.node.lock:
            has_writer = self.node.writer is not None
        if not has_writer:
            return False
        if self.sm.config and self.sm.config.record_rosbag:
            return self.bag_proc is not None and self.bag_proc.poll() is None
        return True

    def _poll_enable_future(self, future, deadline_m: float, expected_run_id: str) -> None:
        """Non-blocking poll of /absmc_circle/enable tagged with expected_run_id.

        Transitions PENDING_ENABLE -> RUNNING strictly on accepted response for the
        matching run_id. If a stale future resolves late with success=True after cancel
        or a newer run started, immediately disarms without enabling the current run.
        """
        is_current = (
            self.sm.state == TrialState.PENDING_ENABLE
            and self.sm.active_run_id == expected_run_id
        )
        if future.done():
            try:
                resp = future.result()
                accepted = bool(getattr(resp, "success", False))
            except Exception as exc:
                if is_current:
                    self.on_estop(f"ABSMC_ENABLE_EXCEPTION: {exc}")
                return
            if not is_current:
                # Late acceptance from a cancelled/previous run: disarm immediately, do NOT enable later run
                if accepted:
                    self.node.send_estop()
                return
            if accepted:
                if self.sm.config is not None:
                    self.node.lap_tracker.reset(self.sm.config.target_laps)
                with self.node.lock:
                    if self.node.writer is not None:
                        self.node.writer.mark_enable_accepted(time.monotonic())
                ok, _ = self.sm.confirm_enable(expected_run_id)
                if not ok:
                    self.node.send_estop()
            else:
                self.on_estop(f"ABSMC_ENABLE_REJECTED: {getattr(resp, 'message', '')}")
            return
        if time.monotonic() >= deadline_m:
            if is_current:
                self.on_estop("ABSMC_ENABLE_TIMEOUT")
            return
        self.root.after(50, lambda: self._poll_enable_future(future, deadline_m, expected_run_id))

    def on_start_motion(self) -> None:
        health = self.node.compute_health()
        interlocks = PhysicalInterlocks(
            battery_checked=self.il_batt.get(),
            caster_aligned=self.il_caster.get(),
            floor_clear=self.il_floor.get(),
            estop_in_hand=self.il_estop.get(),
        )
        cfg = self.sm.config
        if cfg is None:
            messagebox.showerror("Motion Gate Blocked", "No trial prepared.")
            return
        spec = CONTROLLER_CATALOG[cfg.controller]
        if spec.uses_enable_service:
            ok, blockers = self.sm.request_enable(
                health, interlocks, self.phrase_var.get(), recorder_alive=self._recorder_alive()
            )
            if not ok:
                messagebox.showerror("Motion Gate Blocked", "\n".join(blockers))
                return
            assert self.active_trial_dir is not None and self.sm.active_run_id is not None
            req_run_id = self.sm.active_run_id
            # Release any prior /pause_control latch ONLY after all motion gates pass
            self.node.release_pause()
            fut = self.node.call_absmc_enable_future(True)
            if fut is None:
                cmd = build_controller_command(cfg, self.active_trial_dir, req_run_id)
                self.ctrl_proc = subprocess.Popen(cmd)
                self.root.after(1000, lambda: self._retry_absmc_enable_after_spawn(req_run_id))
            else:
                self._poll_enable_future(fut, time.monotonic() + 2.0, req_run_id)
        else:
            ok, blockers = self.sm.start_motion(
                health, interlocks, self.phrase_var.get(), recorder_alive=self._recorder_alive()
            )
            if not ok:
                messagebox.showerror("Motion Gate Blocked", "\n".join(blockers))
                return
            assert self.active_trial_dir is not None and self.sm.active_run_id is not None
            self.node.release_pause()
            self.node.lap_tracker.reset(cfg.target_laps)
            cmd = build_controller_command(cfg, self.active_trial_dir, self.sm.active_run_id)
            self.ctrl_proc = subprocess.Popen(cmd)

    def _retry_absmc_enable_after_spawn(self, expected_run_id: str) -> None:
        if self.sm.state != TrialState.PENDING_ENABLE or self.sm.active_run_id != expected_run_id:
            return
        self.node.release_pause()
        fut = self.node.call_absmc_enable_future(True)
        if fut is None:
            self.on_estop("ABSMC_ENABLE_SERVICE_UNAVAILABLE")
            return
        self._poll_enable_future(fut, time.monotonic() + 2.0, expected_run_id)

    def _poll_stop_evidence(
        self,
        trial_dir: Optional[Path],
        req_m: float,
        req_utc: str,
        disarm_future,
        deadline_m: float,
    ) -> None:
        """Bounded non-blocking stop observation; persists final StopEvidence to manifest."""
        if trial_dir is None or not (trial_dir / "trial_manifest.json").exists():
            return
        ev, done = self.node.observe_stop_evidence(req_m, req_utc, disarm_future)
        if done or time.monotonic() >= deadline_m:
            persist_stop_evidence(trial_dir, ev)
            return
        self.root.after(50, lambda: self._poll_stop_evidence(trial_dir, req_m, req_utc, disarm_future, deadline_m))

    def on_estop(self, reason: str = "OPERATOR_ESTOP") -> None:
        stop_ev, disarm_fut, req_m, req_utc = self.node.send_estop_async()
        _terminate_proc(self.ctrl_proc)
        self.ctrl_proc = None
        if self.sm.state in (TrialState.RUNNING, TrialState.PENDING_ENABLE, TrialState.RECORDING_ARMED):
            self.sm.abort_trial(reason)
            self._finalize_artifacts(TrialState.ABORTED, reason, stop_evidence=stop_ev)
            if self.active_trial_dir and (self.active_trial_dir / "trial_manifest.json").exists():
                persist_validation_result(self.active_trial_dir, False, [reason])
                self._poll_stop_evidence(self.active_trial_dir, req_m, req_utc, disarm_fut, time.monotonic() + 1.5)
            if self.sm.config and self.sm.active_run_id:
                self.session.record_aborted(self.sm.config.case_id, self.sm.config.controller, self.sm.active_run_id, reason)

    def on_stop_and_validate(self) -> None:
        stop_ev, disarm_fut, req_m, req_utc = self.node.send_estop_async()
        _terminate_proc(self.ctrl_proc)
        self.ctrl_proc = None
        if self.sm.state == TrialState.RUNNING and self.sm.config:
            ok, msg = self.sm.complete_trial(self.node.lap_tracker.lap_progress, self.sm.config.target_laps)
            self._finalize_artifacts(self.sm.state, None if ok else msg, stop_evidence=stop_ev)
            # Validate BEFORE incrementing completed count!
            if self.active_trial_dir and (self.active_trial_dir / "trial_manifest.json").exists():
                valid, errs = validate_trial_bundle(self.active_trial_dir)
                persist_validation_result(self.active_trial_dir, valid, errs)
                self._poll_stop_evidence(self.active_trial_dir, req_m, req_utc, disarm_fut, time.monotonic() + 1.5)
                if ok and valid and self.sm.active_run_id:
                    self.session.record_completed(self.sm.config.case_id, self.sm.config.controller, self.sm.active_run_id)
                    self.rep_var.set(self.session.next_repetition(self.sm.config.case_id, self.sm.config.controller))
                    messagebox.showinfo("Bundle Validation PASS", f"Valid trial bundle:\n{self.active_trial_dir}")
                else:
                    if self.sm.active_run_id:
                        self.session.record_aborted(
                            self.sm.config.case_id, self.sm.config.controller, self.sm.active_run_id,
                            "; ".join(errs) if errs else msg,
                        )
                    messagebox.showwarning("Bundle Validation FAIL", "\n".join(errs or [msg]))
        elif self.sm.state in (TrialState.RECORDING_ARMED, TrialState.PENDING_ENABLE):
            self.sm.abort_trial("STOPPED_BEFORE_MOTION")
            self._finalize_artifacts(TrialState.ABORTED, "STOPPED_BEFORE_MOTION", stop_evidence=stop_ev)
            if self.active_trial_dir and (self.active_trial_dir / "trial_manifest.json").exists():
                persist_validation_result(self.active_trial_dir, False, ["STOPPED_BEFORE_MOTION"])
                self._poll_stop_evidence(self.active_trial_dir, req_m, req_utc, disarm_fut, time.monotonic() + 1.5)

    def _finalize_artifacts(
        self,
        status: TrialState,
        reason: Optional[str],
        stop_evidence: Optional[StopEvidence] = None,
    ) -> None:
        _terminate_proc(self.bag_proc)
        self.bag_proc = None
        with self.node.lock:
            writer = self.node.writer
            self.node.writer = None
        if writer is not None:
            writer.finalize(
                status=status,
                completed_laps=self.node.lap_tracker.lap_progress,
                abort_reason=reason,
                stop_evidence=stop_evidence,
            )

    def _schedule_refresh(self) -> None:
        health = self.node.compute_health()
        if self.sm.state == TrialState.RUNNING:
            if self.ctrl_proc is not None and self.ctrl_proc.poll() is not None:
                self.on_estop(f"CONTROLLER_PROCESS_EXITED (rc={self.ctrl_proc.returncode})")
            else:
                abort_reason = health.check_running_abort()
                if abort_reason is not None:
                    self.on_estop(abort_reason)
                elif self.sm.config and self.node.lap_tracker.target_reached:
                    self.on_stop_and_validate()

        # Update status text
        with self.node.lock:
            rows = self.node.writer.row_count if self.node.writer else 0
            lap = self.node.lap_tracker.lap_progress
            target_l = self.node.lap_tracker.target_laps
            dx, dy = list(self.node.desired_x), list(self.node.desired_y)
            ox, oy = list(self.node.odom_x), list(self.node.odom_y)
            cx, cy = list(self.node.cam_x), list(self.node.cam_y)
            et, ex, ey, eth = list(self.node.err_t), list(self.node.err_ex), list(self.node.err_ey), list(self.node.err_eth)
            rt, rl, rr, gz = list(self.node.rpm_t), list(self.node.rpm_l), list(self.node.rpm_r), list(self.node.gyro_z)
            dt, k1, k2 = list(self.node.diag_t), list(self.node.kh1_hist), list(self.node.kh2_hist)

        preflight_issues = health.check_preflight()
        pf_text = "PASS" if not preflight_issues else "BLOCKED: " + "; ".join(preflight_issues)
        sess_line = self.session.summary_line(self.case_var.get(), self.ctrl_var.get())
        self.status_lbl.config(text=(
            f"State:   {self.sm.state.value}\n"
            f"Run ID:  {self.sm.active_run_id or '—'}\n"
            f"Lap:     {lap:.2f} / {target_l:g}\n"
            f"Session: {sess_line}\n"
            f"CSV rows:{rows} | Bag: {'ON' if self.bag_proc else 'OFF'}\n"
            f"Camera:  {health.camera_rate_hz:.1f}Hz age={format_age_or_unknown(health.camera_age_s)}\n"
            f"EKF:     {health.odom_rate_hz:.1f}Hz age={format_age_or_unknown(health.odom_age_s)}\n"
            f"State:   age={format_age_or_unknown(health.robot_state_age_s)}\n"
            f"ESP-NOW: {'UNKNOWN' if not self.node._link_gaps else f'loss={health.espnow_loss_pct:.1f}%'}\n"
            f"/cmd_vel pubs: {health.cmd_vel_publishers}\n"
            f"Preflight: {pf_text}"
        ))

        # Redraw 4 panels cleanly
        self.ax_xy.clear()
        self.ax_xy.set_title("XY Trajectory (Actual Circle Reference)")
        if dx:
            self.ax_xy.plot(dx, dy, "r--", lw=1.5, label="Desired")
        if ox:
            self.ax_xy.plot(ox, oy, "b-", lw=1.5, label="EKF")
        if cx:
            self.ax_xy.plot(cx, cy, "g.", ms=2, alpha=0.45, label="Camera")
        self.ax_xy.set_aspect("equal", adjustable="datalim")
        self.ax_xy.grid(True, alpha=0.3)
        self.ax_xy.legend(loc="upper right", fontsize=7)

        self.ax_err.clear()
        self.ax_err.set_title("Tracking Errors (e_x, e_y, e_theta)")
        if et:
            self.ax_err.plot(et, ex, label="e_x (m)")
            self.ax_err.plot(et, ey, label="e_y (m)")
            self.ax_err.plot(et, eth, label="e_th (rad)")
            self.ax_err.legend(loc="upper right", fontsize=7)
        self.ax_err.grid(True, alpha=0.3)

        self.ax_rpm.clear()
        self.ax_rpm.set_title("Wheel RPM & Gyro (/robot_state)")
        if rt:
            self.ax_rpm.plot(rt, rl, label="RPM_L")
            self.ax_rpm.plot(rt, rr, label="RPM_R")
            self.ax_rpm.plot(rt, gz, label="gyro_z (rad/s)")
            self.ax_rpm.legend(loc="upper right", fontsize=7)
        self.ax_rpm.grid(True, alpha=0.3)

        self.ax_diag.clear()
        self.ax_diag.set_title("ABSMC Adaptive Gains (/absmc/diagnostics)")
        if dt:
            self.ax_diag.plot(dt, k1, label="Kh1")
            self.ax_diag.plot(dt, k2, label="Kh2")
            self.ax_diag.legend(loc="upper right", fontsize=7)
        self.ax_diag.grid(True, alpha=0.3)

        self.canvas.draw_idle()
        self.root.after(200, self._schedule_refresh)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = Q2OperatorROSNode()
    spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin_thread.start()
    root = tk.Tk()
    app = Q2OperatorApp(root, node)
    try:
        root.mainloop()
    finally:
        app.on_estop("GUI_CLOSED")
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
