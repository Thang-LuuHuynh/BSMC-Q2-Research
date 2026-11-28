#!/usr/bin/env python3
"""Analyze, plot, inventory, and archive the complete E1.5 running-steps collection."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


LOG_ROOT = Path.home() / "exp_logs"

E1P5_CALIBRATION_DIR = LOG_ROOT / "20261127_141129_e1p5_stationary_gyro_calibration_v2"
E1P5_ABORTED_DIRS = [
    {
        "directory": str(LOG_ROOT / "20261127_141030_e1p5_stationary_gyro_calibration"),
        "type": "stationary_check",
        "status": "aborted",
        "reason": "telemetry_gap_during_calibration_0.255s (partial readline split on 50ms timeout; fixed via BufferedLineReader before v2; zero motion commands sent)",
    }
]

E1P5_LINEAR_DIRS = [
    LOG_ROOT / "20261127_141244_Tv_E1p5_pilot01",
    LOG_ROOT / "20261127_141721_Tv_E1p5_r02",
    LOG_ROOT / "20261127_141834_Tv_E1p5_r03",
    LOG_ROOT / "20261127_141942_Tv_E1p5_r04",
    LOG_ROOT / "20261127_142030_Tv_E1p5_r05",
]

E1P5_OMEGA_POS_DIRS = [
    LOG_ROOT / "20261127_142254_Tw_E1p5_pos_r01",
    LOG_ROOT / "20261127_142350_Tw_E1p5_pos_r02",
    LOG_ROOT / "20261127_142544_Tw_E1p5_pos_r03",
]

E1P5_OMEGA_NEG_DIRS = [
    LOG_ROOT / "20261127_142724_Tw_E1p5_neg_r01",
    LOG_ROOT / "20261127_142826_Tw_E1p5_neg_r02",
    LOG_ROOT / "20261127_142940_Tw_E1p5_neg_r03",
]


def load_run(run_dir: Path) -> Tuple[dict, List[dict]]:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    rows: List[dict] = []
    with open(run_dir / "samples.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["rpm_l_x10"] != "":
                rows.append(
                    {
                        "t": float(r["monotonic_s"]),
                        "phase": r["phase"],
                        "v": float(r["v_mps"]),
                        "w_enc": float(r["w_enc_rad_s"]),
                        "w_gyro": float(r["gyro_cal_rad_s"]),
                    }
                )
    return manifest, rows


def phase_rows(rows: List[dict], name: str) -> List[dict]:
    return [r for r in rows if r["phase"] == name]


def step_metrics(
    prev_rows: List[dict],
    cur_rows: List[dict],
    t0: float,
    key: str,
    cmd_prev: float,
    cmd_cur: float,
    *,
    init_window_s: float = 0.5,
    end_window_s: float = 1.0,
    coupling_key: str = "w_gyro",
) -> dict:
    y_init = statistics.fmean(r[key] for r in prev_rows if r["t"] >= prev_rows[-1]["t"] - init_window_s)
    y_fin = statistics.fmean(r[key] for r in cur_rows if r["t"] >= cur_rows[-1]["t"] - end_window_s)
    dy = y_fin - y_init
    sign = 1.0 if dy >= 0 else -1.0
    seq = [{"t": t0, key: y_init}] + cur_rows

    def cross(frac: float) -> float:
        target = y_init + frac * dy
        for i in range(1, len(seq)):
            y0, y1 = seq[i - 1][key], seq[i][key]
            if (sign * (y0 - target) <= 0) and (sign * (y1 - target) >= 0):
                dt = seq[i]["t"] - seq[i - 1]["t"]
                f_i = 0.0 if y1 == y0 else (target - y0) / (y1 - y0)
                return (seq[i - 1]["t"] + f_i * dt) - t0
        return float("nan")

    peak = max(r[key] for r in cur_rows) if sign > 0 else min(r[key] for r in cur_rows)
    overshoot_pct = (sign * (peak - y_fin) / abs(dy)) * 100.0 if abs(dy) > 1e-6 else float("nan")
    gain = dy / (cmd_cur - cmd_prev) if abs(cmd_cur - cmd_prev) > 1e-9 else float("nan")
    coup_vals = [r[coupling_key] for r in cur_rows]
    return {
        "y_init": y_init,
        "y_fin": y_fin,
        "t10_s": cross(0.10),
        "t63_s": cross(0.63),
        "t90_s": cross(0.90),
        "peak": peak,
        "overshoot_pct": overshoot_pct,
        "gain": gain,
        "coupling_mean": statistics.fmean(coup_vals),
        "coupling_absmax": max(abs(x) for x in coup_vals),
    }


def agg(items: List[dict], keys: List[str]) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for k in keys:
        vals = [x[k] for x in items if not math.isnan(x[k])]
        out[k] = {
            "n": len(vals),
            "mean": statistics.fmean(vals) if vals else float("nan"),
            "sd": statistics.stdev(vals) if len(vals) >= 2 else 0.0,
        }
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    col_dir = LOG_ROOT / f"{ts}_E1p5_running_steps_collection"
    col_dir.mkdir(parents=True, exist_ok=False)

    # 1. Analyze Linear Tv (n=5)
    tv_runs = []
    tv_up_list, tv_dn_list = [], []
    fig_tv, axes_tv = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)

    for d in E1P5_LINEAR_DIRS:
        m, rows = load_run(d)
        ev = {e["phase"]: e["start_monotonic_s"] for e in m["phase_events"]}
        wr = phase_rows(rows, "warmup")
        ur = phase_rows(rows, "step_up")
        dr = phase_rows(rows, "step_down")
        first_move = next((r["t"] - ev["warmup"] for r in wr if abs(r["v"]) > 0.005), float("nan"))
        up = step_metrics(wr, ur, ev["step_up"], "v", 0.08, 0.14, coupling_key="w_gyro")
        dn = step_metrics(ur, dr, ev["step_down"], "v", 0.14, 0.08, coupling_key="w_gyro")
        tv_up_list.append(up)
        tv_dn_list.append(dn)
        tv_runs.append(
            {
                "directory": str(d),
                "status": m["status"],
                "stop_observed": m["stop_observed"],
                "warmup_settled": m["warmup_settled"],
                "warmup_first_motion_s": first_move,
                "estimated_distance_m": m["estimated_distance_m"],
                "step_up": up,
                "step_down": dn,
            }
        )
        t_rel = [r["t"] - ev["warmup"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
        v_rel = [r["v"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
        w_rel = [r["w_gyro"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
        axes_tv[0].plot(t_rel, v_rel, alpha=0.8, label=d.name.split("_Tv_")[-1])
        axes_tv[1].plot(t_rel, w_rel, alpha=0.8, label=d.name.split("_Tv_")[-1])

    axes_tv[0].axhline(0.08, ls="--", color="gray", lw=0.9)
    axes_tv[0].axhline(0.14, ls="--", color="gray", lw=0.9)
    axes_tv[0].set_ylabel("v_enc (m/s)")
    axes_tv[0].set_title("E1.5 (3.399 kg) Straight Tv Running Steps (n=5, 4s+3s+3s)")
    axes_tv[0].legend(fontsize=8, ncol=3)
    axes_tv[0].grid(True, alpha=0.3)
    axes_tv[1].axhline(0.0, ls="--", color="gray", lw=0.9)
    axes_tv[1].set_ylabel("gyro_cal (rad/s)")
    axes_tv[1].set_xlabel("Time since warmup start (s)")
    axes_tv[1].grid(True, alpha=0.3)
    fig_tv.tight_layout()
    fig_tv.savefig(col_dir / "E1p5_Tv_responses.png", dpi=150)
    plt.close(fig_tv)

    # 2. Analyze Moving Tw (+0.40 and -0.40, n=3 each) with 1s and 2s end-window sensitivity
    def analyze_tw_group(dirs: List[Path], w_cmd: float, label: str, ax_w, ax_v):
        runs_out = []
        up_1s, up_2s, dn_1s, enc_1s = [], [], [], []
        for d in dirs:
            m, rows = load_run(d)
            ev = {e["phase"]: e["start_monotonic_s"] for e in m["phase_events"]}
            wr = phase_rows(rows, "warmup")
            ur = phase_rows(rows, "step_up")
            dr = phase_rows(rows, "step_down")
            m_up_1s = step_metrics(wr, ur, ev["step_up"], "w_gyro", 0.0, w_cmd, end_window_s=1.0, coupling_key="v")
            m_up_2s = step_metrics(wr, ur, ev["step_up"], "w_gyro", 0.0, w_cmd, end_window_s=2.0, coupling_key="v")
            m_enc_1s = step_metrics(wr, ur, ev["step_up"], "w_enc", 0.0, w_cmd, end_window_s=1.0, coupling_key="v")
            m_dn_1s = step_metrics(ur, dr, ev["step_down"], "w_gyro", w_cmd, 0.0, end_window_s=1.0, coupling_key="v")
            up_1s.append(m_up_1s)
            up_2s.append(m_up_2s)
            enc_1s.append(m_enc_1s)
            dn_1s.append(m_dn_1s)
            runs_out.append(
                {
                    "directory": str(d),
                    "status": m["status"],
                    "stop_observed": m["stop_observed"],
                    "warmup_settled": m["warmup_settled"],
                    "estimated_distance_m": m["estimated_distance_m"],
                    "step_up_gyro_end1s": m_up_1s,
                    "step_up_gyro_end2s": m_up_2s,
                    "step_up_wenc_end1s": m_enc_1s,
                    "return_straight_gyro_end1s": m_dn_1s,
                }
            )
            t_rel = [r["t"] - ev["warmup"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
            w_rel = [r["w_gyro"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
            v_rel = [r["v"] for r in rows if r["phase"] in ("warmup", "step_up", "step_down", "after_stop")]
            ax_w.plot(t_rel, w_rel, alpha=0.85, label=d.name.split("_Tw_")[-1])
            ax_v.plot(t_rel, v_rel, alpha=0.85, label=d.name.split("_Tw_")[-1])
        ax_w.axhline(w_cmd, ls="--", color="gray", lw=0.9)
        ax_w.axhline(0.0, ls=":", color="gray", lw=0.8)
        ax_w.set_ylabel("gyro_cal (rad/s)")
        ax_w.set_title(f"E1.5 Moving Tw {label} (w_serial={w_cmd:+.2f}, n={len(dirs)})")
        ax_w.legend(fontsize=8)
        ax_w.grid(True, alpha=0.3)
        ax_v.axhline(0.10, ls="--", color="gray", lw=0.9)
        ax_v.set_ylabel("v_enc (m/s)")
        ax_v.set_xlabel("Time since warmup start (s)")
        ax_v.grid(True, alpha=0.3)
        return runs_out, up_1s, up_2s, enc_1s, dn_1s

    fig_tw, axes_tw = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    pos_runs, pos_up1, pos_up2, pos_enc1, pos_dn1 = analyze_tw_group(
        E1P5_OMEGA_POS_DIRS, +0.40, "Positive", axes_tw[0, 0], axes_tw[1, 0]
    )
    neg_runs, neg_up1, neg_up2, neg_enc1, neg_dn1 = analyze_tw_group(
        E1P5_OMEGA_NEG_DIRS, -0.40, "Negative", axes_tw[0, 1], axes_tw[1, 1]
    )
    fig_tw.tight_layout()
    fig_tw.savefig(col_dir / "E1p5_Tw_responses.png", dpi=150)
    plt.close(fig_tw)

    keys = ["y_init", "y_fin", "t10_s", "t63_s", "t90_s", "overshoot_pct", "gain", "coupling_mean", "coupling_absmax"]
    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "configuration": "E1.5 (m0=1.899 kg + 1.5 kg stacked coaxial COM +5 cm forward = 3.399 kg)",
        "angular_convention": "wire_serial (NOT ROS cmd_vel; legacy bridge angular_scale=-1.0)",
        "gyro_calibration": str(E1P5_CALIBRATION_DIR / "calibration.json"),
        "note": "Closed-loop effective servo step response by direction/transition; NOT a first-order plant tau or ABSMC hardware certification.",
        "tv_step_up": agg(tv_up_list, keys),
        "tv_step_down": agg(tv_dn_list, keys),
        "tw_pos_step_up_gyro_end1s": agg(pos_up1, keys),
        "tw_pos_step_up_gyro_end2s": agg(pos_up2, keys),
        "tw_pos_step_up_wenc_end1s": agg(pos_enc1, keys),
        "tw_pos_return_straight_gyro": agg(pos_dn1, keys),
        "tw_neg_step_up_gyro_end1s": agg(neg_up1, keys),
        "tw_neg_step_up_gyro_end2s": agg(neg_up2, keys),
        "tw_neg_step_up_wenc_end1s": agg(neg_enc1, keys),
        "tw_neg_return_straight_gyro": agg(neg_dn1, keys),
        "per_run": {
            "linear": tv_runs,
            "omega_positive": pos_runs,
            "omega_negative": neg_runs,
        },
        "aborted_or_invalid": E1P5_ABORTED_DIRS,
    }

    inventory = {
        "calibration": {
            "directory": str(E1P5_CALIBRATION_DIR),
            "passed": True,
        },
        "linear": [
            {"directory": r["directory"], "status": r["status"], "stop_observed": r["stop_observed"], "warmup_settled": r["warmup_settled"]}
            for r in tv_runs
        ],
        "omega_positive": [
            {"directory": r["directory"], "status": r["status"], "stop_observed": r["stop_observed"], "warmup_settled": r["warmup_settled"]}
            for r in pos_runs
        ],
        "omega_negative": [
            {"directory": r["directory"], "status": r["status"], "stop_observed": r["stop_observed"], "warmup_settled": r["warmup_settled"]}
            for r in neg_runs
        ],
        "aborted_or_invalid": E1P5_ABORTED_DIRS,
    }

    (col_dir / "inventory.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    (col_dir / "summary_metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Write SHA256SUMS inside collection dir
    col_files = ["inventory.json", "summary_metrics.json", "E1p5_Tv_responses.png", "E1p5_Tw_responses.png"]
    sums = [f"{sha256_file(col_dir / fn)}  {fn}\n" for fn in sorted(col_files)]
    (col_dir / "SHA256SUMS.txt").write_text("".join(sums), encoding="utf-8")

    # Create tar.gz archive containing collection dir + calibration + all 11 raw run dirs + aborted log
    tar_path = LOG_ROOT / f"{col_dir.name}.tar.gz"
    all_dirs = [col_dir, E1P5_CALIBRATION_DIR, Path(E1P5_ABORTED_DIRS[0]["directory"])] + E1P5_LINEAR_DIRS + E1P5_OMEGA_POS_DIRS + E1P5_OMEGA_NEG_DIRS
    with tarfile.open(tar_path, "w:gz") as tf:
        for d in all_dirs:
            tf.add(d, arcname=d.name)
    tar_sha = sha256_file(tar_path)
    (LOG_ROOT / f"{tar_path.name}.sha256").write_text(f"{tar_sha}  {tar_path.name}\n", encoding="utf-8")

    print(json.dumps({"collection_dir": str(col_dir), "archive": str(tar_path), "archive_sha256": tar_sha}, indent=2))
    # Print compact human-readable table
    def fmt(block, k):
        return f"{block[k]['mean']:.3f}+-{block[k]['sd']:.3f}"
    print("\n=== E1.5 SUMMARY (Mean +- SD) ===")
    for name, blk in [
        ("Tv step_up (n=5)", summary["tv_step_up"]),
        ("Tv step_down (n=5)", summary["tv_step_down"]),
        ("Tw+ step_up gyro end1s (n=3)", summary["tw_pos_step_up_gyro_end1s"]),
        ("Tw+ step_up gyro end2s (n=3)", summary["tw_pos_step_up_gyro_end2s"]),
        ("Tw+ step_up w_enc end1s (n=3)", summary["tw_pos_step_up_wenc_end1s"]),
        ("Tw+ return straight (n=3)", summary["tw_pos_return_straight_gyro"]),
        ("Tw- step_up gyro end1s (n=3)", summary["tw_neg_step_up_gyro_end1s"]),
        ("Tw- step_up gyro end2s (n=3)", summary["tw_neg_step_up_gyro_end2s"]),
        ("Tw- step_up w_enc end1s (n=3)", summary["tw_neg_step_up_wenc_end1s"]),
        ("Tw- return straight (n=3)", summary["tw_neg_return_straight_gyro"]),
    ]:
        print(
            f"{name:32s} | y_fin={fmt(blk,'y_fin')} | t10={fmt(blk,'t10_s')} | t63={fmt(blk,'t63_s')} | "
            f"t90={fmt(blk,'t90_s')} | ov={fmt(blk,'overshoot_pct')}% | gain={fmt(blk,'gain')} | coup={fmt(blk,'coupling_mean')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
