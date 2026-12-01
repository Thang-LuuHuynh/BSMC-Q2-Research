"""Self-contained 25 Hz ABSMC-Repaired (R0-R3b) controller matching MATLAB compute_control.m.

This module implements ONLY the mathematically audited ABSMC-Repaired law from
`ABSMC_Q2_Lyapunov.md` (R0)-(R3b) and `matlab_absmc_q2/controllers/compute_control.m`,
preserving exact initialization, evaluation, projection, update, and saturation order.

Legacy heuristics present in `info/.../bsmc_circle.py` (`yaw_bias_gain`,
`radius_position_gain`, `radius_feedback_gain`) are intentionally excluded so the
tested control law is preserved verbatim.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict, Tuple


def wrap_angle(angle: float) -> float:
    """Wrap angle to (-pi, pi] identically to MATLAB atan2(sin(a), cos(a))."""
    return math.atan2(math.sin(angle), math.cos(angle))


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp scalar identically to MATLAB max(lo, min(hi, value))."""
    return max(lo, min(hi, value))


@dataclass(frozen=True)
class ABSMCGains:
    """ABSMC-Repaired parameter set matching `config_sim.m`."""

    k1: float
    k2: float
    k3: float
    mu: float
    gamma1: float
    gamma2: float
    rho1: float
    rho2: float
    phi1: float
    phi2: float
    K1_bar: float
    K2_bar: float
    K1_init: float
    K2_init: float

    def validate(self) -> None:
        if self.k1 <= 0.0 or self.k2 <= 0.0 or self.k3 <= 0.0:
            raise ValueError("Nominal gains (k1, k2, k3) must be strictly positive.")
        if self.mu <= 0.0:
            raise ValueError("Coupling constant mu must be strictly positive.")
        if self.phi1 <= 0.0 or self.phi2 <= 0.0:
            raise ValueError("Boundary layers (phi1, phi2) must be strictly positive.")
        if self.gamma1 < 0.0 or self.gamma2 < 0.0:
            raise ValueError("Adaptation rates (gamma1, gamma2) must be non-negative.")
        if self.rho1 < 0.0 or self.rho2 < 0.0:
            raise ValueError("Leakage coefficients (rho1, rho2) must be non-negative.")
        if self.K1_bar < 0.0 or self.K2_bar < 0.0:
            raise ValueError("Gain caps (K1_bar, K2_bar) must be non-negative.")
        if not (0.0 <= self.K1_init <= self.K1_bar):
            raise ValueError("K1_init must lie in [0, K1_bar].")
        if not (0.0 <= self.K2_init <= self.K2_bar):
            raise ValueError("K2_init must lie in [0, K2_bar].")


@dataclass(frozen=True)
class CommandLimits:
    """Controller output limits matching `config_sim.m` and `bsmc_circle.py`."""

    v_min: float = 0.0
    v_max: float = 0.18
    w_max: float = 0.85

    def validate(self) -> None:
        if self.v_min > self.v_max:
            raise ValueError("v_min must be <= v_max.")
        if self.w_max < 0.0:
            raise ValueError("w_max must be >= 0.")


@dataclass
class ABSMCState:
    """Internal adaptive state matching MATLAB `ctrl_state`."""

    Kh1: float
    Kh2: float


@dataclass(frozen=True)
class ControlOutput:
    """Structured output of one 25 Hz controller tick."""

    v_cmd: float
    w_cmd: float
    v_raw: float
    w_raw: float
    ex: float
    ey: float
    eth: float
    eta_th: float
    sat1: float
    sat2: float
    Kh1_used: float
    Kh2_used: float
    Kh1_next: float
    Kh2_next: float
    is_sat: bool
    enabled: bool


# Exact gains sourced from D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2/config_sim.m
MATLAB_GAINS_BY_PATH: Dict[str, ABSMCGains] = {
    "circle": ABSMCGains(
        k1=0.3500,
        k2=12.8544,
        k3=4.6899,
        mu=0.057347,
        gamma1=1.5,
        gamma2=1.5,
        rho1=0.05,
        rho2=0.05,
        phi1=0.05,
        phi2=0.08,
        K1_bar=0.05,
        K2_bar=0.12,
        K1_init=0.01164,
        K2_init=0.01841,
    ),
    "square": ABSMCGains(
        k1=0.708,
        k2=33.917,
        k3=16.433,
        mu=0.025,
        gamma1=1.5,
        gamma2=1.5,
        rho1=0.05,
        rho2=0.05,
        phi1=0.05,
        phi2=0.10,
        K1_bar=0.05,
        K2_bar=0.15,
        K1_init=0.00850,
        K2_init=0.05184,
    ),
    "eight": ABSMCGains(
        k1=0.457,
        k2=20.238,
        k3=21.478,
        mu=0.030,
        gamma1=1.5,
        gamma2=1.5,
        rho1=0.05,
        rho2=0.05,
        phi1=0.06,
        phi2=0.10,
        K1_bar=0.05,
        K2_bar=0.20,
        K1_init=0.00500,
        K2_init=0.13701,
    ),
}

# Exact illustrative Theorem 1 Section 5 parameters from ABSMC_Q2_Lyapunov.md & run_sim0_validation.m
THEOREM1_SECTION5_GAINS = ABSMCGains(
    k1=0.3500,
    k2=12.8544,
    k3=4.6899,
    mu=0.057347,
    gamma1=2.0,
    gamma2=2.0,
    rho1=0.05,
    rho2=0.05,
    phi1=0.02,
    phi2=0.02,
    K1_bar=0.02,
    K2_bar=0.10,
    K1_init=0.005,
    K2_init=0.010,
)

# Separate conservative Circle hardware commissioning profile (preserves published MATLAB gains untouched).
# Certified via exact coupled Omega_W(h) optimization at h = 0.0085 (theta_bar = 45 deg) across:
#   - Illustrative (Dv=0.01, Dw=0.02)
#   - Real unloaded N steady MAX (Dv=0.014, Dw=0.054)
#   - Real eccentric E1.5 steady P95 (Dv=0.011, Dw=0.067)
CIRCLE_COMMISSIONING_GAINS = ABSMCGains(
    k1=0.3500,
    k2=12.8544,
    k3=4.6899,
    mu=0.057347,
    gamma1=2.0,
    gamma2=2.0,
    rho1=0.05,
    rho2=0.05,
    phi1=0.02,
    phi2=0.02,
    K1_bar=0.025,
    K2_bar=0.10,
    K1_init=0.01164,
    K2_init=0.01841,
)

# Versioned A/B Circle tuning candidates approved 2026-11-28 (baseline preserved untouched):
CIRCLE_V1_CLEAN_BOUNDARY_GAINS = ABSMCGains(
    k1=0.3500,
    k2=12.8544,
    k3=4.6899,
    mu=0.057347,
    gamma1=1.5,
    gamma2=1.5,
    rho1=0.05,
    rho2=0.05,
    phi1=0.05,
    phi2=0.08,
    K1_bar=0.025,
    K2_bar=0.10,
    K1_init=0.01164,
    K2_init=0.01841,
)

CIRCLE_V2_DAMPED_LOAD_GAINS = ABSMCGains(
    k1=0.3500,
    k2=12.8544,
    k3=4.6899,
    mu=0.057347,
    gamma1=1.0,
    gamma2=1.0,
    rho1=0.05,
    rho2=0.05,
    phi1=0.06,
    phi2=0.12,
    K1_bar=0.025,
    K2_bar=0.08,
    K1_init=0.01164,
    K2_init=0.01841,
)

# Jointly recommended by Antigravity + Claude + DeepSeek (2026-11-28):
# Tight longitudinal boundary layer (phi1=0.025, gamma1=1.5) + V2 smooth yaw channel.
CIRCLE_V3_TIGHT_V_SMOOTH_W_GAINS = ABSMCGains(
    k1=0.3500,
    k2=12.8544,
    k3=4.6899,
    mu=0.057347,
    gamma1=1.5,
    gamma2=1.0,
    rho1=0.05,
    rho2=0.05,
    phi1=0.025,
    phi2=0.12,
    K1_bar=0.025,
    K2_bar=0.08,
    K1_init=0.01164,
    K2_init=0.01841,
)

# Jointly recommended by Antigravity + Claude + DeepSeek (2026-11-28):
# Servo-bandwidth-matched nominal yaw gains (k2=6.0, k3=2.0, mu=0.05) + tight phi1 + smooth phi2.
CIRCLE_V4_SERVO_MATCHED_GAINS = ABSMCGains(
    k1=0.3500,
    k2=6.0000,
    k3=2.0000,
    mu=0.0500,
    gamma1=1.5,
    gamma2=1.0,
    rho1=0.05,
    rho2=0.05,
    phi1=0.025,
    phi2=0.12,
    K1_bar=0.025,
    K2_bar=0.08,
    K1_init=0.01164,
    K2_init=0.01841,
)

# Certified c205 family (2026-12-01, strict A2+A3v+A3w+R5+R9 PASS across N & E1.5):
CIRCLE_C205_GAINS = ABSMCGains(
    k1=0.32661004422078155,
    k2=12.779273940229988,
    k3=2.6900635587487973,
    mu=0.05882988057413459,
    gamma1=1.33302246306486,
    gamma2=0.521626161925075,
    rho1=0.07543808429341167,
    rho2=0.05820224853267347,
    phi1=0.026239812060760252,
    phi2=0.0698897647949767,
    K1_bar=0.02,
    K2_bar=0.13003909217353832,
    K1_init=0.012,
    K2_init=0.05,
)

CIRCLE_C205_PHI08_GAINS = ABSMCGains(
    k1=0.32661004422078155,
    k2=12.779273940229988,
    k3=2.6900635587487973,
    mu=0.05882988057413459,
    gamma1=1.33302246306486,
    gamma2=0.521626161925075,
    rho1=0.07543808429341167,
    rho2=0.05820224853267347,
    phi1=0.026239812060760252,
    phi2=0.08,
    K1_bar=0.02,
    K2_bar=0.13003909217353832,
    K1_init=0.012,
    K2_init=0.05,
)

CIRCLE_C205_SMOOTH_GAINS = ABSMCGains(
    k1=0.32661004422078155,
    k2=12.779273940229988,
    k3=2.6900635587487973,
    mu=0.05882988057413459,
    gamma1=1.33302246306486,
    gamma2=0.521626161925075,
    rho1=0.07543808429341167,
    rho2=0.05820224853267347,
    phi1=0.026239812060760252,
    phi2=0.10,
    K1_bar=0.02,
    K2_bar=0.067,
    K1_init=0.012,
    K2_init=0.030,
)

COMMISSIONING_PROFILES: Dict[str, ABSMCGains] = {
    "circle_commissioning": CIRCLE_COMMISSIONING_GAINS,
    "circle": CIRCLE_COMMISSIONING_GAINS,
    "circle_v1_clean_boundary": CIRCLE_V1_CLEAN_BOUNDARY_GAINS,
    "circle_v2_damped_load": CIRCLE_V2_DAMPED_LOAD_GAINS,
    "circle_v3_tight_v_smooth_w": CIRCLE_V3_TIGHT_V_SMOOTH_W_GAINS,
    "circle_v4_servo_matched": CIRCLE_V4_SERVO_MATCHED_GAINS,
    "circle_c205": CIRCLE_C205_GAINS,
    "circle_c205_phi08": CIRCLE_C205_PHI08_GAINS,
    "circle_c205_smooth": CIRCLE_C205_SMOOTH_GAINS,
}


def get_matlab_gains(path_name: str) -> ABSMCGains:
    """Return validated ABSMCGains matching `config_sim.m` for path_name."""
    key = path_name.strip().lower()
    if key not in MATLAB_GAINS_BY_PATH:
        raise ValueError(
            f"Unknown path {path_name!r}; choose from {sorted(MATLAB_GAINS_BY_PATH)}"
        )
    return MATLAB_GAINS_BY_PATH[key]


def get_commissioning_gains(profile_name: str = "circle_commissioning") -> ABSMCGains:
    """Return versioned hardware Circle profile (default 'circle_commissioning' untouched)."""
    key = profile_name.strip().lower()
    if key in COMMISSIONING_PROFILES:
        return COMMISSIONING_PROFILES[key]
    raise ValueError(
        f"Unknown commissioning profile {profile_name!r}; choose from {sorted(COMMISSIONING_PROFILES)}"
    )


class ABSMCController:
    """25 Hz discrete-time ABSMC-Repaired controller matching MATLAB `compute_control.m`.

    Execution order per step (matches `compute_control.m` lines 11-96):
      1. Compute body-frame error `(ex, ey, eth)` from `pose_est` and `ref_pt`.
      2. Compute `eta_th = sin(eth) + mu * k2 * ey * cos(eth)` (R0).
      3. Compute `sat1 = clamp(ex / phi1, -1, 1)` and `sat2 = clamp(eta_th / phi2, -1, 1)`.
      4. Use CURRENT `(Kh1, Kh2)` to compute raw commands `(vc, wc)` (R1)-(R2).
      5. Compute projected Euler update `(Kh1_next, Kh2_next)` onto `[0, K_bar]` (R3a)-(R3b).
      6. Saturate `(vc, wc)` to `[v_min, v_max]` and `[-w_max, w_max]`.

    Safety / enable semantics:
      - When `enabled` is False, `step()` emits zero commands `(0.0, 0.0)` and holds
        `(Kh1, Kh2)` frozen (no adaptation wind-up while paused/disabled/settling).
      - `reset()` restores `(Kh1, Kh2)` to `(K1_init, K2_init)` (or optional overrides).
    """

    def __init__(
        self,
        gains: ABSMCGains,
        limits: CommandLimits | None = None,
        dt_ctrl: float = 0.04,
        enabled: bool = True,
    ) -> None:
        gains.validate()
        self.gains = gains
        self.limits = limits if limits is not None else CommandLimits()
        self.limits.validate()
        if dt_ctrl <= 0.0:
            raise ValueError("dt_ctrl must be strictly positive.")
        self.dt_ctrl = float(dt_ctrl)
        self._enabled = bool(enabled)
        self.state = ABSMCState(Kh1=float(gains.K1_init), Kh2=float(gains.K2_init))

    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable control output and adaptation without resetting gains."""
        self._enabled = bool(enabled)

    def reset(
        self,
        Kh1: float | None = None,
        Kh2: float | None = None,
        enabled: bool | None = None,
    ) -> None:
        """Reset adaptive state to initial gains (or clamped overrides)."""
        k1_val = self.gains.K1_init if Kh1 is None else float(Kh1)
        k2_val = self.gains.K2_init if Kh2 is None else float(Kh2)
        self.state.Kh1 = clamp(k1_val, 0.0, self.gains.K1_bar)
        self.state.Kh2 = clamp(k2_val, 0.0, self.gains.K2_bar)
        if enabled is not None:
            self._enabled = bool(enabled)

    def step(
        self,
        pose_est: Tuple[float, float, float],
        ref_pt: Tuple[float, float, float, float, float],
        dt_ctrl: float | None = None,
    ) -> ControlOutput:
        """Run one controller tick using ONLY estimated pose `(x, y, theta)`.

        Args:
            pose_est: `(x, y, theta)` in `(m, m, rad)` from EKF (`/odometry/filtered`).
            ref_pt: `(xd, yd, thd, vd, wd)` in `(m, m, rad, m/s, rad/s)`.
            dt_ctrl: optional override for sampling step (defaults to `self.dt_ctrl = 0.04 s`).
        """
        dt = self.dt_ctrl if dt_ctrl is None else float(dt_ctrl)
        if dt <= 0.0:
            raise ValueError("dt_ctrl must be strictly positive.")

        x, y, th = float(pose_est[0]), float(pose_est[1]), float(pose_est[2])
        xd, yd, thd, vd, wd = (
            float(ref_pt[0]),
            float(ref_pt[1]),
            float(ref_pt[2]),
            float(ref_pt[3]),
            float(ref_pt[4]),
        )

        # 1. Body-frame error (compute_control.m lines 11-16)
        dx = xd - x
        dy = yd - y
        c_th = math.cos(th)
        s_th = math.sin(th)
        ex = dx * c_th + dy * s_th
        ey = -dx * s_th + dy * c_th
        eth = wrap_angle(thd - th)

        g = self.gains
        eta_th = math.sin(eth) + g.mu * g.k2 * ey * math.cos(eth)
        sat1 = clamp(ex / g.phi1, -1.0, 1.0)
        sat2 = clamp(eta_th / g.phi2, -1.0, 1.0)

        Kh1 = self.state.Kh1
        Kh2 = self.state.Kh2

        if not self._enabled:
            return ControlOutput(
                v_cmd=0.0,
                w_cmd=0.0,
                v_raw=0.0,
                w_raw=0.0,
                ex=ex,
                ey=ey,
                eth=eth,
                eta_th=eta_th,
                sat1=sat1,
                sat2=sat2,
                Kh1_used=Kh1,
                Kh2_used=Kh2,
                Kh1_next=Kh1,
                Kh2_next=Kh2,
                is_sat=False,
                enabled=False,
            )

        # 2. Control law using CURRENT (Kh1, Kh2) (compute_control.m lines 55-58)
        vc = vd * math.cos(eth) + g.k1 * ex + Kh1 * sat1
        wc = wd + vd * (g.k2 * ey + g.k3 * math.sin(eth)) + Kh2 * sat2

        # 3. Sampled projected Euler update onto [0, K_bar] (compute_control.m lines 61-70)
        tau1 = g.gamma1 * (ex * sat1 - g.rho1 * Kh1)
        tau2 = g.gamma2 * (eta_th * sat2 - g.rho2 * Kh2)
        if (Kh1 <= 0.0 and tau1 < 0.0) or (Kh1 >= g.K1_bar and tau1 > 0.0):
            tau1 = 0.0
        if (Kh2 <= 0.0 and tau2 < 0.0) or (Kh2 >= g.K2_bar and tau2 > 0.0):
            tau2 = 0.0
        Kh1_next = clamp(Kh1 + dt * tau1, 0.0, g.K1_bar)
        Kh2_next = clamp(Kh2 + dt * tau2, 0.0, g.K2_bar)
        self.state.Kh1 = Kh1_next
        self.state.Kh2 = Kh2_next

        # 4. Command saturation (compute_control.m lines 92-96)
        v_sat = clamp(vc, self.limits.v_min, self.limits.v_max)
        w_sat = clamp(wc, -self.limits.w_max, self.limits.w_max)
        is_sat = (vc != v_sat) or (wc != w_sat)

        return ControlOutput(
            v_cmd=v_sat,
            w_cmd=w_sat,
            v_raw=vc,
            w_raw=wc,
            ex=ex,
            ey=ey,
            eth=eth,
            eta_th=eta_th,
            sat1=sat1,
            sat2=sat2,
            Kh1_used=Kh1,
            Kh2_used=Kh2,
            Kh1_next=Kh1_next,
            Kh2_next=Kh2_next,
            is_sat=is_sat,
            enabled=True,
        )
