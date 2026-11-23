"""Reproducible CSV timestamp/steady-window reconciliation & numerical certificate
checker for ABSMC-Repaired (R0-R14) + sampled/ZOH servo mismatch recursion.

Read-only on `D:/AA1-phanmeM/orca/test1/info`. Writes only its own JSON report
inside `absmc_hw_integration/reconciliation_and_certificates.json`.
"""

from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List
import numpy as np

from absmc_controller import (
    ABSMCGains,
    MATLAB_GAINS_BY_PATH,
    THEOREM1_SECTION5_GAINS,
)

HERE = Path(__file__).resolve().parent
INFO_ROOT = Path(os.environ.get("AMR_INFO_ROOT", str(HERE.parents[2] / "info")))


def _stats(arr: np.ndarray) -> Dict[str, float]:
    a = np.abs(arr)
    return {
        "n": int(a.size),
        "mae": float(np.mean(a)),
        "rmse": float(np.sqrt(np.mean(a * a))),
        "p95": float(np.percentile(a, 95)),
        "p99": float(np.percentile(a, 99)),
        "max": float(np.max(a)),
        "pct_gt_0p01": float(100.0 * np.mean(a > 0.01)),
        "pct_gt_0p02": float(100.0 * np.mean(a > 0.02)),
        "pct_gt_0p05": float(100.0 * np.mean(a > 0.05)),
        "pct_gt_0p10": float(100.0 * np.mean(a > 0.10)),
        "pct_gt_0p12": float(100.0 * np.mean(a > 0.12)),
    }


def reconcile_csvs() -> Dict[str, Any]:
    """Reconcile timestamp alignment & steady windows on N and E1.5 legacy CSVs."""
    targets = [
        ("load/set01/nominal", INFO_ROOT / "load/set01/nominal"),
        ("load/set01/m1p5_offset_5cm", INFO_ROOT / "load/set01/m1p5_offset_5cm"),
        ("bsmc_load_set01/m1p5_offset_5cm", INFO_ROOT / "bsmc_load_set01/m1p5_offset_5cm"),
    ]
    out: Dict[str, Any] = {}
    for label, folder in targets:
        for p in sorted(folder.glob("2026*.csv")):
            rows = list(csv.DictReader(open(p, encoding="utf-8", errors="replace")))
            t = np.array([float(r["t"]) for r in rows])
            rt = np.array([float(r["ros_time"]) for r in rows])
            os_s = np.array([float(r["odom_stamp"]) for r in rows])
            cs_s = np.array([float(r["cmd_stamp"]) for r in rows])
            cv = np.array([float(r["cmd_v"]) for r in rows])
            cw = np.array([float(r["cmd_w"]) for r in rows])
            ov = np.array([float(r["odom_v"]) for r in rows])
            ow = np.array([float(r["odom_w"]) for r in rows])

            ctrl = rows[0].get("controller", "?")
            mv = np.abs(cv) > 0.005
            t_m0 = float(t[mv][0])

            # Timestamp offsets on moving samples (finite stamps only)
            fin_st = mv & np.isfinite(os_s) & np.isfinite(cs_s) & np.isfinite(rt)
            dt_cmd_minus_odom_ms = (cs_s[fin_st] - os_s[fin_st]) * 1000.0
            dt_ros_minus_cmd_ms = (rt[fin_st] - cs_s[fin_st]) * 1000.0
            dt_ros_minus_odom_ms = (rt[fin_st] - os_s[fin_st]) * 1000.0

            # Interpolate odom(t) to exact cmd_stamp (timestamp-reconciled zero-lag)
            valid_os = np.isfinite(os_s) & np.isfinite(ov) & np.isfinite(ow)
            uniq_os, uniq_idx = np.unique(os_s[valid_os], return_index=True)
            ov_valid = ov[valid_os][uniq_idx]
            ow_valid = ow[valid_os][uniq_idx]
            ov_at_cmd = np.interp(cs_s, uniq_os, ov_valid)
            ow_at_cmd = np.interp(cs_s, uniq_os, ow_valid)

            # Steady window definitions
            windows = {
                "steady_tm0_plus_5s": mv & (t >= t_m0 + 5.0),
                "steady_tm0_plus_10s": mv & (t >= t_m0 + 10.0),
                "steady_abs_10s_to_170s": mv & (t >= 10.0) & (t <= 170.0),
                "steady_tm0_plus_15s": mv & (t >= t_m0 + 15.0),
            }
            win_results: Dict[str, Any] = {}
            for wname, mask in windows.items():
                win_results[wname] = {
                    "row_aligned_ev": _stats(cv[mask] - ov[mask]),
                    "row_aligned_ew": _stats(cw[mask] - ow[mask]),
                    "stamp_interp_ev": _stats(cv[mask] - ov_at_cmd[mask]),
                    "stamp_interp_ew": _stats(cw[mask] - ow_at_cmd[mask]),
                }

            # Best integer shift lag (40 ms/step) on steady_tm0_plus_5s (cmd[k] vs odom[k+lag])
            s5 = windows["steady_tm0_plus_5s"]
            cv5, cw5, ov5, ow5 = cv[s5], cw[s5], ov[s5], ow[s5]
            best_v = {"lag_steps": 0, "lag_ms": 0, "mae": 999.0, "p95": 999.0, "max": 999.0}
            best_w = {"lag_steps": 0, "lag_ms": 0, "mae": 999.0, "p95": 999.0, "max": 999.0}
            for lag in range(-4, 16):
                if lag > 0:
                    ev_l = np.abs(cv5[:-lag] - ov5[lag:])
                    ew_l = np.abs(cw5[:-lag] - ow5[lag:])
                elif lag < 0:
                    ll = -lag
                    ev_l = np.abs(cv5[ll:] - ov5[:-ll])
                    ew_l = np.abs(cw5[ll:] - ow5[:-ll])
                else:
                    ev_l = np.abs(cv5 - ov5)
                    ew_l = np.abs(cw5 - ow5)
                if float(np.mean(ev_l)) < best_v["mae"]:
                    best_v = {
                        "lag_steps": lag,
                        "lag_ms": lag * 40,
                        "mae": float(np.mean(ev_l)),
                        "p95": float(np.percentile(ev_l, 95)),
                        "max": float(np.max(ev_l)),
                    }
                if float(np.mean(ew_l)) < best_w["mae"]:
                    best_w = {
                        "lag_steps": lag,
                        "lag_ms": lag * 40,
                        "mae": float(np.mean(ew_l)),
                        "p95": float(np.percentile(ew_l, 95)),
                        "max": float(np.max(ew_l)),
                    }

            key = f"{label}/{ctrl}"
            out[key] = {
                "file": str(p.relative_to(INFO_ROOT)),
                "rows": len(rows),
                "dt_median_s": float(np.median(np.diff(t))),
                "t_m0_s": t_m0,
                "stamp_offsets_ms": {
                    "cmd_minus_odom_median": float(np.median(dt_cmd_minus_odom_ms)),
                    "cmd_minus_odom_p05": float(np.percentile(dt_cmd_minus_odom_ms, 5)),
                    "cmd_minus_odom_p95": float(np.percentile(dt_cmd_minus_odom_ms, 95)),
                    "ros_minus_cmd_median": float(np.median(dt_ros_minus_cmd_ms)),
                    "ros_minus_odom_median": float(np.median(dt_ros_minus_odom_ms)),
                },
                "windows": win_results,
                "best_shift_s5": {"v": best_v, "w": best_w},
            }
    return out


def compute_zoh_servo_recursion_bounds() -> Dict[str, Any]:
    """Compute exact sampled/ZOH servo mismatch recursion bounds for N and E1.5.

    Plant from `config_sim.m` & `step_plant_rk4.m`:
      m0 = 1.55 kg, J0 = 0.0099845833 kg*m^2, kv0 = 3.38 s^-1 (Tv=0.296s unloaded),
      kw0 = 1.56 s^-1 (Tw=0.642s unloaded), gv = 0.98, gw = 0.96, mu_roll = 0.01, g = 9.81.
      Actuator ZOH period h_a = 0.050 s (20 Hz).
      For b = 0:
        dot(v) = -k_ve * v + k_ve * g_v * v_c + d_v_eff(t)
        dot(w) = -k_we * w + k_we * g_w * w_c + d_w_eff(t)
      where k_ve = (m0/m)*kv0, k_we = (J0/JO)*kw0,
            d_v_eff = a*w^2 - (mu_roll*dm*g/m)*tanh(v/0.01) + da_v,
            d_w_eff = -(m*a/JO)*v*w + da_w.
      Exact ZOH mismatch tilde_v(t_j^+) = v_{c,j} - v(t_j) recursion:
        tilde_v_{j+1} = alpha_v * tilde_v_j + (1 - alpha_v)*(1 - g_v)*v_{c,j}
                        + Delta_vc_{j+1} - (1 - alpha_v)/k_ve * bar_d_v_j
      with alpha_v = exp(-k_ve * h_a), and similarly for w.
    """
    m0 = 1.55
    L0, W0 = 0.22, 0.17
    Lp, Wp = 0.16, 0.12
    J0 = m0 * (L0**2 + W0**2) / 12.0
    kv0, kw0 = 3.38, 1.56
    gv, gw = 0.98, 0.96
    mu_roll, g_acc = 0.01, 9.81
    h_a = 0.050

    # Prescribed acceleration disturbance peaks from config_sim.m
    da_v_max = 0.004 + 0.010  # 0.014 m/s^2
    da_w_max = 0.012 + 0.025  # 0.037 rad/s^2

    # Operating regime bounds (steady circle nominal vs worst-case cap)
    regimes = {
        "circle_nominal_steady": {"v_max": 0.108, "w_max": 0.108, "dv_rate": 0.02, "dw_rate": 0.10},
        "operating_cap_full": {"v_max": 0.18, "w_max": 0.85, "dv_rate": 0.10, "dw_rate": 0.50},
    }

    loads = {
        "N": {"dm": 0.0, "dx": 0.0},
        "C1.5": {"dm": 1.5, "dx": 0.0},
        "E1.5": {"dm": 1.5, "dx": 0.05},
    }

    results: Dict[str, Any] = {}
    for lname, lp in loads.items():
        dm, dx = lp["dm"], lp["dx"]
        m = m0 + dm
        a = (dm * dx) / m
        Jp = dm * (Lp**2 + Wp**2) / 12.0
        JO = J0 + Jp + dm * (dx**2)
        k_ve = (m0 / m) * kv0
        k_we = (J0 / JO) * kw0
        alpha_v = math.exp(-k_ve * h_a)
        alpha_w = math.exp(-k_we * h_a)

        load_out: Dict[str, Any] = {
            "m_kg": m,
            "JO_kg_m2": JO,
            "a_m": a,
            "k_ve_s_inv": k_ve,
            "T_ve_s": 1.0 / k_ve,
            "k_we_s_inv": k_we,
            "T_we_s": 1.0 / k_we,
            "alpha_v": alpha_v,
            "alpha_w": alpha_w,
            "regimes": {},
        }
        for rname, reg in regimes.items():
            vmax, wmax = reg["v_max"], reg["w_max"]
            # Command jump per ZOH step under rate bound
            Jv = reg["dv_rate"] * h_a
            Jw = reg["dw_rate"] * h_a
            # Disturbance upper bounds
            fr_acc = (mu_roll * dm * g_acc) / m
            dv_dist_max = a * (wmax**2) + fr_acc + da_v_max
            dw_dist_max = (m * a / JO) * vmax * wmax + da_w_max

            # Ultimate (asymptotic) discrete-time ZOH bound:
            # limsup |tilde_v_j| <= (1 - g_v)*vmax + dv_dist_max/k_ve + Jv / (1 - alpha_v)
            dv_static = (1.0 - gv) * vmax
            dv_dist_term = dv_dist_max / k_ve
            dv_jump_term = Jv / (1.0 - alpha_v)
            D_v_zoh_ult = dv_static + dv_dist_term + dv_jump_term

            dw_static = (1.0 - gw) * wmax
            dw_dist_term = dw_dist_max / k_we
            dw_jump_term = Jw / (1.0 - alpha_w)
            D_w_zoh_ult = dw_static + dw_dist_term + dw_jump_term

            load_out["regimes"][rname] = {
                "dv_dist_max_mps2": dv_dist_max,
                "dw_dist_max_rads2": dw_dist_max,
                "D_v_static": dv_static,
                "D_v_dist_term": dv_dist_term,
                "D_v_jump_term": dv_jump_term,
                "D_v_zoh_ultimate_mps": D_v_zoh_ult,
                "D_w_static": dw_static,
                "D_w_dist_term": dw_dist_term,
                "D_w_jump_term": dw_jump_term,
                "D_w_zoh_ultimate_rads": D_w_zoh_ult,
            }
        results[lname] = load_out
    return results


def evaluate_theorem1_certificate(
    name: str,
    g: ABSMCGains,
    v_min: float,
    v_max: float,
    w_max_d: float,
    Dv: float,
    Dw: float,
    theta_bar_deg: float = 45.0,
    h_frac: float = 0.977,
) -> Dict[str, Any]:
    """Evaluate every inequality of Theorem 1 (R4a, R4b, R5, R7, R8, R9, A2, A3)."""
    th_bar = math.radians(theta_bar_deg)
    c_th = math.cos(th_bar)
    h_max = (math.sin(th_bar) ** 2) / (4.0 * g.k2)
    h = h_frac * h_max

    ex_max = math.sqrt(2.0 * h)
    ey_max = 2.0 * math.sqrt(h)
    sin_eth_max = min(1.0, 2.0 * math.sqrt(g.k2 * h))
    eth_max = math.asin(sin_eth_max)

    # Command bounds on Omega_W (A3 check vs [0, 0.18] and [-0.85, 0.85])
    vc_min = v_min * math.cos(eth_max) - g.k1 * ex_max - g.K1_bar
    vc_max = v_max + g.k1 * ex_max + g.K1_bar
    wc_max = w_max_d + v_max * (g.k2 * ey_max + g.k3 * sin_eth_max) + g.K2_bar
    w_bar = wc_max + Dw

    # (R5) checks
    mu_lim1 = 1.0 / (2.0 * math.sqrt(g.k2))
    r5_lhs = g.mu * (1.0 + (g.k3**2) / (2.0 * g.k2)) + (g.mu**2 * w_bar**2) / (2.0 * g.k1 * v_min)
    r5_rhs = g.k3 / (2.0 * g.k2)

    # (R7), (R8), (R9)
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

    a2_cap_ok = (Dv <= g.K1_bar) and (Dw <= g.K2_bar)
    a3_v_ok = (vc_min > 0.0) and (vc_max < 0.18)
    a3_w_ok = wc_max < 0.85
    r5_ok = (g.mu <= mu_lim1) and (r5_lhs <= r5_rhs)
    r9_ok = ratio < h

    return {
        "name": name,
        "inputs": {
            "v_min": v_min,
            "v_max": v_max,
            "w_max_d": w_max_d,
            "Dv": Dv,
            "Dw": Dw,
            "theta_bar_deg": theta_bar_deg,
        },
        "h_max": h_max,
        "h": h,
        "ex_max_m": ex_max,
        "ey_max_m": ey_max,
        "eth_max_deg": math.degrees(eth_max),
        "vc_range_mps": [vc_min, vc_max],
        "wc_max_rads": wc_max,
        "w_bar_rads": w_bar,
        "mu": g.mu,
        "mu_lim1": mu_lim1,
        "r5_lhs": r5_lhs,
        "r5_rhs": r5_rhs,
        "alpha": alpha,
        "Delta": Delta,
        "Delta_over_alpha": ratio,
        "checks": {
            "A2_D_le_Kbar": a2_cap_ok,
            "A3_v_in_0_0p18": a3_v_ok,
            "A3_w_lt_0p85": a3_w_ok,
            "R5_mu_valid": r5_ok,
            "R9_invariant": r9_ok,
            "ALL_PASS": a2_cap_ok and a3_v_ok and a3_w_ok and r5_ok and r9_ok,
        },
    }


def main() -> None:
    csv_rec = reconcile_csvs()
    zoh_bounds = compute_zoh_servo_recursion_bounds()

    certs: List[Dict[str, Any]] = [
        # 1. Approved Theorem 1 Section 5 illustrative baseline (should PASS)
        evaluate_theorem1_certificate(
            "Theorem1_Sec5_Illustrative",
            THEOREM1_SECTION5_GAINS,
            v_min=0.108, v_max=0.108, w_max_d=0.108, Dv=0.01, Dw=0.02, h_frac=0.950 / 0.97243,
        ),
        # 2. Actual MATLAB Circle gains with illustrative (Dv=0.01, Dw=0.02)
        evaluate_theorem1_certificate(
            "MATLAB_Circle_Illustrative_Dv0p01_Dw0p02",
            MATLAB_GAINS_BY_PATH["circle"],
            v_min=0.108, v_max=0.108, w_max_d=0.108, Dv=0.01, Dw=0.02, h_frac=0.50,
        ),
        # 3. Actual MATLAB Circle gains with ZOH E1.5 circle_nominal_steady bounds
        evaluate_theorem1_certificate(
            "MATLAB_Circle_ZOH_E1p5_Steady",
            MATLAB_GAINS_BY_PATH["circle"],
            v_min=0.108, v_max=0.108, w_max_d=0.108,
            Dv=zoh_bounds["E1.5"]["regimes"]["circle_nominal_steady"]["D_v_zoh_ultimate_mps"],
            Dw=zoh_bounds["E1.5"]["regimes"]["circle_nominal_steady"]["D_w_zoh_ultimate_rads"],
            h_frac=0.50,
        ),
        # 4. Actual MATLAB Circle gains with REAL E1.5 BSMC steady P95 (0.0107, 0.0666)
        evaluate_theorem1_certificate(
            "MATLAB_Circle_Real_E1p5_Steady_P95",
            MATLAB_GAINS_BY_PATH["circle"],
            v_min=0.108, v_max=0.108, w_max_d=0.108, Dv=0.0107, Dw=0.0666, h_frac=0.50,
        ),
        # 5. Actual MATLAB Circle gains with REAL E1.5 BSMC steady MAX (0.0307, 0.2012)
        evaluate_theorem1_certificate(
            "MATLAB_Circle_Real_E1p5_Steady_MAX",
            MATLAB_GAINS_BY_PATH["circle"],
            v_min=0.108, v_max=0.108, w_max_d=0.108, Dv=0.0307, Dw=0.2012, h_frac=0.50,
        ),
        # 6. Actual MATLAB Square gains (v_min=0.04 corner, v_max=0.10 straight, w_max_d=0)
        evaluate_theorem1_certificate(
            "MATLAB_Square_Illustrative_Dv0p01_Dw0p02",
            MATLAB_GAINS_BY_PATH["square"],
            v_min=0.04, v_max=0.10, w_max_d=0.0, Dv=0.01, Dw=0.02, h_frac=0.50,
        ),
        # 7. Actual MATLAB Eight gains (v_min=0.10, v_max=0.10, max curvature w_max_d ~ 0.30)
        evaluate_theorem1_certificate(
            "MATLAB_Eight_Illustrative_Dv0p01_Dw0p02",
            MATLAB_GAINS_BY_PATH["eight"],
            v_min=0.10, v_max=0.10, w_max_d=0.30, Dv=0.01, Dw=0.02, h_frac=0.50,
        ),
    ]

    report = {
        "csv_reconciliation": csv_rec,
        "zoh_servo_recursion": zoh_bounds,
        "theorem1_certificates": certs,
    }
    out_path = HERE / "reconciliation_and_certificates.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")

    print("\n=== SUMMARY: THEOREM 1 CERTIFICATES ===")
    for c in certs:
        chk = c["checks"]
        print(
            f"  {c['name']:42s}: ALL={str(chk['ALL_PASS']):5s} | "
            f"A2={chk['A2_D_le_Kbar']} A3v={chk['A3_v_in_0_0p18']} A3w={chk['A3_w_lt_0p85']} "
            f"R5={chk['R5_mu_valid']} R9={chk['R9_invariant']} | "
            f"vc=[{c['vc_range_mps'][0]:+.4f},{c['vc_range_mps'][1]:+.4f}] wc_max={c['wc_max_rads']:.4f} "
            f"D/a={c['Delta_over_alpha']:.5f} vs h={c['h']:.5f}"
        )


if __name__ == "__main__":
    main()
