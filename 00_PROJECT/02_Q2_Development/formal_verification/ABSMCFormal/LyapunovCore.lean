import ABSMCFormal.Basic

/-!
# Stage 1 Algebraic Lyapunov Analysis of ABSMC-Repaired (R0–R14)

This module formalizes the complete Stage 1 algebraic core of Theorem 1 in
`ABSMC_Q2_Lyapunov.md` over `ℝ`:
- `(R0)`–`(R3b)`: Gradient-matched sliding variable `η_θ = s + μ k2 e_y c`, velocity laws
  `(v_c, ω_c)`, and projected `σ`-modification adaptive laws.
- `(R6)` & `(R12)`: Coupled Lyapunov function `W(e, K̃)` and its exact two-sided quadratic
  sandwich on `UnitCircle s c` with `0 ≤ c` and `4 k2 μ^2 ≤ 1`.
- Sublevel state bounds (`e_x^2 ≤ 2h`, `e_y^2 ≤ 4h`, `s^2 ≤ 4 k2 h`) and angular velocity
  bound `|ω| ≤ ω_bar` (`R4b`) on `Ω_W`.
- Exact chain-rule algebraic identity `W0_dot_exact_decomposition` along the kinematic error ODE
  `(8a)`–`(8c)`, proving exact cancellation of `+ω e_x e_y - ω e_x e_y` and `+v_d e_y s - v_d s e_y`
  and exact gradient matching `∂W_0/∂e_θ = η_θ / k_2`.
- `(R13)`: Nominal dissipation bound via Young's inequality under `(R5)`.
- `(R14)` & `(R7)`–`(R8)`: Adaptive compensation + projection + leakage bound and the
  5-way minimum decay rate `α` assembling `W_dot ≤ -α * W + Δ`.
- `(R11)`: Explicit ultimate residual set bounds when `W ≤ Δ / α`.
-/

namespace ABSMCFormal

/-- Bundled design parameters, reference bounds, and exogenous mismatch bounds for ABSMC-Repaired. -/
structure ABSMCParams where
  k1 : ℝ
  k2 : ℝ
  k3 : ℝ
  phi1 : ℝ
  phi2 : ℝ
  gamma1 : ℝ
  gamma2 : ℝ
  rho1 : ℝ
  rho2 : ℝ
  Kbar1 : ℝ
  Kbar2 : ℝ
  mu : ℝ
  vmin : ℝ
  vmax : ℝ
  wmax_d : ℝ
  c_theta : ℝ
  s_theta : ℝ
  h : ℝ
  Dv : ℝ
  Dw : ℝ

/-- Well-posedness / positivity of design constants and operating region parameters. -/
structure PosDesign (p : ABSMCParams) : Prop where
  hk1 : 0 < p.k1
  hk2 : 0 < p.k2
  hk3 : 0 < p.k3
  hphi1 : 0 < p.phi1
  hphi2 : 0 < p.phi2
  hgamma1 : 0 < p.gamma1
  hgamma2 : 0 < p.gamma2
  hrho1 : 0 < p.rho1
  hrho2 : 0 < p.rho2
  hmu : 0 < p.mu
  hvmin : 0 < p.vmin
  hvmax : p.vmin ≤ p.vmax
  hwmax_d : 0 ≤ p.wmax_d
  hcth_pos : 0 < p.c_theta
  hcth_le : p.c_theta ≤ 1
  hsth_nonneg : 0 ≤ p.s_theta
  hh : 0 < p.h

/-! ## 1. Controller Equations (R0)–(R3b) and Lyapunov Function (R6) -/

/-- `(R0)` Gradient-matched lateral–heading sliding variable `η_θ = s + μ k2 e_y c`. -/
def etaTheta (p : ABSMCParams) (ey s c : ℝ) : ℝ :=
  s + p.mu * p.k2 * ey * c

/-- `(R1)` Longitudinal velocity command `v_c`. -/
noncomputable def vcCmd (p : ABSMCParams) (vd ex c Kh1 : ℝ) : ℝ :=
  vd * c + p.k1 * ex + Kh1 * satPhi ex p.phi1

/-- `(R2)` Angular velocity command `ω_c`. -/
noncomputable def wcCmd (p : ABSMCParams) (vd wd ey s c Kh2 : ℝ) : ℝ :=
  wd + vd * (p.k2 * ey + p.k3 * s) + Kh2 * satPhi (etaTheta p ey s c) p.phi2

/-- `(R3a)` Projected longitudinal adaptive gain rate `dK̂_s1/dt`. -/
noncomputable def Kh1Dot (p : ABSMCParams) (ex Kh1 : ℝ) : ℝ :=
  projInterval p.Kbar1 (p.gamma1 * (ex * satPhi ex p.phi1 - p.rho1 * Kh1)) Kh1

/-- `(R3b)` Projected angular adaptive gain rate `dK̂_s2/dt`. -/
noncomputable def Kh2Dot (p : ABSMCParams) (ey s c Kh2 : ℝ) : ℝ :=
  let eta := etaTheta p ey s c
  projInterval p.Kbar2 (p.gamma2 * (eta * satPhi eta p.phi2 - p.rho2 * Kh2)) Kh2

/-- Kinematic posture part `W_0(e)` of the Lyapunov function `(R6)`. -/
noncomputable def W0 (p : ABSMCParams) (ex ey s c : ℝ) : ℝ :=
  (1 / 2 : ℝ) * ex ^ 2 + (1 / 2 : ℝ) * ey ^ 2 + (1 - c) / p.k2 + p.mu * ey * s

/-- Full coupled Lyapunov function `W(e, K̃)` from `(R6)` with `K̃_i = D_i - K̂_si`. -/
noncomputable def WFull (p : ABSMCParams) (ex ey s c Kh1 Kh2 : ℝ) : ℝ :=
  W0 p ex ey s c
    + (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2
    + (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2

/-- `(R7)` Explicit 5-term decay rate `α`. -/
noncomputable def alphaRate (p : ABSMCParams) : ℝ :=
  min p.k1
    (min (2 * p.mu * p.vmin * p.k2 * p.c_theta / 3)
      (min (2 * p.vmin * p.k3 / 5)
        (min (p.gamma1 * p.rho1) (p.gamma2 * p.rho2))))

/-- `(R8)` Explicit residual constant `Δ`. -/
noncomputable def DeltaRes (p : ABSMCParams) : ℝ :=
  p.Dv * p.phi1 / 4
    + p.Dw * p.phi2 / (4 * p.k2)
    + (p.rho1 / 2) * p.Dv ^ 2
    + (p.rho2 / (2 * p.k2)) * p.Dw ^ 2

theorem alphaRate_pos (p : ABSMCParams) (hp : PosDesign p) : 0 < alphaRate p := by
  unfold alphaRate
  refine lt_min hp.hk1 (lt_min ?_ (lt_min ?_ (lt_min ?_ ?_)))
  · exact div_pos (mul_pos (mul_pos (mul_pos (mul_pos (by norm_num) hp.hmu) hp.hvmin) hp.hk2) hp.hcth_pos) (by norm_num)
  · exact div_pos (mul_pos (mul_pos (by norm_num) hp.hvmin) hp.hk3) (by norm_num)
  · exact mul_pos hp.hgamma1 hp.hrho1
  · exact mul_pos hp.hgamma2 hp.hrho2

/-! ## 2. Two-Sided Sandwich `(R12)`, Sublevel Bounds, and `|ω| ≤ ω_bar` `(R4b)` -/

/-- `(R12)` Lower bound: `(1/2) e_x^2 + (1/4) e_y^2 + (1/(4 k_2)) s^2 ≤ W_0`
under `s^2 + c^2 = 1` and `4 k_2 μ^2 ≤ 1`. -/
theorem W0_lower_R12 (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c : ℝ) (hsc : UnitCircle s c) :
    (1 / 2 : ℝ) * ex ^ 2 + (1 / 4 : ℝ) * ey ^ 2 + (1 / (4 * p.k2)) * s ^ 2 ≤ W0 p ex ey s c := by
  have hk2 := hp.hk2
  unfold W0
  have htrig := half_s_sq_le_one_sub_c hsc
  have hk2_inv : 0 ≤ (1 / p.k2 : ℝ) := by positivity
  have hm := mul_le_mul_of_nonneg_left htrig hk2_inv
  have hl : (1 / p.k2) * ((1 / 2 : ℝ) * s ^ 2) = (1 / (4 * p.k2)) * s ^ 2 + (1 / (4 * p.k2)) * s ^ 2 := by
    field_simp [ne_of_gt hk2]
    try ring
  have hr : (1 / p.k2) * (1 - c) = (1 - c) / p.k2 := by ring
  have hmu_s : p.mu ^ 2 * s ^ 2 ≤ (1 / (4 * p.k2)) * s ^ 2 := by
    have hs2 : 0 ≤ s ^ 2 := sq_nonneg s
    have h1 : p.mu ^ 2 ≤ 1 / (4 * p.k2) := by
      rw [le_div_iff₀ (by positivity)]
      linarith
    exact mul_le_mul_of_nonneg_right h1 hs2
  have hyoung : -(1 / 4 : ℝ) * ey ^ 2 - p.mu ^ 2 * s ^ 2 ≤ p.mu * ey * s := by
    nlinarith [sq_nonneg ((1 / 2 : ℝ) * ey + p.mu * s)]
  linarith

/-- `(R12)` Upper bound: `W_0 ≤ (1/2) e_x^2 + (3/4) e_y^2 + (5/(4 k_2)) s^2`
under `s^2 + c^2 = 1`, `0 ≤ c` (`|e_θ| ≤ π/2`), and `4 k_2 μ^2 ≤ 1`. -/
theorem W0_upper_R12 (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c : ℝ) (hsc : UnitCircle s c) (hc : 0 ≤ c) :
    W0 p ex ey s c ≤ (1 / 2 : ℝ) * ex ^ 2 + (3 / 4 : ℝ) * ey ^ 2 + (5 / (4 * p.k2)) * s ^ 2 := by
  have hk2 := hp.hk2
  unfold W0
  have htrig := one_sub_c_le_s_sq hsc hc
  have hk2_inv : 0 ≤ (1 / p.k2 : ℝ) := by positivity
  have hm := mul_le_mul_of_nonneg_left htrig hk2_inv
  have hl : (1 / p.k2) * (1 - c) = (1 - c) / p.k2 := by ring
  have hr : (1 / p.k2) * s ^ 2 + (1 / (4 * p.k2)) * s ^ 2 = (5 / (4 * p.k2)) * s ^ 2 := by
    field_simp [ne_of_gt hk2]
    try ring
  have hmu_s : p.mu ^ 2 * s ^ 2 ≤ (1 / (4 * p.k2)) * s ^ 2 := by
    have hs2 : 0 ≤ s ^ 2 := sq_nonneg s
    have h1 : p.mu ^ 2 ≤ 1 / (4 * p.k2) := by
      rw [le_div_iff₀ (by positivity)]
      linarith
    exact mul_le_mul_of_nonneg_right h1 hs2
  have hyoung : p.mu * ey * s ≤ (1 / 4 : ℝ) * ey ^ 2 + p.mu ^ 2 * s ^ 2 := by
    nlinarith [sq_nonneg ((1 / 2 : ℝ) * ey - p.mu * s)]
  linarith

/-- State-norm implications of `W(e, K̃) ≤ h_lvl`:
`e_x^2 ≤ 2 h_lvl`, `e_y^2 ≤ 4 h_lvl`, and `s^2 ≤ 4 k_2 h_lvl`. -/
theorem sublevel_state_bounds (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c Kh1 Kh2 h_lvl : ℝ)
    (hsc : UnitCircle s c)
    (hW : WFull p ex ey s c Kh1 Kh2 ≤ h_lvl) :
    ex ^ 2 ≤ 2 * h_lvl ∧ ey ^ 2 ≤ 4 * h_lvl ∧ s ^ 2 ≤ 4 * p.k2 * h_lvl := by
  have hk2 := hp.hk2
  have hgamma1 := hp.hgamma1
  have hgamma2 := hp.hgamma2
  have hW0_le : W0 p ex ey s c ≤ WFull p ex ey s c Kh1 Kh2 := by
    unfold WFull
    have h1 : 0 ≤ (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2 := by positivity
    have h2 : 0 ≤ (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2 := by positivity
    linarith
  have hlow := W0_lower_R12 p hp hmu_sq ex ey s c hsc
  have hex_nn : 0 ≤ ex ^ 2 := sq_nonneg ex
  have hey_nn : 0 ≤ ey ^ 2 := sq_nonneg ey
  have hs_nn : 0 ≤ (1 / (4 * p.k2)) * s ^ 2 := by positivity
  refine ⟨by linarith, by linarith, ?_⟩
  have hs_div : (1 / (4 * p.k2)) * s ^ 2 ≤ h_lvl := by linarith
  have hk2_4 : 0 ≤ 4 * p.k2 := by positivity
  have hm := mul_le_mul_of_nonneg_left hs_div hk2_4
  have hid : 4 * p.k2 * ((1 / (4 * p.k2)) * s ^ 2) = s ^ 2 := by
    field_simp [ne_of_gt hk2]
    try ring
  linarith

/-- `(R4b)` Derivation of the angular speed bound `|ω| ≤ ω_bar` on `Ω_W`, where `ω = ω_c - ω_tilde`
and `sqrt_h ≥ 0` satisfies `sqrt_h ^ 2 = h`. -/
theorem omega_bound_on_OmegaW_R4b (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c Kh1 Kh2 vd wd w_tilde sqrt_h : ℝ)
    (hsc : UnitCircle s c)
    (hW : WFull p ex ey s c Kh1 Kh2 ≤ p.h)
    (hs_bound : |s| ≤ p.s_theta)
    (hKh2_0 : 0 ≤ Kh2) (hKh2_bar : Kh2 ≤ p.Kbar2)
    (hvd0 : 0 ≤ vd) (hvd_max : vd ≤ p.vmax)
    (hwd : |wd| ≤ p.wmax_d)
    (hwt : |w_tilde| ≤ p.Dw)
    (hsqrt_nn : 0 ≤ sqrt_h) (hsqrt_sq : sqrt_h ^ 2 = p.h) :
    |wcCmd p vd wd ey s c Kh2 - w_tilde|
      ≤ p.wmax_d + p.vmax * (2 * p.k2 * sqrt_h + p.k3 * p.s_theta) + p.Kbar2 + p.Dw := by
  have hsub := sublevel_state_bounds p hp hmu_sq ex ey s c Kh1 Kh2 p.h hsc hW
  have hey_abs : |ey| ≤ 2 * sqrt_h := by
    have hsq : |ey| ^ 2 ≤ (2 * sqrt_h) ^ 2 := by
      rw [sq_abs]
      nlinarith [hsub.2.1, hsqrt_sq]
    by_contra hlt
    nlinarith [abs_nonneg ey]
  have hsat := abs_sat_le_one (etaTheta p ey s c / p.phi2)
  have hsat_term : |Kh2 * satPhi (etaTheta p ey s c) p.phi2| ≤ p.Kbar2 := by
    rw [abs_mul, abs_of_nonneg hKh2_0]
    unfold satPhi
    nlinarith [abs_nonneg (sat (etaTheta p ey s c / p.phi2))]
  have hlin_term : |vd * (p.k2 * ey + p.k3 * s)| ≤ p.vmax * (2 * p.k2 * sqrt_h + p.k3 * p.s_theta) := by
    rw [abs_mul, abs_of_nonneg hvd0]
    have hinner : |p.k2 * ey + p.k3 * s| ≤ 2 * p.k2 * sqrt_h + p.k3 * p.s_theta := by
      have htri := abs_add_le (p.k2 * ey) (p.k3 * s)
      rw [abs_mul, abs_of_pos hp.hk2, abs_mul, abs_of_pos hp.hk3] at htri
      nlinarith [hp.hk2, hp.hk3]
    exact mul_le_mul hvd_max hinner (abs_nonneg _) (le_trans hp.hvmin.le hp.hvmax)
  have h1 := abs_sub (wcCmd p vd wd ey s c Kh2) w_tilde
  unfold wcCmd at h1 ⊢
  have h2 := abs_add_le (wd + vd * (p.k2 * ey + p.k3 * s)) (Kh2 * satPhi (etaTheta p ey s c) p.phi2)
  have h3 := abs_add_le wd (vd * (p.k2 * ey + p.k3 * s))
  linarith

/-! ## 3. Exact Kinematic Chain-Rule Decomposition & `(R13)`–`(R14)` Assembly -/

/-- Nominal quadratic + cross-term part `Ẇ_nom` of `Ẇ` along `(8a)`–`(8c)`. -/
noncomputable def WdotNom (p : ABSMCParams) (vd w ex ey s c : ℝ) : ℝ :=
  -p.k1 * ex ^ 2
    - p.mu * vd * p.k2 * c * ey ^ 2
    - vd * (p.k3 / p.k2 - p.mu) * s ^ 2
    - p.mu * vd * p.k3 * c * ey * s
    - p.mu * w * ex * s

/-- Exact algebraic differential of `W_0` along the kinematic error equations
`ė_x = ω e_y - v_c + v_d c + ṽ`, `ė_y = -ω e_x + v_d s`, `ė_θ = ω_d - ω_c + ω̃`
with unit-circle chain-rule derivatives `ṡ = c ė_θ`, `ċ = -s ė_θ`. -/
noncomputable def W0DotKinematic
    (p : ABSMCParams) (vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ) : ℝ :=
  let vc := vcCmd p vd ex c Kh1
  let wc := wcCmd p vd wd ey s c Kh2
  let ex_dot := w * ey - vc + vd * c + v_tilde
  let ey_dot := -w * ex + vd * s
  let eth_dot := wd - wc + w_tilde
  let s_dot := c * eth_dot
  let c_dot := -s * eth_dot
  ex * ex_dot + ey * ey_dot + (-c_dot) / p.k2 + p.mu * ey_dot * s + p.mu * ey * s_dot

/-- Exact algebraic differential of the full Lyapunov function `W` along `(8a)`–`(8c)` and `(R3a)`–`(R3b)`. -/
noncomputable def WFullDotKinematic
    (p : ABSMCParams) (vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ) : ℝ :=
  W0DotKinematic p vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
    - (1 / p.gamma1) * (p.Dv - Kh1) * Kh1Dot p ex Kh1
    - (1 / (p.gamma2 * p.k2)) * (p.Dw - Kh2) * Kh2Dot p ey s c Kh2

/-- **Gradient-Compensation & Cancellation Theorem:**
Along `(8a)`–`(8c)` with `(R1)`–`(R2)`, `+ω e_x e_y - ω e_x e_y` and `+v_d e_y s - v_d s e_y`
cancel identically and `∂W_0/∂e_θ = η_θ / k_2` matches `η_θ` exactly. -/
theorem W0_dot_exact_decomposition
    (p : ABSMCParams) (hp : PosDesign p)
    (vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ) :
    W0DotKinematic p vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
      = WdotNom p vd w ex ey s c
        + (-Kh1 * ex * satPhi ex p.phi1 + ex * v_tilde)
        + (1 / p.k2) * (-Kh2 * (etaTheta p ey s c) * satPhi (etaTheta p ey s c) p.phi2
            + (etaTheta p ey s c) * w_tilde) := by
  unfold W0DotKinematic WdotNom vcCmd wcCmd etaTheta
  field_simp [ne_of_gt hp.hk2]
  try ring

/-- **`(R13)` Nominal Dissipation Theorem:**
Under unit-circle `s^2 + c^2 = 1`, `c ≥ c_θ > 0`, `v_d ≥ v_min > 0`, `w^2 ≤ w_bar^2`,
and the second `(R5)` coupling inequality,
`Ẇ_nom ≤ -(k_1/2) e_x^2 - (μ v_min k_2 c_θ / 2) e_y^2 - (v_min k_3 / (2 k_2)) s^2`. -/
theorem WdotNom_bound_R13
    (p : ABSMCParams) (hp : PosDesign p)
    (w_bar vd w ex ey s c : ℝ)
    (hsc : UnitCircle s c)
    (hc : p.c_theta ≤ c)
    (hvd : p.vmin ≤ vd)
    (hw_sq : w ^ 2 ≤ w_bar ^ 2)
    (hR5_2 : p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin)
      ≤ p.k3 / (2 * p.k2)) :
    WdotNom p vd w ex ey s c
      ≤ -(p.k1 / 2) * ex ^ 2
        - (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2
        - (p.vmin * p.k3 / (2 * p.k2)) * s ^ 2 := by
  have hk1 := hp.hk1
  have hk2 := hp.hk2
  have hk3 := hp.hk3
  have hmu := hp.hmu
  have hvmin := hp.hvmin
  have hcth_pos := hp.hcth_pos
  unfold WdotNom
  have hc_pos : 0 < c := lt_of_lt_of_le hcth_pos hc
  have hc_le1 : c ≤ 1 := c_le_one hsc
  have hvd_pos : 0 < vd := lt_of_lt_of_le hvmin hvd
  -- Young inequality 1
  have hy1_c :
      -p.mu * vd * p.k3 * c * ey * s
        ≤ (1 / 2 : ℝ) * p.mu * vd * p.k2 * c * ey ^ 2
          + (p.mu * vd * p.k3 ^ 2 * c / (2 * p.k2)) * s ^ 2 := by
    have hsq : 0 ≤ (p.mu * vd * c / (2 * p.k2)) * (p.k2 * ey + p.k3 * s) ^ 2 := by positivity
    have hid :
        ((1 / 2 : ℝ) * p.mu * vd * p.k2 * c * ey ^ 2
            + (p.mu * vd * p.k3 ^ 2 * c / (2 * p.k2)) * s ^ 2)
          - (-p.mu * vd * p.k3 * c * ey * s)
        = (p.mu * vd * c / (2 * p.k2)) * (p.k2 * ey + p.k3 * s) ^ 2 := by
      field_simp [ne_of_gt hk2]
      try ring
    linarith
  have hy1 :
      -p.mu * vd * p.k3 * c * ey * s
        ≤ (1 / 2 : ℝ) * p.mu * vd * p.k2 * c * ey ^ 2
          + (p.mu * vd * p.k3 ^ 2 / (2 * p.k2)) * s ^ 2 := by
    have h1c_nn : 0 ≤ 1 - c := by linarith
    have hdrop_nn : 0 ≤ (p.mu * vd * p.k3 ^ 2 / (2 * p.k2)) * (1 - c) * s ^ 2 := by positivity
    have hid_c :
        (p.mu * vd * p.k3 ^ 2 / (2 * p.k2)) * s ^ 2
          - (p.mu * vd * p.k3 ^ 2 * c / (2 * p.k2)) * s ^ 2
        = (p.mu * vd * p.k3 ^ 2 / (2 * p.k2)) * (1 - c) * s ^ 2 := by ring
    linarith
  -- Young inequality 2
  have hy2 :
      -p.mu * w * ex * s ≤ (p.k1 / 2) * ex ^ 2 + (p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)) * s ^ 2 := by
    have hsq : 0 ≤ (1 / (2 * p.k1)) * (p.k1 * ex + p.mu * w * s) ^ 2 := by positivity
    have hid_w :
        ((p.k1 / 2) * ex ^ 2 + (p.mu ^ 2 * w ^ 2 / (2 * p.k1)) * s ^ 2)
          - (-p.mu * w * ex * s)
        = (1 / (2 * p.k1)) * (p.k1 * ex + p.mu * w * s) ^ 2 := by
      field_simp [ne_of_gt hk1]
      try ring
    have hw_diff_nn : 0 ≤ w_bar ^ 2 - w ^ 2 := by linarith
    have hw_step_nn : 0 ≤ (p.mu ^ 2 / (2 * p.k1)) * (w_bar ^ 2 - w ^ 2) * s ^ 2 := by positivity
    have hid_wb :
        (p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)) * s ^ 2 - (p.mu ^ 2 * w ^ 2 / (2 * p.k1)) * s ^ 2
        = (p.mu ^ 2 / (2 * p.k1)) * (w_bar ^ 2 - w ^ 2) * s ^ 2 := by ring
    linarith
  -- Lateral coefficient monotonicity
  have hey_term :
      -(1 / 2 : ℝ) * p.mu * vd * p.k2 * c * ey ^ 2
        ≤ -(p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2 := by
    have hvdc : p.vmin * p.c_theta ≤ vd * c :=
      mul_le_mul hvd hc (le_of_lt hcth_pos) (le_of_lt hvd_pos)
    have hfac : 0 ≤ (p.mu * p.k2 / 2) * ey ^ 2 := by positivity
    have hm := mul_le_mul_of_nonneg_right hvdc hfac
    linarith [show (p.vmin * p.c_theta) * ((p.mu * p.k2 / 2) * ey ^ 2)
                = (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2 by ring,
              show (vd * c) * ((p.mu * p.k2 / 2) * ey ^ 2)
                = (1 / 2 : ℝ) * p.mu * vd * p.k2 * c * ey ^ 2 by ring]
  -- Heading s^2 coefficient via (R5) and vd ≥ vmin > 0
  have hk3_two : p.k3 / p.k2 = 2 * (p.k3 / (2 * p.k2)) := by
    field_simp [ne_of_gt hk2]
    try ring
  have hs_coeff_pos : 0 ≤ p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) := by
    have hw_term_nn : 0 ≤ p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin) := by positivity
    have hk3k2 : 0 ≤ p.k3 / (2 * p.k2) := by positivity
    linarith
  have hs_vd_step :
      -vd * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)))
        ≤ -p.vmin * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2))) := by
    have hm := mul_le_mul_of_nonneg_right hvd hs_coeff_pos
    linarith
  have hs_r5_mul :
      -p.vmin * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)))
        + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)
        ≤ -(p.vmin * p.k3 / (2 * p.k2)) := by
    have hm := mul_le_mul_of_nonneg_left hR5_2 (le_of_lt hvmin)
    have hcancel :
        p.vmin * (p.mu * (1 + p.k3 ^ 2 / (2 * p.k2))
            + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin))
          = p.vmin * p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1) := by
      field_simp [ne_of_gt hk1, ne_of_gt hk2, ne_of_gt hvmin]
      try ring
    have hk3_vmin : -p.vmin * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)))
        = -2 * (p.vmin * p.k3 / (2 * p.k2)) + p.vmin * p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) := by
      field_simp [ne_of_gt hk2]
      try ring
    linarith [show p.vmin * (p.k3 / (2 * p.k2)) = p.vmin * p.k3 / (2 * p.k2) by ring]
  have hs_term :
      (-vd * (p.k3 / p.k2 - p.mu) + p.mu * vd * p.k3 ^ 2 / (2 * p.k2)
        + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)) * s ^ 2
        ≤ -(p.vmin * p.k3 / (2 * p.k2)) * s ^ 2 := by
    have hrew :
        -vd * (p.k3 / p.k2 - p.mu) + p.mu * vd * p.k3 ^ 2 / (2 * p.k2)
          = -vd * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2))) := by
      ring
    rw [hrew]
    have hcoef :
        -vd * (p.k3 / p.k2 - p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)))
          + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)
          ≤ -(p.vmin * p.k3 / (2 * p.k2)) := by linarith
    exact mul_le_mul_of_nonneg_right hcoef (sq_nonneg s)
  linarith

/-- **`(R14)` Adaptive Compensation + Projection + Leakage Theorem** -/
theorem WdotComp_bound_R14
    (p : ABSMCParams) (hp : PosDesign p)
    (v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ)
    (hDv0 : 0 ≤ p.Dv) (hDvK : p.Dv ≤ p.Kbar1) (hvt : |v_tilde| ≤ p.Dv)
    (hDw0 : 0 ≤ p.Dw) (hDwK : p.Dw ≤ p.Kbar2) (hwt : |w_tilde| ≤ p.Dw) :
    (-Kh1 * ex * satPhi ex p.phi1 + ex * v_tilde
      - (1 / p.gamma1) * (p.Dv - Kh1) * Kh1Dot p ex Kh1)
    + ((1 / p.k2) * (-Kh2 * (etaTheta p ey s c) * satPhi (etaTheta p ey s c) p.phi2
        + (etaTheta p ey s c) * w_tilde)
      - (1 / (p.gamma2 * p.k2)) * (p.Dw - Kh2) * Kh2Dot p ey s c Kh2)
    ≤ -(p.rho1 / 2) * (p.Dv - Kh1) ^ 2
      - (p.rho2 / (2 * p.k2)) * (p.Dw - Kh2) ^ 2
      + DeltaRes p := by
  have hk2 := hp.hk2
  unfold Kh1Dot Kh2Dot DeltaRes
  have hch1 :=
    channel_adaptive_comp_bound ex v_tilde Kh1 p.Dv p.Kbar1 p.phi1 p.gamma1 p.rho1
      hp.hphi1 hp.hgamma1 (le_of_lt hp.hrho1) hDv0 hDvK hvt
  set eta := etaTheta p ey s c
  have hch2_raw :=
    channel_adaptive_comp_bound eta w_tilde Kh2 p.Dw p.Kbar2 p.phi2 p.gamma2 p.rho2
      hp.hphi2 hp.hgamma2 (le_of_lt hp.hrho2) hDw0 hDwK hwt
  have hk2_inv : 0 ≤ (1 / p.k2 : ℝ) := by positivity
  have hch2 := mul_le_mul_of_nonneg_left hch2_raw hk2_inv
  have hlhs2 :
      (1 / p.k2) * (-Kh2 * eta * satPhi eta p.phi2 + eta * w_tilde
        - (1 / p.gamma2) * (p.Dw - Kh2)
          * projInterval p.Kbar2 (p.gamma2 * (eta * satPhi eta p.phi2 - p.rho2 * Kh2)) Kh2)
      = (1 / p.k2) * (-Kh2 * eta * satPhi eta p.phi2 + eta * w_tilde)
        - (1 / (p.gamma2 * p.k2)) * (p.Dw - Kh2)
          * projInterval p.Kbar2 (p.gamma2 * (eta * satPhi eta p.phi2 - p.rho2 * Kh2)) Kh2 := by
    field_simp [ne_of_gt hk2, ne_of_gt hp.hgamma2]
    try ring
  have hrhs2 :
      (1 / p.k2) * (-(p.rho2 / 2) * (p.Dw - Kh2) ^ 2 + p.Dw * p.phi2 / 4 + (p.rho2 / 2) * p.Dw ^ 2)
      = -(p.rho2 / (2 * p.k2)) * (p.Dw - Kh2) ^ 2
        + p.Dw * p.phi2 / (4 * p.k2) + (p.rho2 / (2 * p.k2)) * p.Dw ^ 2 := by
    field_simp [ne_of_gt hk2]
    try ring
  linarith

/-- Helper lemma: `α * W ≤ Diss` via the 5 component ratios in `(R7)`. -/
theorem alpha_mul_WFull_le_dissipation
    (p : ABSMCParams) (hp : PosDesign p)
    (hR5_1 : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c Kh1 Kh2 : ℝ)
    (hsc : UnitCircle s c) (hc0 : 0 ≤ c) :
    alphaRate p * WFull p ex ey s c Kh1 Kh2
      ≤ (p.k1 / 2) * ex ^ 2
        + (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2
        + (p.vmin * p.k3 / (2 * p.k2)) * s ^ 2
        + (p.rho1 / 2) * (p.Dv - Kh1) ^ 2
        + (p.rho2 / (2 * p.k2)) * (p.Dw - Kh2) ^ 2 := by
  have hk2 := hp.hk2
  have hgamma1 := hp.hgamma1
  have hgamma2 := hp.hgamma2
  have hW0_up := W0_upper_R12 p hp hR5_1 ex ey s c hsc hc0
  have halpha_pos : 0 ≤ alphaRate p := le_of_lt (alphaRate_pos p hp)
  have ha1 : alphaRate p ≤ p.k1 := min_le_left _ _
  have ha_rest1 := min_le_right p.k1
    (min (2 * p.mu * p.vmin * p.k2 * p.c_theta / 3)
      (min (2 * p.vmin * p.k3 / 5) (min (p.gamma1 * p.rho1) (p.gamma2 * p.rho2))))
  have ha2 : alphaRate p ≤ 2 * p.mu * p.vmin * p.k2 * p.c_theta / 3 :=
    le_trans ha_rest1 (min_le_left _ _)
  have ha_rest2 := le_trans ha_rest1 (min_le_right _ _)
  have ha3 : alphaRate p ≤ 2 * p.vmin * p.k3 / 5 :=
    le_trans ha_rest2 (min_le_left _ _)
  have ha_rest3 := le_trans ha_rest2 (min_le_right _ _)
  have ha4 : alphaRate p ≤ p.gamma1 * p.rho1 :=
    le_trans ha_rest3 (min_le_left _ _)
  have ha5 : alphaRate p ≤ p.gamma2 * p.rho2 :=
    le_trans ha_rest3 (min_le_right _ _)
  have ht1 : alphaRate p * ((1 / 2 : ℝ) * ex ^ 2) ≤ (p.k1 / 2) * ex ^ 2 := by
    nlinarith [sq_nonneg ex]
  have ht2 : alphaRate p * ((3 / 4 : ℝ) * ey ^ 2) ≤ (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2 := by
    nlinarith [sq_nonneg ey]
  have ht3 : alphaRate p * ((5 / (4 * p.k2)) * s ^ 2) ≤ (p.vmin * p.k3 / (2 * p.k2)) * s ^ 2 := by
    have hk2_inv : 0 ≤ (5 / (4 * p.k2) : ℝ) := by positivity
    have hm := mul_le_mul_of_nonneg_right ha3 hk2_inv
    have hid : (2 * p.vmin * p.k3 / 5) * (5 / (4 * p.k2)) = p.vmin * p.k3 / (2 * p.k2) := by
      field_simp [ne_of_gt hk2]
      try ring
    have hcoef : alphaRate p * (5 / (4 * p.k2)) ≤ p.vmin * p.k3 / (2 * p.k2) := by linarith
    have hm2 := mul_le_mul_of_nonneg_right hcoef (sq_nonneg s)
    linarith [show alphaRate p * (5 / (4 * p.k2)) * s ^ 2 = alphaRate p * ((5 / (4 * p.k2)) * s ^ 2) by ring]
  have ht4 :
      alphaRate p * ((1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2)
        ≤ (p.rho1 / 2) * (p.Dv - Kh1) ^ 2 := by
    have hg_inv : 0 ≤ (1 / (2 * p.gamma1) : ℝ) := by positivity
    have hm := mul_le_mul_of_nonneg_right ha4 hg_inv
    have hid : (p.gamma1 * p.rho1) * (1 / (2 * p.gamma1)) = p.rho1 / 2 := by
      field_simp [ne_of_gt hgamma1]
      try ring
    have hcoef : alphaRate p * (1 / (2 * p.gamma1)) ≤ p.rho1 / 2 := by linarith
    have hm2 := mul_le_mul_of_nonneg_right hcoef (sq_nonneg (p.Dv - Kh1))
    linarith [show alphaRate p * (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2
                = alphaRate p * ((1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2) by ring]
  have ht5 :
      alphaRate p * ((1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2)
        ≤ (p.rho2 / (2 * p.k2)) * (p.Dw - Kh2) ^ 2 := by
    have hg_inv : 0 ≤ (1 / (2 * p.gamma2 * p.k2) : ℝ) := by positivity
    have hm := mul_le_mul_of_nonneg_right ha5 hg_inv
    have hid : (p.gamma2 * p.rho2) * (1 / (2 * p.gamma2 * p.k2)) = p.rho2 / (2 * p.k2) := by
      field_simp [ne_of_gt hgamma2, ne_of_gt hk2]
      try ring
    have hcoef : alphaRate p * (1 / (2 * p.gamma2 * p.k2)) ≤ p.rho2 / (2 * p.k2) := by linarith
    have hm2 := mul_le_mul_of_nonneg_right hcoef (sq_nonneg (p.Dw - Kh2))
    linarith [show alphaRate p * (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2
                = alphaRate p * ((1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2) by ring]
  have hW_up :
      WFull p ex ey s c Kh1 Kh2
        ≤ (1 / 2 : ℝ) * ex ^ 2 + (3 / 4 : ℝ) * ey ^ 2 + (5 / (4 * p.k2)) * s ^ 2
          + (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2
          + (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2 := by
    unfold WFull
    linarith
  have halpha_W := mul_le_mul_of_nonneg_left hW_up halpha_pos
  linarith

/-- **Main Stage 1 Master Inequality (`Ẇ ≤ -α W + Δ`)** -/
theorem WFullDot_le_neg_alpha_W_add_Delta
    (p : ABSMCParams) (hp : PosDesign p)
    (w_bar vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ)
    (hsc : UnitCircle s c)
    (hc : p.c_theta ≤ c)
    (hvd : p.vmin ≤ vd)
    (hw_sq : w ^ 2 ≤ w_bar ^ 2)
    (hR5_1 : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (hR5_2 : p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin)
      ≤ p.k3 / (2 * p.k2))
    (hDv0 : 0 ≤ p.Dv) (hDvK : p.Dv ≤ p.Kbar1) (hvt : |v_tilde| ≤ p.Dv)
    (hDw0 : 0 ≤ p.Dw) (hDwK : p.Dw ≤ p.Kbar2) (hwt : |w_tilde| ≤ p.Dw) :
    WFullDotKinematic p vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
      ≤ -alphaRate p * WFull p ex ey s c Kh1 Kh2 + DeltaRes p := by
  have hdecomp := W0_dot_exact_decomposition p hp vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
  have hnom := WdotNom_bound_R13 p hp w_bar vd w ex ey s c hsc hc hvd hw_sq hR5_2
  have hcomp := WdotComp_bound_R14 p hp v_tilde w_tilde ex ey s c Kh1 Kh2 hDv0 hDvK hvt hDw0 hDwK hwt
  have hc0 : 0 ≤ c := le_trans (le_of_lt hp.hcth_pos) hc
  have hdiss := alpha_mul_WFull_le_dissipation p hp hR5_1 ex ey s c Kh1 Kh2 hsc hc0
  unfold WFullDotKinematic
  linarith

/-- **`(R11)` Residual Set Coordinate Bounds** -/
theorem residual_set_bounds_R11
    (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c Kh1 Kh2 : ℝ)
    (hsc : UnitCircle s c)
    (hW_res : WFull p ex ey s c Kh1 Kh2 ≤ DeltaRes p / alphaRate p) :
    ex ^ 2 ≤ 2 * (DeltaRes p / alphaRate p)
      ∧ ey ^ 2 ≤ 4 * (DeltaRes p / alphaRate p)
      ∧ s ^ 2 ≤ 4 * p.k2 * (DeltaRes p / alphaRate p) :=
  sublevel_state_bounds p hp hmu_sq ex ey s c Kh1 Kh2 (DeltaRes p / alphaRate p) hsc hW_res

end ABSMCFormal
