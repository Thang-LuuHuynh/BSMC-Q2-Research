#!/usr/bin/env python3
"""Offline unit & replay tests for e1p5_step_launcher.py (zero hardware/serial access)."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import tempfile
import unittest
from pathlib import Path
from typing import List, Optional, Tuple

import e1p5_step_launcher as launcher


class VirtualClock:
    def __init__(self, start: float = 1000.0) -> None:
        self.t = start

    def now(self) -> float:
        return self.t

    def sleep(self, dt: float) -> None:
        self.t += max(0.0, dt)


class FakeTransport:
    """Deterministic fake serial transport driven by VirtualClock at 20 Hz."""

    def __init__(
        self,
        clock: VirtualClock,
        *,
        gyro_bias_rad_s: float = -0.323,
        drop_after_s: Optional[float] = None,
        ignore_stop: bool = False,
        replay_rows: Optional[List[Tuple[int, int, int]]] = None,
    ) -> None:
        self.clock = clock
        self.gyro_bias_rad_s = gyro_bias_rad_s
        self.drop_after_s = drop_after_s
        self.ignore_stop = ignore_stop
        self.replay_rows = list(replay_rows) if replay_rows is not None else None
        self.replay_idx = 0
        self.start_t = clock.t
        self.sent: List[str] = []
        self.v_cmd = 0.0
        self.w_cmd = 0.0
        self.stopped = True
        self.reset_count = 0
        self.closed = False

    def reset_input_buffer(self) -> None:
        self.reset_count += 1

    def write(self, data: bytes) -> int:
        text = data.decode("ascii").strip()
        self.sent.append(text)
        if text == "STOP":
            if not self.ignore_stop:
                self.v_cmd = 0.0
                self.w_cmd = 0.0
                self.stopped = True
        elif text.startswith("CMD,"):
            _, vs, ws = text.split(",")
            self.v_cmd = float(vs)
            self.w_cmd = float(ws)
            self.stopped = False
        return len(data)

    def flush(self) -> None:
        pass

    def readline(self) -> bytes:
        self.clock.sleep(0.05)  # 20 Hz
        if self.drop_after_s is not None and (self.clock.t - self.start_t) >= self.drop_after_s:
            return b""

        if self.replay_rows is not None and self.replay_idx < len(self.replay_rows):
            l, r, g = self.replay_rows[self.replay_idx]
            self.replay_idx += 1
            if self.stopped and not self.ignore_stop:
                l, r = 0, 0
            return f"DATA,{l},{r},{g}\r\n".encode("ascii")

        if self.stopped:
            l, r = 0, 0
            g = int(round(self.gyro_bias_rad_s * 1000))
        else:
            # Convert v_cmd, w_cmd to wheel RPM*10
            scale = math.pi * launcher.WHEEL_DIAMETER_M / 60.0
            v_l = self.v_cmd - 0.5 * self.w_cmd * launcher.WHEEL_BASE_M
            v_r = self.v_cmd + 0.5 * self.w_cmd * launcher.WHEEL_BASE_M
            l = int(round((v_l / scale) * 10.0))
            r = int(round((v_r / scale) * 10.0))
            g = int(round((self.w_cmd + self.gyro_bias_rad_s) * 1000))
        return f"DATA,{l},{r},{g}\r\n".encode("ascii")

    def close(self) -> None:
        self.closed = True


class TestE1P5Launcher(unittest.TestCase):
    def test_safety_bounds_enforced(self) -> None:
        with self.assertRaises(ValueError):
            launcher.validate_phases([launcher.PhaseSpec("bad_v", 0.25, 0.0, 2.0)], 1.0)
        with self.assertRaises(ValueError):
            launcher.validate_phases([launcher.PhaseSpec("bad_w", 0.10, 0.85, 2.0)], 1.0)
        with self.assertRaises(ValueError):
            launcher.validate_phases([launcher.PhaseSpec("too_long", 0.10, 0.0, 30.0)], 1.5)

    def test_stationary_check_pass_and_sha256(self) -> None:
        clk = VirtualClock()
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323)
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "stat_test")
            res = launcher.run_stationary_check(
                tr,
                run_dir,
                total_mass_kg=3.399,
                settle_s=0.1,
                discard_s=0.2,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertTrue(res["passed"])
            self.assertAlmostEqual(res["bias_rad_s"], -0.323, places=3)
            self.assertEqual(res["nonzero_rpm_samples"], 0)
            self.assertTrue(all(cmd == "STOP" for cmd in tr.sent))
            # Verify SHA256SUMS
            sums_file = run_dir / "SHA256SUMS.txt"
            self.assertTrue(sums_file.exists())
            for line in sums_file.read_text(encoding="utf-8").splitlines():
                digest, fname = line.split()
                actual = hashlib.sha256((run_dir / fname).read_bytes()).hexdigest()
                self.assertEqual(digest, actual)

    def test_single_tv_run_normal_and_warmup_settled(self) -> None:
        clk = VirtualClock()
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323)
        preset = launcher.PRESETS["tv_short_e1p5"]
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "tv_test")
            m = launcher.run_single_protocol(
                tr,
                run_dir,
                preset_name="tv_short_e1p5",
                phases=preset["phases"],
                distance_guard_m=preset["distance_guard_m"],
                gyro_bias_rad_s=-0.323,
                gyro_calibration_source="synthetic_cal.json",
                total_mass_kg=3.399,
                operator_confirmation="offline_test",
                warmup_target_v_mps=preset["warmup_target_v_mps"],
                settle_s=0.1,
                discard_s=0.2,
                baseline_s=1.0,
                post_stop_s=1.0,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertEqual(m["status"], "finished")
            self.assertTrue(m["stop_observed"])
            self.assertTrue(m["warmup_settled"])
            self.assertAlmostEqual(m["estimated_distance_m"], 0.98, delta=0.12)
            self.assertEqual(tr.sent[-1], "STOP")

    def test_watchdog_aborts_on_telemetry_loss(self) -> None:
        clk = VirtualClock()
        # Drop telemetry right after baseline finishes (~2.0s)
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323, drop_after_s=2.0)
        preset = launcher.PRESETS["tv_short_e1p5"]
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "watchdog_test")
            m = launcher.run_single_protocol(
                tr,
                run_dir,
                preset_name="tv_short_e1p5",
                phases=preset["phases"],
                distance_guard_m=preset["distance_guard_m"],
                gyro_bias_rad_s=-0.323,
                gyro_calibration_source="synthetic_cal.json",
                total_mass_kg=3.399,
                operator_confirmation="offline_test",
                settle_s=0.1,
                discard_s=0.2,
                baseline_s=1.0,
                post_stop_s=0.5,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertEqual(m["status"], "aborted")
            self.assertIn("telemetry_watchdog", m["abort_reason"])
            self.assertFalse(m["stop_observed"])
            self.assertEqual(tr.sent[-1], "STOP")

    def test_unconfirmed_stop_marks_aborted(self) -> None:
        clk = VirtualClock()
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323, ignore_stop=True)
        phases = [launcher.PhaseSpec("warmup", 0.08, 0.0, 0.5)]
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "nostop_test")
            m = launcher.run_single_protocol(
                tr,
                run_dir,
                preset_name="custom_test",
                phases=phases,
                distance_guard_m=1.0,
                gyro_bias_rad_s=-0.323,
                gyro_calibration_source="synthetic_cal.json",
                total_mass_kg=3.399,
                operator_confirmation="offline_test",
                settle_s=0.0,
                discard_s=0.1,
                baseline_s=0.5,
                post_stop_s=0.5,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertEqual(m["status"], "aborted")
            self.assertFalse(m["stop_observed"])
            self.assertIn("stop_not_confirmed", m["abort_reason"])

    def test_distance_guard_aborts(self) -> None:
        clk = VirtualClock()
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323)
        preset = launcher.PRESETS["tv_short_e1p5"]
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "distguard_test")
            m = launcher.run_single_protocol(
                tr,
                run_dir,
                preset_name="tv_short_e1p5",
                phases=preset["phases"],
                distance_guard_m=0.35,  # intentionally smaller than 0.98m
                gyro_bias_rad_s=-0.323,
                gyro_calibration_source="synthetic_cal.json",
                total_mass_kg=3.399,
                operator_confirmation="offline_test",
                settle_s=0.0,
                discard_s=0.1,
                baseline_s=0.5,
                post_stop_s=0.5,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertEqual(m["status"], "aborted")
            self.assertIn("distance_guard", m["abort_reason"])
            self.assertTrue(m["stop_observed"])

    def test_replay_real_n_log_if_present(self) -> None:
        n_csv = Path(
            "/home/thang/exp_logs/20261127_131333_Tv_N_running_short_calibrated_r03/samples.csv"
        )
        if not n_csv.exists():
            self.skipTest("Real N log not present")
        rows: List[Tuple[int, int, int]] = []
        with open(n_csv, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["rpm_l_x10"] != "":
                    rows.append(
                        (int(row["rpm_l_x10"]), int(row["rpm_r_x10"]), int(row["gyro_z_x1000"]))
                    )
        # Skip initial discard rows so we get stationary baseline + motion
        sample_slice = rows[-400:]
        clk = VirtualClock()
        tr = FakeTransport(clk, gyro_bias_rad_s=-0.323035, replay_rows=sample_slice)
        with tempfile.TemporaryDirectory() as td:
            run_dir = launcher.make_unique_run_dir(Path(td), "replay_n")
            m = launcher.run_single_protocol(
                tr,
                run_dir,
                preset_name="tv_short_e1p5",
                phases=[launcher.PhaseSpec("warmup", 0.08, 0.0, 1.0)],
                distance_guard_m=1.30,
                gyro_bias_rad_s=-0.323035,
                gyro_calibration_source=str(n_csv),
                total_mass_kg=1.899,
                operator_confirmation="offline_replay_only",
                settle_s=0.0,
                discard_s=0.1,
                baseline_s=0.5,
                post_stop_s=0.5,
                clock=clk.now,
                sleeper=clk.sleep,
            )
            self.assertEqual(m["status"], "finished")
            self.assertTrue(m["stop_observed"])


if __name__ == "__main__":
    unittest.main()
