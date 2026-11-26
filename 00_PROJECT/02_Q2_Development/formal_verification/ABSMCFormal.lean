import ABSMCFormal.Basic
import ABSMCFormal.LyapunovCore
import ABSMCFormal.CounterexamplesAndRepairs

/-!
# Root Barrel & Kernel Axiom Audit for `ABSMCFormal`

Compiling this file verifies every Stage 1 theorem, counterexample, certificate,
and `(A2+)` repair in `ABSMCFormal`, and runs `#print axioms` on the key results
so the build log proves zero `sorryAx` and zero custom `axiom`s are present.
-/

#print axioms ABSMCFormal.W0_lower_R12
#print axioms ABSMCFormal.W0_upper_R12
#print axioms ABSMCFormal.omega_bound_on_OmegaW_R4b
#print axioms ABSMCFormal.W0_dot_exact_decomposition
#print axioms ABSMCFormal.WdotNom_bound_R13
#print axioms ABSMCFormal.WdotComp_bound_R14
#print axioms ABSMCFormal.WFullDot_le_neg_alpha_W_add_Delta
#print axioms ABSMCFormal.residual_set_bounds_R11
#print axioms ABSMCFormal.draft_sign_hypothesis_false_forall_c_pos
#print axioms ABSMCFormal.draft_eq15_v6_circle_counterexample
#print axioms ABSMCFormal.draft_missing_ey_dissipation_unbounded
#print axioms ABSMCFormal.projInterval_fails_when_D_gt_Kbar
#print axioms ABSMCFormal.matlab_circle_A3v_feasible_witness
#print axioms ABSMCFormal.section5_and_commissioning_certificates_pass
#print axioms ABSMCFormal.A2_plus_R5_equality_defect_on_unit_circle
#print axioms ABSMCFormal.unit_circle_arbitrarily_close_to_one
#print axioms ABSMCFormal.WFullDot_perturbed_on_OmegaW_eps
#print axioms ABSMCFormal.collar_strict_negativity_A2_plus_repaired
#print axioms ABSMCFormal.projInterval_boundary_cases
#print axioms ABSMCFormal.zero_disturbance_pure_exponential_decay
#print axioms ABSMCFormal.initial_parameter_energy_budget
#print axioms ABSMCFormal.sqrt_increment_le_linear
#print axioms ABSMCFormal.noncircular_collar_eps_exists
