"""Offline and CSV-replay unit tests for `q2_operator_core.py` (no ROS 2 / display required)."""

from __future__ import annotations

import csv
import math
import sys
import tempfile
import unittest
from pathlib import Path

# Allow running directly via `python -m unittest` without colcon install
PKG_ROOT = Path(__file__).resolve().parents[1]
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from amr_control.q2_operator_core import (
    CASE_CATALOG,
    CONTROLLER_CATALOG,
    LapProgressTracker,
    PhysicalInterlocks,
    SensorHealth,
    SessionProgressTracker,
    StopEvidence,
    TrialArtifactWriter,
    TrialConfig,
    TrialState,
    TrialStateMachine,
    build_controller_command,
    build_rosbag_command,
    build_unified_csv_row,
    format_age_or_unknown,
    persist_stop_evidence,
    persist_validation_result,
    validate_trial_bundle,
)


def _good_health() -> SensorHealth:
    return SensorHealth(
        camera_age_s=0.04,
        odom_age_s=0.03,
        robot_state_age_s=0.05,
        espnow_loss_pct=0.0,
        cmd_vel_publishers=1,
        camera_rate_hz=20.0,
        odom_rate_hz=20.0,
    )


def _all_interlocks() -> PhysicalInterlocks:
    return PhysicalInterlocks(
        battery_checked=True,
        caster_aligned=True,
        floor_clear=True,
        estop_in_hand=True,
    )


class TestQ2OperatorCore(unittest.TestCase):
    def test_01_confirmed_payload_inertias_and_legacy_flags(self):
        self.assertAlmostEqual(CASE_CATALOG["N"].payload_jz_com_kg_m2, 0.0, places=9)
        self.assertAlmostEqual(CASE_CATALOG["C1.5"].payload_jz_com_kg_m2, 0.002634375, places=9)
        self.assertAlmostEqual(CASE_CATALOG["E1.5"].payload_offset_x_m, 0.05, places=6)
        self.assertFalse(CONTROLLER_CATALOG["absmc_circle"].auto_starts_on_launch)
        self.assertTrue(CONTROLLER_CATALOG["bsmc_circle"].auto_starts_on_launch)
        self.assertTrue(CONTROLLER_CATALOG["backstepping_circle"].auto_starts_on_launch)
        self.assertTrue(CONTROLLER_CATALOG["smc_circle"].auto_starts_on_launch)

    def test_02_zero_motion_on_select_prepare_and_record(self):
        sm = TrialStateMachine()
        cfg = TrialConfig(case_id="E1.5", controller="bsmc_circle", repetition=1)
        sm.select_case(cfg)
        self.assertEqual(sm.state, TrialState.CASE_SELECTED)
        self.assertFalse(sm.motion_permitted)

        run_id = sm.prepare_trial(timestamp="20261127_090000")
        self.assertTrue(run_id.startswith("20261127_090000_E1p5_bsmc_circle_r01_"))
        self.assertEqual(sm.state, TrialState.PREPARED)
        self.assertFalse(sm.motion_permitted)

        sm.mark_recording_started()
        self.assertEqual(sm.state, TrialState.RECORDING_ARMED)
        self.assertTrue(sm.recording_active)
        self.assertFalse(sm.motion_permitted)

    def test_03_motion_gate_blocks_stale_conflict_interlocks_and_phrase(self):
        sm = TrialStateMachine()
        sm.select_case(TrialConfig(case_id="N", controller="absmc_circle", repetition=1))
        sm.prepare_trial(timestamp="20261127_090500")
        sm.mark_recording_started()

        # Conflicting /cmd_vel publishers (>1) must block start
        bad_conflict = _good_health()
        bad_conflict.cmd_vel_publishers = 2
        ok, blockers = sm.start_motion(bad_conflict, _all_interlocks(), "robot ready")
        self.assertFalse(ok)
        self.assertTrue(any("conflicting_cmd_vel_publishers" in b for b in blockers))
        self.assertEqual(sm.state, TrialState.RECORDING_ARMED)

        # Stale EKF (>0.15s) and missing interlocks and wrong phrase must block
        bad_stale = _good_health()
        bad_stale.odom_age_s = 0.22
        ok2, blockers2 = sm.start_motion(bad_stale, PhysicalInterlocks(), "go")
        self.assertFalse(ok2)
        self.assertTrue(any("ekf_stale" in b for b in blockers2))
        self.assertTrue(any("missing_interlocks" in b for b in blockers2))
        self.assertTrue(any("operator_phrase" in b for b in blockers2))

        # All gates satisfied -> RUNNING
        ok3, blockers3 = sm.start_motion(_good_health(), _all_interlocks(), "robot ready")
        self.assertTrue(ok3)
        self.assertEqual(blockers3, [])
        self.assertEqual(sm.state, TrialState.RUNNING)
        self.assertTrue(sm.motion_permitted)

    def test_04_truthful_abort_on_incomplete_laps_or_runtime_fault(self):
        sm = TrialStateMachine()
        sm.select_case(TrialConfig(case_id="C1.5", controller="absmc_circle", repetition=2))
        sm.prepare_trial(timestamp="20261127_091000")
        sm.mark_recording_started()
        ok, _ = sm.start_motion(_good_health(), _all_interlocks(), "robot ready")
        self.assertTrue(ok)

        # Trying to complete at 1.4 laps when target is 3.0 MUST mark ABORTED
        done, msg = sm.complete_trial(lap_progress=1.4, target_laps=3.0)
        self.assertFalse(done)
        self.assertEqual(sm.state, TrialState.ABORTED)
        self.assertIn("INCOMPLETE_LAPS", msg)

        # Runtime health check detects stale EKF and conflicting publishers
        h_ekf = _good_health()
        h_ekf.odom_age_s = 0.19
        self.assertIn("EKF_STALE", h_ekf.check_running_abort() or "")

        h_pub = _good_health()
        h_pub.cmd_vel_publishers = 2
        self.assertIn("CONFLICTING_CMD_VEL_PUBLISHERS", h_pub.check_running_abort() or "")

    def test_05_separate_lap_and_repetition_tracking(self):
        laps = LapProgressTracker(target_laps=3.0)
        # Simulate 3.0 full CCW circles (300 steps of 2*pi/100)
        for k in range(301):
            yaw = math.atan2(math.sin(k * 2.0 * math.pi / 100.0), math.cos(k * 2.0 * math.pi / 100.0))
            laps.update(yaw)
        self.assertAlmostEqual(laps.lap_progress, 3.0, places=3)
        self.assertEqual(laps.completed_laps_int, 3)
        self.assertTrue(laps.target_reached)

        sess = SessionProgressTracker(target_repetitions=5)
        self.assertEqual(sess.next_repetition("N", "absmc_circle"), 1)
        sess.record_aborted("N", "absmc_circle", "run_ab1", "EKF_STALE")
        # Aborted run must NOT advance valid repetition count
        self.assertEqual(sess.next_repetition("N", "absmc_circle"), 1)
        sess.record_completed("N", "absmc_circle", "run_ok1")
        self.assertEqual(sess.next_repetition("N", "absmc_circle"), 2)
        self.assertIn("1/5 valid (1 aborted)", sess.summary_line("N", "absmc_circle"))

    def test_06_artifact_bundle_validation_pass_and_tamper_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp) / "trial_ok"
            cfg = TrialConfig(case_id="E1.5", controller="absmc_circle", repetition=1, target_laps=3.0, m0_new_kg=1.85, battery_v=12.4)
            writer = TrialArtifactWriter(tdir, cfg, "20261127_092000_E1p5_absmc_circle_r01", git_sha="5ff710c")
            writer.mark_enable_accepted(100.0)
            for i in range(100):
                writer.write_row({
                    "t": i * 0.04, "ros_time": 1000.0 + i * 0.04,
                    "case_id": "E1.5", "controller": "absmc_circle",
                    "run_id": writer.run_id, "repetition": 1, "lap_progress": 3.0 * i / 99.0,
                    "camera_age_s": 0.04, "rpm_l_x10": 120.0, "rpm_r_x10": 125.0, "gyro_z_x1000": 108.0,
                    "absmc_Kh1": 0.01164, "absmc_Kh2": 0.01841, "absmc_diag_rx_m": 100.04 + i * 0.04,
                })
            # Simulate non-empty rosbag db3 file with valid metadata.yaml topic counts & duration
            writer.bag_dir.mkdir(parents=True, exist_ok=True)
            (writer.bag_dir / "metadata.yaml").write_text(
                "rosbag2_bagfile_information:\n"
                "  duration:\n"
                "    nanoseconds: 4000000000\n"
                "  topics_with_message_count:\n"
                "    - topic_metadata:\n        name: /odometry/filtered\n      message_count: 80\n"
                "    - topic_metadata:\n        name: /odom_camera\n      message_count: 80\n"
                "    - topic_metadata:\n        name: /robot_state\n      message_count: 80\n"
                "    - topic_metadata:\n        name: /desired_trajectory\n      message_count: 80\n"
                "    - topic_metadata:\n        name: /tracking_error\n      message_count: 80\n"
                "    - topic_metadata:\n        name: /absmc/diagnostics\n      message_count: 80\n",
                encoding="utf-8",
            )
            (writer.bag_dir / "bag_0.db3").write_bytes(b"SQLite format 3\x00" + b"\x00" * 128)
            writer.finalize(status=TrialState.COMPLETED, completed_laps=3.0)

            valid, errs = validate_trial_bundle(tdir)
            self.assertTrue(valid, f"Expected valid bundle, got errors: {errs}")

            # Tamper with CSV -> SHA-256 mismatch must fail validation
            with writer.csv_path.open("a", encoding="utf-8") as f:
                f.write("\n")
            valid2, errs2 = validate_trial_bundle(tdir)
            self.assertFalse(valid2)
            self.assertIn("csv_sha256_mismatch", errs2)

    def test_07_offline_replay_real_repo_circle_csv(self):
        repo_csv = (
            Path(__file__).resolve().parents[5]
            / "load" / "set01" / "nominal"
            / "20261010_091705_circle_BSMC_set01_nominal_bsmc_r01.csv"
        )
        if not repo_csv.exists():
            self.skipTest(f"Legacy CSV not present at {repo_csv}")
        laps = LapProgressTracker(target_laps=3.0)
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp) / "replay_nominal"
            cfg = TrialConfig(case_id="N", controller="bsmc_circle", repetition=1, target_laps=3.0, record_rosbag=False)
            writer = TrialArtifactWriter(tdir, cfg, "replay_nominal_bsmc_r01", git_sha="replay")
            with repo_csv.open("r", encoding="utf-8", errors="ignore") as f:
                cleaned = (line.replace("\x00", "") for line in f)
                reader = csv.DictReader(cleaned)
                for row in reader:
                    try:
                        dyaw = float(row.get("desired_yaw", "nan"))
                    except ValueError:
                        dyaw = math.nan
                    if math.isfinite(dyaw):
                        laps.update(dyaw)
                    writer.write_row({
                        "t": row.get("t", ""), "ros_time": row.get("ros_time", ""),
                        "case_id": "N", "controller": "bsmc_circle",
                        "run_id": writer.run_id, "repetition": 1, "lap_progress": laps.lap_progress,
                        "camera_age_s": row.get("camera_age_s", "0.05"),
                        "rpm_l_x10": 0.0, "rpm_r_x10": 0.0, "gyro_z_x1000": 0.0,
                        "absmc_Kh1": 0.0, "absmc_Kh2": 0.0,
                    })
            writer.finalize(status=TrialState.COMPLETED, completed_laps=laps.lap_progress)
            self.assertGreaterEqual(laps.lap_progress, 2.97)
            valid, errs = validate_trial_bundle(tdir)
            self.assertTrue(valid, f"Replay validation failed: {errs}")

    def test_08_command_builders_preserve_safety_defaults(self):
        cfg_shadow = TrialConfig(case_id="N", controller="absmc_circle", repetition=1, remap_absmc_to_cmd_vel=False)
        cmd_shadow = build_controller_command(cfg_shadow, Path("/tmp/t"), "r1")
        self.assertEqual(cmd_shadow, ["ros2", "run", "amr_control", "absmc_circle"])

        cfg_floor = TrialConfig(case_id="N", controller="absmc_circle", repetition=1, remap_absmc_to_cmd_vel=True)
        cmd_floor = build_controller_command(cfg_floor, Path("/tmp/t"), "r1")
        self.assertIn("/absmc/candidate_cmd:=/cmd_vel", cmd_floor)

        bag_cmd = build_rosbag_command(Path("/tmp/t/bag"))
        self.assertIn("/robot_state", bag_cmd)
        self.assertIn("/absmc/diagnostics", bag_cmd)
        self.assertIn("/cmd_vel_robot", bag_cmd)

    def test_09_saturation_poor_tracking_valid_and_synthetic_log_stop_reset(self):
        # 1. Absent telemetry displays UNKNOWN
        self.assertEqual(format_age_or_unknown(math.inf), "UNKNOWN")
        self.assertEqual(format_age_or_unknown(0.04), "0.04s")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sm = TrialStateMachine()
            laps = LapProgressTracker(target_laps=3.0)
            sess = SessionProgressTracker(target_repetitions=5)

            # 2. Attempt 1: synthetic log -> operator E-STOP abort -> preserved on disk
            cfg1 = TrialConfig(case_id="E1.5", controller="absmc_circle", repetition=1, target_laps=3.0, record_rosbag=False)
            sm.select_case(cfg1)
            r1 = sm.prepare_trial(timestamp="20261127_100000")
            d1 = root / r1
            w1 = TrialArtifactWriter(d1, cfg1, r1, git_sha="5ff710c")
            sm.mark_recording_started()
            ok, _ = sm.start_motion(_good_health(), _all_interlocks(), "robot ready")
            self.assertTrue(ok)
            w1.write_row({"t": 0.0, "camera_age_s": 0.04, "rpm_l_x10": 100.0, "absmc_is_sat": 1.0, "error_ex": 0.20, "error_ey": 0.15})
            sm.abort_trial("OPERATOR_ESTOP")
            m1 = w1.finalize(status=TrialState.ABORTED, completed_laps=0.5, abort_reason="OPERATOR_ESTOP")
            sess.record_aborted("E1.5", "absmc_circle", r1, "OPERATOR_ESTOP")
            self.assertEqual(m1["safety_aborts"], ["OPERATOR_ESTOP"])
            self.assertTrue((d1 / "trial_manifest.json").exists())

            # 3. Reset & Attempt 2: 100% saturation + poor tracking -> STILL VALID outcome!
            laps.reset(3.0)
            cfg2 = TrialConfig(case_id="E1.5", controller="absmc_circle", repetition=sess.next_repetition("E1.5", "absmc_circle"), target_laps=3.0, record_rosbag=False)
            self.assertEqual(cfg2.repetition, 1)
            sm.select_case(cfg2)
            r2 = sm.prepare_trial(timestamp="20261127_100500")
            d2 = root / r2
            w2 = TrialArtifactWriter(d2, cfg2, r2, git_sha="5ff710c")
            sm.mark_recording_started()
            ok2, _ = sm.start_motion(_good_health(), _all_interlocks(), "robot ready")
            self.assertTrue(ok2)
            w2.mark_enable_accepted(200.0)
            for k in range(301):
                yaw = math.atan2(math.sin(k * 2.0 * math.pi / 100.0), math.cos(k * 2.0 * math.pi / 100.0))
                laps.update(yaw)
                w2.write_row({
                    "t": k * 0.04, "camera_age_s": 0.05,
                    "rpm_l_x10": 120.0, "rpm_r_x10": 125.0,
                    "absmc_Kh1": 0.01164 if k == 0 else 0.025,
                    "absmc_Kh2": 0.01841 if k == 0 else 0.10,
                    "absmc_diag_rx_m": 200.04 + k * 0.04,
                    "absmc_is_sat": 1.0, "error_ex": 0.25, "error_ey": 0.20,
                })
            done, _ = sm.complete_trial(laps.lap_progress, 3.0)
            self.assertTrue(done)
            m2 = w2.finalize(status=TrialState.COMPLETED, completed_laps=laps.lap_progress)
            valid2, errs2 = validate_trial_bundle(d2)
            self.assertTrue(valid2, f"High saturation/poor tracking must NOT invalidate run: {errs2}")
            self.assertEqual(m2["outcomes"]["saturation_fraction"], 1.0)
            self.assertGreater(m2["outcomes"]["tracking_rmse_m"], 0.30)
            self.assertEqual(m2["safety_aborts"], [])
            # Both attempt 1 and attempt 2 preserved on disk
            self.assertTrue((d1 / "trial_manifest.json").exists() and (d2 / "trial_manifest.json").exists())

    def test_10_codex_blockers_bag_topics_coverage_dead_recorder_and_restart_persistence(self):
        # 1. Dead recorder must block motion even if state is RECORDING_ARMED
        sm = TrialStateMachine()
        sm.select_case(TrialConfig(case_id="N", controller="absmc_circle", repetition=1))
        sm.prepare_trial(timestamp="20261127_110000")
        sm.mark_recording_started()
        ok, blockers = sm.start_motion(_good_health(), _all_interlocks(), "robot ready", recorder_alive=False)
        self.assertFalse(ok)
        self.assertIn("recorder_not_running", blockers)

        # 2. Non-empty .db3 missing required topic (/absmc/diagnostics) or short duration MUST FAIL validation
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tdir = root / "bad_bag_trial"
            cfg = TrialConfig(case_id="E1.5", controller="absmc_circle", repetition=1, target_laps=3.0, record_rosbag=True)
            w = TrialArtifactWriter(tdir, cfg, "20261127_110500_E1p5_absmc_circle_r01", git_sha="5ff710c")
            for i in range(50):
                w.write_row({
                    "t": i * 0.2, "camera_age_s": 0.04,
                    "rpm_l_x10": 100.0, "rpm_r_x10": 100.0, "absmc_Kh1": 0.01, "absmc_Kh2": 0.02,
                })
            w.bag_dir.mkdir(parents=True, exist_ok=True)
            (w.bag_dir / "bag_0.db3").write_bytes(b"SQLite format 3\x00" + b"\x00" * 64)
            # Missing /absmc/diagnostics and duration 1.0s < 80% of 9.8s
            (w.bag_dir / "metadata.yaml").write_text(
                "rosbag2_bagfile_information:\n"
                "  duration:\n"
                "    nanoseconds: 1000000000\n"
                "  topics_with_message_count:\n"
                "    - topic_metadata:\n        name: /odometry/filtered\n      message_count: 20\n"
                "    - topic_metadata:\n        name: /odom_camera\n      message_count: 20\n"
                "    - topic_metadata:\n        name: /robot_state\n      message_count: 20\n"
                "    - topic_metadata:\n        name: /desired_trajectory\n      message_count: 20\n"
                "    - topic_metadata:\n        name: /tracking_error\n      message_count: 20\n",
                encoding="utf-8",
            )
            w.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid, errs = validate_trial_bundle(tdir)
            self.assertFalse(valid)
            self.assertTrue(any("rosbag_missing_topic_data:/absmc/diagnostics" in e for e in errs))
            self.assertTrue(any("rosbag_insufficient_time_coverage" in e for e in errs))

            # 3. Persist truthful INVALID_DATA & verify restart does NOT count invalid run as completed
            m_persisted = persist_validation_result(tdir, valid, errs)
            self.assertEqual(m_persisted["status"], "INVALID_DATA")
            self.assertFalse(m_persisted["validation_passed"])

            sess_restarted = SessionProgressTracker(target_repetitions=5)
            loaded = sess_restarted.load_from_output_root(root)
            self.assertEqual(loaded, 1)
            self.assertEqual(sess_restarted.next_repetition("E1.5", "absmc_circle"), 1)
            self.assertIn("0/5 valid (1 aborted)", sess_restarted.summary_line("E1.5", "absmc_circle"))

    def test_11_claude_hold_blockers_collision_safe_exclusive_dir_kh_reset_and_stop_evidence(self):
        # 1. Collision-safe unique run IDs even with identical timestamp
        cfg = TrialConfig(case_id="N", controller="absmc_circle", repetition=1, record_rosbag=False)
        id_a = cfg.run_id(timestamp="20261127_120000")
        id_b = cfg.run_id(timestamp="20261127_120000")
        self.assertNotEqual(id_a, id_b)

        # 2. Exclusive directory creation raises FileExistsError on reuse
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "exclusive_dir"
            w1 = TrialArtifactWriter(d, cfg, id_a, git_sha="5ff710c")
            w1.finalize(status=TrialState.ABORTED, completed_laps=0.0, abort_reason="TEST")
            with self.assertRaises(FileExistsError):
                TrialArtifactWriter(d, cfg, id_b, git_sha="5ff710c")

            # 3. Stale Kh stuck at cap (0.025, 0.10) from row 0 MUST FAIL validation
            d_stale = Path(tmp) / "stale_kh"
            w_stale = TrialArtifactWriter(d_stale, cfg, "stale_kh_run", git_sha="5ff710c")
            w_stale.mark_enable_accepted(300.0)
            for i in range(20):
                w_stale.write_row({
                    "t": i * 0.04, "camera_age_s": 0.04,
                    "rpm_l_x10": 100.0, "rpm_r_x10": 100.0,
                    "absmc_Kh1": 0.025, "absmc_Kh2": 0.10,
                    "absmc_diag_rx_m": 300.04 + i * 0.04,
                })
            w_stale.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid_s, errs_s = validate_trial_bundle(d_stale)
            self.assertFalse(valid_s)
            self.assertTrue(any("invalid_absmc_kh_init" in e for e in errs_s))

            # 4. StopEvidence distinguishes request vs receipt vs physical stop (never falsely True)
            ev_unknown = StopEvidence.from_rpm_x10(math.nan, math.nan, stop_requested_utc="2026-11-27T00:00:00Z", disarm_ack_received=None)
            self.assertIsNone(ev_unknown.physical_stop_observed)
            self.assertIsNone(ev_unknown.disarm_ack_received)

            ev_moving = StopEvidence.from_rpm_x10(120.0, 120.0, stop_requested_utc="2026-11-27T00:00:00Z", disarm_ack_received=True)
            self.assertFalse(ev_moving.physical_stop_observed)

            ev_stopped = StopEvidence.from_rpm_x10(0.0, 2.0, stop_requested_utc="2026-11-27T00:00:00Z", disarm_ack_received=True)
            self.assertTrue(ev_stopped.physical_stop_observed)

    def test_12_pending_enable_late_acceptance_wrong_kh_and_post_stop_evidence(self):
        # 1. Pending-enable lifecycle: never RUNNING before accepted response for current run_id
        sm = TrialStateMachine()
        cfg = TrialConfig(case_id="N", controller="absmc_circle", repetition=1, record_rosbag=False)
        sm.select_case(cfg)
        run1 = sm.prepare_trial(timestamp="20261127_130000")
        sm.mark_recording_started()
        ok, blockers = sm.request_enable(_good_health(), _all_interlocks(), "robot ready", recorder_alive=True)
        self.assertTrue(ok)
        self.assertEqual(blockers, [])
        self.assertEqual(sm.state, TrialState.PENDING_ENABLE)
        self.assertFalse(sm.motion_permitted)

        # Rejected enable aborts without ever entering RUNNING
        sm.abort_trial("ABSMC_ENABLE_REJECTED")
        self.assertEqual(sm.state, TrialState.ABORTED)
        self.assertFalse(sm.motion_permitted)

        # Late acceptance from run1 cannot enable run2
        run2 = sm.prepare_trial(timestamp="20261127_130100")
        self.assertNotEqual(run1, run2)
        sm.mark_recording_started()
        ok2, _ = sm.request_enable(_good_health(), _all_interlocks(), "robot ready", recorder_alive=True)
        self.assertTrue(ok2)
        self.assertEqual(sm.state, TrialState.PENDING_ENABLE)
        ok_stale, _ = sm.confirm_enable(run1)
        self.assertFalse(ok_stale)
        self.assertEqual(sm.state, TrialState.PENDING_ENABLE)
        self.assertFalse(sm.motion_permitted)

        # Matching run2 acceptance transitions PENDING_ENABLE -> RUNNING
        ok_curr, _ = sm.confirm_enable(run2)
        self.assertTrue(ok_curr)
        self.assertEqual(sm.state, TrialState.RUNNING)
        self.assertTrue(sm.motion_permitted)

        # 2. Wrong-but-below-cap Kh=(0, 0) MUST FAIL validation
        with tempfile.TemporaryDirectory() as tmp:
            d_zero = Path(tmp) / "zero_kh"
            w_zero = TrialArtifactWriter(d_zero, cfg, "zero_kh_run", git_sha="5ff710c")
            w_zero.mark_enable_accepted(400.0)
            for i in range(20):
                w_zero.write_row({
                    "t": i * 0.04, "camera_age_s": 0.04,
                    "rpm_l_x10": 100.0, "rpm_r_x10": 100.0,
                    "absmc_Kh1": 0.0, "absmc_Kh2": 0.0,
                    "absmc_diag_rx_m": 400.04 + i * 0.04,
                })
            w_zero.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid_z, errs_z = validate_trial_bundle(d_zero)
            self.assertFalse(valid_z)
            self.assertTrue(any("invalid_absmc_kh_init" in e for e in errs_z))

            # 3. Missing enable marker (enable_accepted_m=None) MUST FAIL for ABSMC
            d_noen = Path(tmp) / "no_enable_marker"
            w_noen = TrialArtifactWriter(d_noen, cfg, "no_enable_run", git_sha="5ff710c")
            for i in range(20):
                w_noen.write_row({
                    "t": i * 0.04, "camera_age_s": 0.04,
                    "rpm_l_x10": 100.0, "rpm_r_x10": 100.0,
                    "absmc_Kh1": 0.01164, "absmc_Kh2": 0.01841,
                    "absmc_diag_rx_m": 500.04 + i * 0.04,
                })
            w_noen.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid_ne, errs_ne = validate_trial_bundle(d_noen)
            self.assertFalse(valid_ne)
            self.assertTrue(any("missing_enable_accepted_marker" in e for e in errs_ne))

            # 4. Exact production sequence via build_unified_csv_row (no synthetic fresh flag):
            #    recorder start (100.0) -> old K_init diag (rx_m=101.0) -> enable (105.0)
            #    -> tick at 105.04 with NO new diag (must NOT count as fresh!) -> new diag (rx_m=105.08) -> PASS
            d_seq_fail = Path(tmp) / "seq_no_new_diag"
            w_seq_fail = TrialArtifactWriter(d_seq_fail, cfg, "seq_fail_run", git_sha="5ff710c")
            writer_start_s = 100.0
            latest = {
                "cam": {"rx_m": 105.02, "stamp": 105.02, "x": 0.0, "y": 0.0, "yaw": 0.0},
                "state": {"rx_m": 105.02, "stamp": 105.02, "rpm_l_x10": 100.0, "rpm_r_x10": 100.0, "gyro_z_x1000": 0.0},
                "diag": {"rx_m": 101.0, "Kh1": 0.01164, "Kh2": 0.01841, "eta": 0.01, "v_raw": 0.1, "w_raw": 0.1, "sat": 0.0},
            }
            # Enable accepted at 105.0 (after old diag at 101.0)
            w_seq_fail.mark_enable_accepted(105.0)
            # Tick at 105.04..105.80 with NO new diag callback (dg.rx_m stays 101.0)
            for i in range(20):
                now_m = 105.04 + i * 0.04
                latest["cam"]["rx_m"] = now_m - 0.02
                row = build_unified_csv_row(
                    now_m=now_m, writer_start_s=writer_start_s, now_ros=now_m,
                    active_case_id="N", active_controller="absmc_circle", active_run_id="seq_fail_run",
                    active_repetition=1, lap_progress=3.0 * i / 19.0, latest=latest, paused_flag=False,
                )
                w_seq_fail.write_row(row)
            self.assertIsNone(w_seq_fail.initial_absmc_kh1)
            w_seq_fail.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid_sf, errs_sf = validate_trial_bundle(d_seq_fail)
            self.assertFalse(valid_sf)
            self.assertTrue(any("stale_pre_enable_absmc_kh_evidence" in e for e in errs_sf))

            # Now same sequence, followed by an actual new diag callback at rx_m=105.08 > 105.0 -> PASS
            d_seq_ok = Path(tmp) / "seq_with_new_diag"
            w_seq_ok = TrialArtifactWriter(d_seq_ok, cfg, "seq_ok_run", git_sha="5ff710c")
            latest["diag"]["rx_m"] = 101.0
            w_seq_ok.mark_enable_accepted(105.0)
            # First tick after enable with old diag still cached -> still None
            row0 = build_unified_csv_row(
                now_m=105.04, writer_start_s=writer_start_s, now_ros=105.04,
                active_case_id="N", active_controller="absmc_circle", active_run_id="seq_ok_run",
                active_repetition=1, lap_progress=0.0, latest=latest, paused_flag=False,
            )
            w_seq_ok.write_row(row0)
            self.assertIsNone(w_seq_ok.initial_absmc_kh1)
            # New diag arrives at 105.08 > 105.0
            latest["diag"]["rx_m"] = 105.08
            for i in range(1, 20):
                now_m = 105.08 + i * 0.04
                latest["cam"]["rx_m"] = now_m - 0.02
                row = build_unified_csv_row(
                    now_m=now_m, writer_start_s=writer_start_s, now_ros=now_m,
                    active_case_id="N", active_controller="absmc_circle", active_run_id="seq_ok_run",
                    active_repetition=1, lap_progress=3.0 * i / 19.0, latest=latest, paused_flag=False,
                )
                w_seq_ok.write_row(row)
            self.assertAlmostEqual(w_seq_ok.initial_absmc_kh1, 0.01164)
            self.assertAlmostEqual(w_seq_ok.initial_absmc_kh_rx_m, 105.08)
            w_seq_ok.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
            valid_so, errs_so = validate_trial_bundle(d_seq_ok)
            self.assertTrue(valid_so, f"Expected valid post-enable sequence, got: {errs_so}")

        # 4. Cached zero RPM from BEFORE stop request is NOT post-stop evidence
        ev_cached = StopEvidence.from_rpm_x10(
            0.0, 0.0,
            stop_requested_utc="2026-11-27T00:00:00Z",
            disarm_ack_received=None,
            stop_requested_m=100.0,
            sample_rx_m=99.5,
        )
        self.assertIsNone(ev_cached.physical_stop_observed)
        self.assertFalse(ev_cached.sample_after_stop_request)
        self.assertIsNone(ev_cached.disarm_ack_received)

        # Fresh post-stop zero RPM sets wheel rest observed while keeping disarm_ack independent
        ev_post = StopEvidence.from_rpm_x10(
            0.0, 0.0,
            stop_requested_utc="2026-11-27T00:00:00Z",
            disarm_ack_received=None,
            stop_requested_m=100.0,
            sample_rx_m=100.2,
        )
        self.assertTrue(ev_post.physical_stop_observed)
        self.assertTrue(ev_post.sample_after_stop_request)
        self.assertIsNone(ev_post.disarm_ack_received)

    def test_13_real_gui_callbacks_end_to_end_and_async_stop_evidence(self):
        import importlib
        import json
        import threading
        import time
        import types
        from collections import deque

        # Lightweight stubs for ROS 2 / matplotlib / tkinter when running offline on Windows
        stub_names = [
            "rclpy", "rclpy.node", "geometry_msgs", "geometry_msgs.msg",
            "nav_msgs", "nav_msgs.msg", "std_msgs", "std_msgs.msg",
            "std_srvs", "std_srvs.srv", "matplotlib", "matplotlib.backends",
            "matplotlib.backends.backend_tkagg", "matplotlib.figure",
            "tkinter", "tkinter.messagebox", "tkinter.ttk",
        ]
        saved = {n: sys.modules.get(n) for n in stub_names}
        try:
            for n in stub_names:
                if n not in sys.modules:
                    sys.modules[n] = types.ModuleType(n)
            sys.modules["rclpy.node"].Node = object
            sys.modules["geometry_msgs.msg"].Point = type("Point", (), {})
            sys.modules["geometry_msgs.msg"].Twist = type("Twist", (), {})
            sys.modules["nav_msgs.msg"].Odometry = type("Odometry", (), {})
            sys.modules["std_msgs.msg"].Bool = type("Bool", (), {})
            sys.modules["std_msgs.msg"].Float32MultiArray = type("Float32MultiArray", (), {})
            sys.modules["std_msgs.msg"].Float64MultiArray = type("Float64MultiArray", (), {})
            sys.modules["std_srvs.srv"].SetBool = type("SetBool", (), {})
            sys.modules["matplotlib"].use = lambda *_a, **_k: None
            sys.modules["matplotlib.backends.backend_tkagg"].FigureCanvasTkAgg = object
            sys.modules["matplotlib.figure"].Figure = object
            sys.modules["tkinter"].Tk = object
            sys.modules["tkinter"].messagebox = sys.modules["tkinter.messagebox"]
            sys.modules["tkinter"].ttk = sys.modules["tkinter.ttk"]

            gui_mod = importlib.import_module("amr_control.q2_operator_gui")
            Q2OperatorROSNode = gui_mod.Q2OperatorROSNode

            node = Q2OperatorROSNode.__new__(Q2OperatorROSNode)
            node.lock = threading.Lock()
            node.t0 = time.monotonic()
            node.lap_tracker = LapProgressTracker(target_laps=3.0)
            node.paused_flag = False
            node.rpm_t = deque(maxlen=100)
            node.rpm_l = deque(maxlen=100)
            node.rpm_r = deque(maxlen=100)
            node.gyro_z = deque(maxlen=100)
            node.diag_t = deque(maxlen=100)
            node.kh1_hist = deque(maxlen=100)
            node.kh2_hist = deque(maxlen=100)
            node.sat_hist = deque(maxlen=100)
            node._state_last_rx = None
            node.latest = {k: {} for k in ("odom", "cam", "desired", "err", "cmd", "cmd_robot", "state", "link", "diag")}
            node._now_ros = lambda: time.monotonic()

            with tempfile.TemporaryDirectory() as tmp:
                tdir = Path(tmp) / "real_cb_trial"
                cfg = TrialConfig(case_id="N", controller="absmc_circle", repetition=1, target_laps=3.0, record_rosbag=False)
                writer = TrialArtifactWriter(tdir, cfg, "real_cb_run", git_sha="5ff710c")
                node.writer = writer
                node.writer_start_s = time.monotonic()
                node.active_case_id = cfg.case_id
                node.active_controller = cfg.controller
                node.active_run_id = writer.run_id
                node.active_repetition = cfg.repetition

                # Accept enable before post-enable callbacks
                writer.mark_enable_accepted(time.monotonic())
                time.sleep(0.01)

                # Exercise ACTUAL _state_cb and _diag_cb with real publisher payload arrays
                state_msg = types.SimpleNamespace(data=[120.0, 122.0, 108.0])
                diag_msg = types.SimpleNamespace(data=[0.01164, 0.01841, 0.012, 0.12, 0.108, 0.0])
                node._state_cb(state_msg)
                node._diag_cb(diag_msg)
                self.assertIn("rx_m", node.latest["state"])
                self.assertIn("rx_m", node.latest["diag"])

                for i in range(10):
                    node.latest["cam"] = {"rx_m": time.monotonic(), "stamp": time.monotonic(), "x": 0.0, "y": 0.0, "yaw": 0.0}
                    node._sample_csv_tick()

                writer.finalize(status=TrialState.COMPLETED, completed_laps=3.0)
                valid, errs = validate_trial_bundle(tdir)
                self.assertTrue(valid, f"Real callback end-to-end bundle should pass, got: {errs}")

                # Async stop observation: before new RPM & before disarm ack -> unknown & not done
                req_m = time.monotonic() + 0.005
                req_utc = "2026-11-27T00:00:00Z"
                pending_fut = types.SimpleNamespace(done=lambda: False, result=lambda: None)
                ev_pre, done_pre = node.observe_stop_evidence(req_m, req_utc, pending_fut)
                self.assertFalse(done_pre)
                self.assertIsNone(ev_pre.physical_stop_observed)
                self.assertIsNone(ev_pre.disarm_ack_received)

                # After disarm ack + fresh post-stop zero RPM via actual _state_cb -> done & persisted
                time.sleep(0.01)
                node._state_cb(types.SimpleNamespace(data=[0.0, 0.0, 0.0]))
                ok_fut = types.SimpleNamespace(done=lambda: True, result=lambda: types.SimpleNamespace(success=True))
                ev_post, done_post = node.observe_stop_evidence(req_m, req_utc, ok_fut)
                self.assertTrue(done_post)
                self.assertTrue(ev_post.disarm_ack_received)
                self.assertTrue(ev_post.physical_stop_observed)
                self.assertTrue(ev_post.sample_after_stop_request)
                m_updated = persist_stop_evidence(tdir, ev_post)
                self.assertTrue(m_updated["stop_evidence"]["disarm_ack_received"])
                self.assertTrue(m_updated["stop_evidence"]["physical_stop_observed"])
        finally:
            for n, old in saved.items():
                if old is None:
                    sys.modules.pop(n, None)
                else:
                    sys.modules[n] = old


if __name__ == "__main__":
    unittest.main()
