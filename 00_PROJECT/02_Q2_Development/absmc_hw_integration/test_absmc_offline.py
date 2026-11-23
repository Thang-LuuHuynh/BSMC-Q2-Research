"""Offline unit test suite verifying the 25 Hz ABSMC hardware integration candidate
against MATLAB R2023a reference vectors (`matlab_reference_vectors.json`).

Explicit scope:
  - SOFTWARE-ONLY OFFLINE CHECKS (no ROS2 runtime, no serial port, no STM32 flash,
    no live robot motion).
  - Verifies exact numerical equivalence (< 1e-12) against MATLAB `compute_control.m`
    across representative states, zero-speed startup, saturation, both gain caps &
    projection boundaries, 50-step closed-loop rollout, and legacy adapter enable/reset.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import unittest

from absmc_controller import (
    ABSMCController,
    CIRCLE_COMMISSIONING_GAINS,
    CommandLimits,
    MATLAB_GAINS_BY_PATH,
    get_commissioning_gains,
    get_matlab_gains,
)
from ros2_legacy_adapter import (
    DownstreamBridgeSpec,
    LegacyROS2ABSMCAdapter,
    OdomSample,
    WatchdogBridgeSimulator,
    format_stm32_cmd,
    format_stm32_stop,
)
from coupled_sublevel_and_commissioning import (
    evaluate_W,
    run_offline_smoke_comparison,
    search_verified_certificate,
    verified_interval_omega_w_enclosure,
)

HERE = Path(__file__).resolve().parent
REF_PATH = HERE / "matlab_reference_vectors.json"
TOL = 1e-12


class TestABSMCAgainstMATLAB(unittest.TestCase):
    """Bit-accurate software verification against MATLAB `compute_control.m`."""

    @classmethod
    def setUpClass(cls) -> None:
        if not REF_PATH.exists():
            raise FileNotFoundError(
                f"Missing MATLAB golden vectors: {REF_PATH}. "
                "Run generate_matlab_reference.m first."
            )
        cls.ref_data = json.loads(REF_PATH.read_text(encoding="utf-8"))
        lim = cls.ref_data["limits"]
        cls.limits = CommandLimits(
            v_min=float(lim["v_min"]),
            v_max=float(lim["v_max"]),
            w_max=float(lim["w_max"]),
        )
        cls.dt_ctrl = float(cls.ref_data["dt_ctrl"])

    def _check_single_case(self, case: dict) -> None:
        g = get_matlab_gains(case["path"])
        ctrl = ABSMCController(gains=g, limits=self.limits, dt_ctrl=case["dt_ctrl"])
        ctrl.reset(Kh1=case["Kh_in"][0], Kh2=case["Kh_in"][1], enabled=True)

        out = ctrl.step(tuple(case["pose_est"]), tuple(case["ref_pt"]))

        self.assertAlmostEqual(out.v_cmd, case["u_cmd"][0], delta=TOL, msg=case["name"])
        self.assertAlmostEqual(out.w_cmd, case["u_cmd"][1], delta=TOL, msg=case["name"])
        self.assertAlmostEqual(out.v_raw, case["u_raw"][0], delta=TOL, msg=case["name"])
        self.assertAlmostEqual(out.w_raw, case["u_raw"][1], delta=TOL, msg=case["name"])
        self.assertAlmostEqual(out.Kh1_next, case["Kh_out"][0], delta=TOL, msg=case["name"])
        self.assertAlmostEqual(out.Kh2_next, case["Kh_out"][1], delta=TOL, msg=case["name"])
        self.assertEqual(out.is_sat, bool(case["is_sat"]), msg=case["name"])
        # Verify projection invariants always hold
        self.assertGreaterEqual(out.Kh1_next, 0.0)
        self.assertLessEqual(out.Kh1_next, g.K1_bar)
        self.assertGreaterEqual(out.Kh2_next, 0.0)
        self.assertLessEqual(out.Kh2_next, g.K2_bar)

    def test_01_representative_states_all_paths(self) -> None:
        cases = [c for c in self.ref_data["single_step_cases"] if c["category"] == "representative"]
        self.assertEqual(len(cases), 15)
        for c in cases:
            with self.subTest(case=c["name"]):
                self._check_single_case(c)

    def test_02_zero_speed_startup_all_paths(self) -> None:
        cases = [c for c in self.ref_data["single_step_cases"] if c["category"] == "startup_zero_speed"]
        self.assertEqual(len(cases), 3)
        for c in cases:
            with self.subTest(case=c["name"]):
                self._check_single_case(c)

    def test_03_saturation_all_bounds(self) -> None:
        cases = [c for c in self.ref_data["single_step_cases"] if c["category"] == "saturation"]
        self.assertEqual(len(cases), 5)
        for c in cases:
            with self.subTest(case=c["name"]):
                self._check_single_case(c)
                self.assertTrue(c["is_sat"])

    def test_04_both_gain_caps_and_projection_all_paths(self) -> None:
        cases = [c for c in self.ref_data["single_step_cases"] if c["category"] == "gain_caps"]
        self.assertEqual(len(cases), 15)
        for c in cases:
            with self.subTest(case=c["name"]):
                self._check_single_case(c)

    def test_05_50step_25hz_rollout_exact_match(self) -> None:
        g = get_matlab_gains("circle")
        ctrl = ABSMCController(gains=g, limits=self.limits, dt_ctrl=self.dt_ctrl)
        rollout = self.ref_data["circle_rollout_50steps"]
        self.assertEqual(len(rollout), 50)
        for item in rollout:
            self.assertAlmostEqual(ctrl.state.Kh1, item["Kh_in"][0], delta=TOL)
            self.assertAlmostEqual(ctrl.state.Kh2, item["Kh_in"][1], delta=TOL)
            out = ctrl.step(tuple(item["pose_est"]), tuple(item["ref_pt"]))
            self.assertAlmostEqual(out.v_cmd, item["u_cmd"][0], delta=TOL)
            self.assertAlmostEqual(out.w_cmd, item["u_cmd"][1], delta=TOL)
            self.assertAlmostEqual(out.Kh1_next, item["Kh_out"][0], delta=TOL)
            self.assertAlmostEqual(out.Kh2_next, item["Kh_out"][1], delta=TOL)
            self.assertEqual(out.is_sat, bool(item["is_sat"]))


class TestEnableResetAndLegacyAdapter(unittest.TestCase):
    """Offline software checks for enable/disable, pause, reset, and legacy ROS2 interface."""

    def test_06_enable_disable_freezes_gains_and_zeroes_cmd(self) -> None:
        g = get_matlab_gains("circle")
        ctrl = ABSMCController(gains=g, dt_ctrl=0.04, enabled=True)
        pose = (0.0, 0.0, 0.0)
        ref = (0.10, -0.05, 0.10, 0.108, 0.108)

        out1 = ctrl.step(pose, ref)
        self.assertGreater(out1.Kh1_next, g.K1_init)
        kh1_saved, kh2_saved = ctrl.state.Kh1, ctrl.state.Kh2

        # Disable: output must be (0, 0) and gains must remain frozen
        ctrl.set_enabled(False)
        for _ in range(10):
            out_off = ctrl.step(pose, ref)
            self.assertEqual(out_off.v_cmd, 0.0)
            self.assertEqual(out_off.w_cmd, 0.0)
            self.assertFalse(out_off.enabled)
            self.assertEqual(ctrl.state.Kh1, kh1_saved)
            self.assertEqual(ctrl.state.Kh2, kh2_saved)

        # Reset restores exact K_init
        ctrl.reset(enabled=True)
        self.assertEqual(ctrl.state.Kh1, g.K1_init)
        self.assertEqual(ctrl.state.Kh2, g.K2_init)
        self.assertTrue(ctrl.enabled)

    def test_07_legacy_adapter_startup_settling_pause_staleness_reset(self) -> None:
        cmds = []
        adapter = LegacyROS2ABSMCAdapter(
            path_name="circle",
            control_frequency=25.0,
            startup_delay=1.0,
            settle_time=2.0,
            on_cmd=lambda v, w: cmds.append((v, w)),
        )
        g = get_matlab_gains("circle")

        # Drive 0.0s .. 3.0s (startup delay 1.0s + EKF settling 2.0s)
        for k in range(76):
            t = k * 0.04
            adapter.on_odom(OdomSample(stamp_s=t, x=0.0, y=0.0, theta=0.0))
            out = adapter.control_loop(t)
            self.assertIsNone(out)
            self.assertEqual(cmds[-1], (0.0, 0.0))
        # Gains must remain untouched at K_init during startup + settling
        self.assertTrue(adapter.tracking_started)
        self.assertEqual(adapter.controller.state.Kh1, g.K1_init)
        self.assertEqual(adapter.controller.state.Kh2, g.K2_init)

        # Active tracking tick at t = 3.04s
        t_act = 3.04
        adapter.on_odom(OdomSample(stamp_s=t_act, x=-0.03, y=0.02, theta=-0.05))
        out_track = adapter.control_loop(t_act)
        self.assertIsNotNone(out_track)
        self.assertGreaterEqual(out_track.v_cmd, 0.0)
        self.assertLessEqual(out_track.v_cmd, 0.18)
        self.assertLessEqual(abs(out_track.w_cmd), 0.85)

        # Pause must zero cmd and freeze gains
        kh1_pre, kh2_pre = adapter.controller.state.Kh1, adapter.controller.state.Kh2
        adapter.set_paused(True)
        adapter.on_odom(OdomSample(stamp_s=3.08, x=-0.03, y=0.02, theta=-0.05))
        self.assertIsNone(adapter.control_loop(3.08))
        self.assertEqual(cmds[-1], (0.0, 0.0))
        self.assertEqual(adapter.controller.state.Kh1, kh1_pre)
        self.assertEqual(adapter.controller.state.Kh2, kh2_pre)
        adapter.set_paused(False)

        # Stale EKF (> 0.15s) must stop robot and freeze gains
        self.assertIsNone(adapter.control_loop(3.30))
        self.assertEqual(cmds[-1], (0.0, 0.0))
        self.assertEqual(adapter.controller.state.Kh1, kh1_pre)

        # Reset must restore K_init and clear tracking_started
        adapter.reset(reinit_gains=True)
        self.assertFalse(adapter.tracking_started)
        self.assertEqual(adapter.controller.state.Kh1, g.K1_init)
        self.assertEqual(adapter.controller.state.Kh2, g.K2_init)

    def test_08_downstream_bridge_sign_clipping_and_framing(self) -> None:
        spec = DownstreamBridgeSpec()
        # Nominal command within controller limits -> no downstream clipping, angular inverted
        frame, v_tx, w_tx = format_stm32_cmd(0.18, 0.85, spec)
        self.assertAlmostEqual(v_tx, 0.18, delta=TOL)
        self.assertAlmostEqual(w_tx, -0.85, delta=TOL)
        self.assertEqual(frame, "CMD,0.1800,-0.8500\r\n")

        # Over-range command clipped at bridge limits (+/-0.25, +/-0.90)
        frame2, v_tx2, w_tx2 = format_stm32_cmd(0.40, -1.20, spec)
        self.assertAlmostEqual(v_tx2, 0.25, delta=TOL)
        self.assertAlmostEqual(w_tx2, 0.90, delta=TOL)
        self.assertEqual(frame2, "CMD,0.2500,0.9000\r\n")
        # Confirm STM32 wheel max speed > bridge max speed > controller max speed
        self.assertGreater(spec.stm32_max_v_mps, spec.bridge_max_linear_mps)
        self.assertGreater(spec.bridge_max_linear_mps, spec.ctrl_v_max_mps)
        self.assertGreater(spec.bridge_max_angular_rads, spec.ctrl_w_max_rads)

    def test_09_circle_commissioning_profile_verified_enclosure_and_witness(self) -> None:
        g_comm = get_commissioning_gains("circle_commissioning")
        self.assertEqual(g_comm, CIRCLE_COMMISSIONING_GAINS)
        # Published MATLAB Circle preset must remain untouched
        self.assertEqual(MATLAB_GAINS_BY_PATH["circle"].K1_bar, 0.05)
        self.assertEqual(MATLAB_GAINS_BY_PATH["circle"].K2_bar, 0.12)

        # Commissioning profile passes VERIFIED INTERVAL ENCLOSURE (zero between-grid error)
        # for conditional scenarios (0.01, 0.02), (0.014, 0.054), and (0.011, 0.067)
        for Dv, Dw in [(0.01, 0.02), (0.014, 0.054), (0.011, 0.067)]:
            res = search_verified_certificate("comm", g_comm, (0.108, 0.108), 0.108, Dv, Dw)
            self.assertTrue(res["verified_pass"], f"Expected verified PASS for Dv={Dv}, Dw={Dw}")
            enc = verified_interval_omega_w_enclosure(
                g_comm, 0.0085, math.radians(45.0), Dv, Dw, (0.108, 0.108), 0.108
            )
            self.assertGreater(enc["vc_lo_enclosure"], 0.0)
            self.assertLess(enc["vc_hi_enclosure"], 0.18)
            self.assertLess(enc["wc_hi_enclosure"], 0.85)
            # Verified interval enclosure must be strictly tighter than loose decoupled bound
            self.assertLess(enc["wc_hi_enclosure"], enc["wc_hi_loose"])

        # Published MATLAB Circle FAILS with an EXPLICIT FEASIBLE WITNESS (W <= h, vc > 0.18)
        g_pub = MATLAB_GAINS_BY_PATH["circle"]
        res_pub = search_verified_certificate("pub", g_pub, (0.108, 0.108), 0.108, 0.01, 0.02)
        self.assertFalse(res_pub["verified_pass"])
        w = res_pub["closest_fail_with_witness"]["enclosure"]["witness_vc_max"]
        self.assertIsNotNone(w)
        # Independently verify witness feasibility W <= h and A3 violation vc > 0.18
        W_check = evaluate_W(g_pub, w["ex"], w["ey"], w["eth"], w["Kh1"], w["Kh2"], 0.01, 0.02)
        self.assertLessEqual(W_check, w["h"])
        self.assertGreater(w["vc"], 0.18)

    def test_10_offline_smoke_comparison_commissioning_vs_matlab(self) -> None:
        smoke = run_offline_smoke_comparison()
        for load_name in ("N", "E1.5"):
            for prof in ("MATLAB_Circle_Published", "Circle_Commissioning"):
                st = smoke[load_name][prof]
                self.assertEqual(st["steady_sat_pct"], 0.0)
                self.assertLess(st["steady_rmse_pos_cm"], 3.0)
                self.assertLess(st["steady_rmse_eth_deg"], 3.0)

    def test_11_stm32_stop_watchdog_and_wheel_reversal_mitigation(self) -> None:
        self.assertEqual(format_stm32_stop(), "STOP\r\n")
        wd = WatchdogBridgeSimulator(use_stop_frame_on_zero=True)
        # Active command -> CMD frame
        f1 = wd.on_cmd_vel(1.00, 0.108, 0.108)
        self.assertEqual(f1, "CMD,0.1080,-0.1080\r\n")
        # Within 0.25 s -> watchdog silent
        self.assertIsNone(wd.watchdog_tick(1.20))
        # Exceeds 0.25 s -> emits explicit STOP frame to reset STM32 PID integrators
        f_stop = wd.watchdog_tick(1.30)
        self.assertEqual(f_stop, "STOP\r\n")
        # Zero command emits explicit STOP frame
        self.assertEqual(wd.on_cmd_vel(1.40, 0.0, 0.0), "STOP\r\n")

        # Wheel-reversal guard keeps v_L = v - (L/2)*w >= 0 and v_R = v + (L/2)*w >= 0
        cmds = []
        adapter = LegacyROS2ABSMCAdapter(
            path_name="circle",
            gains=CIRCLE_COMMISSIONING_GAINS,
            startup_delay=0.0,
            settle_time=0.0,
            prevent_wheel_reversal=True,
            on_cmd=lambda v, w: cmds.append((v, w)),
        )
        adapter.on_odom(OdomSample(stamp_s=0.0, x=0.0, y=0.0, theta=0.0))
        adapter.control_loop(0.0)  # completes 0s settling
        # Large lateral error at low vd -> would normally command large w at small v
        adapter.on_odom(OdomSample(stamp_s=0.04, x=0.0, y=-0.30, theta=0.0))
        adapter.control_loop(0.04, external_ref=(0.0, 0.0, 0.0, 0.04, 0.0))
        v_pub, w_pub = cmds[-1]
        L_half = adapter.bridge_spec.wheel_base_m / 2.0
        self.assertGreaterEqual(v_pub - L_half * abs(w_pub), -1e-12)

    def test_12_disable_reenable_freezes_clock_and_gains(self) -> None:
        cmds = []
        adapter = LegacyROS2ABSMCAdapter(
            path_name="circle",
            gains=CIRCLE_COMMISSIONING_GAINS,
            startup_delay=0.0,
            settle_time=0.0,
            on_cmd=lambda v, w: cmds.append((v, w)),
        )
        adapter.on_odom(OdomSample(stamp_s=0.0, x=0.0, y=0.0, theta=0.0))
        adapter.control_loop(0.0)
        adapter.on_odom(OdomSample(stamp_s=0.04, x=0.0, y=0.0, theta=0.0))
        out1 = adapter.control_loop(0.04)
        self.assertIsNotNone(out1)
        kh1_before, kh2_before = adapter.controller.state.Kh1, adapter.controller.state.Kh2

        # Disable for 2 seconds: gains and trajectory clock must both freeze
        adapter.set_enabled(False)
        for k in range(2, 52):
            t = k * 0.04
            adapter.on_odom(OdomSample(stamp_s=t, x=0.0, y=0.0, theta=0.0))
            self.assertIsNone(adapter.control_loop(t))
            self.assertEqual(cmds[-1], (0.0, 0.0))
        self.assertEqual(adapter.controller.state.Kh1, kh1_before)
        self.assertEqual(adapter.controller.state.Kh2, kh2_before)

        # Re-enable at t = 2.08s -> total_paused_time absorbs the 2s gap (no ref jump!)
        adapter.set_enabled(True)
        adapter.on_odom(OdomSample(stamp_s=2.08, x=0.0, y=0.0, theta=0.0))
        out2 = adapter.control_loop(2.08)
        self.assertIsNotNone(out2)
        self.assertLess(math.hypot(out2.ex, out2.ey), 0.05)


if __name__ == "__main__":
    unittest.main(verbosity=2)
