"""Legacy ROS2 interface adapter & downstream STM32/ESP32 bridge specification.

Matches the legacy topic/parameter contract in `info/Paper1-main/.../bsmc_circle.py`
and `robot_serial_bridge.py` while remaining 100% runnable offline without ROS2 (`rclpy`).
No live robot motion, serial I/O, or firmware flashing is performed here.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Dict, List, Optional, Tuple

try:
    from .absmc_controller import (
        ABSMCController,
        ABSMCGains,
        CommandLimits,
        ControlOutput,
        clamp,
        get_matlab_gains,
        wrap_angle,
    )
except ImportError:
    from absmc_controller import (
        ABSMCController,
        ABSMCGains,
        CommandLimits,
        ControlOutput,
        clamp,
        get_matlab_gains,
        wrap_angle,
    )


@dataclass(frozen=True)
class DownstreamBridgeSpec:
    """Verified downstream clipping, sign, unit, and timing parameters from `info/`.

    Sources:
      - `Paper1-main/Paper1-main/src/amr_control/amr_control/robot_serial_bridge.py`
      - `Paper1-main/Paper1-main/src/amr_control/amr_control/state_bridge.py`
      - `Paper1-main/Paper1-main/src/amr_control/config/custom_ekf.yaml`
      - `main.c` (`8de6ddb94c5c`, identical to `15thang6/DO_AN1-main/Core/Src/main.c`)
    """

    # Controller outer loop (bsmc_circle.py)
    ctrl_hz: float = 25.0
    ctrl_dt_s: float = 0.040
    ctrl_v_min_mps: float = 0.0
    ctrl_v_max_mps: float = 0.18
    ctrl_w_max_rads: float = 0.85

    # ROS2 -> ESP32 bridge (robot_serial_bridge.py)
    bridge_watchdog_hz: float = 20.0
    bridge_cmd_timeout_s: float = 0.25
    bridge_linear_scale: float = 1.0
    bridge_angular_scale: float = -1.0
    bridge_max_linear_mps: float = 0.25
    bridge_max_angular_rads: float = 0.90
    uart_baud: int = 115200

    # STM32 inner wheel PI loop (main.c)
    stm32_hz: float = 20.0
    stm32_dt_s: float = 0.050
    wheel_diameter_m: float = 0.063
    wheel_base_m: float = 0.17
    ppr: float = 937.0
    max_rpm: float = 150.0
    stm32_max_v_mps: float = 150.0 * math.pi * 0.063 / 60.0  # 0.4948008... m/s
    stm32_pwm_min: float = 120.0  # out of 0..999 (16 kHz TIM1/TIM3)
    stm32_lpf_rpm_alpha: float = 0.30
    stm32_left_calib_scale: float = 1.22

    # ROS2 odometry + EKF feedback (state_bridge.py + custom_ekf.yaml)
    state_bridge_lpf_alpha: float = 0.60
    ekf_hz: float = 20.0
    ekf_use_imu_w: bool = False
    ekf_freshness_stop_s: float = 0.15  # 3 / 20.0 s in bsmc_circle.py L285
    ekf_hard_timeout_s: float = 1.0     # bsmc_circle.py L363


def format_stm32_cmd(
    v_cmd_mps: float,
    w_cmd_rads: float,
    spec: DownstreamBridgeSpec = DownstreamBridgeSpec(),
) -> Tuple[str, float, float]:
    """Reproduce `robot_serial_bridge.py` scaling, clipping, and ASCII framing.

    Returns:
        `(wire_frame, v_tx, w_tx)` where `wire_frame` matches `CMD,{v:.4f},{w:.4f}\\r\\n`.
    """
    v_tx = clamp(
        float(v_cmd_mps) * spec.bridge_linear_scale,
        -spec.bridge_max_linear_mps,
        spec.bridge_max_linear_mps,
    )
    w_tx = clamp(
        float(w_cmd_rads) * spec.bridge_angular_scale,
        -spec.bridge_max_angular_rads,
        spec.bridge_max_angular_rads,
    )
    frame = f"CMD,{v_tx:.4f},{w_tx:.4f}\r\n"
    return frame, v_tx, w_tx


def format_stm32_stop() -> str:
    """Explicit STM32 stop frame resetting `pidL.integral` and `pidR.integral` (`main.c` L767-775).

    Mitigates the verified `main.c` L684-686/L703-705 defect where `CMD,0.0000,0.0000`
    sent by `robot_serial_bridge.py` allows `pid.integral` to wind negative while
    coasting down because only `"STOP"` resets integral states.
    """
    return "STOP\r\n"


class WatchdogBridgeSimulator:
    """Offline model of `robot_serial_bridge.py` (immediate TX on `/cmd_vel` + 20 Hz timeout watchdog).

    Source behavior (`robot_serial_bridge.py` L68, L150-193):
      - `cmd_callback` transmits immediately upon `/cmd_vel` arrival (25 Hz).
      - `watchdog_callback` runs at 20 Hz and sends stop if `now - last_cmd_time > cmd_timeout` (0.25 s).
      - Optional mitigation `use_stop_frame_on_zero=True` emits `"STOP\\r\\n"` on zero/timeout
        instead of `"CMD,0.0000,0.0000\\r\\n"` to reset STM32 PID integrators.
    """

    def __init__(
        self,
        spec: DownstreamBridgeSpec = DownstreamBridgeSpec(),
        use_stop_frame_on_zero: bool = True,
    ) -> None:
        self.spec = spec
        self.use_stop_frame_on_zero = bool(use_stop_frame_on_zero)
        self.last_cmd_time: Optional[float] = None
        self.watchdog_stopped: bool = True
        self.tx_frames: List[Tuple[float, str]] = []

    def on_cmd_vel(self, now_s: float, v_cmd: float, w_cmd: float) -> str:
        self.last_cmd_time = float(now_s)
        self.watchdog_stopped = False
        if self.use_stop_frame_on_zero and abs(v_cmd) <= 1e-9 and abs(w_cmd) <= 1e-9:
            frame = format_stm32_stop()
        else:
            frame, _, _ = format_stm32_cmd(v_cmd, w_cmd, self.spec)
        self.tx_frames.append((float(now_s), frame))
        return frame

    def watchdog_tick(self, now_s: float) -> Optional[str]:
        if self.watchdog_stopped or self.last_cmd_time is None:
            return None
        if float(now_s) - self.last_cmd_time <= self.spec.bridge_cmd_timeout_s:
            return None
        self.watchdog_stopped = True
        frame = (
            format_stm32_stop()
            if self.use_stop_frame_on_zero
            else format_stm32_cmd(0.0, 0.0, self.spec)[0]
        )
        self.tx_frames.append((float(now_s), frame))
        return frame


@dataclass
class OdomSample:
    """Minimal representation of `nav_msgs/Odometry` consumed by legacy controller."""

    stamp_s: float
    x: float
    y: float
    theta: float
    v: float = 0.0
    w: float = 0.0


class LegacyROS2ABSMCAdapter:
    """Offline-testable adapter mirroring the legacy `BSMCCircle` ROS2 interface.

    Legacy interface contract preserved:
      - Subscribes to `/odometry/filtered` (via `on_odom(OdomSample)`)
      - Subscribes to `/pause_control` (via `set_paused(bool)`)
      - Publishes `/cmd_vel` (`linear.x`, `angular.z`), `/tracking_error` (`ex, ey, eth`),
        `/desired_trajectory` (`xd, yd, thd`) via injectable publish callbacks.
      - Runs `control_loop(now_s)` at 25 Hz (`dt = 0.04 s`), respecting:
          * Odometry timeout (`> 1.0 s`) and EKF staleness (`> 0.15 s`) -> stop & hold gains
          * Pause / Disable -> stop & hold gains (no wind-up)
          * Startup delay (`1.0 s`) + EKF settling (`2.0 s`) -> stop & hold gains, anchor pose
          * Explicit `reset()` -> restores `(Kh1, Kh2)` to `(K1_init, K2_init)` and clears anchor/timers
    """

    LEGACY_TOPICS: Dict[str, str] = {
        "odom_sub": "/odometry/filtered",
        "pause_sub": "/pause_control",
        "cmd_pub": "/cmd_vel",
        "err_pub": "/tracking_error",
        "desired_pub": "/desired_trajectory",
    }

    def __init__(
        self,
        path_name: str = "circle",
        gains: Optional[ABSMCGains] = None,
        limits: Optional[CommandLimits] = None,
        control_frequency: float = 25.0,
        startup_delay: float = 1.0,
        settle_time: float = 2.0,
        radius: float = 1.0,
        angular_speed: float = 0.108,
        trajectory_ramp_time: float = 2.0,
        prevent_wheel_reversal: bool = False,
        bridge_spec: DownstreamBridgeSpec = DownstreamBridgeSpec(),
        on_cmd: Optional[Callable[[float, float], None]] = None,
        on_error: Optional[Callable[[float, float, float], None]] = None,
        on_desired: Optional[Callable[[float, float, float], None]] = None,
    ) -> None:
        self.path_name = path_name
        self.gains = gains if gains is not None else get_matlab_gains(path_name)
        self.limits = limits if limits is not None else CommandLimits()
        self.dt_ctrl = 1.0 / max(1.0, float(control_frequency))
        self.startup_delay = float(startup_delay)
        self.settle_time = float(settle_time)
        self.R = float(radius)
        self.W = float(angular_speed)
        self.trajectory_ramp_time = float(trajectory_ramp_time)
        self.prevent_wheel_reversal = bool(prevent_wheel_reversal)
        self.bridge_spec = bridge_spec

        self.controller = ABSMCController(
            gains=self.gains,
            limits=self.limits,
            dt_ctrl=self.dt_ctrl,
            enabled=True,
        )

        self._on_cmd = on_cmd
        self._on_error = on_error
        self._on_desired = on_desired

        # Runtime state matching bsmc_circle.py
        self.odom_received = False
        self.last_odom: Optional[OdomSample] = None
        self.start_time: Optional[float] = None
        self.is_paused = False
        self.pause_start_time: Optional[float] = None
        self.total_paused_time = 0.0

        self.tracking_started = False
        self.settling = False
        self._settle_x: List[float] = []
        self._settle_y: List[float] = []
        self._settle_th: List[float] = []
        self.x0 = 0.0
        self.y0 = 0.0
        self.theta0 = 0.0

        self.last_output: Optional[ControlOutput] = None
        self.published_cmds: List[Tuple[float, float]] = []

    def _emit_cmd(self, v_cmd: float, w_cmd: float) -> None:
        self.published_cmds.append((float(v_cmd), float(w_cmd)))
        if self._on_cmd is not None:
            self._on_cmd(float(v_cmd), float(w_cmd))

    def _emit_error(self, ex: float, ey: float, eth: float) -> None:
        if self._on_error is not None:
            self._on_error(float(ex), float(ey), float(eth))

    def _emit_desired(self, xd: float, yd: float, thd: float) -> None:
        if self._on_desired is not None:
            self._on_desired(float(xd), float(yd), float(thd))

    def on_odom(self, sample: OdomSample) -> None:
        """Ingest one `/odometry/filtered` message."""
        self.last_odom = sample
        self.odom_received = True
        if self.start_time is None:
            self.start_time = sample.stamp_s

    def set_paused(self, paused: bool) -> None:
        """Mirror `/pause_control` topic callback."""
        self.is_paused = bool(paused)

    def set_enabled(self, enabled: bool) -> None:
        """Enable/disable control law while preserving adaptive state."""
        self.controller.set_enabled(enabled)

    def reset(self, reinit_gains: bool = True) -> None:
        """Reset tracking lifecycle and optionally reset adaptive gains to K_init."""
        if reinit_gains:
            self.controller.reset(enabled=True)
        self.start_time = None
        self.is_paused = False
        self.pause_start_time = None
        self.total_paused_time = 0.0
        self.tracking_started = False
        self.settling = False
        self._settle_x.clear()
        self._settle_y.clear()
        self._settle_th.clear()
        self.x0 = 0.0
        self.y0 = 0.0
        self.theta0 = 0.0
        self.last_output = None

    def generate_circle_reference(
        self, t_track: float
    ) -> Tuple[float, float, float, float, float]:
        """Exact circle reference matching `bsmc_circle.py` and `eval_reference.m`."""
        t = max(0.0, float(t_track))
        Tr = self.trajectory_ramp_time
        vd_nom = self.R * self.W
        if Tr > 0.0 and t < Tr:
            v_d = vd_nom * (t / Tr)
            w_d = v_d / self.R
            s = 0.5 * (vd_nom / Tr) * t * t
        else:
            v_d = vd_nom
            w_d = self.W
            s = 0.5 * vd_nom * Tr + vd_nom * (t - Tr)

        ang = s / self.R
        x_local = self.R * math.sin(ang)
        y_local = self.R * (1.0 - math.cos(ang))
        c0 = math.cos(self.theta0)
        s0 = math.sin(self.theta0)
        xd = self.x0 + c0 * x_local - s0 * y_local
        yd = self.y0 + s0 * x_local + c0 * y_local
        thd = wrap_angle(self.theta0 + ang)
        return xd, yd, thd, v_d, w_d

    def _finish_settling(self) -> None:
        n = len(self._settle_x)
        if n == 0:
            self.tracking_started = True
            self.settling = False
            return
        xm = sum(self._settle_x) / n
        ym = sum(self._settle_y) / n
        dists = [math.hypot(x - xm, y - ym) for x, y in zip(self._settle_x, self._settle_y)]
        sorted_d = sorted(dists)
        idx_80 = min(n - 1, int(math.floor(0.8 * (n - 1))))
        thresh = sorted_d[idx_80]
        good = [i for i, d in enumerate(dists) if d <= thresh]
        self.x0 = sum(self._settle_x[i] for i in good) / len(good)
        self.y0 = sum(self._settle_y[i] for i in good) / len(good)
        s_sum = sum(math.sin(self._settle_th[i]) for i in good)
        c_sum = sum(math.cos(self._settle_th[i]) for i in good)
        self.theta0 = math.atan2(s_sum, c_sum)
        self._settle_x.clear()
        self._settle_y.clear()
        self._settle_th.clear()
        self.tracking_started = True
        self.settling = False

    def control_loop(
        self,
        now_s: float,
        external_ref: Optional[Tuple[float, float, float, float, float]] = None,
    ) -> Optional[ControlOutput]:
        """Run one 25 Hz control tick following legacy `BSMCCircle.control_loop`."""
        if not self.odom_received or self.last_odom is None or self.start_time is None:
            return None

        odom = self.last_odom
        if now_s - odom.stamp_s > self.bridge_spec.ekf_hard_timeout_s:
            self._emit_cmd(0.0, 0.0)
            return None

        if self.is_paused or not self.controller.enabled:
            if self.pause_start_time is None:
                self.pause_start_time = now_s
            self._emit_cmd(0.0, 0.0)
            return None
        if self.pause_start_time is not None:
            self.total_paused_time += now_s - self.pause_start_time
            self.pause_start_time = None

        t = now_s - self.start_time - self.total_paused_time

        # Phase 1: startup delay (zero command, gains frozen)
        if t < self.startup_delay:
            self._emit_cmd(0.0, 0.0)
            return None

        # Phase 2: EKF settling (zero command, gains frozen, collect anchor samples)
        if not self.tracking_started:
            self.settling = True
            settle_t = t - self.startup_delay
            self._settle_x.append(odom.x)
            self._settle_y.append(odom.y)
            self._settle_th.append(odom.theta)
            self._emit_desired(odom.x, odom.y, odom.theta)
            self._emit_cmd(0.0, 0.0)
            if settle_t >= self.settle_time:
                self._finish_settling()
            return None

        # Phase 3: freshness guard during tracking (150 ms in bsmc_circle.py)
        if now_s - odom.stamp_s > self.bridge_spec.ekf_freshness_stop_s:
            self._emit_cmd(0.0, 0.0)
            return None

        t_track = t - self.startup_delay - self.settle_time
        ref_pt = (
            external_ref
            if external_ref is not None
            else self.generate_circle_reference(t_track)
        )
        self._emit_desired(ref_pt[0], ref_pt[1], ref_pt[2])

        out = self.controller.step((odom.x, odom.y, odom.theta), ref_pt, self.dt_ctrl)
        v_pub, w_pub = out.v_cmd, out.w_cmd
        if self.prevent_wheel_reversal:
            # Optional commissioning safety guard: keep v_L, v_R >= 0 to avoid
            # STM32 direction-flip without integral reset (main.c L756-760).
            w_safe = (2.0 * v_pub) / self.bridge_spec.wheel_base_m
            w_lim = min(self.limits.w_max, max(0.0, w_safe))
            w_pub = clamp(w_pub, -w_lim, w_lim)
        self.last_output = out
        self._emit_error(out.ex, out.ey, out.eth)
        self._emit_cmd(v_pub, w_pub)
        return out
