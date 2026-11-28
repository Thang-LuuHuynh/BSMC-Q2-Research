# Unloaded ABSMC Circle Commissioning — Final Execution & Verification Report (2026-11-28)

- **Tactical Coordinator**: Antigravity (reviewed independently with Claude)
- **Date**: 2026-11-28, Asia/Ho_Chi_Minh
- **Final Status**: **COMMISSIONING PILOT PASSED (`20261128_114326_circle_N_absmc_pilot04`)** — Full `359.41°` lap completed after repairing the right-wheel encoder connection and passing lifted-wheel bench verification; **`1.22 cm` steady-state EKF RMSE (`1.48 cm` camera-direct RMSE), `0.0%` controller saturation, `0` negative wheel counts, `stop_observed = true` (`RPM = 0, 0`)**.
- **Complete Immutable Archive & SHA-256**:
  - `/home/thang/exp_logs/20261128_114326_circle_N_commissioning_complete.tar.gz`
  - SHA-256: `b70bec9529430421cb64843493ed7ae0b50d1a2951c82c6218cfc4c6c0dd62b8`

---

## 1. Complete Chronology of Commissioning Runs (All Preserved Under `~/exp_logs/`)

| Run Directory | Gate / Purpose | Outcome | Key Evidence |
| --- | --- | --- | --- |
| `20261128_111712_sign_test_N_ccw_r01` | Gate 1 Sign Test (`v=0.08, w=+0.25, 1.5s`) | Zero motion (STM32 power off) | `546` rows `rpm=(0,0), gyro=0.0`; `stop_observed=true`. |
| `20261128_111832_sign_test_N_ccw_r02` | Gate 1 Retry after STM32 power-on | **Sign Agreement PASS** | `/cmd_vel` `+0.25` -> `/cmd_vel_robot` `-0.25` -> `/odom_raw` `+0.258 rad/s`, `/odom_camera` & `/odometry/filtered` both **`+0.4211 rad` (`+24.13°` CCW)**, `stop_observed=true`. |
| `20261128_112233_circle_N_absmc_pilot01` | Gate 2 Pre-arm check | Aborted pre-arm (0 motion) | `pre_arm_robot_state_stale` (1.5s DDS discovery window); fixed in `bench/run_circle_n_pilot.py`. |
| `20261128_112639_circle_N_absmc_pilot02` | Gate 2 Pre-arm check | Aborted pre-arm (0 motion) | `absmc_circle` rejected `enable` prior to first `/odometry/filtered` message; added `0.4s` enable retry. |
| `20261128_112804_circle_N_absmc_pilot03` | Gate 2 Attempt 1 (pre-repair) | **Halted at `11.34 s` by watchdog; `stop_observed=true`** | Exposed **right-wheel encoder fault** (`rpm_r_x10` `pos_count=0`, `min=-1466`, `max=0`), causing STM32 inner PID overdrive + `587 ms` ESP-NOW gap; jointly confirmed by Claude (`msg_150bd4b78f3a`). |
| `20261128_114007_lifted_wheel_encoder_check_r01` | Lifted-wheel bench check | Zero motion (STM32 needed reset after wire reseat) | `rpm=(0,0), gyro=0.0`; operator pressed STM32 `RESET`. |
| `20261128_114130_lifted_wheel_encoder_check_r02` | **Lifted-wheel encoder gate (`v=0.08, w=0, 1.5s`)** | **PASS (`16/16` positive on both wheels)** | `rpm_l_x10 = +218..+265`, `rpm_r_x10 = +217..+256` (`0` negative, `0` dropouts, started on exact same sample `+0.98 s`), `stop_observed=true`. |
| **`20261128_114326_circle_N_absmc_pilot04`** | **Gate 2 Unloaded ABSMC Circle N Pilot (`Circle_Commissioning`)** | **PASS (`status=finished`, `stop_observed=true`)** | Full **`359.41°`** circle in `58.92 s` active (`62.166 s` armed, `1551` `/cmd_vel` msgs), **`1.22 cm` steady-state RMSE**, **`0.0%` saturation**, **`0` negative RPMs**. |

---

## 2. Headline Metrics — `20261128_114326_circle_N_absmc_pilot04`

- **Profile & Bounds**: Unchanged `Circle_Commissioning`, `v_max = 0.18 m/s`, `w_max = 0.80 rad/s`, `prevent_wheel_reversal = True`, `R = 1.0 m`, `v_ref = 0.108 m/s`, `w_ref = +0.108 rad/s`.
- **Plot**: `/home/thang/exp_logs/20261128_114326_circle_N_absmc_pilot04/pilot04_commissioning_summary.png`
- **Metrics JSON**: `/home/thang/exp_logs/20261128_114326_circle_N_absmc_pilot04/pilot04_metrics.json`

| Metric | Value | Assessment |
| --- | --- | --- |
| Armed / Active motion duration | `62.166 s` / `58.920 s` (`1474` active rows @ 25 Hz) | Complete 1-lap horizon |
| Angular coverage around circle center | **`359.41°`** | Full `2π` circle completed |
| Position RMSE (EKF vs Desired, all / `t >= 10 s`) | **`1.84 cm`** / **`1.22 cm`** (`max = 2.42 cm` after `10 s`) | Excellent tracking |
| Position RMSE (Camera AprilTag vs Desired, all / `t >= 10 s`) | **`2.05 cm`** / **`1.48 cm`** | Direct ground-truth agreement |
| Heading RMSE (`e_theta`, all / `t >= 10 s`) | **`0.0923 rad` (`5.29°`)** / **`0.0950 rad` (`5.44°`)** | Stable tangent alignment |
| Controller saturation (`absmc_controller_saturated`) | **`0.0%`** (`v_cmd`: `0.002..0.165 m/s`; `w_cmd`: `-0.082..+0.287 rad/s`) | Wide margin inside `0.18 / 0.80` |
| Adaptive gains `Kh1` / `Kh2` (`min -> end / max`) | `Kh1: 0.0113 -> 0.0250`; `Kh2: 0.0179 -> 0.1000` | Bounded projection (`K_bar`) verified |
| Wheel speeds (`RPM_L` / `RPM_R`, `rpm_r_neg_count`) | `L: mean 31.21 (max 59.3)`, `R: mean 25.81 (max 46.7)`, **`neg = 0`** | Zero wheel reversal, zero encoder fault |
| Max telemetry staleness (`camera_age_s` / `robot_state_age_s`) | **`78.6 ms`** / **`115.1 ms`** | Zero dropouts or brownouts |
| Post-run `STOP\r\n` & `RPM = 0` | `stop_observed = true`, `last_robot_state = [0.0, 0.0, 0.0]` | Clean stop verified |

---

## 3. Conclusion & Next Strategic Gate

1. **Unloaded ABSMC Circle Commissioning (`Circle_Commissioning`) is COMPLETE and PASSES** with `1.22 cm` steady-state EKF RMSE (`1.48 cm` camera RMSE), `0.0%` command saturation, `359.41°` coverage, and verified `STOP\r\n` -> `RPM = 0`, with **zero changes** to controller law, gains, firmware, calibration (`1.22`), or safety bounds.
2. **Independent Final Verification (Claude, `ctx_05b3abc2ad82` / `msg_3481fdcaf963`)**: Independently recomputed all raw CSV metrics (`lifted_wheel_r02`: `16/16` positive on both wheels, `0` negatives; `pilot04`: `359.41°` coverage, `1.84 / 1.22 cm` EKF RMSE, `2.05 / 1.48 cm` camera RMSE, `0.0%` saturation, bounded `Kh1=0.01134..0.025` & `Kh2=0.01790..0.100`, `1449` positive right counts & `0` negatives, telemetry maxima `78.6 / 115.1 ms`, `stop_observed = true`) and signed off **Unloaded ABSMC Circle Commissioning PASS**.
3. **Gain retention recommendation**: `Circle_Commissioning` already achieves `~1.2–1.5 cm` steady-state circle tracking with `0%` saturation on physical hardware; no gain retuning is needed before proceeding to Strategic Coordinator review for the approved Circle experiment campaign.
