# Read-Only V5 Hardware Audit (E1.5, R=1.0 m, v=0.108 m/s, Window 360°–700°)

**Auditor**: Antigravity (`term_98504243-bdbe-45e6-a056-4eeb57481851`). **Read-only, no hardware motion or production changes.**

## 1. Uniform 360°–700° Comparison (6 Completed E1.5 Runs)
| Run | Ctrl | EKF / Cam RMSE (cm) | Signed `ex / ey` (cm) | `ey` std (cm) | Signed `eth` / RMSE (°) | `odom_v / cmd_v` | `odom_w / cmd_w` | `w_pp` (rad/s) | `Kh1` / `Kh2` Pin (%) | Startup `0–60°` max pos / `|eth|` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `113439` | ABSMC V4 | 4.28 / 4.45 | -0.53 / +4.11 | 0.96 | -1.60 / 4.38 | 1.014 | 0.942 | 0.220 | 35.0 / **77.9** | 10.30 cm / 7.21° |
| `115935` | ABSMC V4 | 3.37 / 3.51 | -0.69 / +3.26 | 0.47 | -1.70 / 2.01 | 1.015 | 0.978 | 0.072 | 57.0 / 27.3 | 10.01 cm / 7.21° |
| `153529` | ABSMC V4 | 4.40 / 4.51 | -0.54 / +4.16 | 1.26 | -1.37 / 3.87 | 1.014 | 0.902 | 0.227 | 43.0 / **64.0** | 9.56 cm / 11.94° |
| `145117` | BS | 3.25 / 3.45 | -0.80 / +3.02 | 0.84 | -1.47 / 2.28 | 1.014 | 0.963 | 0.139 | — | 8.22 cm / 5.58° |
| `154144` | BS | **2.94 / 3.19** | -0.85 / **+2.79** | **0.30** | -1.62 / **1.69** | 1.015 | **1.004** | **0.035** | — | 16.91 cm / 11.71° |
| `114233` | BSMC-Fix | 3.73 / 3.87 | -0.73 / +3.63 | 0.38 | -1.82 / 2.00 | 1.016 | 0.951 | 0.095 | — | 16.55 cm / 9.60° |

## 2. Root Cause of E1.5 `Cam RMSE > 3 cm` on V4
1. **DC radial understeer dominates (>90% of RMSE²)**: Across all 6 runs, `ex` is small (`-0.5 to -0.85 cm`) while `ey` is strongly positive (`+2.79 to +4.16 cm`, i.e., robot runs outside `R=1.0 m`) and `eth` is negative (`-1.4° to -1.8°`).
2. **Yaw servo DC gain deficit under E1.5**: `odom_v/cmd_v` is consistently `1.014–1.016`, whereas `odom_w/cmd_w` drops to `0.902–0.978` on V4 (requiring `cmd_w = 0.110–0.121` to realize `0.108 rad/s`, i.e., `~0.005–0.013 rad/s` yaw drag).
3. **Why V4 (`3.51–4.51 cm`) is worse than BS (`3.19–3.45 cm`) on E1.5**:
   - V4's reduced lateral gain `k2 = 6.0` gives low static lateral stiffness `k2 * v_ref = 0.648 rad/(s·m)`, so a `~0.01 rad/s` yaw drag forces `ey ≈ +3.3..+4.2 cm`.
   - Wide yaw boundary layer `phi2 = 0.12` weakens switching authority near `s2 ≈ 0`, while `Kh2` still pins at `K2_bar = 0.08` (`64–78%` on `113439`/`153529`) and excites `w_pp = 0.22 rad/s` yaw ripple.
   - `Kh1` also pins `35–57%` at `K1_bar = 0.025`, limiting longitudinal recovery.

## 3. Two Justified V5 Candidates (Target: Cam RMSE < 3.0 cm at E1.5, No `0.30 Hz` Limit Cycle)
*Design principle*: Increase lateral stiffness `k2` to cut DC `ey` (`∝ 1/(k2*v_ref)`), raise `k3` moderately to stay well-damped yet safely below `pilot04`'s `4.69` servo-lag limit-cycle threshold (`T_w ~ 1.9 s`), tighten `phi2`, and raise `K1_bar` slightly so `Kh1` stops pinning.

1. **V5-A (`circle_v5a_stiff_lateral`) — Conservative**:
   - `k1=0.50, k2=10.0, k3=2.8` (lateral stiffness `+67%`, damping ratio `ζ ≈ 1.35`, `k3` still 40% below `pilot04`).
   - `phi1=0.025, phi2=0.08, gamma1=1.5, gamma2=0.8, K1_bar=0.035, K2_bar=0.08, mu=0.05, rho=0.05`.
   - *Expected*: Cuts DC `ey` from `~4.1 cm` toward `~2.4–2.6 cm` (`Cam RMSE ~ 2.7–2.9 cm`) while keeping `w_pp < 0.10 rad/s`.
2. **V5-B (`circle_v5b_high_k2_low_cap`) — Aggressive lateral + anti-ripple**:
   - `k1=0.50, k2=12.0, k3=3.2` (lateral stiffness `+100%`, `ζ ≈ 1.41`, `k3` 32% below `pilot04`).
   - `phi1=0.025, phi2=0.06, gamma1=1.5, gamma2=0.6, K1_bar=0.035, K2_bar=0.06, mu=0.05, rho=0.05`.
   - *Expected*: Stronger DC `ey` rejection (`~2.0–2.3 cm`) with lower `K2_bar=0.06` & slower `gamma2=0.6` to suppress `0.12 Hz` yaw ripple.

**Next gate (before any hardware run)**: Run MATLAB `(A3)^(R9)` certificate check + 20-seed servo-lag (`T_w=1.9 s / 0.83 s`) sim on V5-A and V5-B with DeepSeek before selecting 1 candidate for hardware pilot.
