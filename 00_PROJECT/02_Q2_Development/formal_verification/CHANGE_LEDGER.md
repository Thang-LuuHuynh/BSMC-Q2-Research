# Change Ledger — Stage 1 Lean 4 Audit & Boundary Proof / Witness Corrections

## 1. Exact Files Modified / Added (No Controller Law or Gain Changes; No Git Push)

| File Path | Equations / Items Changed | Reason |
|---|---|---|
| `00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md` | §4.2 `(A2)/(A2+)`, §4.4.3 (`t_1 = 0` branch), Stage 1 vs Stage 2 Lean scope note | Replaced imprecise `Ẇ ≤ -α h + Δ < 0` prose on `Ω_W^ε` with non-circular `(ε_1, ε)` two-sided collar proof using perturbed decay rate `α - δ_α(ε)` (`δ_α(ε) = 2 k_2 μ^2 (ω̄_ε^2 - ω̄^2)/k_1 → 0`), compact relative neighborhood wording `Ω_W^{ε_0}`, and strict `(R9)` margin `M = α h - Δ > 0`. |
| `C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/ABSMC_Q2_Lyapunov.md` | Exact mirror of canonical `ABSMC_Q2_Lyapunov.md` | Kept workspace copy synchronized with canonical file. |
| `00_PROJECT/02_Q2_Development/ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md` | §4.1 Table row 1 (`MATLAB_Circle` witness) | Fixed 4-decimal upward rounding overshoot `e_x = 0.0872` (`W = 0.00433525 > h`) to verified `e_x = 0.08716` (`W = 0.00433177 < h = 0.00433208`, `v_c = 0.188506 > 0.18`; JSON exact `0.0871636` / `0.188507`), and aligned `vc_lo/wc_hi` to `[+0.0275, +0.1885] / 0.4179`. |
| `00_PROJECT/02_Q2_Development/Tom_tat_ABSMC_va_mo_phong_MATLAB.docx` | §2.2 `(A2+)` & Step 4 (`t_1 = 0`), §3 Table 1 row 1 witness, §5 Q1 | Applied exact same `(A2+)` compact relative neighborhood + `δ_α(ε)` non-circular collar proof and `e_x = 0,08716` (`W = 0,00433177 < h = 0,00433208`, `v_c = 0,188506 > 0,18`) witness; rebuilt in 100% black Times New Roman 13 pt (`bad_fonts=0, bad_sizes=0, bad_colors=0`, all 7 text assertions PASS). **Pending QA:** headless PDF/PNG visual render blocked because Word COM hung on open Word lock (`~$m_tat_...docx`, user Word untouched) and LibreOffice is not installed. |
| `00_PROJECT/02_Q2_Development/formal_verification/ABSMCFormal/CounterexamplesAndRepairs.lean` & `ABSMCFormal.lean` | Added 5 targeted regression theorems + `#print axioms` | Machine-checked `projInterval_boundary_cases`, `zero_disturbance_pure_exponential_decay` (`D = 0`), `initial_parameter_energy_budget` (`W_param`), `sqrt_increment_le_linear`, and `noncircular_collar_eps_exists`. |

**Unchanged by design:** `matlab_absmc_q2/config_sim.m`, `matlab_absmc_q2/controllers/compute_control.m`, `absmc_hw_integration/absmc_controller.py`, `absmc_hw_integration/ros2_legacy_adapter.py`, `coupled_certificates_and_smoke.json` (which already held exact float `ex = 0.08716363238436421`, `W = 0.004332082738551626 < h = 0.004332082738559224`).

---

## 2. Audit of Lean Theorem Statements vs. Handwritten Chain Rule

| Audit Dimension | What IS Machine-Proved in Lean 4.15.0 + Mathlib4 (`0` `sorry`, `0` custom `axiom`) | What Is NOT Yet Formalized (Stage 2 Analytical Obligations) |
|---|---|---|
| **Unit-circle `s, c` vs. `sin/cos` ODE** | Explicit algebraic `UnitCircle s c := s^2 + c^2 = 1`, `half_s_sq_le_one_sub_c`, `one_sub_c_le_s_sq` (for `0 ≤ c`), counterexample at `(0, -1)`, and chain-rule differential substitution `ṡ = c ė_θ, ċ = -s ė_θ` (`W0_dot_exact_decomposition`). | Linking time-indexed trajectories `s(t) = Real.sin (e_θ t), c(t) = Real.cos (e_θ t)` with `HasDerivAt` a.e. for absolutely continuous functions. |
| **Positivity & `min` ratios** | `PosDesign p` bundles all 17 positivity/nonnegativity conditions; `alphaRate_pos` proves `0 < α`; `alpha_mul_WFull_le_dissipation` proves all 5 component ratios in `(R7)`. | — (100% formalized in Stage 1). |
| **Projection & boundary equality** | `projInterval_variational_bound` (`0 ≤ D ≤ K̄`), `projInterval_fails_when_D_gt_Kbar`, and `projInterval_boundary_cases` covering `K̂ = 0`, `K̂ = K̄` across `τ < 0`, `τ = 0`, `τ > 0`. | Existence/uniqueness of Carathéodory / Moreau solutions to discontinuous projected ODEs `(R3a)`–`(R3b)` and invariance `K̂_si(t) ∈ [0, K̄_si]` over `t ≥ 0`. |
| **`D = 0` & initial parameter energy** | `zero_disturbance_pure_exponential_decay` (`D_v = D_ω = 0 ⟹ Δ = 0 ∧ Ẇ ≤ -α W`) and `initial_parameter_energy_budget` (`W_0 ≤ h - W_param ∧ e_x^2 ≤ 2(h - W_param)`). | — (100% formalized in Stage 1). |
| **Boundary `(A2+)` collar & non-circular `(ε_1, ε)`** | `A2_plus_R5_equality_defect_on_unit_circle`, `WFullDot_perturbed_on_OmegaW_eps` (`Ẇ ≤ -(α - δ_α) W + Δ`), `collar_strict_negativity_A2_plus_repaired`, `sqrt_increment_le_linear`, and `noncircular_collar_eps_exists`. | Topological first-exit infimum `t_1 = inf{t ≥ 0 : x(t) ∉ Ω_W}` contradiction and Grönwall integration `(R10)` over `[0, t_1]` and `[0, δ_0]`. |
| **Certificates & hardware gap** | `matlab_circle_A3v_feasible_witness` (`W(0.08716) < h < W(0.0872)` and `v_c > 0.18`), `section5_and_commissioning_certificates_pass`. | 25 Hz discrete Euler controller, 20 Hz ZOH, noisy 5-state EKF, and physical hardware validation (none claimed by Stage 1). |
