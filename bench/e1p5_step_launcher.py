#!/usr/bin/env python3
"""Finite single-run E1.5 servo identification launcher and stationary gyro checker.

Safety guarantees:
- Never auto-starts on import; requires explicit CLI subcommand.
- Single finite run only (no batching, no loops).
- Enforces AGENTS.md command bounds (|v| <= 0.22 m/s, |w| <= 0.80 rad/s).
- Checks port ownership before opening serial to avoid resetting Base while another reader is active.
- Always sends STOP\\r\\n in finally, verifies RPM==0 on fresh post-STOP samples, and marks aborted if unconfirmed.
- Telemetry watchdog (>0.25 s gap -> abort & STOP) and encoder distance guard (NOT a wall detector).
- Immutable raw logging with exclusive file creation ('x') and SHA-256 checksums.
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
from typing import Iterable, List, Optional, Protocol, Sequence, Tuple

try:
    import serial
except ImportError:  # pragma: no cover - allowed for pure offline tests without pyserial
    serial = None  # type: ignore[assignment]


DEFAULT_PORT = (
    "/dev/serial/by-id/"
    "usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0"
)
DEFAULT_BAUD = 115200
DEFAULT_LOG_ROOT = Path.home() / "exp_logs"

# Hard safety limits from AGENTS.md (DO NOT ALTER without explicit user approval)
V_MAX_MPS = 0.22
W_MAX_RAD_S = 0.80
MAX_TOTAL_MOTION_S = 25.0

# Robot kinematics constants from BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md
WHEEL_DIAMETER_M = 0.063
WHEEL_BASE_M = 0.17

# Default watchdogs and timings
CMD_PERIOD_S = 0.045  # ~22 Hz command keepalive (matches N logs ~43 ms)
WATCHDOG_GAP_S = 0.25
PORT_SETTLE_S = 3.0
DISCARD_WARMUP_S = 0.5
BASELINE_DURATION_S = 2.0
POST_STOP_DURATION_S = 5.0
STOP_CONFIRM_CONSECUTIVE = 3
MAX_BASELINE_GYRO_ABS_RAD_S = 0.05
SANITY_MAX_V_MPS = 0.45
SANITY_MAX_GYRO_RAD_S = 2.5


@dataclass(frozen=True)
class PhaseSpec:
    name: str
    v_mps: float
    w_serial_rad_s: float
    duration_s: float


PRESETS = {
    # Straight Tv: 4s warmup (0.32m) + 3s step_up (0.42m) + 3s step_down (0.24m) = 0.98m nominal
    "tv_short_e1p5": {
        "phases": [
            PhaseSpec("warmup", 0.08, 0.0, 4.0),
            PhaseSpec("step_up", 0.14, 0.0, 3.0),
            PhaseSpec("step_down", 0.08, 0.0, 3.0),
        ],
        "distance_guard_m": 1.30,
        "warmup_target_v_mps": 0.08,
        "description": "E1.5 straight Tv short step (4s warmup + 3s up + 3s down; nominal 0.98m)",
    },
    # Moving Tw +0.40: 3s warmup (0.30m) + 10s turn (1.00m arc, R~0.25m) + 3s return (0.30m) = 1.60m nominal
    "tw_pos_e1p5": {
        "phases": [
            PhaseSpec("warmup", 0.10, 0.0, 3.0),
            PhaseSpec("step_up", 0.10, 0.40, 10.0),
            PhaseSpec("step_down", 0.10, 0.0, 3.0),
        ],
        "distance_guard_m": 1.85,
        "warmup_target_v_mps": 0.10,
        "description": "E1.5 moving Tw positive w_serial=+0.40 (3s+10s+3s; nominal 1.60m arc)",
    },
    # Moving Tw -0.40: 3s warmup (0.30m) + 10s turn (1.00m arc, R~0.25m) + 3s return (0.30m) = 1.60m nominal
    "tw_neg_e1p5": {
        "phases": [
            PhaseSpec("warmup", 0.10, 0.0, 3.0),
            PhaseSpec("step_up", 0.10, -0.40, 10.0),
            PhaseSpec("step_down", 0.10, 0.0, 3.0),
        ],
        "distance_guard_m": 1.85,
        "warmup_target_v_mps": 0.10,
        "description": "E1.5 moving Tw negative w_serial=-0.40 (3s+10s+3s; nominal 1.60m arc)",
    },
}


class SerialTransport(Protocol):
    """Minimal serial interface allowing live pyserial or offline fake/replay transport."""

    def reset_input_buffer(self) -> None: ...
    def write(self, data: bytes) -> int: ...
    def flush(self) -> None: ...
    def readline(self) -> bytes: ...
    def close(self) -> None: ...


def compute_kinematics(
    rpm_l_x10: int, rpm_r_x10: int, gyro_z_x1000: int, gyro_bias_rad_s: float
) -> Tuple[float, float, float]:
    """Compute (v_mps, w_enc_rad_s, gyro_cal_rad_s) matching BAN_GIAO formulas."""
    scale = math.pi * WHEEL_DIAMETER_M / 60.0
    v_mps = ((rpm_l_x10 + rpm_r_x10) / 20.0) * scale
    w_enc_rad_s = (((rpm_r_x10 - rpm_l_x10) / 10.0) * scale) / WHEEL_BASE_M
    gyro_cal_rad_s = (gyro_z_x1000 / 1000.0) - gyro_bias_rad_s
    return v_mps, w_enc_rad_s, gyro_cal_rad_s


def parse_data_line(raw_line: bytes) -> Optional[Tuple[int, int, int]]:
    """Parse 'DATA,l,r,g' into (rpm_l_x10, rpm_r_x10, gyro_z_x1000), or None."""
    try:
        text = raw_line.decode("ascii", errors="ignore").strip()
    except Exception:
        return None
    if not text.startswith("DATA,"):
        return None
    parts = text.split(",")
    if len(parts) != 4:
        return None
    try:
        return int(parts[1]), int(parts[2]), int(parts[3])
    except ValueError:
        return None


def validate_phases(phases: Sequence[PhaseSpec], distance_guard_m: float) -> float:
    """Enforce AGENTS.md safety bounds and return nominal distance (m)."""
    if not phases:
        raise ValueError("Protocol must contain at least one phase")
    total_dur = 0.0
    nominal_dist = 0.0
    for p in phases:
        if p.duration_s <= 0:
            raise ValueError(f"Phase {p.name!r} duration must be > 0")
        if abs(p.v_mps) > V_MAX_MPS + 1e-9:
            raise ValueError(
                f"Phase {p.name!r} v={p.v_mps} exceeds AGENTS.md bound |v| <= {V_MAX_MPS}"
            )
        if abs(p.w_serial_rad_s) > W_MAX_RAD_S + 1e-9:
            raise ValueError(
                f"Phase {p.name!r} w={p.w_serial_rad_s} exceeds AGENTS.md bound |w| <= {W_MAX_RAD_S}"
            )
        total_dur += p.duration_s
        nominal_dist += abs(p.v_mps) * p.duration_s
    if total_dur > MAX_TOTAL_MOTION_S + 1e-9:
        raise ValueError(
            f"Total motion duration {total_dur:.2f}s exceeds cap {MAX_TOTAL_MOTION_S:.2f}s"
        )
    if distance_guard_m <= 0 or distance_guard_m > 2.2:
        raise ValueError(f"distance_guard_m={distance_guard_m} out of safe range (0, 2.2]")
    return nominal_dist


def find_port_holders(port_path: str) -> List[int]:
    """Return PIDs currently holding the resolved serial device node (Linux /proc check)."""
    resolved = os.path.realpath(port_path)
    holders: List[int] = []
    my_pid = os.getpid()
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return holders
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid == my_pid:
            continue
        fd_dir = entry / "fd"
        try:
            for fd in fd_dir.iterdir():
                try:
                    target = os.readlink(fd)
                    if target == resolved:
                        holders.append(pid)
                        break
                except OSError:
                    continue
        except OSError:
            continue
    return holders


def open_serial_checked(port_path: str, baud: int = DEFAULT_BAUD) -> SerialTransport:
    """Refuse to open port if another process holds it (prevents resetting Base ESP32)."""
    if serial is None:
        raise RuntimeError("pyserial is not installed")
    holders = find_port_holders(port_path)
    if holders:
        raise RuntimeError(
            f"Refusing to open {port_path}: already held by PID(s) {holders}. "
            "Stop the other reader first so Base ESP32 is not reset."
        )
    return serial.Serial(
        port=port_path,
        baudrate=baud,
        timeout=0.05,
        write_timeout=0.5,
        exclusive=True,
    )


class BufferedLineReader:
    """Accumulates partial readline() chunks so short serial timeouts never split DATA frames."""

    def __init__(self, transport: SerialTransport, max_buf: int = 512) -> None:
        self._transport = transport
        self._buf = bytearray()
        self._max_buf = max_buf

    def clear(self) -> None:
        self._buf.clear()
        self._transport.reset_input_buffer()

    def next_line(self) -> Optional[bytes]:
        chunk = self._transport.readline()
        if not chunk:
            return None
        self._buf.extend(chunk)
        if b"\n" in self._buf:
            nl = self._buf.index(b"\n")
            line = bytes(self._buf[: nl + 1])
            del self._buf[: nl + 1]
            return line
        if len(self._buf) > self._max_buf:
            self._buf.clear()
        return None


def make_unique_run_dir(log_root: Path, run_id: str) -> Path:
    """Create a unique immutable run directory under log_root."""
    log_root.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_id = "".join(c if (c.isalnum() or c in "_-") else "_" for c in run_id)
    run_dir = log_root / f"{ts}_{safe_id}"
    os.makedirs(run_dir, exist_ok=False)
    return run_dir


def write_json_exclusive(path: Path, payload: object) -> None:
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def write_sha256sums(run_dir: Path, filenames: Sequence[str]) -> None:
    lines: List[str] = []
    for name in sorted(filenames):
        fp = run_dir / name
        h = hashlib.sha256()
        with open(fp, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        lines.append(f"{h.hexdigest()}  {name}\n")
    with open(run_dir / "SHA256SUMS.txt", "x", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)


def _send_wire(
    transport: SerialTransport,
    payload: str,
    clock=time.monotonic,
) -> float:
    """Write CRLF-terminated command, flush, and return host monotonic timestamp AFTER flush."""
    transport.write((payload + "\r\n").encode("ascii"))
    transport.flush()
    return float(clock())


def run_stationary_check(
    transport: SerialTransport,
    run_dir: Path,
    *,
    total_mass_kg: float,
    m0_kg: float = 1.899,
    payload_note: str = "E1.5_1.5kg_com_fwd_5cm",
    cal_duration_s: float = 10.0,
    val_duration_s: float = 3.0,
    settle_s: float = PORT_SETTLE_S,
    discard_s: float = DISCARD_WARMUP_S,
    watchdog_gap_s: float = WATCHDOG_GAP_S,
    clock=time.monotonic,
    sleeper=time.sleep,
) -> dict:
    """Send STOP only, wait settle + flush, collect 10s gyro bias + 3s validation."""
    csv_path = run_dir / "samples.csv"
    header = [
        "monotonic_s",
        "phase",
        "rpm_l_x10",
        "rpm_r_x10",
        "gyro_z_x1000",
        "v_mps",
        "w_enc_rad_s",
        "gyro_cal_rad_s",
        "event",
    ]
    cal_gyro: List[float] = []
    val_gyro: List[float] = []
    cal_ts: List[float] = []
    nonzero_rpm_count = 0
    abort_reason: Optional[str] = None

    reader = BufferedLineReader(transport)

    with open(csv_path, "x", encoding="utf-8", newline="\n") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)

        if settle_s > 0:
            sleeper(settle_s)
        reader.clear()

        t_stop = _send_wire(transport, "STOP", clock=clock)
        writer.writerow([f"{t_stop:.9f}", "stop_check", "", "", "", "", "", "", "STOP"])

        # Discard initial buffered packets
        t_discard_end = clock() + discard_s
        while clock() < t_discard_end:
            raw = reader.next_line()
            parsed = parse_data_line(raw) if raw is not None else None
            if parsed is not None:
                ts = clock()
                l, r, g = parsed
                v, w_enc, _ = compute_kinematics(l, r, g, 0.0)
                writer.writerow(
                    [f"{ts:.9f}", "discard_warmup", l, r, g, f"{v:.6f}", f"{w_enc:.6f}", "", ""]
                )

        # Calibration window (10s)
        t_cal_start = clock()
        t_last = t_cal_start
        while clock() - t_cal_start < cal_duration_s:
            raw = reader.next_line()
            now = clock()
            parsed = parse_data_line(raw) if raw is not None else None
            if parsed is None:
                if now - t_last > watchdog_gap_s:
                    abort_reason = f"telemetry_gap_during_calibration_{now - t_last:.3f}s"
                    break
                continue
            t_last = now
            l, r, g = parsed
            if l != 0 or r != 0:
                nonzero_rpm_count += 1
            cal_gyro.append(g / 1000.0)
            cal_ts.append(now)
            v, w_enc, _ = compute_kinematics(l, r, g, 0.0)
            writer.writerow(
                [f"{now:.9f}", "calibration", l, r, g, f"{v:.6f}", f"{w_enc:.6f}", "", ""]
            )

        bias_rad_s = statistics.fmean(cal_gyro) if cal_gyro else 0.0
        cal_sd = statistics.stdev(cal_gyro) if len(cal_gyro) >= 2 else float("nan")

        # Validation window (3s)
        if abort_reason is None:
            t_val_start = clock()
            t_last = t_val_start
            while clock() - t_val_start < val_duration_s:
                raw = reader.next_line()
                now = clock()
                parsed = parse_data_line(raw) if raw is not None else None
                if parsed is None:
                    if now - t_last > watchdog_gap_s:
                        abort_reason = f"telemetry_gap_during_validation_{now - t_last:.3f}s"
                        break
                    continue
                t_last = now
                l, r, g = parsed
                if l != 0 or r != 0:
                    nonzero_rpm_count += 1
                v, w_enc, g_cal = compute_kinematics(l, r, g, bias_rad_s)
                val_gyro.append(g_cal)
                writer.writerow(
                    [
                        f"{now:.9f}",
                        "validation",
                        l,
                        r,
                        g,
                        f"{v:.6f}",
                        f"{w_enc:.6f}",
                        f"{g_cal:.6f}",
                        "",
                    ]
                )

    dts = [cal_ts[i] - cal_ts[i - 1] for i in range(1, len(cal_ts)) if cal_ts[i] > cal_ts[i - 1]]
    median_dt = statistics.median(dts) if dts else float("nan")
    rate_hz = (1.0 / median_dt) if (dts and median_dt > 0) else 0.0
    val_mean = statistics.fmean(val_gyro) if val_gyro else float("nan")
    val_sd = statistics.stdev(val_gyro) if len(val_gyro) >= 2 else float("nan")

    passed = (
        abort_reason is None
        and len(cal_gyro) >= int(cal_duration_s * 15)
        and len(val_gyro) >= int(val_duration_s * 15)
        and nonzero_rpm_count == 0
        and 17.0 <= rate_hz <= 23.0
        and abs(val_mean) <= 0.01
        and val_sd <= 0.01
    )

    calibration = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "host-side bias for gyro_z_x1000/1000 in current firmware convention",
        "bias_rad_s": bias_rad_s,
        "formula": "corrected_rad_s = gyro_z_x1000 / 1000 - bias_rad_s",
        "calibration_samples": len(cal_gyro),
        "calibration_sd_rad_s": cal_sd,
        "validation_samples": len(val_gyro),
        "validation_mean_rad_s": val_mean,
        "validation_sd_rad_s": val_sd,
        "estimated_rate_hz": rate_hz,
        "nonzero_rpm_samples": nonzero_rpm_count,
        "passed": passed,
        "abort_reason": abort_reason,
        "valid_for": "current sensor session and stationary conditions; recheck after MCU reset",
        "m0_kg": m0_kg,
        "total_mass_kg": total_mass_kg,
        "payload_note": payload_note,
    }
    write_json_exclusive(run_dir / "calibration.json", calibration)
    write_sha256sums(run_dir, ["samples.csv", "calibration.json"])
    return calibration


def run_single_protocol(
    transport: SerialTransport,
    run_dir: Path,
    *,
    preset_name: str,
    phases: Sequence[PhaseSpec],
    distance_guard_m: float,
    gyro_bias_rad_s: float,
    gyro_calibration_source: str,
    total_mass_kg: float,
    m0_kg: float = 1.899,
    payload_note: str = "E1.5_1.5kg_com_fwd_5cm",
    operator_confirmation: str = "",
    warmup_target_v_mps: Optional[float] = None,
    settle_s: float = PORT_SETTLE_S,
    discard_s: float = DISCARD_WARMUP_S,
    baseline_s: float = BASELINE_DURATION_S,
    post_stop_s: float = POST_STOP_DURATION_S,
    watchdog_gap_s: float = WATCHDOG_GAP_S,
    cmd_period_s: float = CMD_PERIOD_S,
    clock=time.monotonic,
    sleeper=time.sleep,
) -> dict:
    """Execute one finite step protocol with baseline, watchdog, distance guard, and STOP verification."""
    nominal_distance_m = validate_phases(phases, distance_guard_m)
    csv_path = run_dir / "samples.csv"
    header = [
        "monotonic_s",
        "phase",
        "rpm_l_x10",
        "rpm_r_x10",
        "gyro_z_x1000",
        "v_mps",
        "w_enc_rad_s",
        "gyro_cal_rad_s",
        "event",
    ]

    status = "finished"
    abort_reason: Optional[str] = None
    estimated_distance_m = 0.0
    last_telemetry: Optional[Tuple[int, int, int]] = None
    stop_observed = False
    phase_events: List[dict] = []
    warmup_tail_v: List[float] = []
    baseline_gyro: List[float] = []
    baseline_nonzero_rpm = 0

    reader = BufferedLineReader(transport)

    with open(csv_path, "x", encoding="utf-8", newline="\n") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)

        try:
            if settle_s > 0:
                sleeper(settle_s)
            reader.clear()

            # Initial STOP and discard buffer
            t_stop0 = _send_wire(transport, "STOP", clock=clock)
            writer.writerow([f"{t_stop0:.9f}", "stop_check", "", "", "", "", "", "", "STOP"])

            t_discard_end = clock() + discard_s
            while clock() < t_discard_end:
                raw = reader.next_line()
                parsed = parse_data_line(raw) if raw is not None else None
                if parsed is not None:
                    now = clock()
                    l, r, g = parsed
                    last_telemetry = (l, r, g)
                    v, w_enc, g_cal = compute_kinematics(l, r, g, gyro_bias_rad_s)
                    writer.writerow(
                        [
                            f"{now:.9f}",
                            "discard_warmup",
                            l,
                            r,
                            g,
                            f"{v:.6f}",
                            f"{w_enc:.6f}",
                            f"{g_cal:.6f}",
                            "",
                        ]
                    )

            # Pre-motion stationary baseline (must confirm fresh telemetry, RPM==0, gyro_cal~0)
            t_base_start = clock()
            t_last_rx = t_base_start
            while clock() - t_base_start < baseline_s:
                raw = reader.next_line()
                now = clock()
                parsed = parse_data_line(raw) if raw is not None else None
                if parsed is None:
                    if now - t_last_rx > watchdog_gap_s:
                        status = "aborted"
                        abort_reason = f"baseline_telemetry_gap_{now - t_last_rx:.3f}s"
                        break
                    continue
                t_last_rx = now
                l, r, g = parsed
                last_telemetry = (l, r, g)
                if l != 0 or r != 0:
                    baseline_nonzero_rpm += 1
                v, w_enc, g_cal = compute_kinematics(l, r, g, gyro_bias_rad_s)
                baseline_gyro.append(g_cal)
                writer.writerow(
                    [
                        f"{now:.9f}",
                        "baseline",
                        l,
                        r,
                        g,
                        f"{v:.6f}",
                        f"{w_enc:.6f}",
                        f"{g_cal:.6f}",
                        "",
                    ]
                )

            if status == "finished":
                if not baseline_gyro:
                    status = "aborted"
                    abort_reason = "baseline_no_samples"
                elif baseline_nonzero_rpm > 0:
                    status = "aborted"
                    abort_reason = f"baseline_nonzero_rpm_{baseline_nonzero_rpm}"
                elif abs(statistics.fmean(baseline_gyro)) > MAX_BASELINE_GYRO_ABS_RAD_S:
                    status = "aborted"
                    abort_reason = (
                        f"baseline_gyro_bias_drift_{statistics.fmean(baseline_gyro):.4f}rad_s"
                    )

            # Motion phases (only if baseline passed)
            if status == "finished":
                prev_motion_ts: Optional[float] = None
                for phase in phases:
                    if status != "finished":
                        break
                    cmd_str = f"CMD,{phase.v_mps:.4f},{phase.w_serial_rad_s:.4f}"
                    t_phase_start = _send_wire(transport, cmd_str, clock=clock)
                    writer.writerow([f"{t_phase_start:.9f}", phase.name, "", "", "", "", "", "", cmd_str])
                    phase_events.append(
                        {
                            "phase": phase.name,
                            "cmd": cmd_str,
                            "start_monotonic_s": t_phase_start,
                            "target_duration_s": phase.duration_s,
                        }
                    )
                    t_next_cmd = t_phase_start + cmd_period_s
                    t_last_rx = t_phase_start

                    while True:
                        now = clock()
                        elapsed = now - t_phase_start
                        if elapsed >= phase.duration_s:
                            break
                        if now >= t_next_cmd:
                            t_sent = _send_wire(transport, cmd_str, clock=clock)
                            writer.writerow(
                                [f"{t_sent:.9f}", phase.name, "", "", "", "", "", "", cmd_str]
                            )
                            t_next_cmd = t_sent + cmd_period_s

                        raw = reader.next_line()
                        rx_now = clock()
                        parsed = parse_data_line(raw) if raw is not None else None
                        if parsed is None:
                            if rx_now - t_last_rx > watchdog_gap_s:
                                status = "aborted"
                                abort_reason = (
                                    f"telemetry_watchdog_{phase.name}_{rx_now - t_last_rx:.3f}s"
                                )
                                break
                            continue

                        t_last_rx = rx_now
                        l, r, g = parsed
                        last_telemetry = (l, r, g)
                        v, w_enc, g_cal = compute_kinematics(l, r, g, gyro_bias_rad_s)

                        if prev_motion_ts is not None:
                            dt = max(0.0, min(rx_now - prev_motion_ts, watchdog_gap_s))
                            estimated_distance_m += abs(v) * dt
                        prev_motion_ts = rx_now

                        writer.writerow(
                            [
                                f"{rx_now:.9f}",
                                phase.name,
                                l,
                                r,
                                g,
                                f"{v:.6f}",
                                f"{w_enc:.6f}",
                                f"{g_cal:.6f}",
                                "",
                            ]
                        )

                        if phase.name == "warmup" and elapsed >= max(0.0, phase.duration_s - 0.5):
                            warmup_tail_v.append(v)

                        if estimated_distance_m >= distance_guard_m:
                            status = "aborted"
                            abort_reason = (
                                f"distance_guard_{estimated_distance_m:.3f}m_ge_{distance_guard_m:.3f}m"
                            )
                            break
                        if abs(v) > SANITY_MAX_V_MPS:
                            status = "aborted"
                            abort_reason = f"velocity_sanity_limit_{v:.3f}mps"
                            break
                        if abs(g_cal) > SANITY_MAX_GYRO_RAD_S:
                            status = "aborted"
                            abort_reason = f"gyro_sanity_limit_{g_cal:.3f}rad_s"
                            break

        except BaseException as exc:
            status = "aborted"
            abort_reason = f"exception_{type(exc).__name__}_{exc}"
        finally:
            # Always issue redundant STOP commands and verify fresh post-STOP zero RPM
            stop_first_ts: Optional[float] = None
            for i in range(5):
                try:
                    t_s = _send_wire(transport, "STOP", clock=clock)
                    if stop_first_ts is None:
                        stop_first_ts = t_s
                    writer.writerow([f"{t_s:.9f}", "stop_cmd", "", "", "", "", "", "", "STOP"])
                except Exception as stop_exc:
                    if abort_reason is None:
                        abort_reason = f"stop_write_failed_{stop_exc}"
                    status = "aborted"
                if i < 4:
                    sleeper(0.04)

            t_post_start = clock()
            zero_streak = 0
            post_samples = 0
            while clock() - t_post_start < post_stop_s:
                try:
                    raw = reader.next_line()
                except Exception:
                    break
                rx_now = clock()
                parsed = parse_data_line(raw) if raw is not None else None
                if parsed is None:
                    continue
                if stop_first_ts is not None and rx_now < stop_first_ts:
                    continue
                post_samples += 1
                l, r, g = parsed
                last_telemetry = (l, r, g)
                v, w_enc, g_cal = compute_kinematics(l, r, g, gyro_bias_rad_s)
                writer.writerow(
                    [
                        f"{rx_now:.9f}",
                        "after_stop",
                        l,
                        r,
                        g,
                        f"{v:.6f}",
                        f"{w_enc:.6f}",
                        f"{g_cal:.6f}",
                        "",
                    ]
                )
                if l == 0 and r == 0:
                    zero_streak += 1
                    if zero_streak >= STOP_CONFIRM_CONSECUTIVE:
                        stop_observed = True
                else:
                    zero_streak = 0

            if not stop_observed:
                status = "aborted"
                if abort_reason is None:
                    abort_reason = f"stop_not_confirmed_post_samples_{post_samples}"

    warmup_tail_mean_v = statistics.fmean(warmup_tail_v) if warmup_tail_v else None
    warmup_settled: Optional[bool] = None
    if warmup_target_v_mps is not None and warmup_tail_mean_v is not None:
        warmup_settled = abs(warmup_tail_mean_v - warmup_target_v_mps) <= 0.025

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "preset": preset_name,
        "m0_kg": m0_kg,
        "total_mass_kg": total_mass_kg,
        "payload_note": payload_note,
        "operator_confirmation": operator_confirmation,
        "protocol": [[p.name, p.v_mps, p.w_serial_rad_s, p.duration_s] for p in phases],
        "angular_convention": "wire_serial",
        "timestamp_convention": "host_monotonic_after_serial_write_and_on_rx_not_one_way_latency",
        "gyro_bias_rad_s": gyro_bias_rad_s,
        "gyro_calibration": gyro_calibration_source,
        "nominal_distance_m": nominal_distance_m,
        "distance_guard_m": distance_guard_m,
        "distance_guard_note": "Encoder-integrated distance guard only; NOT a wall/obstacle detector.",
        "watchdog_gap_s": watchdog_gap_s,
        "baseline_samples": len(baseline_gyro),
        "baseline_gyro_mean_rad_s": statistics.fmean(baseline_gyro) if baseline_gyro else None,
        "warmup_tail_mean_v_mps": warmup_tail_mean_v,
        "warmup_settled": warmup_settled,
        "estimated_distance_m": estimated_distance_m,
        "last_telemetry": list(last_telemetry) if last_telemetry is not None else None,
        "stop_observed": stop_observed,
        "status": status,
        "abort_reason": abort_reason,
        "phase_events": phase_events,
    }
    write_json_exclusive(run_dir / "manifest.json", manifest)
    write_sha256sums(run_dir, ["samples.csv", "manifest.json"])
    return manifest


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_stat = sub.add_parser(
        "stationary-check",
        help="Send STOP only; run 10s gyro bias calibration + 3s validation.",
    )
    p_stat.add_argument("--port", default=DEFAULT_PORT)
    p_stat.add_argument("--log-root", type=Path, default=DEFAULT_LOG_ROOT)
    p_stat.add_argument("--run-id", default="e1p5_stationary_gyro_calibration")
    p_stat.add_argument("--total-mass-kg", type=float, default=3.399)
    p_stat.add_argument("--payload-note", default="E1.5_1.5kg_com_fwd_5cm")

    p_run = sub.add_parser(
        "run-single",
        help="Run ONE finite E1.5 step protocol (requires operator confirmation).",
    )
    p_run.add_argument("--preset", choices=sorted(PRESETS.keys()), required=True)
    p_run.add_argument("--run-id", required=True)
    p_run.add_argument("--calibration-json", type=Path, required=True)
    p_run.add_argument(
        "--operator-confirmed",
        required=True,
        help="Non-empty operator confirmation note (e.g. 'clearance_2m_payload_secured_pilot01').",
    )
    p_run.add_argument("--port", default=DEFAULT_PORT)
    p_run.add_argument("--log-root", type=Path, default=DEFAULT_LOG_ROOT)
    p_run.add_argument("--total-mass-kg", type=float, default=3.399)
    p_run.add_argument("--payload-note", default="E1.5_1.5kg_com_fwd_5cm")
    p_run.add_argument("--distance-guard-m", type=float, default=None)
    p_run.add_argument("--warmup-s", type=float, default=None)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == "stationary-check":
        run_dir = make_unique_run_dir(args.log_root, args.run_id)
        transport = open_serial_checked(args.port)
        try:
            res = run_stationary_check(
                transport,
                run_dir,
                total_mass_kg=args.total_mass_kg,
                payload_note=args.payload_note,
            )
        finally:
            transport.close()
        print(json.dumps({"run_dir": str(run_dir), **res}, indent=2))
        return 0 if res["passed"] else 1

    if args.command == "run-single":
        if not args.operator_confirmed.strip():
            raise SystemExit("ERROR: --operator-confirmed must be non-empty")
        with open(args.calibration_json, encoding="utf-8") as f:
            cal = json.load(f)
        if "bias_rad_s" not in cal:
            raise SystemExit("ERROR: calibration JSON missing bias_rad_s")
        if cal.get("passed") is False:
            raise SystemExit("ERROR: calibration JSON did not pass stationary check")

        preset = PRESETS[args.preset]
        phases = list(preset["phases"])
        if args.warmup_s is not None:
            if not (1.0 <= args.warmup_s <= 5.0):
                raise SystemExit("ERROR: --warmup-s must be within [1.0, 5.0]")
            phases[0] = PhaseSpec(
                phases[0].name, phases[0].v_mps, phases[0].w_serial_rad_s, args.warmup_s
            )
        guard_m = (
            args.distance_guard_m
            if args.distance_guard_m is not None
            else float(preset["distance_guard_m"])
        )
        run_dir = make_unique_run_dir(args.log_root, args.run_id)
        transport = open_serial_checked(args.port)
        try:
            manifest = run_single_protocol(
                transport,
                run_dir,
                preset_name=args.preset,
                phases=phases,
                distance_guard_m=guard_m,
                gyro_bias_rad_s=float(cal["bias_rad_s"]),
                gyro_calibration_source=str(args.calibration_json.resolve()),
                total_mass_kg=args.total_mass_kg,
                payload_note=args.payload_note,
                operator_confirmation=args.operator_confirmed.strip(),
                warmup_target_v_mps=preset["warmup_target_v_mps"],
            )
        finally:
            transport.close()
        print(json.dumps({"run_dir": str(run_dir), **manifest}, indent=2))
        if not manifest["stop_observed"]:
            print("WARNING: STOP NOT CONFIRMED ON TELEMETRY - OPERATOR CUT POWER IMMEDIATELY!")
        return 0 if manifest["status"] == "finished" else 1

    raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
