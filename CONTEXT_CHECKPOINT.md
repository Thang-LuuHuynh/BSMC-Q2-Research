# CONTEXT_CHECKPOINT — Q2 ABSMC Strategic State

Last updated: 2026-11-28, Asia/Ho_Chi_Minh.

This file is the durable strategic checkpoint for the Q2 research project. Read
`AGENTS.md` first. Use `HANDOFF.md` for the older Ubuntu/repository handoff,
`BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md` for the servo-identification handoff, and
the reports linked below for raw evidence. Do not copy credentials into this
file.

## 1. Operating model

- Codex is the strategic coordinator. It retains research context, architecture,
  controller-theory decisions, experiment scope, and final decision authority.
- Antigravity is the tactical coordinator. It owns complete assigned work
  packages, may coordinate DeepSeek and Claude, edits/debugs/tests within scope,
  writes the detailed report, and updates this checkpoint when a technical
  decision changes.
- DeepSeek and Claude are workers/reviewers managed by Antigravity for tactical
  work. Claude remains the preferred independent reviewer for control theory,
  experiment validity, and paper claims.
- Worker details stay in the workspace or `.orca_reports/`. Antigravity sends
  Codex one final message of at most 100 tokens in this format:

  ```text
  TASK:
  STATUS: DONE / FAILED / BLOCKED
  RESULT:
  REPORT_PATH:
  DECISION_REQUIRED: NONE or one concrete issue
  ```

- Codex intervenes when architecture or control-law changes are proposed, a
  technical conflict remains unresolved, physical results contradict the
  research hypothesis, or hardware/data safety is at risk.

## 2. Research objective and evidence boundary

- Objective: validate the proposed ABSMC for a differential-drive AMR under
  nominal and payload conditions, then collect reproducible physical trajectory
  data suitable for the Q2 paper.
- Primary physical comparison remains ABSMC versus BSMC-Fixed. Backstepping and
  matched ablations may be retained where the paper design requires them.
- The next physical gate is the first unloaded Circle pilot using the
  `Circle_Commissioning` profile. The paper campaign has not started.
- Current N/E1.5 step data characterize effective closed-loop wheel/servo
  response. They are not mechanical plant identification and must not be reduced
  to one FOPDT time constant.
- MATLAB is the regression/sensitivity reference. ROS2 offline agreement and
  certificates are implementation evidence. Hardware tracking evidence begins
  only with controlled physical trajectory runs.

## 3. Current system architecture

```text
Camera 192.168.100.56:554, main stream 1280x720
        -> camera_circle_square -> /odom_camera (~20 Hz)
ESP32 Base USB <-> ESP-NOW <-> ESP32 Rover <-> STM32
        -> robot_serial_bridge -> /robot_state (~20 Hz)
/odom_camera + /odom_raw + /imu/data
        -> custom_ekf_node -> /odometry/filtered (~20 Hz)
/odometry/filtered
        -> absmc_circle (25 Hz, explicitly enabled)
        -> /absmc/candidate_cmd in shadow mode
        -> explicit remap/relay to /cmd_vel only for an authorized physical run
/cmd_vel -> robot_serial_bridge -> serial command to STM32
```

- ROS2 workspace: `/home/thang/Q2/Code_moi_nhat` on native ext4, ROS2 Humble.
- Stable Base port:
  `/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0`.
- Camera credentials must come from environment variables or a local untracked
  environment file. Some legacy/local camera sources still contain hardcoded
  fallbacks and must not be committed or quoted in reports.
- ROS convention uses positive angular velocity for left/CCW. The serial bridge
  currently uses `angular_scale=-1.0`; physical sign agreement still requires a
  supervised small-turn test.

## 4. Controller architecture and decisions

- ABSMC code:
  - `Code_moi_nhat/src/amr_control/amr_control/absmc_controller.py`
  - `Code_moi_nhat/src/amr_control/amr_control/ros2_legacy_adapter.py`
  - `Code_moi_nhat/src/amr_control/amr_control/absmc_circle.py`
- The Circle reference remains radius `1.0 m`, angular speed `0.108 rad/s`,
  nominal linear speed `0.108 m/s`, with the centre one metre left of the initial
  robot heading for positive angular speed.
- The new controller replaces the legacy radius-correction heuristics with the
  repaired ABSMC law and projected adaptive switching amplitudes `Kh1`, `Kh2`.
  Feed-forward desired yaw along the circle remains present.
- Keep the current structure and `Circle_Commissioning` gains for the first
  physical pilot. Do not scale gains from measured `t63/t90` values.
- `Circle_Commissioning` is a conservative hardware commissioning profile, not
  the published MATLAB Circle gain set. Record its exact profile name in every
  manifest.
- Current ABSMC node limits are `v_max=0.18 m/s`, `w_max=0.80 rad/s`, with wheel
  reversal prevention. Repository safety ceilings remain `0.22 m/s` and
  `0.80 rad/s`. The bridge defaults are looser (`0.25`, `0.90`), so the approved
  controller/profile must remain the active limiting layer until a separately
  approved bridge-bound change is made.
- Change gains only after repeatable physical tracking error is shown with the
  same profile and after sign, bias, timing, saturation, bridge, servo, and load
  causes are excluded. Any new profile requires MATLAB/replay/bound checks and a
  versioned comparison against the unchanged baseline.

## 5. Confirmed physical parameters and servo datasets

- Measured unloaded vehicle mass: `m0=1.899 kg`.
- E1.5 configuration: total `3.399 kg`, using 1.0 kg + 0.5 kg stacked coaxially,
  payload COM offset `+5 cm` forward.
- Left wheel calibration factor: `1.22`.
- N collection:
  `/home/thang/exp_logs/20261127_133540_N_running_steps_collection/`.
  It contains 5 Tv runs and 3 runs in each yaw direction. One Tv step-up is
  excluded because its warmup did not settle; its raw log is preserved.
- E1.5 collection:
  `/home/thang/exp_logs/20261127_143109_E1p5_running_steps_collection/`.
  All 11 runs are valid: 5 Tv, 3 Tw+, 3 Tw-. Joint report:
  `JOINT_FINAL_REPORT_ANTIGRAVITY_CLAUDE.md`.
- E1.5 headline results:
  - Tv `t63` up/down approximately `0.176/0.214 s`, with substantial
    overshoot/undershoot.
  - Tw+ `t63` approximately `1.90 s`, gain approximately `1.19`.
  - Tw- `t63` approximately `0.83 s`, gain approximately `0.93`.
  - Direction and transition must remain separate in models and paper tables.
- Raw archives and SHA-256 checksums exist locally on ext4. Offline mirroring is
  still pending when an external target is mounted.

## 6. Important failures and lessons

- A prior batched forward sequence reached a wall. Physical tests are therefore
  one finite run at a time. Repositioning and clearance are reconfirmed before
  every run. No unattended batches.
- Earlier apparent Tv/Tw first-order constants near `0.1 s` were rejected because
  sampling, filtering, stiction, overshoot, transition dependence, and direction
  asymmetry made them unsuitable as plant constants.
- Gyro bias changed between sessions. Session-specific stationary calibration is
  required after reset/session changes. Never apply the old E1.5 bias blindly.
- A partial serial line caused a false telemetry-gap abort. The durable E1.5
  launcher uses buffered line assembly and preserves aborted logs.
- The initial ROS bridge watchdog and shutdown sent `CMD,0,0`, which did not reset
  STM32 PID integrators. On 2026-11-28 the host bridge was changed to send the
  real `STOP\r\n` frame on reconnect, timeout, and shutdown. STM32 firmware was
  not changed.
- The initial paper logger interpreted ABSMC Float64 diagnostics as legacy BSMC
  Float32 fields. It was corrected to store six explicit ABSMC fields.
- The dashboard's ESP-NOW quality panel was removed at the user's request. It now
  shows trajectory, command velocities, and tracking errors.
- On 2026-11-28 during the first physical Circle N attempt
  (`20261128_112804_circle_N_absmc_pilot03`), a **right-wheel encoder
  channel/polarity hardware fault** was uncovered: `rpm_r_x10` never reported a
  positive value (`pos_count = 0`, `min = -1466`, `max = 0`), whereas on
  2026-11-27 forward motion produced positive counts on both wheels (`+486`).
  Negative/dropped right-encoder feedback caused STM32's inner wheel PID to
  overdrive/spin (`~2.1 rad/s` CW) and coincided with a `587 ms` ESP-NOW packet
  gap, triggering the host `0.45 s` `watchdog_robot_state_stall`, `STOP\r\n`,
  and confirmed `RPM = 0`. ABSMC (`Circle_Commissioning`), camera (`<= 65 ms`
  age), and EKF behaved properly; do not alter controller gains for this
  hardware fault.

## 7. Software preflight completed on 2026-11-28

- Camera network and RTSP are confirmed at `192.168.100.56:554`; main stream is
  `1280x720`. `.57` is not the active camera.
- `/odom_camera` and `/odometry/filtered` run near 20 Hz.
- Ten-second stationary probe showed very small camera/EKF position and yaw
  variation. Both wheel RPM values remained zero.
- `/robot_state` runs near 20 Hz.
- ABSMC shadow publishes `/absmc/candidate_cmd` near 25 Hz. No automatic path
  connects this topic to `/cmd_vel`.
- Logger dry-run v3 recorded odometry, camera, desired trajectory, tracking
  error, candidate command, raw robot state, and all six ABSMC diagnostic fields.
- `colcon test --packages-select amr_control` passed 39/39 tests.
- `robot_serial_bridge.py` STOP regression test passed.
- Software preflight was jointly reviewed with Claude and is PASS.

Current modified files requiring preservation/review before Git sync:

- `Code_moi_nhat/src/amr_control/amr_control/robot_serial_bridge.py`
- `Code_moi_nhat/src/amr_control/amr_control/paper_data_logger.py`
- `Code_moi_nhat/src/amr_control/amr_control/paper_dashboard.py`
- `Code_moi_nhat/src/amr_control/test/test_robot_serial_bridge_stop.py`

## 8. Current physical gate and exact next task

- **Gate 1 (Signed-turn test) completed on 2026-11-28**:
  `20261128_111832_sign_test_N_ccw_r02` verified end-to-end ROS/serial/camera/EKF
  sign agreement (`/cmd_vel` `+0.25` -> `/cmd_vel_robot` `-0.25` -> `/odom_raw`
  `+0.258 rad/s`, `/odom_camera` and `/odometry/filtered` both `+0.4211 rad` CCW,
  `stop_observed = true`).
- **Right-wheel encoder fault diagnosed & repaired on 2026-11-28**:
  `20261128_112804_circle_N_absmc_pilot03` halted safely at `11.34 s` via
  `watchdog_robot_state_stall` (`stop_observed = true`) due to right-encoder
  open/sign fault (`rpm_r_x10 <= 0`, jointly verified with Claude
  `msg_150bd4b78f3a`). After reseating the right encoder connection and resetting
  STM32, lifted-wheel check `20261128_114130_lifted_wheel_encoder_check_r02`
  confirmed matching positive counts on both wheels (`+249` vs `+243`, `0`
  negative, `stop_observed = true`).
- **Gate 2 — Unloaded ABSMC Circle N Commissioning Pilot PASSED on 2026-11-28**:
  `20261128_114326_circle_N_absmc_pilot04` (`Circle_Commissioning` unchanged,
  `v_max = 0.18 m/s`, `w_max = 0.80 rad/s`, `prevent_wheel_reversal = True`)
  completed **`359.41°`** in `58.92 s` active motion (`62.166 s` armed, `1551`
  commands) with **`1.22 cm` steady-state EKF RMSE** (`1.84 cm` overall),
  **`1.48 cm` steady-state camera-direct RMSE** (`2.05 cm` overall), **`0.0%`
  saturation**, `0` negative wheel counts, `max_camera_age = 78.6 ms`,
  `max_robot_state_age = 115.1 ms`, and `stop_observed = true` (`RPM = 0, 0`).
  - Report: `/home/thang/Q2/.orca_reports/circle_n_commissioning_20261128.md`
  - Archive: `/home/thang/exp_logs/20261128_114326_circle_N_commissioning_complete.tar.gz`
    (SHA-256: `b70bec9529430421cb64843493ed7ae0b50d1a2951c82c6218cfc4c6c0dd62b8`)

Next gate (Strategic Coordinator decision + explicit per-run operator approval):
- **Claude independent final sign-off on `pilot04` COMPLETED (`ctx_05b3abc2ad82` /
  `msg_3481fdcaf963`: Unloaded ABSMC Circle Commissioning PASS)**.
- **Controlled 2-lap A/B gain-tuning runs completed on 2026-11-28 (N & E1.5,
  with Claude + DeepSeek reviews; `circle_commissioning` baseline preserved
  untouched)**:
  - `V2` (`circle_v2_damped_load`: `phi1=0.06, phi2=0.12, gamma=1.0, K2_bar=0.08`):
    `20261128_125633_circle_N_absmc_v2_2lap_r04` (`706.6°`, Lap 2 `RMSE_pos=2.18 cm`,
    `e_theta=2.29°`, `w_pp=0.146 rad/s`, `Kh2` pinned `36.4%`, `0%` sat, `stop_observed=true`).
  - `V3` (`circle_v3_tight_v_smooth_w`: `phi1=0.025, gamma1=1.5` + V2 yaw):
    `20261128_130841_circle_N_absmc_v3_2lap_r01` (`706.2°`, Lap 2 `RMSE_pos=1.65 cm`,
    `e_x=-0.91 cm, e_y=+1.19 cm`, `e_theta=3.10°`, `w_pp=0.259 rad/s`, `0%` sat, `stop_observed=true`).
    Exposed persistent `~0.28 Hz` ripple from high nominal `k2=12.85, k3=4.69` vs real `Tw` lag.
  - `V4` (`circle_v4_servo_matched`: `k1=0.35, k2=6.0, k3=2.0, mu=0.05, gamma1=1.5,
    gamma2=1.0, rho=0.05, phi1=0.025, phi2=0.12, K1_bar=0.025, K2_bar=0.08`):
    - **Unloaded N**: `20261128_132051_circle_N_absmc_v4_2lap_r02` (`706.2°`, Lap 2
      `RMSE_pos=2.18 cm` [EKF] / `2.53 cm` [Cam], `e_x=-0.87 cm, e_y=+1.86 cm`,
      `e_theta=1.68°`, `w_pp=0.066 rad/s` [-82% vs baseline], `Kh2` pinned `20.1%`,
      startup bulge eliminated, `0%` sat, `0` neg RPM, `stop_observed=true`; beats
      Paper 1 `Compensated BSMC` `3.05 cm` / `1.78°` descriptively on N).
    - **E1.5 validation (`3.399 kg`, `+5 cm` fwd)**:
      `20261128_134021_circle_E1p5_absmc_v4_2lap_val01` (`705.9°`, Lap 2
      `RMSE_pos=4.68 cm` [EKF] / `4.78 cm` [Cam], `max=10.37 cm`, `e_x=-0.47 cm`,
      `e_y=+4.33 cm` outward radial understeer, `e_theta=5.18°`, `w_pp=0.280 rad/s`
      at `~0.12-0.14 Hz`, `Kh2` pinned `68.4%`, `0%` sat, `0` neg RPM, `stop_observed=true`).
      *Provenance note*: `manifest.json` in `134021` recorded default `"N_unloaded_1.899kg"`
      for `configuration` while `operator_confirmation` and `e1p5_v4_2lap_val01_metrics.json`
      record E1.5 (`3.399 kg`).
- **Joint Claude (`msg_2f26af48b9a9`) + DeepSeek (`msg_150328f4e85f`) verdict**:
  Do NOT lock `V4` as final Q2 profile yet. Next priority: (1) run 1 clean 2-lap
  `BSMC-Fixed` benchmark on E1.5 (`3.399 kg`) to quantify the true load/caster
  understeer baseline, (2) add `--configuration` metadata flag to
  `bench/run_circle_n_pilot.py` and save formal V4 `Omega_W` certificate JSON,
  (3) decide between fixed radial/caster calibration vs cross-load redesign (`V4-L`)
  before locking one fixed profile for Exp-1 (`N, C1.0, C1.5, E1.5`). Figure-eight
  and square remain uncommissioned.

## 9. Pending research work

- Complete the supervised sign test and first Circle N pilot.
- Review pilot tracking, saturation, coverage, recovery, command activity, and
  STOP evidence before deciding whether another run is justified.
- Run the approved paper experiment matrix only after Circle commissioning.
  Figure-eight and square remain conditional because their ABSMC profiles/nodes
  are not physically commissioned.
- Mirror immutable N/E1.5 archives to offline storage.
- Remove hardcoded credential fallbacks from local camera code before any commit
  or sharing operation, without writing credentials into Git history.
- Preserve and later commit/push the verified host-side preflight changes on an
  approved Ubuntu branch. Never force-push `main`.

## 10. Rejected or deferred approaches

- Do not replace the vehicle model with a single N or E1.5 FOPDT time constant.
- Do not tune ABSMC gains from one physical run or compensate a sign/bias/bridge
  problem by increasing gain, PWM, or bounds.
- Do not use the ROS1 camera file in `/home/thang/Q2/camera/` for the ROS2 paper
  pipeline. Use the ROS2 `camera_circle_square` profile and distorted-domain
  `floor_homography.yaml` for Circle.
- Do not treat simulated Lyapunov/certificate results as automatic hardware
  certification.
- Do not run Square/Eight or multi-run paper batches before Circle commissioning.

## 11. Source-of-truth links

- Safety and repository rules: `/home/thang/Q2/AGENTS.md`
- Historical Ubuntu/repository handoff: `/home/thang/Q2/HANDOFF.md`
- Servo handoff: `/home/thang/Q2/BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md`
- E1.5 joint report:
  `/home/thang/exp_logs/20261127_143109_E1p5_running_steps_collection/JOINT_FINAL_REPORT_ANTIGRAVITY_CLAUDE.md`
- ABSMC theory: `BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md`
- Hardware integration theory:
  `BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md`

