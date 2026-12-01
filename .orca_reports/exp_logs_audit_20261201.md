# Read-Only Audit of `~/exp_logs` (2026-12-01)

**Auditor**: Antigravity (`term_98504243-bdbe-45e6-a056-4eeb57481851`)
**Scope**: Read-only inventory & uniform CSV re-analysis of `~/exp_logs` (100 directories total: 2026-11-27 Step-ID, 2026-11-28 Circle N/E1.5 commissioning & A/B, 2026-12-01 E1.5/N ABSMC vs BSMC-Fixed & speed sweep). **No robot motion.**

---

## 1. High-Level Inventory (`~/exp_logs`, 100 directories)
- **2026-11-27 Step-ID (`55` dirs)**:
  - Unloaded `N` (`1.899 kg`): running steps collection (`20261127_133540_N_running_steps_collection`).
  - Loaded `E1.5` (`3.399 kg`, `+5 cm` fwd COM): 11/11 valid (`5 Tv + 3 Tw+ + 3 Tw-`), jointly signed off with Claude (`20261127_143109_E1p5_running_steps_collection`).
- **2026-11-28 & 2026-12-01 Aux / Diagnostics (`18` dirs)**:
  - Shadow preflights (`3`), Gate-1 signed-turn checks (`2`, PASS), lifted-wheel / hand-encoder checks (`9`), straight-line checks (`2`), plus legacy/ad-hoc `circle_e15/` (`2` CSVs, no manifest, 0 active rows).
- **2026-11-28 & 2026-12-01 Circle Closed-Loop Runs (`27` dirs)**:
  - **13 `finished`** (`stop_observed=True`, `negL/R=0/0` except 2-row benign deceleration ticks on `120917`), **12 `aborted`**, **2 `NO_MANIFEST`** (interrupted/killed mid-run).

---

## 2. Key Finished Pilot Results (Uniform Steady-State / Lap-2 Re-Analysis)
*Window*: Lap 2 (`second half of active motion`) for 2-lap runs (`~705°`), or `t >= 5.0 s` for 1-lap `pilot04` (`359°`). All `finished` runs below had `stop_observed=True`, `SHA256SUMS.txt` present, and `0` right-wheel encoder dropouts.

| Run ID | Load | Controller / Profile | Dur / Deg | Med `cmd_v` (m/s) | EKF RMSE / Max (cm) | Cam RMSE (cm) | Mean `ex / ey` (cm) | `e_theta` RMSE (°) | `w_pp` (rad/s) | Sat (%) | Paper Eligibility |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `20261128_114326_circle_N_absmc_pilot04` | N | ABSMC `Circle_Commissioning` | 58.9s / 359° | 0.095 | 1.26 / 2.42 | 1.51 | -0.78 / +0.24 | 5.39° | 0.369 | 0.0% | **Baseline (1-lap only)**; yaw limit cycle |
| `20261128_125633_circle_N_absmc_v2_2lap_r04` | N | ABSMC `v2_damped_load` | 115.0s / 705° | 0.096 | 2.18 / 2.96 | 2.48 | -1.60 / +1.35 | 2.27° | 0.145 | 0.0% | **A/B tuning** |
| `20261128_130841_circle_N_absmc_v3_2lap_r01` | N | ABSMC `v3_tight_v_smooth_w` | 114.9s / 705° | 0.096 | 1.65 / 2.69 | 2.07 | -0.91 / +1.19 | 3.10° | 0.259 | 0.0% | **A/B tuning** |
| `20261128_132051_circle_N_absmc_v4_2lap_r02` | N | ABSMC `v4_servo_matched` | 115.0s / 705° | 0.096 | 2.19 / 3.41 | 2.53 | -0.87 / +1.87 | 1.69° | 0.066 | 0.0% | **Eligible (N, V4, day 1)** |
| `20261201_120917_circle_N_absmc_v4_retry` | N | ABSMC `v4_servo_matched` | 115.0s / 705° | 0.095 | **1.63 / 2.06** | **1.94** | -0.93 / +1.30 | **1.31°** | **0.034** | 0.0% | **Eligible (N, V4, day 2 — cleanest N)** |
| `20261128_134021_circle_E1p5_absmc_v4_2lap_val01` | E1.5* | ABSMC `v4_servo_matched` | 114.9s / 706° | 0.100 | 4.68 / 10.37 | 4.77 | -0.48 / +4.33 | 5.17° | 0.280 | 0.0% | **Caveat**: manifest says `N_unloaded` |
| `20261201_113439_circle_E1p5_absmc_v4_guarded` | E1.5 | ABSMC `v4_servo_matched` | 114.9s / 705° | 0.100 | 4.23 / 7.04 | 4.41 | -0.55 / +4.05 | 4.30° | 0.220 | 0.0% | **Eligible (E1.5, V4, repeat 1)** |
| `20261201_115935_circle_E1p5_absmc_v4_dashboard` | E1.5 | ABSMC `v4_servo_matched` | 115.0s / 705° | 0.099 | **3.38 / 4.30** | **3.51** | -0.70 / +3.26 | **2.10°** | **0.085** | 0.0% | **Eligible (E1.5, V4, repeat 2 — best E1.5)** |
| `20261201_114233_circle_E1p5_bsmc_fixed_retry` | E1.5 | **BSMC_Fixed** (`Paper1_circle`) | 120.8s / 715° | 0.098 | **3.66 / 4.65** | **4.47** | -0.77 / +3.54 | **1.97°** | **0.095** | 0.0% | **Eligible (E1.5, BSMC-Fixed benchmark)** |

### Speed Sweep on Unloaded `N` (`circle_v4_servo_matched`, 2026-12-01)
| Run ID | Target Tag | Dur / Deg | Med `cmd_v` (m/s) | EKF RMSE / Max (cm) | Cam RMSE (cm) | `e_theta` (°) | `w_pp` (rad/s) | Sat (%) | Status / Eligibility |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `20261201_124412_..._speed0100` | `speed0100` | 125.0s / 710° | 0.088 | 1.75 / 2.38 | 2.10 | 1.50° | 0.085 | 0.0% | **Eligible (N speed sweep)** |
| `20261201_120917_..._v4_retry` | nominal (~0.10) | 115.0s / 705° | 0.095 | 1.63 / 2.06 | 1.94 | 1.31° | 0.034 | 0.0% | **Eligible (N nominal)** |
| `20261201_124132_..._speed0120_repeat2` | `speed0120` | 103.9s / 708° | 0.106 | 1.83 / 2.33 | 2.26 | 1.53° | 0.057 | 0.0% | **Eligible (N speed sweep)** |
| `20261201_125021_..._speed0150_clamped` | `speed0150_clamped` | 82.9s / 704° | 0.133 | 2.20 / 3.25 | 2.63 | 1.89° | 0.083 | **2.4%** | **Caveat**: clamped/saturated (`2.4%`) |

---

## 3. Failures & Aborts Summary (14 Non-Finished Runs — Exclude from Performance Tables, Keep in Audit Trail)
1. **Right-wheel Hall encoder hardware fault (`2` runs)**:
   - `20261128_112804_circle_N_absmc_pilot03` (`watchdog_robot_state_stall`, `negR=108`).
   - `20261201_102323_circle_E1p5_absmc_v4_repeat` (`NO_MANIFEST`, `negR=135`, `EKF=119 cm`, `sat=67.6%`).
   - *Resolved* on 2026-12-01 before `11:34`; all 7 subsequent finished runs had `negR=0`.
2. **Startup saturation guard aborts (`2` runs)**:
   - `20261201_124047_..._speed0120_retry` (aborted at `1.8 s`, `controller_saturation`).
   - `20261201_124815_..._speed0150` (aborted at `1.6 s`, `controller_saturation`).
3. **Pre-arm telemetry stale / DDS arm race (`8` runs, 0 active motion)**:
   - `20261128_112136` (empty), `112233`, `112639`, `125037`, `125323`, `125519`, `132002`, `20261201_114217`, `123838`.
4. **Interrupted mid-run (`1` run, no manifest)**:
   - `20261201_120546_circle_N_absmc_v4_dashboard` (`84.2 s / 515°`, `NO_MANIFEST`, `EKF=1.89 cm`).
5. **Ad-hoc / legacy (`circle_e15/`)**:
   - 2 CSVs with `NO_MANIFEST` and `0` active rows. Exclude.

---

## 4. Critical Metric & Provenance Caveats
1. **No `N` BSMC-Fixed run yet**: We have `E1.5` paired (`ABSMC V4` vs `BSMC-Fixed` on 2026-12-01), but **no 2-lap `BSMC-Fixed` on unloaded `N`** in `~/exp_logs`. Needed for a symmetric 2×2 (`N / E1.5` × `BSMC-Fixed / ABSMC`) paper table.
2. **Manifest metadata bug on `20261128_134021`**: `manifest.json` recorded `"configuration": "N_unloaded_1.899kg"` even though it was `E1.5` (fixed in 2026-12-01 runs, which correctly record `E1.5_total_3.399kg`). Also `manifest.json` does not log `v_ref`/`omega_ref`/`radius` directly (must be inferred from `desired_yaw` rate and `cmd_v`).
3. **E1.5 run-to-run variance**: `ABSMC V4` on E1.5 improved from `4.68 cm / 5.17°` (2026-11-28) -> `4.23 cm / 4.30°` (`113439`) -> `3.38 cm / 2.10°` (`115935`). Compare with `BSMC-Fixed` (`114233`): `3.66 cm` EKF (`4.47 cm` Cam), `1.97°`. On Camera ground-truth, `115935` ABSMC (`3.51 cm`) beats `114233` BSMC-Fixed (`4.47 cm`) by ~21%, while `113439` ABSMC (`4.41 cm`) is nearly tied with BSMC-Fixed (`4.47 cm`). More repeats (n≥3 per cell) are needed before claiming statistical superiority.
4. **Speed-sweep `speed0150_clamped` caveat**: `20261201_125021` had `2.4%` saturation (`clamped`) and `med cmd_v = 0.133 m/s` (not `0.150 m/s`), so it should be flagged as saturation-limited if reported.
5. **Steady-state window definition**: 1-lap `pilot04` uses `t >= 5 s`, whereas 2-lap runs use Lap 2 (`second half`). Always report the exact window (`Lap 2`) consistently in the paper.
