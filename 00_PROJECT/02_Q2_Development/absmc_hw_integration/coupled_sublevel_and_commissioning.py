"""Verified interval-enclosure solver over the 5D coupled sublevel set Omega_W(h),
explicit feasible witness extractor (W <= h) for A3 failures, conservative Circle
commissioning profile verification, empirical EKF scenario coverage, and offline
tracking smoke comparison.

Mathematical guarantee of the interval enclosure (zero between-grid error):
  - Covers [-theta_bar, +theta_bar] x [0, K_bar] with contiguous closed intervals
    [th_lo, th_hi] x [K_lo, K_hi].
  - On each cell, uses exact monotonicity of cos(eth), sin(eth), and
    W_{y,th,min}(eth) = (1 - cos(eth))/k2 - 0.5*mu^2*sin^2(eth) (which is strictly
    increasing in |eth| on [0, pi/2] whenever mu <= 1/(2*sqrt(k2)) < 1/sqrt(k2))
    to compute a provable upper bound on remaining Lyapunov budget rem_hi.
  - Any cell with rem_hi < 0 is provably disjoint from Omega_W(h); on every
    remaining cell, rigorous interval bounds enclose vc and |wc| for ALL points
    in the cell, including all between-grid points.

Read-only on originals; writes only `coupled_certificates_and_smoke.json`.
"""

from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from absmc_controller import (
    ABSMCController,
    ABSMCGains,
    CIRCLE_COMMISSIONING_GAINS,
    CommandLimits,
    MATLAB_GAINS_BY_PATH,
    clamp,
    wrap_angle,
)

HERE = Path(__file__).resolve().parent
INFO_ROOT = Path(os.environ.get("AMR_INFO_ROOT", str(HERE.parents[2] / "info")))


def evaluate_W(
    g: ABSMCGains,
    ex: float,
    ey: float,
    eth: float,
    Kh1: float,
    Kh2: float,
    Dv: float,
    Dw: float,
) -> float:
    """Exact Lyapunov function W(e, tilde_K) from ABSMC_Q2_Lyapunov.md (R6)."""
    return (
        0.5 * ex * ex
        + 0.5 * ey * ey
        + (1.0 - math.cos(eth)) / g.k2
        + g.mu * ey * math.sin(eth)
        + ((Dv - Kh1) ** 2) / (2.0 * g.gamma1)
        + ((Dw - Kh2) ** 2) / (2.0 * g.gamma2 * g.k2)
    )


def verified_interval_omega_w_enclosure(
    g: ABSMCGains,
    h: float,
    theta_bar: float,
    Dv: float,
    Dw: float,
    vd_range: Tuple[float, float],
    wd_abs_max: float,
    n_th_cells: int = 400,
    n_k_cells: int = 200,
) -> Dict[str, Any]:
    """Compute a mathematically verified interval enclosure [vc_lo_enc, vc_hi_enc]
    and upper bound wc_hi_enc over the ENTIRE 5D sublevel set Omega_W(h) (including
    all between-grid points), plus explicit feasible witness points (W <= h) for
    the sample extrema.
    """
    if g.mu > 1.0 / (2.0 * math.sqrt(g.k2)) + 1e-12:
        raise ValueError("Monotonicity of W_{y,th,min}(eth) requires mu <= 1/(2*sqrt(k2)).")

    vd_min, vd_max = vd_range
    th_edges = np.linspace(-theta_bar, theta_bar, n_th_cells + 1)
    th_lo = th_edges[:-1]
    th_hi = th_edges[1:]

    # Exact interval enclosure of cos(eth), sin(eth), and min |eth| on each [th_lo, th_hi]
    spans_zero = (th_lo <= 0.0) & (th_hi >= 0.0)
    c_lo = np.minimum(np.cos(th_lo), np.cos(th_hi))
    c_hi = np.where(spans_zero, 1.0, np.maximum(np.cos(th_lo), np.cos(th_hi)))
    s_lo = np.sin(th_lo)  # sin is strictly increasing on [-pi/2, pi/2]
    s_hi = np.sin(th_hi)
    th_abs_min = np.where(spans_zero, 0.0, np.minimum(np.abs(th_lo), np.abs(th_hi)))
    # Exact minimum of W_{y,th,min}(eth) on each cell (monotone in |eth|)
    w_yth_cell_min = (1.0 - np.cos(th_abs_min)) / g.k2 - 0.5 * (g.mu**2) * (np.sin(th_abs_min) ** 2)

    # --- 1. Verified interval enclosure for v_c ---
    k1_edges = np.linspace(0.0, g.K1_bar, n_k_cells + 1)
    k1_lo, k1_hi = k1_edges[:-1], k1_edges[1:]
    k1_spans_dv = (k1_lo <= Dv) & (k1_hi >= Dv)
    d1_min = np.where(k1_spans_dv, 0.0, np.minimum(np.abs(Dv - k1_lo), np.abs(Dv - k1_hi)))
    w_k1_cell_min = (d1_min**2) / (2.0 * g.gamma1)

    rem_x_hi = h - w_yth_cell_min[:, None] - w_k1_cell_min[None, :]
    feas_x = rem_x_hi >= 0.0
    ex_hi = np.sqrt(2.0 * np.maximum(rem_x_hi, 0.0))

    # Rigorous cell bounds for ALL (eth, ex, Kh1) in cell
    sat1_hi = np.minimum(1.0, ex_hi / g.phi1)
    vc_hi_cells = vd_max * c_hi[:, None] + g.k1 * ex_hi + k1_hi[None, :] * sat1_hi
    vc_lo_cells = vd_min * c_lo[:, None] - g.k1 * ex_hi - k1_hi[None, :] * sat1_hi

    vc_hi_enc = float(np.max(vc_hi_cells[feas_x])) if np.any(feas_x) else float("nan")
    vc_lo_enc = float(np.min(vc_lo_cells[feas_x])) if np.any(feas_x) else float("nan")

    # Construct an EXPLICIT FEASIBLE WITNESS point (strictly W <= h) near the max-vc cell
    witness_vc_max: Optional[Dict[str, float]] = None
    if np.any(feas_x):
        flat_idx = int(np.argmax(np.where(feas_x, vc_hi_cells, -1e9)))
        i_th, i_k1 = divmod(flat_idx, n_k_cells)
        # Pick feasible point at cell's maximizing corner (eth toward 0, Kh1 = k1_hi clamped to feasible)
        eth_w = float(th_abs_min[i_th])
        ey_w = -g.mu * math.sin(eth_w)
        # Evaluate Kh1 candidates inside [k1_lo[i_k1], k1_hi[i_k1]] that satisfy W <= h
        best_vc_w = -1e9
        for kh1_cand in np.linspace(k1_lo[i_k1], k1_hi[i_k1], 11):
            w_base = (
                0.5 * ey_w * ey_w
                + (1.0 - math.cos(eth_w)) / g.k2
                + g.mu * ey_w * math.sin(eth_w)
                + ((Dv - float(kh1_cand)) ** 2) / (2.0 * g.gamma1)
            )
            rem = h - w_base
            if rem >= 0.0:
                ex_w = math.sqrt(2.0 * rem) * (1.0 - 1e-12)
                kh2_w = clamp(Dw, 0.0, g.K2_bar)
                w_val = evaluate_W(g, ex_w, ey_w, eth_w, float(kh1_cand), kh2_w, Dv, Dw)
                if w_val <= h:
                    vc_w = vd_max * math.cos(eth_w) + g.k1 * ex_w + float(kh1_cand) * min(1.0, ex_w / g.phi1)
                    if vc_w > best_vc_w:
                        best_vc_w = vc_w
                        witness_vc_max = {
                            "ex": ex_w,
                            "ey": ey_w,
                            "eth": eth_w,
                            "Kh1": float(kh1_cand),
                            "Kh2": kh2_w,
                            "W": w_val,
                            "h": h,
                            "vc": vc_w,
                        }

    # --- 2. Verified interval enclosure for |w_c| ---
    k2_edges = np.linspace(0.0, g.K2_bar, n_k_cells + 1)
    k2_lo, k2_hi = k2_edges[:-1], k2_edges[1:]
    k2_spans_dw = (k2_lo <= Dw) & (k2_hi >= Dw)
    d2_min = np.where(k2_spans_dw, 0.0, np.minimum(np.abs(Dw - k2_lo), np.abs(Dw - k2_hi)))
    w_k2_cell_min = (d2_min**2) / (2.0 * g.gamma2 * g.k2)

    rem_y_hi = h - w_yth_cell_min[:, None] - w_k2_cell_min[None, :]
    feas_y = rem_y_hi >= 0.0
    rad_y = np.sqrt(2.0 * np.maximum(rem_y_hi, 0.0))

    # Completing square: 0.5*(ey + mu*sin(eth))^2 <= rem_y_hi -> ey in [-mu*s_hi - rad_y, -mu*s_lo + rad_y]
    ey_lo_c = -g.mu * s_hi[:, None] - rad_y
    ey_hi_c = -g.mu * s_lo[:, None] + rad_y

    # Interval enclosure of eta_th = sin(eth) + mu*k2*ey*cos(eth) on cell (cos >= 0 on [-pi/2, pi/2])
    eta_hi_c = s_hi[:, None] + g.mu * g.k2 * np.where(ey_hi_c >= 0.0, ey_hi_c * c_hi[:, None], ey_hi_c * c_lo[:, None])
    eta_lo_c = s_lo[:, None] + g.mu * g.k2 * np.where(ey_lo_c >= 0.0, ey_lo_c * c_lo[:, None], ey_lo_c * c_hi[:, None])
    sat2_hi_c = np.clip(eta_hi_c / g.phi2, -1.0, 1.0)
    sat2_lo_c = np.clip(eta_lo_c / g.phi2, -1.0, 1.0)

    # Interval enclosure of term = vd*(k2*ey + k3*sin(eth)) + Kh2*sat2
    lin_hi = g.k2 * ey_hi_c + g.k3 * s_hi[:, None]
    lin_lo = g.k2 * ey_lo_c + g.k3 * s_lo[:, None]
    vd_term_hi = np.maximum(vd_min * lin_hi, vd_max * lin_hi)
    vd_term_lo = np.minimum(vd_min * lin_lo, vd_max * lin_lo)
    k_sat_hi = np.where(sat2_hi_c >= 0.0, k2_hi[None, :] * sat2_hi_c, k2_lo[None, :] * sat2_hi_c)
    k_sat_lo = np.where(sat2_lo_c >= 0.0, k2_lo[None, :] * sat2_lo_c, k2_hi[None, :] * sat2_lo_c)

    wc_hi_cells = np.maximum(
        np.abs(wd_abs_max + vd_term_hi + k_sat_hi),
        np.abs(-wd_abs_max + vd_term_lo + k_sat_lo),
    )
    wc_hi_enc = float(np.max(wc_hi_cells[feas_y])) if np.any(feas_y) else float("nan")

    # Loose decoupled bounds for reference comparison
    ex_loose = math.sqrt(2.0 * h)
    ey_loose = 2.0 * math.sqrt(h)
    sin_loose = min(1.0, 2.0 * math.sqrt(g.k2 * h))
    eth_loose = math.asin(sin_loose)
    vc_lo_loose = vd_min * math.cos(eth_loose) - g.k1 * ex_loose - g.K1_bar
    vc_hi_loose = vd_max + g.k1 * ex_loose + g.K1_bar
    wc_hi_loose = wd_abs_max + vd_max * (g.k2 * ey_loose + g.k3 * sin_loose) + g.K2_bar

    return {
        "vc_lo_enclosure": vc_lo_enc,
        "vc_hi_enclosure": vc_hi_enc,
        "wc_hi_enclosure": wc_hi_enc,
        "vc_lo_loose": vc_lo_loose,
        "vc_hi_loose": vc_hi_loose,
        "wc_hi_loose": wc_hi_loose,
        "witness_vc_max": witness_vc_max,
        "grid_cells": {"n_th_cells": n_th_cells, "n_k_cells": n_k_cells},
    }


def search_verified_certificate(
    name: str,
    g: ABSMCGains,
    vd_range: Tuple[float, float],
    wd_abs_max: float,
    Dv: float,
    Dw: float,
    theta_bar_deg: float = 45.0,
) -> Dict[str, Any]:
    """Search for a rigorously verified h in (Delta/alpha, h_max) using interval enclosure."""
    th_bar = math.radians(theta_bar_deg)
    c_th = math.cos(th_bar)
    h_max = (math.sin(th_bar) ** 2) / (4.0 * g.k2)
    v_min, _ = vd_range

    alpha = min(
        g.k1,
        (2.0 / 3.0) * g.mu * v_min * g.k2 * c_th,
        (2.0 / 5.0) * v_min * g.k3,
        g.gamma1 * g.rho1,
        g.gamma2 * g.rho2,
    )
    Delta = (
        (Dv * g.phi1) / 4.0
        + (Dw * g.phi2) / (4.0 * g.k2)
        + 0.5 * g.rho1 * (Dv**2)
        + (g.rho2 / (2.0 * g.k2)) * (Dw**2)
    )
    ratio = Delta / alpha
    a2_ok = (Dv <= g.K1_bar) and (Dw <= g.K2_bar)

    if ratio >= h_max:
        return {
            "name": name,
            "Dv": Dv,
            "Dw": Dw,
            "h_max": h_max,
            "Delta_over_alpha": ratio,
            "alpha": alpha,
            "Delta": Delta,
            "a2_ok": a2_ok,
            "verified_pass": False,
            "reason": "R9_infeasible_Delta_over_alpha_ge_h_max",
        }

    h_grid = np.linspace(ratio * 1.02, h_max * 0.995, 30)
    best_pass = None
    closest_fail = None
    best_margin = -1e9
    for h_cand in h_grid:
        enc = verified_interval_omega_w_enclosure(g, float(h_cand), th_bar, Dv, Dw, vd_range, wd_abs_max)
        w_bar = enc["wc_hi_enclosure"] + Dw
        r5_lhs = g.mu * (1.0 + g.k3**2 / (2.0 * g.k2)) + (g.mu**2 * w_bar**2) / (2.0 * g.k1 * v_min)
        r5_rhs = g.k3 / (2.0 * g.k2)
        r5_ok = (g.mu <= 1.0 / (2.0 * math.sqrt(g.k2))) and (r5_lhs <= r5_rhs)
        a3v_ok = (enc["vc_lo_enclosure"] > 0.0) and (enc["vc_hi_enclosure"] < 0.18)
        a3w_ok = enc["wc_hi_enclosure"] < 0.85
        margin = min(enc["vc_lo_enclosure"], 0.18 - enc["vc_hi_enclosure"], 0.85 - enc["wc_hi_enclosure"])
        rec = {
            "h": float(h_cand),
            "enclosure": enc,
            "w_bar": float(w_bar),
            "r5_lhs": float(r5_lhs),
            "r5_rhs": float(r5_rhs),
            "r5_ok": bool(r5_ok),
            "a3v_ok": bool(a3v_ok),
            "a3w_ok": bool(a3w_ok),
            "a3_margin": float(margin),
            "safety_ratio_h_over_res": float(h_cand / ratio),
        }
        if margin > best_margin:
            best_margin = margin
            closest_fail = rec
        if a2_ok and r5_ok and a3v_ok and a3w_ok:
            best_pass = rec

    return {
        "name": name,
        "Dv": Dv,
        "Dw": Dw,
        "h_max": h_max,
        "Delta_over_alpha": ratio,
        "alpha": alpha,
        "Delta": Delta,
        "a2_ok": a2_ok,
        "verified_pass": best_pass is not None,
        "best_verified": best_pass,
        "closest_fail_with_witness": closest_fail if best_pass is None else None,
    }


def compute_empirical_ekf_coverage(
    csv_rel: str, Dv: float, Dw: float
) -> Dict[str, Any]:
    """Compute exact steady (>= t_m0 + 5s) empirical EKF-residual coverage and peaks
    for a conditional (Dv, Dw) scenario on a real legacy CSV (NOT an all-time guarantee)."""
    p = INFO_ROOT / csv_rel
    rows = list(csv.DictReader(open(p, encoding="utf-8", errors="replace")))
    t = np.array([float(r["t"]) for r in rows])
    cv = np.array([float(r["cmd_v"]) for r in rows])
    cw = np.array([float(r["cmd_w"]) for r in rows])
    ov = np.array([float(r["odom_v"]) for r in rows])
    ow = np.array([float(r["odom_w"]) for r in rows])
    mv = np.abs(cv) > 0.005
    t_m0 = float(t[mv][0])
    st = mv & (t >= t_m0 + 5.0)
    ev = np.abs(cv[st] - ov[st])
    ew = np.abs(cw[st] - ow[st])
    return {
        "file": csv_rel,
        "steady_n": int(np.sum(st)),
        "scenario_Dv": Dv,
        "scenario_Dw": Dw,
        "pct_v_within_Dv": float(100.0 * np.mean(ev <= Dv)),
        "pct_w_within_Dw": float(100.0 * np.mean(ew <= Dw)),
        "pct_joint_within": float(100.0 * np.mean((ev <= Dv) & (ew <= Dw))),
        "observed_steady_peak_ev": float(np.max(ev)),
        "observed_steady_peak_ew": float(np.max(ew)),
        "observed_moving_peak_ev": float(np.max(np.abs(cv[mv] - ov[mv]))),
        "observed_moving_peak_ew": float(np.max(np.abs(cw[mv] - ow[mv]))),
    }


def run_offline_smoke_comparison() -> Dict[str, Any]:
    """Deterministic offline closed-loop tracking smoke comparison (N and E1.5):
    `circle` (published MATLAB gains) vs `circle_commissioning` (conservative verified).
    """
    m0 = 1.55
    J0 = m0 * (0.22**2 + 0.17**2) / 12.0
    kv0, kw0, gv, gw = 3.38, 1.56, 0.98, 0.96
    mu_roll, g_acc = 0.01, 9.81
    dt = 0.005
    T_end = 59.18
    N_steps = round(T_end / dt)

    loads = {"N": {"dm": 0.0, "dx": 0.0}, "E1.5": {"dm": 1.5, "dx": 0.05}}
    profiles = {
        "MATLAB_Circle_Published": MATLAB_GAINS_BY_PATH["circle"],
        "Circle_Commissioning": CIRCLE_COMMISSIONING_GAINS,
    }

    def rhs(s: np.ndarray, u: Tuple[float, float], t: float, m: float, JO: float, a: float, dm: float) -> np.ndarray:
        th, v, w = s[2], s[3], s[4]
        vc, wc = u
        Fr = mu_roll * dm * g_acc * math.tanh(v / 0.01)
        F_s = m0 * kv0 * (gv * vc - v) - Fr
        tau_s = J0 * kw0 * (gw * wc - w)
        dv = (F_s + m * a * w * w) / m + (0.004 + 0.010 * math.sin(2.0 * math.pi * 0.20 * t))
        dw = (tau_s - m * a * v * w) / JO + (0.012 + 0.025 * math.sin(2.0 * math.pi * 0.17 * t))
        return np.array([v * math.cos(th), v * math.sin(th), w, dv, dw])

    out: Dict[str, Any] = {}
    for lname, lp in loads.items():
        dm, dx = lp["dm"], lp["dx"]
        m = m0 + dm
        a = (dm * dx) / m
        Jp = dm * (0.16**2 + 0.12**2) / 12.0
        JO = J0 + Jp + dm * (dx**2)
        out[lname] = {}
        for pname, gains in profiles.items():
            ctrl = ABSMCController(gains=gains, limits=CommandLimits(), dt_ctrl=0.04)
            th0 = -math.radians(3.0)
            c0, s0 = math.cos(th0), math.sin(th0)
            x0 = -(c0 * 0.03 - s0 * (-0.02))
            y0 = -(s0 * 0.03 + c0 * (-0.02))
            s = np.array([x0, y0, th0, 0.0, 0.0], dtype=float)
            u_cmd = (0.0, 0.0)
            u_act = (0.0, 0.0)

            ep_list, eth_list, sat_list, ev_list, ew_list, kh1_list, kh2_list = [], [], [], [], [], [], []
            for k in range(N_steps + 1):
                t = k * dt
                v_d = 0.108 * min(t / 2.0, 1.0)
                w_d = v_d
                psi = 0.5 * (0.108 / 2.0) * t * t if t <= 2.0 else 0.5 * 0.108 * 2.0 + 0.108 * (t - 2.0)
                ref_pt = (math.sin(psi), 1.0 - math.cos(psi), wrap_angle(psi), v_d, w_d)
                if k % 8 == 0:
                    res = ctrl.step((s[0], s[1], s[2]), ref_pt, 0.04)
                    u_cmd = (res.v_cmd, res.w_cmd)
                    if t >= 5.0:
                        ep_list.append(math.hypot(ref_pt[0] - s[0], ref_pt[1] - s[1]))
                        eth_list.append(abs(wrap_angle(ref_pt[2] - s[2])))
                        sat_list.append(1.0 if res.is_sat else 0.0)
                        ev_list.append(abs(u_cmd[0] - s[3]))
                        ew_list.append(abs(u_cmd[1] - s[4]))
                        kh1_list.append(res.Kh1_next)
                        kh2_list.append(res.Kh2_next)
                if k % 10 == 0:
                    u_act = u_cmd
                if k < N_steps:
                    k1 = rhs(s, u_act, t, m, JO, a, dm)
                    k2 = rhs(s + 0.5 * dt * k1, u_act, t + 0.5 * dt, m, JO, a, dm)
                    k3 = rhs(s + 0.5 * dt * k2, u_act, t + 0.5 * dt, m, JO, a, dm)
                    k4 = rhs(s + dt * k3, u_act, t + dt, m, JO, a, dm)
                    s = s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
                    s[2] = wrap_angle(s[2])

            out[lname][pname] = {
                "steady_rmse_pos_cm": float(100.0 * math.sqrt(np.mean(np.square(ep_list)))),
                "steady_max_pos_cm": float(100.0 * np.max(ep_list)),
                "steady_rmse_eth_deg": float(math.degrees(math.sqrt(np.mean(np.square(eth_list))))),
                "steady_sat_pct": float(100.0 * np.mean(sat_list)),
                "steady_max_ev_phys_mps": float(np.max(ev_list)),
                "steady_max_ew_phys_rads": float(np.max(ew_list)),
                "Kh1_final": float(kh1_list[-1]),
                "Kh2_final": float(kh2_list[-1]),
            }
    return out


def main() -> None:
    n_bsmc_csv = "load/set01/nominal/20261010_091705_circle_BSMC_set01_nominal_bsmc_r01.csv"
    e15_bsmc_csv = "load/set01/m1p5_offset_5cm/20261010_114825_circle_BSMC_set01_m1p5_offset_5cm_bsmc_r01.csv"

    certs = [
        search_verified_certificate("MATLAB_Circle_Scenario_0p01_0p02", MATLAB_GAINS_BY_PATH["circle"], (0.108, 0.108), 0.108, 0.01, 0.02),
        search_verified_certificate("MATLAB_Square_Scenario_0p01_0p02", MATLAB_GAINS_BY_PATH["square"], (0.04, 0.10), 0.0, 0.01, 0.02),
        search_verified_certificate("MATLAB_Eight_Scenario_0p01_0p02", MATLAB_GAINS_BY_PATH["eight"], (0.10, 0.10), 0.30, 0.01, 0.02),
        search_verified_certificate("Circle_Commissioning_Scenario_0p01_0p02", CIRCLE_COMMISSIONING_GAINS, (0.108, 0.108), 0.108, 0.01, 0.02),
        search_verified_certificate("Circle_Commissioning_Scenario_N_P95_0p008_0p033", CIRCLE_COMMISSIONING_GAINS, (0.108, 0.108), 0.108, 0.008, 0.033),
        search_verified_certificate("Circle_Commissioning_Scenario_N_Peak_0p014_0p054", CIRCLE_COMMISSIONING_GAINS, (0.108, 0.108), 0.108, 0.014, 0.054),
        search_verified_certificate("Circle_Commissioning_Scenario_E1p5_P95_0p011_0p067", CIRCLE_COMMISSIONING_GAINS, (0.108, 0.108), 0.108, 0.011, 0.067),
        search_verified_certificate("Circle_Commissioning_Scenario_E1p5_Peak_0p031_0p201", CIRCLE_COMMISSIONING_GAINS, (0.108, 0.108), 0.108, 0.031, 0.201),
    ]

    coverages = {
        "N_scenario_0p008_0p033": compute_empirical_ekf_coverage(n_bsmc_csv, 0.008, 0.033),
        "N_scenario_0p014_0p054": compute_empirical_ekf_coverage(n_bsmc_csv, 0.014, 0.054),
        "E1p5_scenario_0p011_0p067": compute_empirical_ekf_coverage(e15_bsmc_csv, 0.011, 0.067),
        "E1p5_scenario_0p031_0p201": compute_empirical_ekf_coverage(e15_bsmc_csv, 0.031, 0.201),
    }

    smoke = run_offline_smoke_comparison()
    payload = {
        "verified_interval_certificates": certs,
        "empirical_ekf_scenario_coverage": coverages,
        "offline_smoke_comparison": smoke,
    }
    out_path = HERE / "coupled_certificates_and_smoke.json"
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}\n")

    print("=== VERIFIED INTERVAL-ENCLOSURE CERTIFICATES (ZERO BETWEEN-GRID ERROR) ===")
    for c in certs:
        if c["verified_pass"]:
            bv = c["best_verified"]
            en = bv["enclosure"]
            print(
                f"  PASS | {c['name']:48s} | h={bv['h']:.5f} ({bv['safety_ratio_h_over_res']:.2f}x) | "
                f"ENC vc=[{en['vc_lo_enclosure']:+.4f},{en['vc_hi_enclosure']:+.4f}] wc_hi={en['wc_hi_enclosure']:.4f}"
            )
        else:
            cf = c.get("closest_fail_with_witness")
            if cf:
                en = cf["enclosure"]
                w = en["witness_vc_max"]
                w_str = f"WITNESS W={w['W']:.6f}<=h={w['h']:.6f} -> vc={w['vc']:.5f} (ex={w['ex']:.4f},Kh1={w['Kh1']:.4f})" if w else "no-witness"
                print(
                    f"  FAIL | {c['name']:48s} | h={cf['h']:.5f} (D/a={c['Delta_over_alpha']:.5f}) | "
                    f"a2={c['a2_ok']} a3v={cf['a3v_ok']} | {w_str}"
                )
            else:
                print(
                    f"  FAIL | {c['name']:48s} | {c['reason']} | D/a={c['Delta_over_alpha']:.5f} vs h_max={c['h_max']:.5f}"
                )

    print("\n=== EMPIRICAL EKF RESIDUAL SCENARIO COVERAGE (CONDITIONAL, NOT ALL-TIME BOUND) ===")
    for k, v in coverages.items():
        print(
            f"  {k:28s}: n={v['steady_n']} | joint_cov={v['pct_joint_within']:.2f}% "
            f"(v:{v['pct_v_within_Dv']:.2f}%, w:{v['pct_w_within_Dw']:.2f}%) | "
            f"steady_peaks=({v['observed_steady_peak_ev']:.4f},{v['observed_steady_peak_ew']:.4f}) | "
            f"moving_peaks=({v['observed_moving_peak_ev']:.4f},{v['observed_moving_peak_ew']:.4f})"
        )


if __name__ == "__main__":
    main()
