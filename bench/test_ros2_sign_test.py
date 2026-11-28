#!/usr/bin/env python3
"""Offline unit tests for ros2_sign_test.py (zero ROS2/serial/hardware motion)."""

import math
import unittest

import ros2_sign_test as st


class TestRos2SignTest(unittest.TestCase):
    def test_default_params_safe_and_no_wheel_reversal(self) -> None:
        info = st.validate_sign_test_params(0.08, 0.25, 1.5)
        self.assertGreater(info["v_left_mps"], 0.0)
        self.assertGreater(info["v_right_mps"], 0.0)
        self.assertAlmostEqual(info["expected_w_serial_rad_s"], -0.25)
        self.assertAlmostEqual(info["nominal_arc_m"], 0.12)
        self.assertAlmostEqual(info["nominal_delta_yaw_rad"], 0.375)

    def test_rejects_excessive_speed_duration_or_wheel_reversal(self) -> None:
        with self.assertRaises(ValueError):
            st.validate_sign_test_params(0.15, 0.25, 1.5)  # v > 0.12
        with self.assertRaises(ValueError):
            st.validate_sign_test_params(0.08, 0.50, 1.5)  # w > 0.40
        with self.assertRaises(ValueError):
            st.validate_sign_test_params(0.08, 0.25, 2.5)  # duration > 2.0
        with self.assertRaises(ValueError):
            st.validate_sign_test_params(0.01, 0.30, 1.5)  # wheel reversal

    def test_sign_evaluation_pass_ccw(self) -> None:
        ev = st.evaluate_sign_agreement(
            w_ros_cmd=0.25,
            robot_cmd_w_samples=[-0.25, -0.25, 0.0],
            cam_yaw_start=1.55,
            cam_yaw_end=1.90,
            ekf_yaw_start=1.55,
            ekf_yaw_end=1.89,
            odom_raw_w_samples=[0.20, 0.24, 0.23],
            stop_observed=True,
        )
        self.assertTrue(ev.passed)
        self.assertTrue(ev.bridge_sign_ok)
        self.assertTrue(ev.camera_sign_ok)
        self.assertTrue(ev.ekf_sign_ok)
        self.assertTrue(ev.odom_raw_sign_ok)

    def test_sign_evaluation_fails_on_inverted_camera_or_unconfirmed_stop(self) -> None:
        ev_inv = st.evaluate_sign_agreement(
            w_ros_cmd=0.25,
            robot_cmd_w_samples=[-0.25, -0.25],
            cam_yaw_start=1.55,
            cam_yaw_end=1.20,  # turned CW instead of CCW!
            ekf_yaw_start=1.55,
            ekf_yaw_end=1.21,
            odom_raw_w_samples=[-0.22, -0.21],
            stop_observed=True,
        )
        self.assertFalse(ev_inv.passed)
        self.assertFalse(ev_inv.camera_sign_ok)

        ev_nostop = st.evaluate_sign_agreement(
            w_ros_cmd=0.25,
            robot_cmd_w_samples=[-0.25, -0.25],
            cam_yaw_start=1.55,
            cam_yaw_end=1.90,
            ekf_yaw_start=1.55,
            ekf_yaw_end=1.89,
            odom_raw_w_samples=[0.22],
            stop_observed=False,
        )
        self.assertFalse(ev_nostop.passed)
        self.assertFalse(ev_nostop.stop_observed)

    def test_wrap_angle_across_pi_boundary(self) -> None:
        ev = st.evaluate_sign_agreement(
            w_ros_cmd=0.25,
            robot_cmd_w_samples=[-0.25],
            cam_yaw_start=3.05,
            cam_yaw_end=-2.90,  # +0.333 rad across +pi/-pi
            ekf_yaw_start=3.05,
            ekf_yaw_end=-2.91,
            odom_raw_w_samples=[0.22],
            stop_observed=True,
        )
        self.assertTrue(ev.passed)
        self.assertGreater(ev.camera_delta_yaw_rad, 0.30)


if __name__ == "__main__":
    unittest.main()
