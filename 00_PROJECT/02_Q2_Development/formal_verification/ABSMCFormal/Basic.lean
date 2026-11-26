import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp

/-!
# Stage 1 Basic Building Blocks for ABSMC-Repaired Formal Verification

This module formalizes the elementary algebraic primitives used in the Stage 1
Lyapunov derivative analysis (`ABSMC_Q2_Lyapunov.md`, R0–R14):
1. Unit-circle representation `(s, c : ℝ)` with explicit `s ^ 2 + c ^ 2 = 1`
   and the exact two-sided trigonometric bounds `(1/2) s^2 ≤ 1 - c ≤ s^2` (for `c ≥ 0`).
2. Scalar boundary-layer saturation `sat(u) = max(-1, min(1, u))`, exact `phi / 4`
   residual bound, and tightness at `z = phi / 2`.
3. Discontinuous convex interval projection `Proj_{[0, Kbar]}(tau; Kh)` and its
   variational inequality `-(D - Kh) * Proj(tau; Kh) ≤ -(D - Kh) * tau` when `0 ≤ D ≤ Kbar`,
   plus the `sigma`-modification leakage completion-of-squares bound.

Zero custom `axiom`s and zero `sorry`s are used.
-/

namespace ABSMCFormal

open Classical

/-! ## 1. Unit-Circle Algebraic Representation (`s = sin e_θ`, `c = cos e_θ`) -/

/-- Explicit algebraic unit-circle constraint `s^2 + c^2 = 1`. -/
def UnitCircle (s c : ℝ) : Prop :=
  s ^ 2 + c ^ 2 = 1

theorem s_sq_le_one {s c : ℝ} (hsc : UnitCircle s c) : s ^ 2 ≤ 1 := by
  unfold UnitCircle at hsc
  nlinarith [sq_nonneg c]

theorem c_sq_le_one {s c : ℝ} (hsc : UnitCircle s c) : c ^ 2 ≤ 1 := by
  unfold UnitCircle at hsc
  nlinarith [sq_nonneg s]

theorem c_le_one {s c : ℝ} (hsc : UnitCircle s c) : c ≤ 1 := by
  unfold UnitCircle at hsc
  nlinarith [sq_nonneg (1 - c), sq_nonneg s]

theorem neg_one_le_c {s c : ℝ} (hsc : UnitCircle s c) : -1 ≤ c := by
  unfold UnitCircle at hsc
  nlinarith [sq_nonneg (1 + c), sq_nonneg s]

/-- Lower unit-circle envelope `(1/2) * s^2 ≤ 1 - c`, valid on the entire unit circle. -/
theorem half_s_sq_le_one_sub_c {s c : ℝ} (hsc : UnitCircle s c) :
    (1 / 2 : ℝ) * s ^ 2 ≤ 1 - c := by
  unfold UnitCircle at hsc
  nlinarith [sq_nonneg (1 - c)]

/-- Upper unit-circle envelope `1 - c ≤ s^2`, valid whenever `0 ≤ c` (`|e_θ| ≤ π/2`). -/
theorem one_sub_c_le_s_sq {s c : ℝ} (hsc : UnitCircle s c) (hc : 0 ≤ c) :
    1 - c ≤ s ^ 2 := by
  have hc1 : c ≤ 1 := c_le_one hsc
  unfold UnitCircle at hsc
  nlinarith

/-- Witness showing `0 ≤ c` (`|e_θ| ≤ π/2`) is strictly required for `1 - c ≤ s^2`:
at `s = 0, c = -1` (`e_θ = ±π`), `1 - c = 2 > 0 = s^2`. -/
theorem one_sub_c_gt_s_sq_when_c_neg :
    ∃ s c : ℝ, UnitCircle s c ∧ c < 0 ∧ s ^ 2 < 1 - c := by
  refine ⟨0, -1, ?_, by norm_num, by norm_num⟩
  unfold UnitCircle
  norm_num

/-! ## 2. Scalar Saturation `sat` and Exact `phi / 4` Boundary-Layer Residual -/

/-- Standard scalar saturation `sat(u) = max(-1, min(1, u))`. -/
noncomputable def sat (u : ℝ) : ℝ :=
  max (-1) (min 1 u)

/-- Boundary-layer saturation `sat(z / phi)`. -/
noncomputable def satPhi (z phi : ℝ) : ℝ :=
  sat (z / phi)

theorem sat_bounds (u : ℝ) : -1 ≤ sat u ∧ sat u ≤ 1 := by
  unfold sat
  refine ⟨le_max_left (-1) (min 1 u), max_le (by norm_num) (min_le_left 1 u)⟩

theorem abs_sat_le_one (u : ℝ) : |sat u| ≤ 1 :=
  abs_le.mpr (sat_bounds u)

theorem sat_of_ge_one {u : ℝ} (hu : 1 ≤ u) : sat u = 1 := by
  unfold sat
  rw [min_eq_left hu]
  exact max_eq_right (by norm_num)

theorem sat_of_le_neg_one {u : ℝ} (hu : u ≤ -1) : sat u = -1 := by
  unfold sat
  have hmin : min 1 u = u := min_eq_right (by linarith)
  rw [hmin]
  exact max_eq_left hu

theorem sat_of_mem_Icc {u : ℝ} (h1 : -1 ≤ u) (h2 : u ≤ 1) : sat u = u := by
  unfold sat
  rw [min_eq_right h2, max_eq_right h1]

/-- Sign-matching nonnegativity `0 ≤ z * sat(z / phi)` for `phi > 0`. -/
theorem mul_satPhi_nonneg (z : ℝ) {phi : ℝ} (hphi : 0 < phi) :
    0 ≤ z * satPhi z phi := by
  unfold satPhi
  set u := z / phi with hu_def
  have hz : z = u * phi := by
    rw [hu_def]
    field_simp [ne_of_gt hphi]
  rw [hz]
  rcases le_or_gt u (-1) with hle | hgt
  · rw [sat_of_le_neg_one hle]
    nlinarith
  · rcases le_or_gt 1 u with hge | hlt
    · rw [sat_of_ge_one hge]
      nlinarith
    · rw [sat_of_mem_Icc (le_of_lt hgt) (le_of_lt hlt)]
      have hu2 : 0 ≤ u ^ 2 := sq_nonneg u
      have hp := mul_nonneg hu2 (le_of_lt hphi)
      linarith [show u * phi * u = u ^ 2 * phi by ring]

/-- Textbook boundary-layer bound `|z| * (1 - sat(|z| / phi)) ≤ phi / 4` for `phi > 0`. -/
theorem abs_mul_one_sub_satPhi_le_quarter (z : ℝ) {phi : ℝ} (hphi : 0 < phi) :
    |z| * (1 - satPhi |z| phi) ≤ phi / 4 := by
  unfold satPhi
  set a := |z|
  have ha : 0 ≤ a := abs_nonneg z
  set u := a / phi with hu_def
  have ha_eq : a = u * phi := by
    rw [hu_def]
    field_simp [ne_of_gt hphi]
  have hu_nonneg : 0 ≤ u := div_nonneg ha (le_of_lt hphi)
  rw [ha_eq]
  rcases le_or_gt 1 u with hge | hlt
  · rw [sat_of_ge_one hge]
    linarith
  · rw [sat_of_mem_Icc (by linarith) (le_of_lt hlt)]
    have hsq : 0 ≤ phi * (u - 1 / 2) ^ 2 := by positivity
    have hid : phi / 4 - u * phi * (1 - u) = phi * (u - 1 / 2) ^ 2 := by ring
    linarith

/-- Tightness of `phi / 4`: equality holds at `z = phi / 2` for every `phi > 0`. -/
theorem satPhi_quarter_tight {phi : ℝ} (hphi : 0 < phi) :
    |phi / 2| * (1 - satPhi |phi / 2| phi) = phi / 4 := by
  have hp2 : 0 ≤ phi / 2 := by linarith
  rw [abs_of_nonneg hp2]
  unfold satPhi
  have hdiv : (phi / 2) / phi = (1 / 2 : ℝ) := by
    field_simp [ne_of_gt hphi]
    ring
  rw [hdiv, sat_of_mem_Icc (by norm_num) (by norm_num)]
  ring

/-- Direct disturbance vs. boundary-layer switching residual bound:
for `|d| ≤ D`, `0 ≤ D`, and `0 < phi`, `z * d - D * z * sat(z / phi) ≤ D * phi / 4`. -/
theorem disturbance_satPhi_le_quarter (z d D phi : ℝ)
    (hphi : 0 < phi) (hD : 0 ≤ D) (hd : |d| ≤ D) :
    z * d - D * z * satPhi z phi ≤ D * phi / 4 := by
  have hd_bounds : -D ≤ d ∧ d ≤ D := abs_le.mp hd
  unfold satPhi
  set u := z / phi with hu_def
  have hz : z = u * phi := by
    rw [hu_def]
    field_simp [ne_of_gt hphi]
  rw [hz]
  rcases le_or_gt u (-1) with hle | hgt
  · rw [sat_of_le_neg_one hle]
    have hup_neg : u * phi ≤ 0 := by nlinarith
    have hdiff_nn : 0 ≤ -(u * phi) * (d + D) :=
      mul_nonneg (by linarith) (by linarith [hd_bounds.1])
    have hid : u * phi * d - D * (u * phi) * (-1) = u * phi * (d + D) := by ring
    have hdp : 0 ≤ D * phi / 4 := by positivity
    linarith [show -(u * phi) * (d + D) = -(u * phi * (d + D)) by ring]
  · rcases le_or_gt 1 u with hge | hlt
    · rw [sat_of_ge_one hge]
      have hup_pos : 0 ≤ u * phi := by nlinarith
      have hdiff_nn : 0 ≤ (u * phi) * (D - d) :=
        mul_nonneg hup_pos (by linarith [hd_bounds.2])
      have hid : u * phi * d - D * (u * phi) * 1 = -(u * phi * (D - d)) := by ring
      have hdp : 0 ≤ D * phi / 4 := by positivity
      linarith
    · rw [sat_of_mem_Icc (le_of_lt hgt) (le_of_lt hlt)]
      rcases le_or_gt 0 u with hu0 | hu_neg
      · have hup : 0 ≤ u * phi := mul_nonneg hu0 (le_of_lt hphi)
        have hzd : u * phi * d ≤ u * phi * D :=
          mul_le_mul_of_nonneg_left hd_bounds.2 hup
        have hsq : 0 ≤ D * phi * (u - 1 / 2) ^ 2 := by positivity
        have hid : D * phi / 4 - (u * phi * D - D * (u * phi) * u) = D * phi * (u - 1 / 2) ^ 2 := by
          ring
        linarith
      · have hup : 0 ≤ -(u * phi) := by nlinarith
        have hzd_nn : 0 ≤ -(u * phi) * (d + D) :=
          mul_nonneg hup (by linarith [hd_bounds.1])
        have hzd : u * phi * d ≤ -(u * phi) * D := by linarith [show -(u * phi) * (d + D) = -(u * phi * d) - u * phi * D by ring]
        have hsq : 0 ≤ D * phi * (u + 1 / 2) ^ 2 := by positivity
        have hid : D * phi / 4 - (-(u * phi) * D - D * (u * phi) * u) = D * phi * (u + 1 / 2) ^ 2 := by
          ring
        linarith

/-! ## 3. Convex Interval Projection `Proj_{[0, Kbar]}` and Leakage Bound -/

/-- Discontinuous convex projection onto `[0, Kbar]` from (R3a)–(R3b). -/
noncomputable def projInterval (Kbar tau Kh : ℝ) : ℝ :=
  if (Kh = 0 ∧ tau < 0) ∨ (Kh = Kbar ∧ 0 < tau) then 0 else tau

/-- Fundamental projection variational inequality: whenever the true disturbance bound
satisfies `0 ≤ D ≤ Kbar`, projection never increases `-(D - Kh) * Kh_dot`. -/
theorem projInterval_variational_bound {D Kbar : ℝ}
    (hD0 : 0 ≤ D) (hDK : D ≤ Kbar) (tau Kh : ℝ) :
    -(D - Kh) * projInterval Kbar tau Kh ≤ -(D - Kh) * tau := by
  unfold projInterval
  split_ifs with h
  · rcases h with ⟨rfl, htau⟩ | ⟨rfl, htau⟩ <;> nlinarith
  · linarith

/-- `sigma`-modification completion of squares:
`(D - Kh) * Kh ≤ -(1/2) * (D - Kh)^2 + (1/2) * D^2`, since the difference is `(1/2) * Kh^2 ≥ 0`. -/
theorem leakage_cross_bound (D Kh : ℝ) :
    (D - Kh) * Kh ≤ -(1 / 2 : ℝ) * (D - Kh) ^ 2 + (1 / 2 : ℝ) * D ^ 2 := by
  nlinarith [sq_nonneg Kh]

/-- Single-channel combined adaptive compensation + projection + leakage inequality
used identically in both longitudinal (`e_x`) and angular (`η_θ`) channels (R14). -/
theorem channel_adaptive_comp_bound
    (z d Kh D Kbar phi gamma rho : ℝ)
    (hphi : 0 < phi) (hgamma : 0 < gamma) (hrho : 0 ≤ rho)
    (hD0 : 0 ≤ D) (hDK : D ≤ Kbar) (hd : |d| ≤ D) :
    -Kh * z * satPhi z phi + z * d
      - (1 / gamma) * (D - Kh) * projInterval Kbar (gamma * (z * satPhi z phi - rho * Kh)) Kh
      ≤ -(rho / 2) * (D - Kh) ^ 2 + D * phi / 4 + (rho / 2) * D ^ 2 := by
  have hproj :=
    projInterval_variational_bound hD0 hDK (gamma * (z * satPhi z phi - rho * Kh)) Kh
  have hgam_inv : 0 ≤ (1 / gamma : ℝ) := by positivity
  have hstep1 :
      -(1 / gamma) * (D - Kh) * projInterval Kbar (gamma * (z * satPhi z phi - rho * Kh)) Kh
        ≤ -(1 / gamma) * (D - Kh) * (gamma * (z * satPhi z phi - rho * Kh)) := by
    have hm := mul_le_mul_of_nonneg_left hproj hgam_inv
    linarith [show (1 / gamma) * (-(D - Kh) * projInterval Kbar (gamma * (z * satPhi z phi - rho * Kh)) Kh)
                = -(1 / gamma) * (D - Kh) * projInterval Kbar (gamma * (z * satPhi z phi - rho * Kh)) Kh by ring,
              show (1 / gamma) * (-(D - Kh) * (gamma * (z * satPhi z phi - rho * Kh)))
                = -(1 / gamma) * (D - Kh) * (gamma * (z * satPhi z phi - rho * Kh)) by ring]
  have hsimp :
      -(1 / gamma) * (D - Kh) * (gamma * (z * satPhi z phi - rho * Kh))
        = -(D - Kh) * (z * satPhi z phi - rho * Kh) := by
    field_simp [ne_of_gt hgamma]
    ring
  have hdist := disturbance_satPhi_le_quarter z d D phi hphi hD0 hd
  have hleak := leakage_cross_bound D Kh
  have hrho_leak : rho * ((D - Kh) * Kh) ≤ rho * (-(1 / 2 : ℝ) * (D - Kh) ^ 2 + (1 / 2 : ℝ) * D ^ 2) :=
    mul_le_mul_of_nonneg_left hleak hrho
  linarith [show -(D - Kh) * (z * satPhi z phi - rho * Kh)
              = -(D - Kh) * (z * satPhi z phi) + rho * ((D - Kh) * Kh) by ring]

end ABSMCFormal
