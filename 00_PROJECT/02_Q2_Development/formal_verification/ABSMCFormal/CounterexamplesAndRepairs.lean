import ABSMCFormal.LyapunovCore

/-!
# Counterexamples, Certificate Contrasts, and `(A2+)` Boundary Perturbation Repair

This module machine-checks in Lean 4:
1. **Universal No-Wrap Falsification of Draft Q2's Sign Hypothesis (Step 1.3 & Eq. 15)**
2. **Concrete `v6` Table III Circle Numerical Counterexample to Draft Eq. (15)** and
   **Unbounded Lateral Error Counterexample to Draft Eq. (16)**
3. **Necessity of Exogenous Hypothesis `(A2)` (`D_i ≤ K̄_si`)** and **Explicit Feasible `(A3v)`
   Failure Witness on Published `MATLAB_Circle` Gains** vs **Section 5 & Commissioning Certificates**
4. **Newly Identified `(A2+)` Boundary Perturbation Gap & Repaired Perturbed Dissipation Theorem**
-/

namespace ABSMCFormal

/-! ## 1. Falsification of Draft Q2's Sign Hypothesis & Missing `e_y^2` Dissipation -/

theorem draft_sign_hypothesis_false_forall_c_pos
    (c_gain phi2 pi_val : ℝ)
    (hc : 0 < c_gain) (hphi : 0 < phi2) (hpi : phi2 < pi_val) :
    ∃ eth ey : ℝ,
      0 < eth ∧ eth < pi_val / 2 ∧ ey < 0 ∧
      -pi_val < eth + c_gain * ey ∧ eth + c_gain * ey ≤ -phi2 ∧
      satPhi (eth + c_gain * ey) phi2 = -1 ∧
      ∀ (s Kh2 k2 : ℝ), 0 < s → 0 < Kh2 → 0 < k2 →
        0 < -(Kh2 / k2) * s * satPhi (eth + c_gain * ey) phi2 := by
  let eth := (pi_val - phi2) / 4
  let ey := -(eth + (phi2 + pi_val) / 2) / c_gain
  have hsig : eth + c_gain * ey = -(phi2 + pi_val) / 2 := by
    dsimp [ey, eth]
    field_simp [ne_of_gt hc]
    try ring
  have hsat_neg : satPhi (eth + c_gain * ey) phi2 = -1 := by
    unfold satPhi
    rw [hsig]
    apply sat_of_le_neg_one
    rw [div_le_iff₀ hphi]
    linarith
  refine ⟨eth, ey, ?_, ?_, ?_, ?_, ?_, hsat_neg, ?_⟩
  · dsimp [eth]; linarith
  · dsimp [eth]; linarith
  · dsimp [ey, eth]
    exact div_neg_of_neg_of_pos (by linarith) hc
  · linarith
  · linarith
  · intro s Kh2 k2 hs hKh2 hk2
    rw [hsat_neg]
    have hpos : 0 < (Kh2 / k2) * s := mul_pos (div_pos hKh2 hk2) hs
    linarith

theorem draft_eq15_v6_circle_counterexample (s20 c20 : ℝ)
    (hsc : UnitCircle s20 c20) (hs_pos : 0 < s20) :
    let k1 : ℝ := 0.35
    let k2 : ℝ := 12.8544
    let k3 : ℝ := 4.6899
    let vd : ℝ := 0.108
    let phi1 : ℝ := 0.12893
    let phi2 : ℝ := 0.21354
    let c_gain : ℝ := 2.0
    let ex : ℝ := 0.12893
    let ey : ℝ := -0.15
    let eth : ℝ := 0.02
    let sigma2 : ℝ := eth + c_gain * ey
    let Kh1 : ℝ := 0.01
    let v_tilde : ℝ := 0.01
    let Kh2 : ℝ := 0.02
    let w_tilde : ℝ := 0.0
    let Vdot_eq14 : ℝ :=
      -k1 * ex ^ 2 - Kh1 * ex * satPhi ex phi1 + ex * v_tilde
      - (vd * k3 / k2) * s20 ^ 2 - (Kh2 / k2) * s20 * satPhi sigma2 phi2 + (s20 / k2) * w_tilde
    let RHS_eq15 : ℝ := -k1 * ex ^ 2 - (vd * k3 / k2) * s20 ^ 2
    |ex| ≥ phi1 ∧ |sigma2| ≥ phi2 ∧ -3.14 < sigma2 ∧ sigma2 < 3.14 ∧ RHS_eq15 < Vdot_eq14 := by
  dsimp only
  have _ := hsc
  have hsat1 : satPhi (0.12893 : ℝ) 0.12893 = 1 := by
    unfold satPhi
    exact sat_of_ge_one (by norm_num)
  have hsat2 : satPhi ((0.02 : ℝ) + 2.0 * (-0.15)) 0.21354 = -1 := by
    unfold satPhi
    exact sat_of_le_neg_one (by norm_num)
  have habs1 : |(0.12893 : ℝ)| ≥ 0.12893 := by
    rw [abs_of_nonneg (by norm_num)]
  have habs2 : |(0.02 : ℝ) + 2.0 * (-0.15)| ≥ 0.21354 := by
    rw [show (0.02 : ℝ) + 2.0 * (-0.15) = -0.28 by norm_num, abs_of_neg (by norm_num)]
    norm_num
  refine ⟨habs1, habs2, by norm_num, by norm_num, ?_⟩
  rw [hsat1, hsat2]
  linarith

theorem draft_missing_ey_dissipation_unbounded
    (k2 alpha Delta_bound M : ℝ) (_hk2 : 0 < k2) (hDelta : 0 < Delta_bound) :
    ∃ ex ey s c : ℝ,
      UnitCircle s c ∧
      M < (1 / 2 : ℝ) * ex ^ 2 + (1 / 2 : ℝ) * ey ^ 2 + (1 - c) / k2 ∧
      0 < -alpha * ((1 / 2 : ℝ) * ex ^ 2 + (1 - c) / k2) + Delta_bound := by
  refine ⟨0, |M| + 2, 0, 1, ?_, ?_, ?_⟩
  · unfold UnitCircle; norm_num
  · have hM : M ≤ |M| := le_abs_self M
    have hsq : 2 * |M| + 4 ≤ (|M| + 2) ^ 2 := by nlinarith [abs_nonneg M, sq_nonneg |M|]
    have hz0 : (1 / 2 : ℝ) * 0 ^ 2 + (1 - 1) / k2 = 0 := by ring
    linarith
  · have hz : (1 / 2 : ℝ) * 0 ^ 2 + (1 - 1) / k2 = 0 := by ring
    rw [hz, mul_zero]
    linarith

/-! ## 2. Necessity of Exogenous `(A2)` (`D ≤ Kbar`) & Published `MATLAB_Circle` `(A3v)` Witness -/

theorem projInterval_fails_when_D_gt_Kbar
    {D Kbar tau : ℝ} (hgt : Kbar < D) (htau : 0 < tau) :
    -(D - Kbar) * tau < -(D - Kbar) * projInterval Kbar tau Kbar := by
  unfold projInterval
  rw [if_pos (Or.inr ⟨rfl, htau⟩)]
  have hpos : 0 < (D - Kbar) * tau := mul_pos (by linarith) htau
  linarith

theorem matlab_circle_A3v_feasible_witness :
    let p : ABSMCParams := {
      k1 := 0.35, k2 := 12.8544, k3 := 4.6899,
      phi1 := 0.05, phi2 := 0.08,
      gamma1 := 1.5, gamma2 := 1.5,
      rho1 := 0.05, rho2 := 0.05,
      Kbar1 := 0.05, Kbar2 := 0.12,
      mu := 0.05,
      vmin := 0.108, vmax := 0.108, wmax_d := 0.108,
      c_theta := 0.707106, s_theta := 0.707107,
      h := 0.004332,
      Dv := 0.01, Dw := 0.02
    }
    let ex : ℝ := 0.08716
    let ey : ℝ := 0
    let s : ℝ := 0
    let c : ℝ := 1
    let Kh1 : ℝ := 0.05
    let Kh2 : ℝ := 0.02
    UnitCircle s c
      ∧ 0 ≤ Kh1 ∧ Kh1 ≤ p.Kbar1
      ∧ 0 ≤ Kh2 ∧ Kh2 ≤ p.Kbar2
      ∧ WFull p ex ey s c Kh1 Kh2 < p.h
      ∧ (0.18 : ℝ) < vcCmd p p.vmax ex c Kh1
      ∧ p.h < WFull p 0.0872 ey s c Kh1 Kh2 := by
  dsimp only
  have hsat : satPhi (0.08716 : ℝ) 0.05 = 1 := by
    unfold satPhi
    exact sat_of_ge_one (by norm_num)
  refine ⟨by unfold UnitCircle; norm_num, by norm_num, by norm_num, by norm_num, by norm_num, ?_, ?_, ?_⟩
  · unfold WFull W0
    norm_num
  · unfold vcCmd
    rw [hsat]
    norm_num
  · unfold WFull W0
    norm_num

theorem section5_and_commissioning_certificates_pass :
    let p_sec5 : ABSMCParams := {
      k1 := 0.35, k2 := 12.8544, k3 := 4.6899,
      phi1 := 0.02, phi2 := 0.02,
      gamma1 := 2.0, gamma2 := 2.0,
      rho1 := 0.05, rho2 := 0.05,
      Kbar1 := 0.02, Kbar2 := 0.10,
      mu := 0.057347,
      vmin := 0.108, vmax := 0.108, wmax_d := 0.108,
      c_theta := 0.707106, s_theta := 0.707107,
      h := 0.0095,
      Dv := 0.01, Dw := 0.02
    }
    let p_comm_N : ABSMCParams := {
      p_sec5 with Kbar1 := 0.025, h := 0.0085, Dv := 0.014, Dw := 0.054
    }
    let p_comm_E15p95 : ABSMCParams := {
      p_sec5 with Kbar1 := 0.025, h := 0.0085, Dv := 0.011, Dw := 0.067
    }
    (p_sec5.Dv ≤ p_sec5.Kbar1 ∧ p_sec5.Dw ≤ p_sec5.Kbar2
      ∧ 4 * p_sec5.k2 * p_sec5.mu ^ 2 ≤ 1
      ∧ p_sec5.h < (0.5 : ℝ) / (4 * p_sec5.k2)
      ∧ DeltaRes p_sec5 < alphaRate p_sec5 * p_sec5.h)
    ∧ (p_comm_N.Dv ≤ p_comm_N.Kbar1 ∧ p_comm_N.Dw ≤ p_comm_N.Kbar2
      ∧ p_comm_N.h < (0.5 : ℝ) / (4 * p_comm_N.k2)
      ∧ DeltaRes p_comm_N < alphaRate p_comm_N * p_comm_N.h)
    ∧ (p_comm_E15p95.Dv ≤ p_comm_E15p95.Kbar1 ∧ p_comm_E15p95.Dw ≤ p_comm_E15p95.Kbar2
      ∧ p_comm_E15p95.h < (0.5 : ℝ) / (4 * p_comm_E15p95.k2)
      ∧ DeltaRes p_comm_E15p95 < alphaRate p_comm_E15p95 * p_comm_E15p95.h) := by
  dsimp only [DeltaRes, alphaRate]
  norm_num

/-! ## 3. Newly Found `(A2+)` Boundary Perturbation Gap (`W(0) = h`) and Exact Repair -/

theorem A2_plus_R5_equality_defect_on_unit_circle
    (k1 k2 k3 vmin mu w_bar w_eps s c : ℝ)
    (hk1 : 0 < k1) (hk2 : 0 < k2) (_hk3 : 0 < k3) (hvmin : 0 < vmin) (_hmu : 0 < mu)
    (_hw_bar : 0 ≤ w_bar) (_hw_gt : w_bar < w_eps)
    (hR5_eq : mu * (1 + k3 ^ 2 / (2 * k2)) + mu ^ 2 * w_bar ^ 2 / (2 * k1 * vmin) = k3 / (2 * k2))
    (_hsc : UnitCircle s c) (hs_ne : s ≠ 0) (_hc_pos : 0 < c)
    (hcollar : (mu * vmin * k3 ^ 2 / (2 * k2)) * (1 - c)
      < (mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2)) / (2 * k1)) :
    let p : ABSMCParams := {
      k1 := k1, k2 := k2, k3 := k3,
      phi1 := 1, phi2 := 1, gamma1 := 1, gamma2 := 1, rho1 := 1, rho2 := 1,
      Kbar1 := 1, Kbar2 := 1, mu := mu, vmin := vmin, vmax := vmin, wmax_d := 0,
      c_theta := c, s_theta := 1, h := 1, Dv := 0, Dw := 0
    }
    let ex := -(mu * w_eps / k1) * s;
    let ey := -(k3 / k2) * s;
    (-(p.k1 / 2) * ex ^ 2 - (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2
      - (p.vmin * p.k3 / (2 * k2)) * s ^ 2
      < WdotNom p vmin w_eps ex ey s c) := by
  dsimp only [WdotNom]
  have hs2 : 0 < s ^ 2 := sq_pos_of_ne_zero hs_ne
  have hdiff :
      (-k1 * (-(mu * w_eps / k1) * s) ^ 2
        - mu * vmin * k2 * c * (-(k3 / k2) * s) ^ 2
        - vmin * (k3 / k2 - mu) * s ^ 2
        - mu * vmin * k3 * c * (-(k3 / k2) * s) * s
        - mu * w_eps * (-(mu * w_eps / k1) * s) * s)
      - (-(k1 / 2) * (-(mu * w_eps / k1) * s) ^ 2
        - (mu * vmin * k2 * c / 2) * (-(k3 / k2) * s) ^ 2
        - (vmin * k3 / (2 * k2)) * s ^ 2)
      = ((mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2)) / (2 * k1)
          - vmin * (k3 / (2 * k2) - mu * (1 + k3 ^ 2 / (2 * k2))
              - mu ^ 2 * w_bar ^ 2 / (2 * k1 * vmin))
          - (mu * vmin * k3 ^ 2 / (2 * k2)) * (1 - c)) * s ^ 2 := by
    field_simp [ne_of_gt hk1, ne_of_gt hk2, ne_of_gt hvmin]
    try ring
  have hzero :
      k3 / (2 * k2) - mu * (1 + k3 ^ 2 / (2 * k2)) - mu ^ 2 * w_bar ^ 2 / (2 * k1 * vmin) = 0 := by
    linarith [hR5_eq]
  rw [hzero, mul_zero, sub_zero] at hdiff
  have hpos_coef :
      0 < (mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2)) / (2 * k1)
        - (mu * vmin * k3 ^ 2 / (2 * k2)) * (1 - c) := by
    linarith
  have hprod : 0 < ((mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2)) / (2 * k1)
        - (mu * vmin * k3 ^ 2 / (2 * k2)) * (1 - c)) * s ^ 2 :=
    mul_pos hpos_coef hs2
  linarith

theorem unit_circle_arbitrarily_close_to_one {delta : ℝ} (hdelta : 0 < delta) :
    ∃ s c : ℝ, UnitCircle s c ∧ s ≠ 0 ∧ 0 < c ∧ 1 - c < delta := by
  let t := min (1 / 2 : ℝ) (delta / 4)
  have ht_pos : 0 < t := lt_min (by norm_num) (by linarith)
  have ht_half : t ≤ 1 / 2 := min_le_left _ _
  have ht_del : t ≤ delta / 4 := min_le_right _ _
  have hden : 0 < 1 + t ^ 2 := by positivity
  refine ⟨2 * t / (1 + t ^ 2), (1 - t ^ 2) / (1 + t ^ 2), ?_, ?_, ?_, ?_⟩
  · unfold UnitCircle
    field_simp [ne_of_gt hden]
    ring
  · exact div_ne_zero (by linarith) (ne_of_gt hden)
  · have hnum : 0 < 1 - t ^ 2 := by nlinarith
    exact div_pos hnum hden
  · have h1c : 1 - (1 - t ^ 2) / (1 + t ^ 2) = 2 * t ^ 2 / (1 + t ^ 2) := by
      field_simp [ne_of_gt hden]
      ring
    rw [h1c, div_lt_iff₀ hden]
    have ht_sq_le : 2 * t ^ 2 ≤ t := by nlinarith [sq_nonneg t]
    have hd_pos : 0 < delta * t ^ 2 := mul_pos hdelta (sq_pos_of_pos ht_pos)
    linarith

noncomputable def deltaAlpha (p : ABSMCParams) (w_bar w_eps : ℝ) : ℝ :=
  2 * p.k2 * p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / p.k1

theorem WFullDot_perturbed_on_OmegaW_eps
    (p : ABSMCParams) (hp : PosDesign p)
    (w_bar w_eps vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2 : ℝ)
    (hsc : UnitCircle s c)
    (hc : p.c_theta ≤ c)
    (hvd : p.vmin ≤ vd)
    (hw_eps : w ^ 2 ≤ w_eps ^ 2)
    (hw_mono : w_bar ^ 2 ≤ w_eps ^ 2)
    (hR5_1 : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (hR5_2 : p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin)
      ≤ p.k3 / (2 * p.k2))
    (hDv0 : 0 ≤ p.Dv) (hDvK : p.Dv ≤ p.Kbar1) (hvt : |v_tilde| ≤ p.Dv)
    (hDw0 : 0 ≤ p.Dw) (hDwK : p.Dw ≤ p.Kbar2) (hwt : |w_tilde| ≤ p.Dw) :
    WFullDotKinematic p vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
      ≤ -(alphaRate p - deltaAlpha p w_bar w_eps) * WFull p ex ey s c Kh1 Kh2 + DeltaRes p := by
  have hk1 := hp.hk1
  have hk2 := hp.hk2
  have hmu := hp.hmu
  have hdecomp := W0_dot_exact_decomposition p hp vd wd w v_tilde w_tilde ex ey s c Kh1 Kh2
  have hnom_eps :
      WdotNom p vd w ex ey s c
        ≤ -(p.k1 / 2) * ex ^ 2
          - (p.mu * p.vmin * p.k2 * p.c_theta / 2) * ey ^ 2
          - (p.vmin * p.k3 / (2 * p.k2)) * s ^ 2
          + (p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / (2 * p.k1)) * s ^ 2 := by
    have hsplit :
        WdotNom p vd w ex ey s c
          = WdotNom p vd 0 0 ey s c - p.k1 * ex ^ 2 - p.mu * w * ex * s := by
      unfold WdotNom
      ring
    have hstar :=
      WdotNom_bound_R13 p hp w_bar vd w_bar (-(p.mu * w_bar / p.k1) * s) ey s c
        hsc hc hvd (le_refl _) hR5_2
    have hstar_id :
        WdotNom p vd w_bar (-(p.mu * w_bar / p.k1) * s) ey s c
          + (p.k1 / 2) * (-(p.mu * w_bar / p.k1) * s) ^ 2
        = WdotNom p vd 0 0 ey s c + (p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)) * s ^ 2 := by
      unfold WdotNom
      field_simp [ne_of_gt hk1]
      try ring
    have hsq : 0 ≤ (1 / (2 * p.k1)) * (p.k1 * ex + p.mu * w * s) ^ 2 := by positivity
    have hid_w :
        ((p.k1 / 2) * ex ^ 2 + (p.mu ^ 2 * w ^ 2 / (2 * p.k1)) * s ^ 2)
          - (-p.mu * w * ex * s)
        = (1 / (2 * p.k1)) * (p.k1 * ex + p.mu * w * s) ^ 2 := by
      field_simp [ne_of_gt hk1]
      try ring
    have hw_diff_nn : 0 ≤ w_eps ^ 2 - w ^ 2 := by linarith
    have hw_step_nn : 0 ≤ (p.mu ^ 2 / (2 * p.k1)) * (w_eps ^ 2 - w ^ 2) * s ^ 2 := by positivity
    have hid_we :
        (p.mu ^ 2 * w_eps ^ 2 / (2 * p.k1)) * s ^ 2 - (p.mu ^ 2 * w ^ 2 / (2 * p.k1)) * s ^ 2
        = (p.mu ^ 2 / (2 * p.k1)) * (w_eps ^ 2 - w ^ 2) * s ^ 2 := by ring
    have hid_sub :
        (p.mu ^ 2 * w_eps ^ 2 / (2 * p.k1)) * s ^ 2 - (p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1)) * s ^ 2
        = (p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / (2 * p.k1)) * s ^ 2 := by ring
    linarith
  have hsub := sublevel_state_bounds p hp hR5_1 ex ey s c Kh1 Kh2
    (WFull p ex ey s c Kh1 Kh2) hsc (le_refl _)
  have hs_le_W : s ^ 2 ≤ 4 * p.k2 * WFull p ex ey s c Kh1 Kh2 := hsub.2.2
  have hexcess_coef_nn : 0 ≤ p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / (2 * p.k1) := by
    have hdiff_nn : 0 ≤ w_eps ^ 2 - w_bar ^ 2 := by linarith
    positivity
  have hexcess :
      (p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / (2 * p.k1)) * s ^ 2
        ≤ deltaAlpha p w_bar w_eps * WFull p ex ey s c Kh1 Kh2 := by
    have hm := mul_le_mul_of_nonneg_left hs_le_W hexcess_coef_nn
    unfold deltaAlpha
    have hid :
        (p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / (2 * p.k1)) * (4 * p.k2 * WFull p ex ey s c Kh1 Kh2)
        = (2 * p.k2 * p.mu ^ 2 * (w_eps ^ 2 - w_bar ^ 2) / p.k1) * WFull p ex ey s c Kh1 Kh2 := by
      field_simp [ne_of_gt hk1]
      try ring
    linarith
  have hcomp := WdotComp_bound_R14 p hp v_tilde w_tilde ex ey s c Kh1 Kh2 hDv0 hDvK hvt hDw0 hDwK hwt
  have hc0 : 0 ≤ c := le_trans (le_of_lt hp.hcth_pos) hc
  have hdiss := alpha_mul_WFull_le_dissipation p hp hR5_1 ex ey s c Kh1 Kh2 hsc hc0
  unfold WFullDotKinematic
  linarith [show -(alphaRate p - deltaAlpha p w_bar w_eps) * WFull p ex ey s c Kh1 Kh2
              = -alphaRate p * WFull p ex ey s c Kh1 Kh2 + deltaAlpha p w_bar w_eps * WFull p ex ey s c Kh1 Kh2 by ring]

theorem collar_strict_negativity_A2_plus_repaired
    (p : ABSMCParams) (hp : PosDesign p)
    (w_bar w_eps eps1 eps W_val Wdot_val : ℝ)
    (hR9 : DeltaRes p < alphaRate p * p.h)
    (hW_lo : p.h - eps1 ≤ W_val) (hW_hi : W_val ≤ p.h + eps)
    (hw_mono : w_bar ^ 2 ≤ w_eps ^ 2)
    (hpert : Wdot_val ≤ -(alphaRate p - deltaAlpha p w_bar w_eps) * W_val + DeltaRes p)
    (hsmall : alphaRate p * eps1 + deltaAlpha p w_bar w_eps * (p.h + eps)
      ≤ (alphaRate p * p.h - DeltaRes p) / 2) :
    Wdot_val ≤ -(alphaRate p * p.h - DeltaRes p) / 2 ∧
      -(alphaRate p * p.h - DeltaRes p) / 2 < 0 := by
  have hk1 := hp.hk1
  have hk2 := hp.hk2
  have hmu := hp.hmu
  have halpha_nn : 0 ≤ alphaRate p := le_of_lt (alphaRate_pos p hp)
  have hda_nn : 0 ≤ deltaAlpha p w_bar w_eps := by
    unfold deltaAlpha
    have : 0 ≤ w_eps ^ 2 - w_bar ^ 2 := by linarith
    positivity
  have h1 := mul_le_mul_of_nonneg_left hW_lo halpha_nn
  have h2 := mul_le_mul_of_nonneg_left hW_hi hda_nn
  refine ⟨?_, by linarith⟩
  linarith [show -(alphaRate p - deltaAlpha p w_bar w_eps) * W_val
              = -alphaRate p * W_val + deltaAlpha p w_bar w_eps * W_val by ring,
            show alphaRate p * (p.h - eps1) = alphaRate p * p.h - alphaRate p * eps1 by ring]

/-! ## 4. Targeted Regression Theorems: Projection Boundaries, `D = 0`, Initial Parameter Energy, and Non-Circular `(ε_1, ε)` Existence -/

/-- **Regression 1 (Projection Boundary Cases):** Verifies all boundary branches of
`projInterval Kbar tau Kh` at `Kh = 0` and `Kh = Kbar` for `tau < 0`, `tau = 0`, and `tau > 0`. -/
theorem projInterval_boundary_cases (Kbar tau : ℝ) (hK : 0 < Kbar) :
    (tau < 0 → projInterval Kbar tau 0 = 0)
      ∧ (projInterval Kbar 0 0 = 0)
      ∧ (0 < tau → projInterval Kbar tau 0 = tau)
      ∧ (0 < tau → projInterval Kbar tau Kbar = 0)
      ∧ (projInterval Kbar 0 Kbar = 0)
      ∧ (tau < 0 → projInterval Kbar tau Kbar = tau) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro htau; unfold projInterval; rw [if_pos (Or.inl ⟨rfl, htau⟩)]
  · unfold projInterval; split_ifs <;> rfl
  · intro htau; unfold projInterval
    rw [if_neg]
    rintro (⟨_, hneg⟩ | ⟨h0K, _⟩) <;> linarith
  · intro htau; unfold projInterval; rw [if_pos (Or.inr ⟨rfl, htau⟩)]
  · unfold projInterval; split_ifs <;> rfl
  · intro htau; unfold projInterval
    rw [if_neg]
    rintro (⟨hK0, _⟩ | ⟨_, hpos⟩) <;> linarith

/-- **Regression 2 (`D = 0` Pure Exponential Decay):** When `D_v = D_ω = 0` and `ṽ = ω̃ = 0`,
`Δ = 0` and `Ẇ ≤ -α W` holds cleanly for any `0 ≤ K̄_s1, K̄_s2` and arbitrary `K̂_s1, K̂_s2` (incl. `0`). -/
theorem zero_disturbance_pure_exponential_decay
    (p : ABSMCParams) (hp : PosDesign p)
    (hDv0 : p.Dv = 0) (hDw0 : p.Dw = 0)
    (hK1 : 0 ≤ p.Kbar1) (hK2 : 0 ≤ p.Kbar2)
    (w_bar vd wd w ex ey s c Kh1 Kh2 : ℝ)
    (hsc : UnitCircle s c)
    (hc : p.c_theta ≤ c)
    (hvd : p.vmin ≤ vd)
    (hw_sq : w ^ 2 ≤ w_bar ^ 2)
    (hR5_1 : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (hR5_2 : p.mu * (1 + p.k3 ^ 2 / (2 * p.k2)) + p.mu ^ 2 * w_bar ^ 2 / (2 * p.k1 * p.vmin)
      ≤ p.k3 / (2 * p.k2)) :
    DeltaRes p = 0 ∧
      WFullDotKinematic p vd wd w 0 0 ex ey s c Kh1 Kh2
        ≤ -alphaRate p * WFull p ex ey s c Kh1 Kh2 := by
  have hDelta : DeltaRes p = 0 := by
    unfold DeltaRes
    rw [hDv0, hDw0]
    ring
  refine ⟨hDelta, ?_⟩
  have hmain := WFullDot_le_neg_alpha_W_add_Delta p hp w_bar vd wd w 0 0 ex ey s c Kh1 Kh2
    hsc hc hvd hw_sq hR5_1 hR5_2
    (by linarith) (by linarith) (by simp [hDv0])
    (by linarith) (by linarith) (by simp [hDw0])
  linarith

/-- **Regression 3 (Initial Parameter Energy Budget):** Explicitly quantifies how initial adaptive
mismatch `W_param = (D_v - K̂_s1)^2 / (2 γ_1) + (D_ω - K̂_s2)^2 / (2 γ_2 k_2) ≥ 0` consumes
part of the `h` budget inside `Ω_W`, tightening the available posture sublevel to `W_0 ≤ h - W_param`. -/
theorem initial_parameter_energy_budget
    (p : ABSMCParams) (hp : PosDesign p)
    (hmu_sq : 4 * p.k2 * p.mu ^ 2 ≤ 1)
    (ex ey s c Kh1 Kh2 h_lvl : ℝ)
    (hsc : UnitCircle s c)
    (hW : WFull p ex ey s c Kh1 Kh2 ≤ h_lvl) :
    let W_param : ℝ :=
      (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2 + (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2
    0 ≤ W_param
      ∧ W0 p ex ey s c ≤ h_lvl - W_param
      ∧ ex ^ 2 ≤ 2 * (h_lvl - W_param) := by
  have hk2 := hp.hk2
  have hgamma1 := hp.hgamma1
  have hgamma2 := hp.hgamma2
  dsimp only
  have hWp_nn :
      0 ≤ (1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2 + (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2 := by
    positivity
  have hW0_le :
      W0 p ex ey s c ≤ h_lvl
        - ((1 / (2 * p.gamma1)) * (p.Dv - Kh1) ^ 2 + (1 / (2 * p.gamma2 * p.k2)) * (p.Dw - Kh2) ^ 2) := by
    unfold WFull at hW
    linarith
  have hlow := W0_lower_R12 p hp hmu_sq ex ey s c hsc
  have hey_nn : 0 ≤ (1 / 4 : ℝ) * ey ^ 2 := by positivity
  have hs_nn : 0 ≤ (1 / (4 * p.k2)) * s ^ 2 := by positivity
  refine ⟨hWp_nn, hW0_le, ?_⟩
  linarith

/-- **Helper for Non-Circular Collar Choice:** For `sqrt_h > 0`, `sqrt_heps ≥ 0`, `eps > 0` with
`sqrt_h^2 = h` and `sqrt_heps^2 = h + eps`, we have `sqrt_heps - sqrt_h ≤ eps / (2 * sqrt_h)`. -/
theorem sqrt_increment_le_linear
    (h eps sqrt_h sqrt_heps : ℝ)
    (hsh : 0 < sqrt_h) (hshe : 0 ≤ sqrt_heps) (heps : 0 < eps)
    (hsq1 : sqrt_h ^ 2 = h) (hsq2 : sqrt_heps ^ 2 = h + eps) :
    sqrt_heps - sqrt_h ≤ eps / (2 * sqrt_h) := by
  have hge : sqrt_h ≤ sqrt_heps := by
    by_contra hlt
    nlinarith
  have hsum_pos : 0 < sqrt_heps + sqrt_h := by linarith
  have hprod : (sqrt_heps - sqrt_h) * (sqrt_heps + sqrt_h) = eps := by nlinarith
  rw [le_div_iff₀ (by positivity)]
  have hdiff_nn : 0 ≤ sqrt_heps - sqrt_h := by linarith
  nlinarith

/-- **Regression 4 (Non-Circular Existence of Collar Parameters `(ε_1, ε)`):**
From strict `(R4a)` (`4 k_2 h < s_θ^2`) and strict `(R9)` (`Δ < α h`) alone (zero circular
assumptions), there exist explicit `ε_1 > 0` and `ε > 0` such that:
1. `4 k_2 (h + ε) < s_θ^2` (strict angle margin preserved on `Ω_W^ε`),
2. For `w_eps := w_bar + (v_max k_2 / sqrt_h) * ε` (which upper-bounds `ω_bar(h + ε)` via
   `sqrt_increment_le_linear`), `α ε_1 + δ_α(w_bar, w_eps) * (h + ε) ≤ (α h - Δ) / 2`. -/
theorem noncircular_collar_eps_exists
    (p : ABSMCParams) (hp : PosDesign p)
    (w_bar sqrt_h : ℝ)
    (hw_bar : 0 ≤ w_bar) (hsh : 0 < sqrt_h) (_hsq : sqrt_h ^ 2 = p.h)
    (hR4a : 4 * p.k2 * p.h < p.s_theta ^ 2)
    (hR9 : DeltaRes p < alphaRate p * p.h) :
    ∃ eps1 eps : ℝ,
      0 < eps1 ∧ 0 < eps
      ∧ 4 * p.k2 * (p.h + eps) < p.s_theta ^ 2
      ∧ let w_eps := w_bar + (p.vmax * p.k2 / sqrt_h) * eps
        w_bar ^ 2 ≤ w_eps ^ 2
        ∧ alphaRate p * eps1 + deltaAlpha p w_bar w_eps * (p.h + eps)
            ≤ (alphaRate p * p.h - DeltaRes p) / 2 := by
  have hk1 := hp.hk1
  have hk2 := hp.hk2
  have hmu := hp.hmu
  have hh := hp.hh
  have hvmax_pos : 0 < p.vmax := lt_of_lt_of_le hp.hvmin hp.hvmax
  have halpha_pos : 0 < alphaRate p := alphaRate_pos p hp
  set M : ℝ := alphaRate p * p.h - DeltaRes p with hM_def
  have hM_pos : 0 < M := by linarith
  let eps1 : ℝ := M / (4 * alphaRate p)
  have heps1_pos : 0 < eps1 := div_pos hM_pos (by positivity)
  have halpha_eps1 : alphaRate p * eps1 = M / 4 := by
    dsimp [eps1]
    field_simp [ne_of_gt halpha_pos]
    try ring
  -- Linear slope L = p.vmax * p.k2 / sqrt_h > 0; for 0 < eps ≤ p.h:
  -- w_eps^2 - w_bar^2 = L * eps * (2 * w_bar + L * eps) ≤ L * (2 * w_bar + L * p.h) * eps,
  -- and h + eps ≤ 2 * p.h.
  let L : ℝ := p.vmax * p.k2 / sqrt_h
  have hL_pos : 0 < L := by positivity
  let C_rate : ℝ := (2 * p.k2 * p.mu ^ 2 / p.k1) * L * (2 * w_bar + L * p.h) * (2 * p.h)
  have hC_pos : 0 < C_rate := by positivity
  let eps_ang : ℝ := (p.s_theta ^ 2 - 4 * p.k2 * p.h) / (8 * p.k2)
  have heps_ang_pos : 0 < eps_ang := div_pos (by linarith) (by positivity)
  let eps : ℝ := min p.h (min eps_ang (M / (4 * C_rate)))
  have heps_pos : 0 < eps := lt_min hh (lt_min heps_ang_pos (div_pos hM_pos (by positivity)))
  have heps_le_h : eps ≤ p.h := min_le_left _ _
  have heps_le_ang : eps ≤ eps_ang := le_trans (min_le_right _ _) (min_le_left _ _)
  have heps_le_rate : eps ≤ M / (4 * C_rate) := le_trans (min_le_right _ _) (min_le_right _ _)
  refine ⟨eps1, eps, heps1_pos, heps_pos, ?_, ?_, ?_⟩
  · -- 4 k2 (h + eps) < s_theta^2
    have hm := mul_le_mul_of_nonneg_left heps_le_ang (by positivity : 0 ≤ 4 * p.k2)
    have hid : 4 * p.k2 * eps_ang = (p.s_theta ^ 2 - 4 * p.k2 * p.h) / 2 := by
      dsimp [eps_ang]
      field_simp [ne_of_gt hk2]
      try ring
    linarith
  · -- w_bar^2 ≤ (w_bar + L * eps)^2
    have hLe_pos : 0 < L * eps := mul_pos hL_pos heps_pos
    nlinarith
  · -- alpha * eps1 + deltaAlpha * (h + eps) ≤ M / 2
    have hdiff_w :
        (w_bar + L * eps) ^ 2 - w_bar ^ 2 ≤ L * (2 * w_bar + L * p.h) * eps := by
      have hid : (w_bar + L * eps) ^ 2 - w_bar ^ 2 = L * (2 * w_bar + L * eps) * eps := by ring
      rw [hid]
      have h1 : 2 * w_bar + L * eps ≤ 2 * w_bar + L * p.h := by nlinarith
      have h2 := mul_le_mul_of_nonneg_left h1 (le_of_lt hL_pos)
      exact mul_le_mul_of_nonneg_right h2 (le_of_lt heps_pos)
    have hda_le :
        deltaAlpha p w_bar (w_bar + L * eps)
          ≤ (2 * p.k2 * p.mu ^ 2 / p.k1) * L * (2 * w_bar + L * p.h) * eps := by
      unfold deltaAlpha
      have hfac : 0 ≤ 2 * p.k2 * p.mu ^ 2 / p.k1 := by positivity
      have hm := mul_le_mul_of_nonneg_left hdiff_w hfac
      have hid1 :
          2 * p.k2 * p.mu ^ 2 * ((w_bar + L * eps) ^ 2 - w_bar ^ 2) / p.k1
            = (2 * p.k2 * p.mu ^ 2 / p.k1) * ((w_bar + L * eps) ^ 2 - w_bar ^ 2) := by ring
      have hid2 :
          (2 * p.k2 * p.mu ^ 2 / p.k1) * (L * (2 * w_bar + L * p.h) * eps)
            = (2 * p.k2 * p.mu ^ 2 / p.k1) * L * (2 * w_bar + L * p.h) * eps := by ring
      linarith
    have hda_nn : 0 ≤ deltaAlpha p w_bar (w_bar + L * eps) := by
      unfold deltaAlpha
      have hLe : 0 ≤ (w_bar + L * eps) ^ 2 - w_bar ^ 2 := by nlinarith [mul_pos hL_pos heps_pos]
      positivity
    have hprod1 :
        deltaAlpha p w_bar (w_bar + L * eps) * (p.h + eps)
          ≤ ((2 * p.k2 * p.mu ^ 2 / p.k1) * L * (2 * w_bar + L * p.h) * eps) * (2 * p.h) :=
      mul_le_mul hda_le (by linarith) (by linarith) (by positivity)
    have hprod2 :
        ((2 * p.k2 * p.mu ^ 2 / p.k1) * L * (2 * w_bar + L * p.h) * eps) * (2 * p.h)
          = C_rate * eps := by
      dsimp [C_rate]
      ring
    have hCeps : C_rate * eps ≤ M / 4 := by
      have hm := mul_le_mul_of_nonneg_left heps_le_rate (le_of_lt hC_pos)
      have hid : C_rate * (M / (4 * C_rate)) = M / 4 := by
        field_simp [ne_of_gt hC_pos]
        try ring
      linarith
    linarith

end ABSMCFormal
