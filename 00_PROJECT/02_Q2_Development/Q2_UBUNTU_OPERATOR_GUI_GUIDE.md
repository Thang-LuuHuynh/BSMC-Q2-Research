# Q2 Ubuntu 22.04 ROS 2 Operator GUI — Setup, Bench Checks & Limitations

## 1. Files Implemented / Updated (No Gain, Safety-Limit, or Firmware Changes)
- `info/Paper1-main/Paper1-main/src/amr_control/amr_control/q2_operator_core.py`: Pure-Python state machine (`IDLE → CASE_SELECTED → PREPARED → RECORDING_ARMED → RUNNING → COMPLETED/ABORTED`), confirmed payload catalog (`N`, `C1.5`, `E1.5`, optional `C1.0` with exact $J_p$), legacy auto-start controller flags, `SensorHealth` preflight & runtime fault/conflict checks, separate `LapProgressTracker` & `SessionProgressTracker`, `TrialArtifactWriter` (unified 25 Hz CSV + `trial_manifest.json` + SHA-256), and `validate_trial_bundle`.
- `info/Paper1-main/Paper1-main/src/amr_control/amr_control/q2_operator_gui.py`: Ubuntu 22.04 ROS 2 Humble + Tkinter + Matplotlib `TkAgg` Operator GUI with correct Circle XY reference, `/odom_camera` default, `/robot_state` RPM/gyro, `/absmc/diagnostics` (`Float64MultiArray`), `/cmd_vel` publisher-conflict alarm (`>1`), 4 physical interlocks + `"robot ready"` gate, and always-enabled `PAUSE / E-STOP` (`Esc`).
- `info/Paper1-main/Paper1-main/src/amr_control/amr_control/paper_dashboard.py`: Minimal 2-bug fix (`camera_topic` default changed to `/odom_camera`; `trajectory_mode` default `"raw"` so Circle plots actual `/desired_trajectory` instead of a square bounding box).
- `info/Paper1-main/Paper1-main/src/amr_control/setup.py`: Registered console script `q2_operator_gui = amr_control.q2_operator_gui:main`.
- `info/Paper1-main/Paper1-main/src/amr_control/test/test_q2_operator_gui.py`: 8 offline & real-CSV-replay unit tests.

## 2. Ubuntu 22.04 Invocation (Native `ext4` Only)
```bash
# 1. Build amr_control on native ext4 (never NTFS)
cd ~/amr_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select amr_control --symlink-install
source install/setup.bash

# 2. Persistent background stack (separate Orca terminals, zero motion)
ros2 run amr_control robot_serial_bridge
ros2 run amr_control state_bridge
ros2 run amr_control custom_ekf_node --ros-args --params-file ~/amr_ws/src/amr_control/config/custom_ekf.yaml
ros2 run amr_control camera_circle_square

# 3. Launch Operator GUI (read-only until operator completes Steps 1-3)
ros2 run amr_control q2_operator_gui
```

## 3. Mandatory Wheels-Off-Ground Bench Checklist (Before Any Floor Trial)
1. **Shadow Mode First (`remap_absmc_to_cmd_vel = unchecked`):** Run `absmc_circle` on `/absmc/candidate_cmd`, verify `/absmc/diagnostics` (`Kh1, Kh2, sat`) updates at 25 Hz and wheels stay stationary.
2. **E-STOP & Interlock Verification:** Press `PAUSE / E-STOP` (or `Esc`), verify `/pause_control=true`, `/absmc_circle/enable=false`, zero `Twist`, and truthful `ABORTED` status in `trial_manifest.json`.
3. **Conflicting Publisher & Stale EKF Check:** Verify `Preflight` blocks start if `/odom_camera` age `> 0.30 s`, `/odometry/filtered` age `> 0.15 s`, or `/cmd_vel` has `> 1` external publisher.
4. **Sign & Direction Check (Wheels Off Ground):** Only with explicit operator authorization, check `angular_scale = -1.0` in `robot_serial_bridge` and confirm wheel direction matches ROS CCW-positive convention.

## 4. Explicit Limitations (Truthfully Documented)
- **No firmware or bridge edits:** `robot_serial_bridge.py` still sends `CMD,0.0000,0.0000\r\n` instead of `STOP\r\n` on watchdog/shutdown; STM32 `pid.integral` wind-down requires operator awareness until explicitly approved to patch.
- **No gain or safety-limit changes:** `absmc_circle.py` keeps `Circle_Commissioning` (`Kbar1=0.025, Kbar2=0.10, v_max=0.18, w_max=0.80`); on `E1.5`, monitor `Kh2` saturation in Panel 4.
- **No live ROS 2 / Tkinter GUI smoke test on Windows:** `q2_operator_core.py` is verified via 8 offline & real-CSV-replay unit tests on Windows; `q2_operator_gui.py` syntax is verified via `py_compile`, while live `rclpy` + `TkAgg` display + `ros2 bag record` subprocess execution must be bench-verified on Ubuntu 22.04 before floor runs.
