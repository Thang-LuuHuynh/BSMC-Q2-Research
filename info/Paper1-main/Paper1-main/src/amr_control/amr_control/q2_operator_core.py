#!/usr/bin/env python3
"""Pure-Python core for the Q2 Ubuntu 22.04 ROS 2 Operator GUI.

Deliberately independent of `rclpy` and `tkinter` so every safety gate,
state transition, preflight check, lap/repetition counter, and CSV/rosbag/
manifest validator can be exhaustively verified offline and via CSV replay.

Safety invariants enforced by this module (per AGENTS.md):
  1. Selecting or preparing a case NEVER launches a controller or commands motion.
  2. Legacy auto-start controllers (`bsmc_circle`, `backstepping_circle`,
     `smc_circle`) are explicitly flagged and CANNOT be launched until
     preflight, active recording, all 4 physical interlocks, and explicit
     operator phrase `"robot ready"` are satisfied.
  3. Conflicting `/cmd_vel` publishers (>1) or stale EKF feedback (>0.15 s)
     block start and trigger truthful `ABORTED` status (never `COMPLETED`).
  4. Laps (phase unwrapping inside one run) and repetitions (independent
     restarts r01..r05) are tracked separately.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Confirmed Q2 Payload Cases & Controller Catalog (NO gain changes)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PayloadCaseSpec:
    case_id: str
    label: str
    payload_mass_kg: float
    payload_offset_x_m: float
    payload_offset_y_m: float
    payload_jz_com_kg_m2: float
    placement: str


CASE_CATALOG: Dict[str, PayloadCaseSpec] = {
    "N": PayloadCaseSpec(
        case_id="N",
        label="N — Unloaded (0.0 kg)",
        payload_mass_kg=0.0,
        payload_offset_x_m=0.0,
        payload_offset_y_m=0.0,
        payload_jz_com_kg_m2=0.0,
        placement="none",
    ),
    "C1.5": PayloadCaseSpec(
        case_id="C1.5",
        label="C1.5 — Centered 1.5 kg (stacked 1.0+0.5 kg)",
        payload_mass_kg=1.5,
        payload_offset_x_m=0.0,
        payload_offset_y_m=0.0,
        payload_jz_com_kg_m2=0.002634375,
        placement="center",
    ),
    "E1.5": PayloadCaseSpec(
        case_id="E1.5",
        label="E1.5 — Forward +5 cm 1.5 kg (stacked 1.0+0.5 kg)",
        payload_mass_kg=1.5,
        payload_offset_x_m=0.05,
        payload_offset_y_m=0.0,
        payload_jz_com_kg_m2=0.002634375,
        placement="offset_5cm_forward",
    ),
    "C1.0": PayloadCaseSpec(
        case_id="C1.0",
        label="C1.0 — Optional Centered 1.0 kg (TBL026 Exp-1)",
        payload_mass_kg=1.0,
        payload_offset_x_m=0.0,
        payload_offset_y_m=0.0,
        payload_jz_com_kg_m2=0.002196167,
        placement="center",
    ),
}


@dataclass(frozen=True)
class ControllerSpec:
    name: str
    executable: str
    auto_starts_on_launch: bool
    default_cmd_topic: str
    uses_enable_service: bool
    gains_profile: str
    notes: str


CONTROLLER_CATALOG: Dict[str, ControllerSpec] = {
    "absmc_circle": ControllerSpec(
        name="absmc_circle",
        executable="absmc_circle",
        auto_starts_on_launch=False,
        default_cmd_topic="/absmc/candidate_cmd",
        uses_enable_service=True,
        gains_profile="Circle_Commissioning (Kbar1=0.025, Kbar2=0.10, phi=0.02, gamma=2.0)",
        notes="Starts disarmed (armed=False). Shadow topic by default; remap to /cmd_vel only when authorized.",
    ),
    "bsmc_circle": ControllerSpec(
        name="bsmc_circle",
        executable="bsmc_circle",
        auto_starts_on_launch=True,
        default_cmd_topic="/cmd_vel",
        uses_enable_service=False,
        gains_profile="Validated Circle BSMC (Ks1=0.024, Ks2=0.050)",
        notes="LEGACY AUTO-START: moves after 1s startup + 2s settle on launch. Never launch before operator gate!",
    ),
    "backstepping_circle": ControllerSpec(
        name="backstepping_circle",
        executable="backstepping_circle",
        auto_starts_on_launch=True,
        default_cmd_topic="/cmd_vel",
        uses_enable_service=False,
        gains_profile="Backstepping Baseline (Ks1=0, Ks2=0)",
        notes="LEGACY AUTO-START: moves after 1s startup + 2s settle on launch. Never launch before operator gate!",
    ),
    "smc_circle": ControllerSpec(
        name="smc_circle",
        executable="smc_circle",
        auto_starts_on_launch=True,
        default_cmd_topic="/cmd_vel",
        uses_enable_service=False,
        gains_profile="Pure SMC Circle",
        notes="LEGACY AUTO-START: moves after 1s startup + 2s settle on launch. Never launch before operator gate!",
    ),
}


# Default ROS 2 topics recorded by `ros2 bag record` per trial
DEFAULT_ROSBAG_TOPICS: Tuple[str, ...] = (
    "/odometry/filtered",
    "/odom_camera",
    "/odom_raw",
    "/imu/data",
    "/robot_state",
    "/espnow_link",
    "/cmd_vel",
    "/cmd_vel_robot",
    "/absmc/candidate_cmd",
    "/absmc/diagnostics",
    "/desired_trajectory",
    "/tracking_error",
    "/pause_control",
)


UNIFIED_CSV_COLUMNS: Tuple[str, ...] = (
    "t",
    "ros_time",
    "case_id",
    "controller",
    "run_id",
    "repetition",
    "lap_progress",
    "odom_stamp",
    "odom_x",
    "odom_y",
    "odom_yaw",
    "odom_v",
    "odom_w",
    "camera_stamp",
    "camera_x",
    "camera_y",
    "camera_yaw",
    "camera_age_s",
    "desired_stamp",
    "desired_x",
    "desired_y",
    "desired_yaw",
    "error_stamp",
    "error_ex",
    "error_ey",
    "error_etheta",
    "cmd_stamp",
    "cmd_v",
    "cmd_w",
    "cmd_robot_v",
    "cmd_robot_w",
    "robot_state_stamp",
    "rpm_l_x10",
    "rpm_r_x10",
    "gyro_z_x1000",
    "espnow_interarrival_ms",
    "espnow_seq_gap",
    "absmc_Kh1",
    "absmc_Kh2",
    "absmc_eta_th",
    "absmc_v_raw",
    "absmc_w_raw",
    "absmc_is_sat",
    "control_paused",
)


# ---------------------------------------------------------------------------
# Health, Freshness, Interlocks, and State Machine
# ---------------------------------------------------------------------------

class TrialState(str, Enum):
    IDLE = "IDLE"
    CASE_SELECTED = "CASE_SELECTED"
    PREPARED = "PREPARED"
    RECORDING_ARMED = "RECORDING_ARMED"
    PENDING_ENABLE = "PENDING_ENABLE"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    ABORTED = "ABORTED"


# Expected ABSMC Circle commissioning K_init values (read-only verification, no gain edits)
ABSMC_EXPECTED_KH1_INIT = 0.01164
ABSMC_EXPECTED_KH2_INIT = 0.01841
ABSMC_KH_INIT_TOL_1 = 0.0025
ABSMC_KH_INIT_TOL_2 = 0.0050


@dataclass
class SensorHealth:
    camera_age_s: float = math.inf
    odom_age_s: float = math.inf
    robot_state_age_s: float = math.inf
    espnow_loss_pct: float = 0.0
    cmd_vel_publishers: int = 0
    camera_rate_hz: float = 0.0
    odom_rate_hz: float = 0.0

    def check_preflight(
        self,
        max_camera_age_s: float = 0.30,
        max_odom_age_s: float = 0.15,
        max_robot_state_age_s: float = 0.25,
        min_camera_hz: float = 5.0,
        min_odom_hz: float = 10.0,
    ) -> List[str]:
        issues: List[str] = []
        if not math.isfinite(self.camera_age_s) or self.camera_age_s > max_camera_age_s:
            issues.append(f"camera_stale ({self.camera_age_s:.3f}s > {max_camera_age_s:.2f}s)")
        if not math.isfinite(self.odom_age_s) or self.odom_age_s > max_odom_age_s:
            issues.append(f"ekf_stale ({self.odom_age_s:.3f}s > {max_odom_age_s:.2f}s)")
        if not math.isfinite(self.robot_state_age_s) or self.robot_state_age_s > max_robot_state_age_s:
            issues.append(f"robot_state_stale ({self.robot_state_age_s:.3f}s > {max_robot_state_age_s:.2f}s)")
        if self.camera_rate_hz < min_camera_hz:
            issues.append(f"camera_rate_low ({self.camera_rate_hz:.1f}Hz < {min_camera_hz:.1f}Hz)")
        if self.odom_rate_hz < min_odom_hz:
            issues.append(f"ekf_rate_low ({self.odom_rate_hz:.1f}Hz < {min_odom_hz:.1f}Hz)")
        if self.cmd_vel_publishers > 1:
            issues.append(f"conflicting_cmd_vel_publishers ({self.cmd_vel_publishers} > 1)")
        return issues

    def check_running_abort(
        self,
        max_odom_age_s: float = 0.15,
        max_robot_state_age_s: float = 0.50,
    ) -> Optional[str]:
        if self.cmd_vel_publishers > 1:
            return f"CONFLICTING_CMD_VEL_PUBLISHERS (count={self.cmd_vel_publishers})"
        if not math.isfinite(self.odom_age_s) or self.odom_age_s > max_odom_age_s:
            return f"EKF_STALE (age={self.odom_age_s:.3f}s > {max_odom_age_s:.2f}s)"
        if not math.isfinite(self.robot_state_age_s) or self.robot_state_age_s > max_robot_state_age_s:
            return f"ROBOT_STATE_TIMEOUT (age={self.robot_state_age_s:.3f}s > {max_robot_state_age_s:.2f}s)"
        return None


def format_age_or_unknown(age_s: float) -> str:
    """Display 'UNKNOWN' when telemetry has never been received (non-finite age)."""
    return f"{age_s:.2f}s" if math.isfinite(age_s) else "UNKNOWN"


@dataclass
class PhysicalInterlocks:
    battery_checked: bool = False
    caster_aligned: bool = False
    floor_clear: bool = False
    estop_in_hand: bool = False

    def missing(self) -> List[str]:
        out: List[str] = []
        if not self.battery_checked:
            out.append("battery_checked")
        if not self.caster_aligned:
            out.append("caster_aligned")
        if not self.floor_clear:
            out.append("floor_clear")
        if not self.estop_in_hand:
            out.append("estop_in_hand")
        return out


@dataclass
class TrialConfig:
    case_id: str
    controller: str
    repetition: int
    target_laps: float = 3.0
    m0_new_kg: Optional[float] = None
    battery_v: Optional[float] = None
    output_root: str = "~/exp_logs"
    remap_absmc_to_cmd_vel: bool = False
    record_rosbag: bool = True

    def run_id(self, timestamp: Optional[str] = None, unique_suffix: Optional[str] = None) -> str:
        ts = timestamp or datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = unique_suffix if unique_suffix is not None else uuid.uuid4().hex[:6]
        safe_case = self.case_id.replace(".", "p")
        base = f"{ts}_{safe_case}_{self.controller}_r{self.repetition:02d}"
        return f"{base}_{suffix}" if suffix else base


@dataclass
class StopEvidence:
    """Distinct tracking of stop request vs. disarm receipt vs. post-request physical wheel rest."""
    stop_requested_utc: Optional[str] = None
    disarm_ack_received: Optional[bool] = None
    physical_stop_observed: Optional[bool] = None
    sample_after_stop_request: Optional[bool] = None
    observed_rpm_l: Optional[float] = None
    observed_rpm_r: Optional[float] = None

    @staticmethod
    def from_rpm_x10(
        rpm_l_x10: float,
        rpm_r_x10: float,
        stop_requested_utc: Optional[str] = None,
        disarm_ack_received: Optional[bool] = None,
        rpm_tol: float = 0.5,
        stop_requested_m: Optional[float] = None,
        sample_rx_m: Optional[float] = None,
    ) -> "StopEvidence":
        # Cached zero RPM from BEFORE stop was requested is NOT post-stop evidence
        if stop_requested_m is not None:
            is_fresh_post = (
                sample_rx_m is not None
                and math.isfinite(sample_rx_m)
                and sample_rx_m > stop_requested_m
            )
            if not is_fresh_post:
                return StopEvidence(
                    stop_requested_utc=stop_requested_utc,
                    disarm_ack_received=disarm_ack_received,
                    physical_stop_observed=None,
                    sample_after_stop_request=False,
                    observed_rpm_l=None,
                    observed_rpm_r=None,
                )
        if math.isfinite(rpm_l_x10) and math.isfinite(rpm_r_x10):
            rl, rr = rpm_l_x10 / 10.0, rpm_r_x10 / 10.0
            stopped = (abs(rl) <= rpm_tol) and (abs(rr) <= rpm_tol)
            return StopEvidence(
                stop_requested_utc=stop_requested_utc,
                disarm_ack_received=disarm_ack_received,
                physical_stop_observed=stopped,
                sample_after_stop_request=(True if stop_requested_m is not None else None),
                observed_rpm_l=round(rl, 2),
                observed_rpm_r=round(rr, 2),
            )
        return StopEvidence(
            stop_requested_utc=stop_requested_utc,
            disarm_ack_received=disarm_ack_received,
            physical_stop_observed=None,
            sample_after_stop_request=(False if stop_requested_m is not None else None),
            observed_rpm_l=None,
            observed_rpm_r=None,
        )


class LapProgressTracker:
    """Tracks continuous Circle lap progress strictly from unwrapped desired_yaw."""

    def __init__(self, target_laps: float = 3.0):
        self.target_laps = max(0.5, float(target_laps))
        self._prev_yaw: Optional[float] = None
        self._unwrapped_phase: float = 0.0
        self.sample_count: int = 0

    def reset(self, target_laps: Optional[float] = None) -> None:
        if target_laps is not None:
            self.target_laps = max(0.5, float(target_laps))
        self._prev_yaw = None
        self._unwrapped_phase = 0.0
        self.sample_count = 0

    def update(self, desired_yaw_rad: float) -> float:
        if not math.isfinite(desired_yaw_rad):
            return self.lap_progress
        if self._prev_yaw is not None:
            delta = math.atan2(
                math.sin(desired_yaw_rad - self._prev_yaw),
                math.cos(desired_yaw_rad - self._prev_yaw),
            )
            self._unwrapped_phase += delta
        self._prev_yaw = desired_yaw_rad
        self.sample_count += 1
        return self.lap_progress

    @property
    def lap_progress(self) -> float:
        return abs(self._unwrapped_phase) / (2.0 * math.pi)

    @property
    def completed_laps_int(self) -> int:
        return int(math.floor(self.lap_progress + 0.03))

    @property
    def target_reached(self) -> bool:
        return self.lap_progress >= self.target_laps - 0.03


class SessionProgressTracker:
    """Tracks independent repetitions (r01..r05) separately from in-run laps."""

    def __init__(self, target_repetitions: int = 5):
        self.target_repetitions = max(1, int(target_repetitions))
        self.valid_runs: Dict[Tuple[str, str], List[str]] = {}
        self.aborted_runs: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}

    def record_completed(self, case_id: str, controller: str, run_id: str) -> None:
        key = (case_id, controller)
        self.valid_runs.setdefault(key, []).append(run_id)

    def record_aborted(self, case_id: str, controller: str, run_id: str, reason: str) -> None:
        key = (case_id, controller)
        self.aborted_runs.setdefault(key, []).append((run_id, reason))

    def next_repetition(self, case_id: str, controller: str) -> int:
        key = (case_id, controller)
        return len(self.valid_runs.get(key, [])) + 1

    def summary_line(self, case_id: str, controller: str) -> str:
        key = (case_id, controller)
        n_ok = len(self.valid_runs.get(key, []))
        n_ab = len(self.aborted_runs.get(key, []))
        return f"{case_id}/{controller}: {n_ok}/{self.target_repetitions} valid ({n_ab} aborted)"


    def load_from_output_root(self, output_root: Path) -> int:
        """Restore valid & aborted/invalid counts from persisted trial_manifest.json files."""
        root = Path(output_root)
        if not root.exists():
            return 0
        loaded = 0
        for mp in sorted(root.rglob("trial_manifest.json")):
            try:
                m = json.loads(mp.read_text(encoding="utf-8"))
                case_id = str(m.get("case", {}).get("case_id", ""))
                ctrl = str(m.get("controller", {}).get("name", ""))
                run_id = str(m.get("run_id", mp.parent.name))
                if not (case_id and ctrl):
                    continue
                if m.get("status") == TrialState.COMPLETED.value and m.get("validation_passed", False):
                    self.record_completed(case_id, ctrl, run_id)
                else:
                    reason = str(m.get("abort_reason") or m.get("status") or "INVALID")
                    self.record_aborted(case_id, ctrl, run_id, reason)
                loaded += 1
            except Exception:
                continue
        return loaded


class TrialStateMachine:
    """Strict operator-gated lifecycle machine.

    Guarantees zero motion commands during IDLE, CASE_SELECTED, PREPARED,
    and RECORDING_ARMED.
    """

    REQUIRED_OPERATOR_PHRASE = "robot ready"

    def __init__(self) -> None:
        self.state: TrialState = TrialState.IDLE
        self.config: Optional[TrialConfig] = None
        self.active_run_id: Optional[str] = None
        self.abort_reason: Optional[str] = None
        self.recording_active: bool = False
        self.motion_permitted: bool = False

    def select_case(self, config: TrialConfig) -> None:
        if self.state in (TrialState.RUNNING, TrialState.PENDING_ENABLE):
            raise RuntimeError(f"Cannot change case while trial is {self.state.value}; abort or stop first.")
        if config.case_id not in CASE_CATALOG:
            raise ValueError(f"Unknown case_id: {config.case_id}")
        if config.controller not in CONTROLLER_CATALOG:
            raise ValueError(f"Unknown controller: {config.controller}")
        self.config = config
        self.state = TrialState.CASE_SELECTED
        self.abort_reason = None
        self.motion_permitted = False
        self.recording_active = False

    def prepare_trial(self, timestamp: Optional[str] = None) -> str:
        if self.config is None or self.state not in (
            TrialState.CASE_SELECTED, TrialState.COMPLETED, TrialState.ABORTED, TrialState.PREPARED
        ):
            raise RuntimeError(f"Cannot prepare trial from state {self.state.value}")
        self.active_run_id = self.config.run_id(timestamp=timestamp)
        self.state = TrialState.PREPARED
        self.abort_reason = None
        self.motion_permitted = False
        self.recording_active = False
        return self.active_run_id

    def mark_recording_started(self) -> None:
        if self.state != TrialState.PREPARED:
            raise RuntimeError(f"Must PREPARE trial before recording (current={self.state.value})")
        self.recording_active = True
        self.motion_permitted = False
        self.state = TrialState.RECORDING_ARMED

    def check_motion_gate(
        self,
        health: SensorHealth,
        interlocks: PhysicalInterlocks,
        operator_phrase: str,
        recorder_alive: bool = True,
    ) -> List[str]:
        blockers: List[str] = []
        if self.state != TrialState.RECORDING_ARMED:
            blockers.append(f"state_not_recording_armed ({self.state.value})")
        if not self.recording_active or not recorder_alive:
            blockers.append("recorder_not_running")
        blockers.extend(health.check_preflight())
        missing_il = interlocks.missing()
        if missing_il:
            blockers.append("missing_interlocks:" + ",".join(missing_il))
        if operator_phrase.strip().lower() != self.REQUIRED_OPERATOR_PHRASE:
            blockers.append(f"operator_phrase_must_be_'{self.REQUIRED_OPERATOR_PHRASE}'")
        return blockers

    def request_enable(
        self,
        health: SensorHealth,
        interlocks: PhysicalInterlocks,
        operator_phrase: str,
        recorder_alive: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Gate check and transition to PENDING_ENABLE (NOT RUNNING) until service accepts."""
        blockers = self.check_motion_gate(health, interlocks, operator_phrase, recorder_alive=recorder_alive)
        if blockers:
            self.motion_permitted = False
            return False, blockers
        self.state = TrialState.PENDING_ENABLE
        self.motion_permitted = False
        self.abort_reason = None
        return True, []

    def confirm_enable(self, run_id: str) -> Tuple[bool, str]:
        """Transition PENDING_ENABLE -> RUNNING strictly for the matching active run_id."""
        if self.state != TrialState.PENDING_ENABLE:
            return False, f"unexpected_state:{self.state.value}"
        if not run_id or run_id != self.active_run_id:
            return False, f"run_id_mismatch (got={run_id}, active={self.active_run_id})"
        self.state = TrialState.RUNNING
        self.motion_permitted = True
        self.abort_reason = None
        return True, "RUNNING"

    def start_motion(
        self,
        health: SensorHealth,
        interlocks: PhysicalInterlocks,
        operator_phrase: str,
        recorder_alive: bool = True,
    ) -> Tuple[bool, List[str]]:
        blockers = self.check_motion_gate(health, interlocks, operator_phrase, recorder_alive=recorder_alive)
        if blockers:
            self.motion_permitted = False
            return False, blockers
        self.state = TrialState.RUNNING
        self.motion_permitted = True
        self.abort_reason = None
        return True, []

    def complete_trial(self, lap_progress: float, target_laps: float) -> Tuple[bool, str]:
        if self.state != TrialState.RUNNING:
            return False, f"Cannot complete from state {self.state.value}"
        self.motion_permitted = False
        self.recording_active = False
        if lap_progress < target_laps - 0.03:
            reason = f"INCOMPLETE_LAPS ({lap_progress:.2f}/{target_laps:g})"
            self.state = TrialState.ABORTED
            self.abort_reason = reason
            return False, reason
        self.state = TrialState.COMPLETED
        self.abort_reason = None
        return True, "COMPLETED"

    def abort_trial(self, reason: str) -> None:
        self.motion_permitted = False
        self.recording_active = False
        self.state = TrialState.ABORTED
        self.abort_reason = reason.strip() or "OPERATOR_ESTOP"


# ---------------------------------------------------------------------------
# Artifact Bundle: Unified CSV, Manifest, SHA-256, and Validator
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def current_git_sha(repo_dir: Optional[Path] = None) -> str:
    try:
        cmd = ["git", "rev-parse", "HEAD"]
        if repo_dir is not None:
            cmd = ["git", "-C", str(repo_dir), "rev-parse", "HEAD"]
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return "unknown"


def build_rosbag_command(bag_dir: Path, topics: Sequence[str] = DEFAULT_ROSBAG_TOPICS) -> List[str]:
    return ["ros2", "bag", "record", "-o", str(bag_dir), *topics]


def build_controller_command(config: TrialConfig, trial_dir: Path, run_id: str) -> List[str]:
    """Construct the exact ROS 2 CLI command for the selected controller (no gain edits)."""
    spec = CONTROLLER_CATALOG[config.controller]
    if config.controller == "absmc_circle":
        cmd = ["ros2", "run", "amr_control", "absmc_circle"]
        if config.remap_absmc_to_cmd_vel:
            cmd += ["--ros-args", "-r", "/absmc/candidate_cmd:=/cmd_vel"]
        return cmd
    # Legacy auto-start controllers use EmbeddedPaperCapture parameters
    return [
        "ros2", "run", "amr_control", spec.executable,
        "--ros-args",
        "-p", "angular_speed:=0.108",
        "-p", f"paper_laps:={config.target_laps}",
        "-p", f"paper_output_dir:={trial_dir}",
        "-p", f"paper_run_id:={run_id}",
    ]


def build_unified_csv_row(
    *,
    now_m: float,
    writer_start_s: float,
    now_ros: float,
    active_case_id: str,
    active_controller: str,
    active_run_id: str,
    active_repetition: int,
    lap_progress: float,
    latest: Dict[str, Dict[str, float]],
    paused_flag: bool,
) -> Dict[str, object]:
    """Production row adapter shared by Q2OperatorROSNode._sample_csv_tick and offline tests.

    Passes the actual monotonic callback receipt timestamp (`absmc_diag_rx_m`) rather than
    a synthetic freshness flag or CSV tick time.
    """
    cam = latest.get("cam", {})
    odom = latest.get("odom", {})
    des = latest.get("desired", {})
    err = latest.get("err", {})
    cmd = latest.get("cmd", {})
    cmd_r = latest.get("cmd_robot", {})
    st = latest.get("state", {})
    lk = latest.get("link", {})
    dg = latest.get("diag", {})
    cam_age = (now_m - cam["rx_m"]) if "rx_m" in cam else math.inf
    return {
        "t": now_m - writer_start_s,
        "ros_time": now_ros,
        "case_id": active_case_id,
        "controller": active_controller,
        "run_id": active_run_id,
        "repetition": active_repetition,
        "lap_progress": lap_progress,
        "odom_stamp": odom.get("stamp", math.nan),
        "odom_x": odom.get("x", math.nan),
        "odom_y": odom.get("y", math.nan),
        "odom_yaw": odom.get("yaw", math.nan),
        "odom_v": odom.get("v", math.nan),
        "odom_w": odom.get("w", math.nan),
        "camera_stamp": cam.get("stamp", math.nan),
        "camera_x": cam.get("x", math.nan),
        "camera_y": cam.get("y", math.nan),
        "camera_yaw": cam.get("yaw", math.nan),
        "camera_age_s": cam_age,
        "desired_stamp": des.get("stamp", math.nan),
        "desired_x": des.get("x", math.nan),
        "desired_y": des.get("y", math.nan),
        "desired_yaw": des.get("yaw", math.nan),
        "error_stamp": err.get("stamp", math.nan),
        "error_ex": err.get("ex", math.nan),
        "error_ey": err.get("ey", math.nan),
        "error_etheta": err.get("eth", math.nan),
        "cmd_stamp": cmd.get("stamp", math.nan),
        "cmd_v": cmd.get("v", math.nan),
        "cmd_w": cmd.get("w", math.nan),
        "cmd_robot_v": cmd_r.get("v", math.nan),
        "cmd_robot_w": cmd_r.get("w", math.nan),
        "robot_state_stamp": st.get("stamp", math.nan),
        "rpm_l_x10": st.get("rpm_l_x10", math.nan),
        "rpm_r_x10": st.get("rpm_r_x10", math.nan),
        "gyro_z_x1000": st.get("gyro_z_x1000", math.nan),
        "espnow_interarrival_ms": lk.get("ia", math.nan),
        "espnow_seq_gap": lk.get("gap", math.nan),
        "absmc_Kh1": dg.get("Kh1", math.nan),
        "absmc_Kh2": dg.get("Kh2", math.nan),
        "absmc_eta_th": dg.get("eta", math.nan),
        "absmc_v_raw": dg.get("v_raw", math.nan),
        "absmc_w_raw": dg.get("w_raw", math.nan),
        "absmc_is_sat": dg.get("sat", math.nan),
        "absmc_diag_rx_m": dg.get("rx_m", math.nan),
        "control_paused": int(paused_flag),
    }


class TrialArtifactWriter:
    """Writes per-trial unified CSV and truthful `trial_manifest.json`."""

    def __init__(self, trial_dir: Path, config: TrialConfig, run_id: str, git_sha: str = "unknown"):
        self.trial_dir = Path(trial_dir)
        # Exclusive directory creation prevents accidental overwrite of prior attempts
        self.trial_dir.mkdir(parents=True, exist_ok=False)
        self.config = config
        self.run_id = run_id
        self.git_sha = git_sha
        self.csv_path = self.trial_dir / f"{run_id}.csv"
        self.manifest_path = self.trial_dir / "trial_manifest.json"
        self.bag_dir = self.trial_dir / f"{run_id}_bag"
        self.started_utc = datetime.now(timezone.utc).isoformat()
        self.row_count = 0
        self.fresh_camera_rows = 0
        self.sat_samples = 0
        self.sat_active_rows = 0
        self.err_sq_sum = 0.0
        self.err_samples = 0
        self.robot_state_samples = 0
        self.enable_accepted_m: Optional[float] = None
        self.initial_absmc_kh1: Optional[float] = None
        self.initial_absmc_kh2: Optional[float] = None
        self.initial_absmc_kh_rx_m: Optional[float] = None
        self.initial_absmc_kh_post_enable: bool = False
        self._stream = self.csv_path.open("w", newline="", encoding="utf-8")
        self._writer = csv.DictWriter(self._stream, fieldnames=UNIFIED_CSV_COLUMNS)
        self._writer.writeheader()
        self._closed = False

    def mark_enable_accepted(self, enable_accepted_m: float) -> None:
        """Record monotonic timestamp when enable/reset was accepted; resets initial Kh capture."""
        self.enable_accepted_m = float(enable_accepted_m)
        self.initial_absmc_kh1 = None
        self.initial_absmc_kh2 = None
        self.initial_absmc_kh_rx_m = None
        self.initial_absmc_kh_post_enable = False

    def write_row(self, row: Dict[str, object]) -> None:
        if self._closed:
            return
        full = {col: row.get(col, "") for col in UNIFIED_CSV_COLUMNS}
        self._writer.writerow(full)
        self.row_count += 1
        cam_age = row.get("camera_age_s", math.inf)
        try:
            if math.isfinite(float(cam_age)) and float(cam_age) <= 0.30:
                self.fresh_camera_rows += 1
        except (TypeError, ValueError):
            pass
        try:
            sat_v = float(row.get("absmc_is_sat", math.nan))
            if math.isfinite(sat_v):
                self.sat_samples += 1
                if sat_v > 0.5:
                    self.sat_active_rows += 1
        except (TypeError, ValueError):
            pass
        try:
            ex_v = float(row.get("error_ex", math.nan))
            ey_v = float(row.get("error_ey", math.nan))
            if math.isfinite(ex_v) and math.isfinite(ey_v):
                self.err_sq_sum += ex_v * ex_v + ey_v * ey_v
                self.err_samples += 1
        except (TypeError, ValueError):
            pass
        try:
            rl_v = float(row.get("rpm_l_x10", math.nan))
            if math.isfinite(rl_v):
                self.robot_state_samples += 1
        except (TypeError, ValueError):
            pass
        if self.initial_absmc_kh1 is None and self.enable_accepted_m is not None:
            try:
                k1_v = float(row.get("absmc_Kh1", math.nan))
                k2_v = float(row.get("absmc_Kh2", math.nan))
                rx_m = float(row.get("absmc_diag_rx_m", math.nan))
                if (
                    math.isfinite(k1_v)
                    and math.isfinite(k2_v)
                    and math.isfinite(rx_m)
                    and rx_m > self.enable_accepted_m
                ):
                    self.initial_absmc_kh1 = k1_v
                    self.initial_absmc_kh2 = k2_v
                    self.initial_absmc_kh_rx_m = rx_m
                    self.initial_absmc_kh_post_enable = True
            except (TypeError, ValueError):
                pass
        if self.row_count % 25 == 0:
            self._stream.flush()

    def finalize(
        self,
        status: TrialState,
        completed_laps: float,
        abort_reason: Optional[str] = None,
        stop_evidence: Optional[StopEvidence] = None,
    ) -> Dict[str, object]:
        if not self._closed:
            self._stream.flush()
            self._stream.close()
            self._closed = True
        case_spec = CASE_CATALOG[self.config.case_id]
        ctrl_spec = CONTROLLER_CATALOG[self.config.controller]
        bag_files: List[str] = []
        bag_bytes = 0
        if self.bag_dir.exists():
            for f in sorted(self.bag_dir.rglob("*")):
                if f.is_file():
                    bag_files.append(str(f.relative_to(self.trial_dir)))
                    bag_bytes += f.stat().st_size
        fresh_frac = (self.fresh_camera_rows / self.row_count) if self.row_count > 0 else 0.0
        sat_frac = round(self.sat_active_rows / self.sat_samples, 4) if self.sat_samples > 0 else None
        rmse_m = round(math.sqrt(self.err_sq_sum / self.err_samples), 6) if self.err_samples > 0 else None

        safety_aborts: List[str] = [abort_reason] if (status == TrialState.ABORTED and abort_reason) else []
        missing_telemetry: List[str] = []
        if self.robot_state_samples == 0:
            missing_telemetry.append("robot_state_absent")
        if self.config.controller == "absmc_circle" and self.sat_samples == 0:
            missing_telemetry.append("absmc_diagnostics_absent")
        protocol_violations: List[str] = []
        if completed_laps < self.config.target_laps - 0.03:
            protocol_violations.append(f"insufficient_laps ({completed_laps:.2f}/{self.config.target_laps:g})")
        if fresh_frac < 0.95:
            protocol_violations.append(f"low_camera_fresh_fraction ({100.0 * fresh_frac:.1f}%)")

        manifest: Dict[str, object] = {
            "schema_version": "q2_trial_manifest_v1",
            "run_id": self.run_id,
            "started_utc": self.started_utc,
            "finished_utc": datetime.now(timezone.utc).isoformat(),
            "git_commit_sha": self.git_sha,
            "status": status.value,
            "abort_reason": abort_reason,
            "safety_aborts": safety_aborts,
            "missing_telemetry": missing_telemetry,
            "protocol_violations": protocol_violations,
            "stop_evidence": asdict(stop_evidence) if stop_evidence is not None else asdict(StopEvidence()),
            "initial_absmc_kh": {
                "Kh1": self.initial_absmc_kh1,
                "Kh2": self.initial_absmc_kh2,
                "diag_rx_m": self.initial_absmc_kh_rx_m,
                "enable_accepted_m": self.enable_accepted_m,
                "post_enable": self.initial_absmc_kh_post_enable,
            },
            "outcomes": {
                "saturation_fraction": sat_frac,
                "tracking_rmse_m": rmse_m,
                "note": "Command clipping/saturation and tracking RMSE are recorded as outcomes and NEVER invalidate an otherwise valid run.",
            },
            "case": asdict(case_spec),
            "controller": {
                "name": ctrl_spec.name,
                "executable": ctrl_spec.executable,
                "auto_starts_on_launch": ctrl_spec.auto_starts_on_launch,
                "gains_profile": ctrl_spec.gains_profile,
                "remap_absmc_to_cmd_vel": self.config.remap_absmc_to_cmd_vel,
            },
            "repetition": self.config.repetition,
            "target_laps": self.config.target_laps,
            "completed_laps": round(float(completed_laps), 4),
            "m0_new_kg": self.config.m0_new_kg,
            "battery_v": self.config.battery_v,
            "csv_file": self.csv_path.name,
            "csv_rows": self.row_count,
            "csv_sha256": sha256_file(self.csv_path),
            "record_rosbag": self.config.record_rosbag,
            "rosbag_dir": self.bag_dir.name,
            "rosbag_files": bag_files,
            "rosbag_total_bytes": bag_bytes,
            "camera_fresh_fraction": round(fresh_frac, 4),
        }
        self.manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return manifest


def parse_rosbag_metadata(metadata_path: Path) -> Tuple[float, Dict[str, int]]:
    """Pure-Python parser for rosbag2 `metadata.yaml` duration (s) and per-topic message counts."""
    text = metadata_path.read_text(encoding="utf-8", errors="ignore")
    duration_s = 0.0
    topic_counts: Dict[str, int] = {}
    in_duration = False
    current_topic: Optional[str] = None
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("duration:"):
            in_duration = True
            continue
        if in_duration and s.startswith("nanoseconds:"):
            try:
                duration_s = float(s.split(":", 1)[1].strip()) * 1e-9
            except ValueError:
                pass
            in_duration = False
            continue
        if s.startswith("name:"):
            val = s.split(":", 1)[1].strip().strip("'\"")
            if val.startswith("/"):
                current_topic = val
        elif s.startswith("message_count:") and current_topic is not None:
            try:
                topic_counts[current_topic] = int(s.split(":", 1)[1].strip())
            except ValueError:
                pass
            current_topic = None
    return duration_s, topic_counts


def required_bag_topics_for_controller(controller: str) -> Tuple[str, ...]:
    base = ("/odometry/filtered", "/odom_camera", "/robot_state", "/desired_trajectory", "/tracking_error")
    if controller == "absmc_circle":
        return base + ("/absmc/diagnostics",)
    return base + ("/cmd_vel",)


def validate_trial_bundle(trial_dir: Path) -> Tuple[bool, List[str]]:
    """Validate CSV, manifest, SHA-256, mandatory finite telemetry, rosbag topics/coverage, laps, and freshness."""
    trial_dir = Path(trial_dir)
    errors: List[str] = []
    manifest_path = trial_dir / "trial_manifest.json"
    if not manifest_path.exists():
        return False, ["missing trial_manifest.json"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ctrl_name = str(manifest.get("controller", {}).get("name", ""))

    if manifest.get("status") != TrialState.COMPLETED.value:
        errors.append(f"trial_status_not_completed ({manifest.get('status')}: {manifest.get('abort_reason')})")

    csv_path = trial_dir / str(manifest.get("csv_file", ""))
    csv_duration_s = 0.0
    if not csv_path.exists():
        errors.append(f"missing csv file: {csv_path.name}")
    else:
        actual_sha = sha256_file(csv_path)
        if actual_sha != manifest.get("csv_sha256"):
            errors.append("csv_sha256_mismatch")
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                errors.append("csv_missing_header")
            else:
                missing_cols = [c for c in ("rpm_l_x10", "rpm_r_x10", "gyro_z_x1000", "camera_age_s", "absmc_Kh1", "absmc_Kh2") if c not in reader.fieldnames]
                if missing_cols:
                    errors.append("csv_missing_columns:" + ",".join(missing_cols))
            rows = 0
            finite_rpm = 0
            finite_absmc = 0
            t_min, t_max = math.inf, -math.inf
            for r in reader:
                rows += 1
                try:
                    tv = float(r.get("t", "nan"))
                    if math.isfinite(tv):
                        t_min = min(t_min, tv)
                        t_max = max(t_max, tv)
                except ValueError:
                    pass
                try:
                    if math.isfinite(float(r.get("rpm_l_x10", "nan"))) and math.isfinite(float(r.get("rpm_r_x10", "nan"))):
                        finite_rpm += 1
                except ValueError:
                    pass
                try:
                    if math.isfinite(float(r.get("absmc_Kh1", "nan"))) and math.isfinite(float(r.get("absmc_Kh2", "nan"))):
                        finite_absmc += 1
                except ValueError:
                    pass
            if rows <= 0:
                errors.append("csv_has_zero_data_rows")
            else:
                if finite_rpm / rows < 0.80:
                    errors.append(f"csv_low_finite_robot_state_coverage ({100.0 * finite_rpm / rows:.1f}% < 80.0%)")
                if ctrl_name == "absmc_circle" and (finite_absmc / rows < 0.80):
                    errors.append(f"csv_low_finite_absmc_diag_coverage ({100.0 * finite_absmc / rows:.1f}% < 80.0%)")
            if math.isfinite(t_min) and math.isfinite(t_max) and t_max >= t_min:
                csv_duration_s = t_max - t_min

    # Verify fresh post-enable ABSMC Kh init evidence matching configured K_init (same monotonic clock)
    if ctrl_name == "absmc_circle":
        init_kh = manifest.get("initial_absmc_kh") or {}
        ik1, ik2 = init_kh.get("Kh1"), init_kh.get("Kh2")
        en_m = init_kh.get("enable_accepted_m")
        rx_m = init_kh.get("diag_rx_m")
        post_enable = bool(init_kh.get("post_enable", False))
        if en_m is None or not math.isfinite(float(en_m)):
            errors.append("missing_enable_accepted_marker")
        elif rx_m is None or not math.isfinite(float(rx_m)) or float(rx_m) <= float(en_m) or not post_enable:
            errors.append("stale_pre_enable_absmc_kh_evidence")
        elif ik1 is None or ik2 is None:
            errors.append("missing_initial_absmc_kh_evidence")
        else:
            k1f, k2f = float(ik1), float(ik2)
            if (
                abs(k1f - ABSMC_EXPECTED_KH1_INIT) > ABSMC_KH_INIT_TOL_1
                or abs(k2f - ABSMC_EXPECTED_KH2_INIT) > ABSMC_KH_INIT_TOL_2
            ):
                errors.append(
                    f"invalid_absmc_kh_init (Kh1={k1f:.5f}, Kh2={k2f:.5f}; "
                    f"expected {ABSMC_EXPECTED_KH1_INIT:.5f}±{ABSMC_KH_INIT_TOL_1:.4f}, "
                    f"{ABSMC_EXPECTED_KH2_INIT:.5f}±{ABSMC_KH_INIT_TOL_2:.4f})"
                )

    target_laps = float(manifest.get("target_laps", 3.0))
    completed_laps = float(manifest.get("completed_laps", 0.0))
    if completed_laps < target_laps - 0.03:
        errors.append(f"insufficient_laps ({completed_laps:.2f} < {target_laps:g})")

    fresh_frac = float(manifest.get("camera_fresh_fraction", 0.0))
    if fresh_frac < 0.95:
        errors.append(f"low_camera_fresh_fraction ({100.0 * fresh_frac:.1f}% < 95.0%)")

    if manifest.get("record_rosbag", False):
        bag_dir = trial_dir / str(manifest.get("rosbag_dir", ""))
        if not bag_dir.exists():
            errors.append("missing_rosbag_directory")
        else:
            bag_data = [
                f for f in bag_dir.rglob("*")
                if f.is_file() and f.suffix.lower() in {".db3", ".mcap"} and f.stat().st_size > 0
            ]
            if not bag_data:
                errors.append("rosbag_missing_nonempty_db3_or_mcap")
            meta_path = bag_dir / "metadata.yaml"
            if not meta_path.exists():
                errors.append("rosbag_missing_metadata_yaml")
            else:
                bag_dur, topic_counts = parse_rosbag_metadata(meta_path)
                for req_topic in required_bag_topics_for_controller(ctrl_name):
                    if topic_counts.get(req_topic, 0) <= 0:
                        errors.append(f"rosbag_missing_topic_data:{req_topic}")
                if csv_duration_s > 1.0 and bag_dur < 0.80 * csv_duration_s:
                    errors.append(f"rosbag_insufficient_time_coverage ({bag_dur:.1f}s < 80% of {csv_duration_s:.1f}s)")

    return (len(errors) == 0), errors


def persist_stop_evidence(trial_dir: Path, stop_evidence: StopEvidence) -> Dict[str, object]:
    """Update trial_manifest.json with bounded asynchronous post-stop evidence."""
    mp = Path(trial_dir) / "trial_manifest.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    m["stop_evidence"] = asdict(stop_evidence)
    mp.write_text(json.dumps(m, indent=2), encoding="utf-8")
    return m


def persist_validation_result(trial_dir: Path, valid: bool, errors: List[str]) -> Dict[str, object]:
    """Persist truthful validation_passed & errors back into trial_manifest.json."""
    mp = Path(trial_dir) / "trial_manifest.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    m["validation_passed"] = bool(valid)
    m["validation_errors"] = list(errors)
    if not valid and m.get("status") == TrialState.COMPLETED.value:
        m["status"] = "INVALID_DATA"
    mp.write_text(json.dumps(m, indent=2), encoding="utf-8")
    return m
