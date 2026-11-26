# Stage 1 Lean 4 + Mathlib4 Formal Verification Report (`ABSMC-Repaired`, R0–R14 & A2+)

- **Location:** `00_PROJECT/02_Q2_Development/formal_verification/`
- **Scope:** Stage 1 machine-checked algebraic formalization over `ℝ` (`Mathlib.Data.Real.Basic`), Draft Q2 counterexamples, exogenous `(A2)` & actuator `(A3v)` witnesses/certificates, and discovery + formal repair of an edge-case gap in the `(A2+)` `W(0) = h` boundary argument.
- **Non-Claim Policy:** **This Stage 1 development does NOT claim full end-to-end ODE / hybrid stability.** Continuous-time Carathéodory/Moreau projected ODE existence, chain rule almost everywhere, Grönwall integration `(R10)`, and the topological first-exit argument remain explicitly listed as **Stage 2 unformalized analysis** in Section 5. Zero `sorry`, zero `admit`, and zero custom `axiom` declarations are used anywhere in `ABSMCFormal`.

---

## 1. Isolated Toolchain, Dependency Pins, and Reproducible Commands

To preserve the user's global Windows environment untouched (`$env:USERPROFILE\.elan` remains absent; user `PATH` and registry were NOT modified), `elan` and Lean 4 were installed strictly inside `.elan_isolated/` (excluded from Git via `formal_verification/.gitignore` alongside `.lake/`).

| Component | Exact Pin / Version |
|---|---|
| `elan` (isolated in `.elan_isolated/`) | `elan 4.4.0 (3cc76985a 2026-11-18)` |
| `lean-toolchain` | `leanprover/lean4:v4.15.0` (`x86_64-w64-windows-gnu`, commit `11651562caae`) |
| `lake` | `Lake version 5.0.0-1165156 (Lean version 4.15.0)` |
| `mathlib` (`lakefile.toml` + `lake-manifest.json`) | `leanprover-community/mathlib4` @ `v4.15.0` (`9837ca9d65d9de6fad1ef4381750ca688774e608`) |
| Transitive pins (`lake-manifest.json`) | `batteries` `e8dc5fc16c`, `aesop` `2689851f38`, `Qq` `f0c584bcb1`, `proofwidgets` `2b000e02d5`, `importGraph` `9a0b533c2f`, `plausible` `2c57364ef8`, `LeanSearchClient` `003ff459cd`, `Cli` `0c8ea32a15` |
| User global `~/.elan` / user `PATH` | **Untouched** (`Test-Path "$env:USERPROFILE\.elan"` = `False`) |

### Reproducible Build & Verification Commands

**Windows PowerShell (using isolated `.elan_isolated`):**
```powershell
$fv = "D:\AA1-phanmeM\orca\test1\00_PROJECT\02_Q2_Development\formal_verification"
$env:ELAN_HOME = Join-Path $fv ".elan_isolated"
$tcBin = Join-Path $env:ELAN_HOME "toolchains\leanprover--lean4---v4.15.0\bin"
$env:PATH = "$tcBin;$(Join-Path $env:ELAN_HOME 'bin');$env:PATH"
Set-Location $fv
lake build
```

**Ubuntu 22.04 (isolated `ELAN_HOME`):**
```bash
cd ~/research/BSMC-Q2-Research/00_PROJECT/02_Q2_Development/formal_verification
export ELAN_HOME="$PWD/.elan_isolated"
export PATH="$ELAN_HOME/bin:$PATH"
# First time only (isolated, no profile modification):
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --no-modify-path --default-toolchain none
elan toolchain install leanprover/lean4:v4.15.0
lake exe cache get ABSMCFormal
lake build
```

---

## 2. Stage 1 Formalized Modules & Theorem Map (`R0`–`R14`)

### 2.1. `ABSMCFormal/Basic.lean` — Unit-Circle, Saturation `φ/4`, Projection & Leakage
- `UnitCircle s c` (`s^2 + c^2 = 1`):
  - `s_sq_le_one`, `c_sq_le_one`, `c_le_one`, `neg_one_le_c`.
  - `half_s_sq_le_one_sub_c`: proves `(1/2) s^2 ≤ 1 - c` on the entire unit circle.
  - `one_sub_c_le_s_sq`: proves `1 - c ≤ s^2` for `0 ≤ c` (`|e_θ| ≤ π/2`).
  - `one_sub_c_gt_s_sq_when_c_neg`: witness `(s = 0, c = -1)` proving `0 ≤ c` is strictly necessary for the upper sandwich in `(R12)`.
- Boundary-layer saturation `sat` & `satPhi`:
  - `sat_bounds`, `abs_sat_le_one`, `mul_satPhi_nonneg` (`0 ≤ z · sat(z/φ)` for `φ > 0`).
  - `abs_mul_one_sub_satPhi_le_quarter`: proves `|z| · (1 - sat(|z|/φ)) ≤ φ / 4`.
  - `satPhi_quarter_tight`: proves exact equality `= φ / 4` at `z = φ / 2` (bound is sharp).
  - `disturbance_satPhi_le_quarter`: proves `z d - D z sat(z/φ) ≤ D φ / 4` whenever `|d| ≤ D`, `0 ≤ D`, `0 < φ`.
- Convex interval projection `projInterval` & `σ`-modification leakage:
  - `projInterval_variational_bound`: proves `-(D - K̂) · Proj_{[0, K̄]}(τ; K̂) ≤ -(D - K̂) · τ` whenever `0 ≤ D ≤ K̄`.
  - `leakage_cross_bound`: proves `(D - K̂) K̂ ≤ -(1/2)(D - K̂)^2 + (1/2) D^2`.
  - `channel_adaptive_comp_bound`: single-channel adaptive switching + projection + leakage inequality.

### 2.2. `ABSMCFormal/LyapunovCore.lean` — Gradient Matching, Young Bounds & `α` Ratios
- Definitions `(R0)`–`(R8)`: `etaTheta`, `vcCmd`, `wcCmd`, `Kh1Dot`, `Kh2Dot`, `W0`, `WFull`, `alphaRate`, `DeltaRes`, `alphaRate_pos`.
- Two-sided quadratic sandwich `(R12)` & sublevel consequences:
  - `W0_lower_R12`: `(1/2) e_x^2 + (1/4) e_y^2 + (1/(4 k_2)) s^2 ≤ W_0` under `4 k_2 μ^2 ≤ 1`.
  - `W0_upper_R12`: `W_0 ≤ (1/2) e_x^2 + (3/4) e_y^2 + (5/(4 k_2)) s^2` under `0 ≤ c` and `4 k_2 μ^2 ≤ 1`.
  - `sublevel_state_bounds`: `W ≤ h_lvl ⟹ e_x^2 ≤ 2 h_lvl ∧ e_y^2 ≤ 4 h_lvl ∧ s^2 ≤ 4 k_2 h_lvl`.
  - `omega_bound_on_OmegaW_R4b`: proves `|ω_c - ω̃| ≤ ω_max,d + v_max (2 k_2 √h + k_3 s_θ) + K̄_s2 + D_ω` on `Ω_W`.
- Exact kinematic chain-rule expansion & dissipation assembly:
  - `W0_dot_exact_decomposition`: expands `Ẇ_0` directly from `ė_x = ω e_y - v_c + v_d c + ṽ`, `ė_y = -ω e_x + v_d s`, `ė_θ = ω_d - ω_c + ω̃`, `ṡ = c ė_θ`, `ċ = -s ė_θ`, proving exact cancellation of `+ω e_x e_y - ω e_x e_y` and `+v_d e_y s - v_d s e_y` and exact gradient matching `∂W_0/∂e_θ = η_θ / k_2`.
  - `WdotNom_bound_R13`: proves `Ẇ_nom ≤ -(k_1/2) e_x^2 - (μ v_min k_2 c_θ / 2) e_y^2 - (v_min k_3 / (2 k_2)) s^2` under `c ≥ c_θ > 0`, `v_d ≥ v_min > 0`, `w^2 ≤ w_bar^2`, and `(R5)`.
  - `WdotComp_bound_R14`: proves two-channel adaptive + projection + leakage bound `≤ -(ρ_1/2) K̃_s1^2 - (ρ_2/(2 k_2)) K̃_s2^2 + Δ`.
  - `WFullDot_le_neg_alpha_W_add_Delta`: **Main Stage 1 Master Theorem** proving `Ẇ ≤ -α W + Δ` via the 5 ratios in `(R7)`.
  - `residual_set_bounds_R11`: proves `(R11)` coordinate bounds whenever `W ≤ Δ / α`.

---

## 3. Errors Found, Formal Counterexamples, and the `(A2+)` Repair

### 3.1. Machine-Checked Falsifications of Draft Q2 (`CounterexamplesAndRepairs.lean` §1)
1. **`draft_sign_hypothesis_false_forall_c_pos`:** Constructively proves that for **every** `c_gain > 0` and **every** `φ_2 ∈ (0, π_val)`, choosing `e_θ = (π_val - φ_2)/4 > 0` and `e_y = -(e_θ + (φ_2 + π_val)/2)/c_gain < 0` places `σ_2 = e_θ + c_gain e_y = -(φ_2 + π_val)/2` strictly inside the **unwrapped exterior strip** `(-π_val, -φ_2]`, where `sat(σ_2/φ_2) = -1` and `-(K̂_s2 / k_2) s sat(σ_2/φ_2) = +(K̂_s2 / k_2) s > 0`. This formally refutes Draft Q2 P062, Eq. (15), and Part B1 Step 1.3.
2. **`draft_eq15_v6_circle_counterexample`:** Verifies the exact numerical counterexample on `v6` Table III Circle gains (`|e_x| ≥ φ_1` and `|σ_2| ≥ φ_2` without wrap, yet `RHS_eq15 < Vdot_eq14`).
3. **`draft_missing_ey_dissipation_unbounded`:** Proves that omitting `(1/2) e_y^2` in `V_sub` allows `V > M` for any `M` while Draft Eq. (16)'s upper bound remains `+Δ_bound > 0`.

### 3.2. Exogenous `(A2)` Necessity & Published `MATLAB_Circle` `(A3v)` Witness (§2)
4. **`projInterval_fails_when_D_gt_Kbar`:** Proves that whenever `D > K̄` (such as `E1.5` peak `D_ω = 0.2012 > K̄_s2 = 0.10`), at `K̂ = K̄` with any `τ > 0`, `-(D - K̄) τ < -(D - K̄) Proj_{[0, K̄]}(τ; K̄) = 0` — the projection inequality strictly reverses.
5. **`matlab_circle_A3v_feasible_witness` vs. `section5_and_commissioning_certificates_pass` (including a 4-decimal rounding catch in `Tom_tat_ABSMC_va_mo_phong_MATLAB.docx` Table 1):**
   - **Lean Kernel Rounding Catch:** When encoding the prose witness `e_x = 0.0872` printed in Table 1 row 1 of `Tom_tat_ABSMC_va_mo_phong_MATLAB.docx` (`h_mid = 0.004332, K̂_s1 = 0.05, K̂_s2 = 0.02, D_v = 0.01, D_ω = 0.02, γ_1 = 1.5`), Lean's `norm_num` rejected `W ≤ 0.004332`! Exact rational evaluation shows that rounding `e_x = 0.087163...` UP to 4 decimals (`0.0872`) gave `W(0.0872) = 0.00380192 + 0.000533333... = 0.004335253... > 0.004332` (exceeding `h_mid` by `+3.25 × 10^-6`). Using `e_x = 0.08716` gives **strict** `W(0.08716) = 0.004331766... < 0.004332` AND **strict** `v_c = 0.188506 > 0.18`! Both inequalities (`W(0.08716) < h_mid < W(0.0872)` and `v_c(0.08716) > 0.18`) are proved inside `matlab_circle_A3v_feasible_witness`. (Recommended minor text edit when updating the Word summary: print `e_x = 0,08716` instead of `0,0872`.)
   - Conversely, `section5_and_commissioning_certificates_pass` machine-checks on exact rationals that Section 5 illustrative gains (`h = 0.0095`) and `CIRCLE_COMMISSIONING_GAINS` (`h = 0.0085`, under illustrative, `N-Peak`, and `E1.5-P95`) satisfy `(A2) ∧ (R4a) ∧ (R9)`.

### 3.3. Newly Discovered Subtle Gap in `(A2+)` (`W(0) = h`) and Its Exact Repair (§3)
During Lean formalization of the `t_1 = 0` (`W(0) = h`) branch in `ABSMC_Q2_Lyapunov.md` §4.4.3 and `Tom_tat_ABSMC_va_mo_phong_MATLAB.docx` §2.2 (`A2+`), we found **two subtle mathematical defects** in the prose proof:
1. **`ω_bar` growth on `Ω_W^ε` breaks unperturbed `(R13)` at the `(R5)` equality boundary:**
   - On `Ω_W^ε = {W ≤ h + ε, |e_θ| ≤ θ̄, K̂_si ∈ [0, K̄_si]}`, `|e_y|` is bounded by `2√(h + ε) > 2√h`, so `|ω(t)|` is bounded only by `ω_eps := ω_bar(h + ε) > ω_bar(h)`.
   - Because `(R5)` is stated with non-strict `≤`, if `μ > 0` sits at the equality boundary of `(R5)` for `ω_bar(h)`, then on `Ω_W^ε \ Ω_W` where `|ω| = ω_eps > ω_bar(h)`, unperturbed `(R13)` (`Ẇ_nom ≤ ...`) **strictly fails** for every unit-circle heading `(s, c)` close to `(0, 1)` (`s ≠ 0, c > 0`). We proved both this failure (`A2_plus_R5_equality_defect_on_unit_circle`) and constructive non-vacuity (`unit_circle_arbitrarily_close_to_one`) in Lean 4!
2. **Topological & collar precision:**
   - `Ω_W^ε = {W ≤ h + ε, |e_θ| ≤ θ̄, K̂_si ∈ [0, K̄_si]}` should be called a **compact relative neighborhood of `Ω_W` in `ℝ^3 × [0, K̄_s1] × [0, K̄_s2]`** (valid because `W ≤ h ⟹ |e_θ| ≤ arcsin(2√(k_2 h)) < θ̄` strictly), not an "open neighborhood" (*lân cận mở*).
   - Moreover, for a continuous trajectory starting at `W(0) = h`, `W(t)` on `[0, δ_0]` lies in a two-sided collar `[h - ε_1, h + ε]`, not `W(t) ≥ h`.

**Machine-Checked Repair (Two Clean Options for the Manuscript):**
- **Option A (Keep `W(0) ≤ h` and `(R5)` unchanged — use our Lean repair theorem):**
  `WFullDot_perturbed_on_OmegaW_eps` proves that on `Ω_W^ε` (`w^2 ≤ w_eps^2`), absorbing the excess angular term via `s^2 ≤ 4 k_2 W` yields
  $$\dot W \le -\bigl(\alpha - \delta_\alpha(w_{\text{bar}}, w_\varepsilon)\bigr) W + \Delta, \qquad \delta_\alpha(w_{\text{bar}}, w_\varepsilon) := \frac{2 k_2 \mu^2 (w_\varepsilon^2 - w_{\text{bar}}^2)}{k_1} \xrightarrow{\varepsilon \to 0^+} 0.$$
  Then `collar_strict_negativity_A2_plus_repaired` proves that since `Δ < α h` (`R9`) is strict, choosing `ε, ε_1 > 0` small enough that `α ε_1 + δ_α(ε)(h + ε) ≤ (α h - Δ)/2` guarantees uniform strict negativity `Ẇ ≤ -(α h - Δ)/2 < 0` across the entire collar `{h - ε_1 ≤ W ≤ h + ε}` (with `(A3)` also holding on `Ω_W^ε` by continuity of `(v_c, ω_c)` and compactness of `Ω_W`).
- **Option B (Simplest statement change):** Restrict initial conditions in Theorem 1 to the strict energy sublevel `W(0) < h` (which never needs `Ω_W^ε` or `(A2+)` at all, since `t_1 > 0` automatically!).

---

## 4. Separation of Axioms, Theorem Hypotheses, Empirical Bounds, and Stage 2 Obligations

| Category | Items | Status in `ABSMCFormal` |
|---|---|---|
| **1. Trusted Lean 4 Foundational Axioms** | `propext`, `Classical.choice`, `Quot.sound` (standard Lean 4 + Mathlib `ℝ` foundations) | Verified via `#print axioms` in `ABSMCFormal.lean`; **zero `sorryAx` and zero custom `axiom`s**. |
| **2. Explicit Conditional Theorem Hypotheses** | `PosDesign`, `(A1)` `0 < v_min ≤ v_d ≤ v_max`, `(A2)` exogenous `0 ≤ D_i ≤ K̄_si` & `|ν̃| ≤ D`, `(A3)` no actuator clipping on `Ω_W`, `(R4a)`–`(R5)`–`(R9)` | Passed as explicit hypotheses to theorems; **never** asserted unconditionally or derived from plant `M^{-1}`. |
| **3. Measured / Simulated / Legacy Quantities** | Legacy BSMC CSV EKF mismatch (`0.2012 rad/s` on `load/set01`), modeled ZOH bound (`0.2278 rad/s`), published `config_sim.m` 25 Hz RK4/EKF runs, newly measured payload block `J_p` (`0.000438 / 0.002196 / 0.002634 kg·m²`) | Treated strictly as external parameter scenarios (`CounterexamplesAndRepairs.lean` §2), **not** hardware truth or stability axioms. |
| **4. Unformalized Stage 2 Analysis (Future Work)** | (a) Existence/uniqueness of Carathéodory / Moreau solutions to discontinuous projected ODEs `(R3a)`–`(R3b)` coupled with `(8a)`–`(8c)`; (b) `s(t) = sin e_θ(t), c(t) = cos e_θ(t)` chain rule a.e. for absolutely continuous trajectories; (c) Grönwall / comparison lemma integration yielding `(R10)` `W(t) ≤ W(0) e^{-α t} + (Δ/α)(1 - e^{-α t})`; (d) Topological first-exit `t_1 = inf{t ≥ 0 : x(t) ∉ Ω_W}` invariance proof; (e) 25 Hz discrete ZOH + noisy 5-state EKF gap. | **Not yet formalized in Lean.** No claim of full closed-loop ODE stability is made in Stage 1. |
