#!/usr/bin/env python3
"""Offline V5 gain screening for ABSMC Circle (screening model, NOT a hardware predictor).

Purpose: rank ABSMC gain candidates against V4 and `circle_commissioning` before any
hardware time is spent, and report the Theorem-1 domain certificate for each one.

WHAT THIS MODEL IS
  Reduced 2-DOF unicycle + first-order servo, integrated at 100 Hz, controller at 25 Hz,
  measurement at 20 Hz with ZOH lag and Gaussian noise.
  Load enters through:
    m      = m0 + dm
    J_O    = J0 + dJz(dm, d)
    k_v_eff = (m0/m) * k_v0        servo bandwidth drops with payload mass
    k_w_eff = (J0/J_O) * k_w0      servo bandwidth drops with payload inertia
    g_v, g_w < 1                   steady-state droop
  A first-order eccentric-coupling proxy adds a yaw term proportional to (m/m0)*d*v*w
  and a longitudinal drag proportional to d*w^2. It is a PROXY for the paper's
  Coriolis/centrifugal terms, not the full dynamic model.

WHAT THIS MODEL IS NOT
  It does not model wheel slip, caster dynamics, encoder quantisation, STM32 PI
  wind-up, ESP-NOW latency, or camera homography error. Its absolute RMSE is
  therefore NOT a hardware prediction. It supports RELATIVE ranking only, and the
  `rmse_cam` column is a noisy-measurement proxy, not a measured camera RMSE.

Usage:
  python3 bench/v5_gain_screen.py --candidates 200 --seed 12345
  python3 bench/v5_gain_screen.py --validate-only --top 6
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SRC_PKG = Path("/home/thang/Q2/Code_moi_nhat/src/amr_control")
if str(SRC_PKG) not in sys.path:
    sys.path.insert(0, str(SRC_PKG))
CERT_DIR = Path(
    "/home/thang/Q2/BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/absmc_hw_integration"
)

from amr_control.absmc_controller import (  # noqa: E402
    ABSMCGains,
    COMMISSIONING_PROFILES,
    CommandLimits,
)

# ----------------------------------------------------------------------------- plant
M0 = 1.899          # measured unloaded mass [kg]
L0, W0 = 0.22, 0.17  # chassis box [m], from config_sim.m
J0 = M0 * (L0 * L0 + W0 * W0) / 12.0
KV0, KW0 = 3.38, 1.56   # servo bandwidths [1/s]
GV, GW = 0.98, 0.96     # servo command gains
DV_BIAS, DW_BIAS = 0.004, 0.012
DV_SIN, DV_HZ = 0.010, 0.20
DW_SIN, DW_HZ = 0.025, 0.17
SIG_CAM_XY = 0.008      # measurement noise floor [m]
SIG_CAM_TH = math.radians(0.6)
ECC_V, ECC_W = 0.05, 0.35   # eccentric-coupling proxy gains

LOADS: Dict[str, Dict[str, float]] = {
    "N":    {"dm": 0.0, "d": 0.0,  "Dv": 0.014, "Dw": 0.054},
    "C1.0": {"dm": 1.0, "d": 0.0,  "Dv": 0.012, "Dw": 0.060},
    "C1.5": {"dm": 1.5, "d": 0.0,  "Dv": 0.012, "Dw": 0.062},
    "E1.0": {"dm": 1.0, "d": 0.05, "Dv": 0.011, "Dw": 0.065},
    "E1.5": {"dm": 1.5, "d": 0.05, "Dv": 0.011, "Dw": 0.067},
}

PAYLOAD_J: Dict[float, float] = {0.0: 0.0, 1.0: 0.002196167, 1.5: 0.002634375}


def load_params(load: str) -> Dict[str, float]:
    cfg = LOADS[load]
    dm, d = cfg["dm"], cfg["d"]
    jp = PAYLOAD_J.get(dm, 0.0)
    d_jz = jp + dm * d * d
    m = M0 + dm
    j_o = J0 + d_jz
    return {
        "m": m, "j_o": j_o,
        "kv": (M0 / m) * KV0, "kw": (J0 / j_o) * KW0,
        "d": d, "mass_ratio": m / M0,
        "Dv": cfg["Dv"], "Dw": cfg["Dw"],
    }


def wrap(a: float) -> float:
    return math.atan2(math.sin(a), math.cos(a))


def circle_ref(t: float, radius: float, omega: float, ramp: float
               ) -> Tuple[float, float, float, float, float, float]:
    """Reference plus its unwrapped arc angle (deg) for the metric window."""
    v_nom = radius * omega
    if ramp > 0.0 and t < ramp:
        v_d = v_nom * (t / ramp)
        w_d = v_d / radius
        s = 0.5 * (v_nom / ramp) * t * t
    else:
        v_d = v_nom
        w_d = omega
        s = 0.5 * v_nom * ramp + v_nom * max(0.0, t - ramp)
    ang = s / radius
    return (radius * math.sin(ang), radius * (1.0 - math.cos(ang)),
            wrap(ang), v_d, w_d, math.degrees(ang))


# ------------------------------------------------------------------------ simulation
@dataclass
class RunMetrics:
    load: str
    name: str
    rmse_sim_m: float
    rmse_cam_m: float
    max_cam_m: float
    rmse_eth_deg: float
    sat_pct: float
    neg_wheel_samples: int
    kh1_pin_pct: float
    kh2_pin_pct: float
    a_omega: float
    mean_ey_cm: float
    mean_ex_cm: float


def simulate(g: ABSMCGains, load: str, seed: int, radius: float = 1.0,
             omega: float = 0.108, ramp: float = 2.0, laps: float = 2.0,
             dt: float = 0.01, ecc: bool = True) -> RunMetrics:
    lp = load_params(load)
    rng = random.Random(seed)
    limits = CommandLimits(v_min=0.0, v_max=0.18, w_max=0.80)
    x = y = th = 0.0
    v = w = 0.0
    kh1, kh2 = g.K1_init, g.K2_init

    t = 0.0
    t_end = laps * (2.0 * math.pi / omega) + ramp + 2.0
    dt_ctrl, dt_meas = 0.04, 0.05
    next_ctrl = next_meas = ramp
    meas = (0.0, 0.0, 0.0)

    eys: List[float] = []
    exs: List[float] = []
    errs_cam: List[float] = []
    errs_sim: List[float] = []
    eths: List[float] = []
    wcmd_prev: Optional[float] = None
    a_omega = 0.0
    sat_n = tot_n = neg_n = 0
    kh1_pin = kh2_pin = kh_tot = 0
    last_s = 0.0

    while t < t_end:
        xd, yd, thd, vd, wd, arc_deg = circle_ref(t, radius, omega, ramp)
        if t >= ramp and arc_deg > last_s:
            last_s = arc_deg
        in_window = 360.0 <= arc_deg <= 700.0

        if t >= next_meas:
            next_meas += dt_meas
            meas = (x + rng.gauss(0.0, SIG_CAM_XY),
                    y + rng.gauss(0.0, SIG_CAM_XY),
                    th + rng.gauss(0.0, SIG_CAM_TH))

        if t >= next_ctrl and t >= ramp:
            next_ctrl += dt_ctrl
            mx, my, mth = meas
            dx, dy = xd - mx, yd - my
            c, s = math.cos(mth), math.sin(mth)
            ex = dx * c + dy * s
            ey = -dx * s + dy * c
            eth = wrap(thd - mth)
            eta = math.sin(eth) + g.mu * g.k2 * ey * math.cos(eth)
            s1 = max(-1.0, min(1.0, ex / g.phi1))
            s2 = max(-1.0, min(1.0, eta / g.phi2))
            vc = vd * math.cos(eth) + g.k1 * ex + kh1 * s1
            wc = wd + vd * (g.k2 * ey + g.k3 * math.sin(eth)) + kh2 * s2
            tau1 = g.gamma1 * (ex * s1 - g.rho1 * kh1)
            tau2 = g.gamma2 * (eta * s2 - g.rho2 * kh2)
            if (kh1 <= 0.0 and tau1 < 0.0) or (kh1 >= g.K1_bar and tau1 > 0.0):
                tau1 = 0.0
            if (kh2 <= 0.0 and tau2 < 0.0) or (kh2 >= g.K2_bar and tau2 > 0.0):
                tau2 = 0.0
            kh1 = min(g.K1_bar, max(0.0, kh1 + dt_ctrl * tau1))
            kh2 = min(g.K2_bar, max(0.0, kh2 + dt_ctrl * tau2))

            v_cmd = min(limits.v_max, max(limits.v_min, vc))
            w_cmd = min(limits.w_max, max(-limits.w_max, wc))
            if (vc != v_cmd) or (wc != w_cmd):
                sat_n += 1
            tot_n += 1
            # no-reversal guard, then inner-wheel-ratio store
            if abs(w_cmd) > 1e-9:
                half = 0.5 * abs(w_cmd) * 0.17
                if v_cmd - half < 0.0:
                    v_cmd = min(limits.v_max, half * (1.15 / 0.85))
            w_lim = min(limits.w_max, max(0.0, 2.0 * v_cmd / 0.17))
            w_cmd = max(-w_lim, min(w_lim, w_cmd))
            if wcmd_prev is not None:
                a_omega += abs(w_cmd - wcmd_prev)
            wcmd_prev = w_cmd
            if v_cmd - abs(w_cmd) * 0.085 < -1e-9:
                neg_n += 1
            kh_tot += 1
            kh1_pin += 1 if kh1 >= 0.999 * g.K1_bar else 0
            kh2_pin += 1 if kh2 >= 0.999 * g.K2_bar else 0

            # ---- plant, finer step
            sub = int(round(dt_ctrl / dt))
            for k in range(sub):
                tk = t + k * dt
                dv = (DV_BIAS + DV_SIN * math.sin(2 * math.pi * DV_HZ * tk)
                      + (ECC_V * lp["mass_ratio"] * lp["d"] * w * w if ecc else 0.0))
                dw = (DW_BIAS + DW_SIN * math.sin(2 * math.pi * DW_HZ * tk)
                      + (ECC_W * lp["mass_ratio"] * lp["d"] * v * w if ecc else 0.0))
                v += dt * (lp["kv"] * (GV * v_cmd - v) + dv)
                w += dt * (lp["kw"] * (GW * w_cmd - w) + dw)
                x += v * math.cos(th) * dt
                y += v * math.sin(th) * dt
                th += w * dt
            if in_window:
                _dx, _dy = xd - x, yd - y
                exs.append(_dx * math.cos(th) + _dy * math.sin(th))
                eys.append(-_dx * math.sin(th) + _dy * math.cos(th))
                errs_sim.append(math.hypot(_dx, _dy))
                errs_cam.append(math.hypot(xd - meas[0], yd - meas[1]))
                eths.append(abs(wrap(thd - th)))
            t += dt_ctrl
        else:
            t += dt

    def rms(vals: List[float]) -> float:
        return math.sqrt(sum(a * a for a in vals) / len(vals)) if vals else float("nan")

    dur = max(1e-9, t_end - ramp)
    return RunMetrics(
        load=load, name="",
        rmse_sim_m=rms(errs_sim), rmse_cam_m=rms(errs_cam),
        max_cam_m=max(errs_cam) if errs_cam else float("nan"),
        rmse_eth_deg=math.degrees(rms(eths)),
        sat_pct=100.0 * sat_n / max(1, tot_n),
        neg_wheel_samples=neg_n,
        kh1_pin_pct=100.0 * kh1_pin / max(1, kh_tot),
        kh2_pin_pct=100.0 * kh2_pin / max(1, kh_tot),
        a_omega=a_omega / dur,
        mean_ey_cm=100.0 * sum(eys) / len(eys) if eys else float("nan"),
        mean_ex_cm=100.0 * sum(exs) / len(exs) if exs else float("nan"),
    )


# ------------------------------------------------------------------------ certificate
def certificate(g: ABSMCGains, load: str) -> Dict[str, object]:
    if str(CERT_DIR) not in sys.path:
        sys.path.insert(0, str(CERT_DIR))
    from reconcile_csv_and_certificates import evaluate_theorem1_certificate  # type: ignore

    lp = load_params(load)
    # Circle commissioning uses w_max_d == v_max/R; both are fixed by the geometry.
    cert = dict(evaluate_theorem1_certificate(
        name=f"v5_{load}", g=g,
        v_min=0.108, v_max=0.108, w_max_d=0.108,
        Dv=lp["Dv"], Dw=lp["Dw"],
    ))
    checks = dict(cert["checks"])
    # Stricter than the published 0.85: the controller saturates at 0.80.
    checks["A3_w_lt_0p80"] = bool(cert["wc_max_rads"] < 0.80)
    checks["ALL_PASS_STRICT"] = bool(
        checks["A2_D_le_Kbar"] and checks["A3_v_in_0_0p18"]
        and checks["A3_w_lt_0p80"] and checks["R5_mu_valid"] and checks["R9_invariant"]
    )
    cert["checks"] = checks
    return cert


# ----------------------------------------------------------------------------- search
def sample_gains(rng: random.Random) -> ABSMCGains:
    k2 = rng.uniform(3.0, 18.0)
    K1 = rng.choice([0.015, 0.02, 0.025, 0.035])
    K2 = rng.uniform(0.06, 0.20)
    return ABSMCGains(
        k1=rng.uniform(0.25, 0.60),
        k2=k2,
        k3=rng.uniform(0.5, 3.0),
        mu=rng.uniform(0.02, min(0.10, 0.45 / math.sqrt(k2))),
        gamma1=rng.uniform(0.8, 2.0),
        gamma2=rng.uniform(0.4, 1.6),
        rho1=rng.uniform(0.03, 0.10),
        rho2=rng.uniform(0.03, 0.10),
        phi1=rng.uniform(0.015, 0.06),
        phi2=rng.uniform(0.06, 0.20),
        K1_bar=K1, K2_bar=K2,
        K1_init=min(K1, 0.012), K2_init=min(K2, 0.05),
    )


def evaluate(g: ABSMCGains, name: str, loads: List[str], seeds: List[int]) -> Dict[str, object]:
    rows: List[RunMetrics] = []
    for load in loads:
        for sd in seeds:
            m = simulate(g, load, sd)
            m.name = name
            rows.append(m)
    by_load: Dict[str, Dict[str, float]] = {}
    for load in loads:
        sel = [r for r in rows if r.load == load]
        by_load[load] = {
            "rmse_sim_cm": 100 * sum(r.rmse_sim_m for r in sel) / len(sel),
            "rmse_cam_cm": 100 * sum(r.rmse_cam_m for r in sel) / len(sel),
            "eth_deg": sum(r.rmse_eth_deg for r in sel) / len(sel),
            "sat_pct": sum(r.sat_pct for r in sel) / len(sel),
            "neg": sum(r.neg_wheel_samples for r in sel),
            "kh1_pin": sum(r.kh1_pin_pct for r in sel) / len(sel),
            "kh2_pin": sum(r.kh2_pin_pct for r in sel) / len(sel),
            "a_omega": sum(r.a_omega for r in sel) / len(sel),
            "mean_ey_cm": sum(r.mean_ey_cm for r in sel) / len(sel),
            "mean_ex_cm": sum(r.mean_ex_cm for r in sel) / len(sel),
        }
    return {
        "name": name,
        "gains": asdict(g),
        "loads": by_load,
        "cert_N": certificate(g, "N"),
        "cert_E1p5": certificate(g, "E1.5"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", type=int, default=200)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--out", type=Path, default=Path("/tmp/v5_screen"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rng = random.Random(args.seed)
    seeds = [1, 2]
    refs = {
        "V4": COMMISSIONING_PROFILES["circle_v4_servo_matched"],
        "commissioning": COMMISSIONING_PROFILES["circle_commissioning"],
        "v2": COMMISSIONING_PROFILES["circle_v2_damped_load"],
        "v3": COMMISSIONING_PROFILES["circle_v3_tight_v_smooth_w"],
    }
    results: List[Dict[str, object]] = []
    print("=== reference profiles, loads N / E1.5 ===", flush=True)
    for nm, g in refs.items():
        r = evaluate(g, nm, ["N", "E1.5"], seeds)
        results.append(r)
        print(f"{nm:14s} N sim {r['loads']['N']['rmse_sim_cm']:.2f} cam "
              f"{r['loads']['N']['rmse_cam_cm']:.2f} | E1.5 sim "
              f"{r['loads']['E1.5']['rmse_sim_cm']:.2f} cam {r['loads']['E1.5']['rmse_cam_cm']:.2f} "
              f"| sat {r['loads']['E1.5']['sat_pct']:.1f}% | cert "
              f"{r['cert_E1p5']['checks']['ALL_PASS_STRICT']}", flush=True)

    print(f"=== screening {args.candidates} random candidates ===", flush=True)
    cands: List[Dict[str, object]] = []
    for i in range(args.candidates):
        g = sample_gains(rng)
        try:
            r = evaluate(g, f"c{i:03d}", ["N", "E1.5"], seeds)
        except Exception:  # noqa: BLE001 - a bad sample must not kill the sweep
            continue
        r["score_E1p5"] = r["loads"]["E1.5"]["rmse_cam_cm"]
        r["certified_E1p5"] = bool(r["cert_E1p5"]["checks"]["ALL_PASS_STRICT"])
        cands.append(r)
        if (i + 1) % 25 == 0:
            print(f"  {i + 1}/{args.candidates}", flush=True)

    results.extend(cands)
    (args.out / "all_candidates.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

    def ok(r: Dict[str, object]) -> bool:
        e = r["loads"]["E1.5"]
        n = r["loads"]["N"]
        return (e["neg"] == 0 and n["neg"] == 0 and e["sat_pct"] < 5.0
                and e["kh2_pin"] < 50.0)

    ranked = sorted([r for r in cands if ok(r)], key=lambda r: r["score_E1p5"])
    certified = [r for r in ranked if r["certified_E1p5"]]

    print(f"\n=== top {args.top} by E1.5 camera-proxy RMSE (feasible) ===")
    for r in ranked[: args.top]:
        g = r["gains"]
        e = r["loads"]["E1.5"]
        print(f"{r['name']} cam {e['rmse_cam_cm']:.2f} sim {e['rmse_sim_cm']:.2f} "
              f"eth {e['eth_deg']:.2f} sat {e['sat_pct']:.1f} kh2pin {e['kh2_pin']:.0f}% "
              f"cert {r['certified_E1p5']} | k1={g['k1']:.3f} k2={g['k2']:.2f} "
              f"k3={g['k3']:.2f} mu={g['mu']:.4f} phi1={g['phi1']:.3f} phi2={g['phi2']:.3f} "
              f"K1={g['K1_bar']:.3f} K2={g['K2_bar']:.3f}")
    print(f"\ncertified candidates found: {len(certified)}")
    for r in certified[: args.top]:
        g = r["gains"]
        e = r["loads"]["E1.5"]
        print(f"  CERT {r['name']} cam {e['rmse_cam_cm']:.2f} | k1={g['k1']:.3f} k2={g['k2']:.2f} "
              f"k3={g['k3']:.2f} mu={g['mu']:.4f} phi1={g['phi1']:.3f} phi2={g['phi2']:.3f} "
              f"K1={g['K1_bar']:.3f} K2={g['K2_bar']:.3f} "
              f"d/a={r['cert_E1p5']['Delta_over_alpha']:.5f} h={r['cert_E1p5']['h']:.5f}")

    finalists = ranked[: args.top] + [c for c in certified[:2] if c not in ranked[: args.top]]
    print("\n=== validating finalists on all 5 loads ===")
    validated: List[Dict[str, object]] = []
    for r in finalists:
        g = ABSMCGains(**r["gains"])
        v = evaluate(g, r["name"], list(LOADS), seeds)
        validated.append(v)
        print(f"{r['name']}: " + "  ".join(
            f"{ld} {v['loads'][ld]['rmse_cam_cm']:.2f}" for ld in LOADS) +
            f"  cert_E1.5={v['cert_E1p5']['checks']['ALL_PASS_STRICT']}")
    (args.out / "validated.json").write_text(json.dumps(validated, indent=1), encoding="utf-8")
    print(f"\nwrote {args.out}/all_candidates.json and validated.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
