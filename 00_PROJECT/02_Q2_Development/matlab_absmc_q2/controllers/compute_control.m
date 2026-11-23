function [u_cmd, u_raw, ctrl_state, is_sat] = compute_control(ctrl_name, pose_est, ref_pt, ctrl_state, dt_ctrl, g, limits)
% COMPUTE_CONTROL Computes velocity command [v_cmd; w_cmd] using ONLY estimated pose pose_est.
% Zero access to true plant pose (enforces no ground-truth leakage).
% Implements:
%   - BS:         v6 Eqs. (10)
%   - SMC:        v6 Eqs. (25)-(26) with safe denominator floor D_min
%   - BSMC_Fixed: v6 Eqs. (13)-(15)
%   - ABSMC:      ABSMC_Q2_Lyapunov.md (R0)-(R3b) sampled projected updates

    % Body-frame error from ESTIMATED pose only
    dx = ref_pt(1) - pose_est(1);
    dy = ref_pt(2) - pose_est(2);
    th = pose_est(3);
    ex =  dx * cos(th) + dy * sin(th);
    ey = -dx * sin(th) + dy * cos(th);
    eth = atan2(sin(ref_pt(3) - th), cos(ref_pt(3) - th));
    vd = ref_pt(4);
    wd = ref_pt(5);

    switch ctrl_name
        case 'BS'
            vc = vd * cos(eth) + g.k1 * ex;
            wc = wd + vd * (g.k2 * ey + g.k3 * sin(eth));

        case 'SMC'
            s1 = ex;
            s2_raw = eth + g.lam2 * ey;
            s2 = atan2(sin(s2_raw), cos(s2_raw));
            sat1 = max(-1.0, min(1.0, s1 / g.phi1));
            sat2 = max(-1.0, min(1.0, s2 / g.phi2));

            % v6 Eq. (25)-(26): angular channel divides by D = 1 + lam2*ex
            D = 1.0 + g.lam2 * ex;
            if abs(D) < g.D_min
                D = sign(D + eps) * g.D_min;
            end
            wc = (wd + g.lam2 * vd * sin(eth) + g.Ks2 * sat2) / D;
            % v6 Eq. (25): v_c = v_d cos(eth) + wc*ey + lam1*s1 + Ks1*sat(s1/phi1)
            vc = vd * cos(eth) + wc * ey + g.lam1 * s1 + g.Ks1 * sat1;

        case 'BSMC_Fixed'
            sig2_raw = eth + g.c * ey;
            sig2 = atan2(sin(sig2_raw), cos(sig2_raw));
            sat1 = max(-1.0, min(1.0, ex / g.phi1));
            sat2 = max(-1.0, min(1.0, sig2 / g.phi2));
            vc = vd * cos(eth) + g.k1 * ex + g.Ks1 * sat1;
            wc = wd + vd * (g.k2 * ey + g.k3 * sin(eth)) + g.Ks2 * sat2;

        case 'ABSMC'
            % ABSMC-Repaired (R0)-(R3b) from ABSMC_Q2_Lyapunov.md
            eta_th = sin(eth) + g.mu * g.k2 * ey * cos(eth);
            sat1 = max(-1.0, min(1.0, ex / g.phi1));
            sat2 = max(-1.0, min(1.0, eta_th / g.phi2));

            Kh1 = ctrl_state.Kh1;
            Kh2 = ctrl_state.Kh2;
            vc = vd * cos(eth) + g.k1 * ex + Kh1 * sat1;
            wc = wd + vd * (g.k2 * ey + g.k3 * sin(eth)) + Kh2 * sat2;

            % Sampled projected Euler update onto [0, K_bar] (R3a)-(R3b)
            tau1 = g.gamma1 * (ex * sat1 - g.rho1 * Kh1);
            tau2 = g.gamma2 * (eta_th * sat2 - g.rho2 * Kh2);
            if (Kh1 <= 0.0 && tau1 < 0.0) || (Kh1 >= g.K1_bar && tau1 > 0.0)
                tau1 = 0.0;
            end
            if (Kh2 <= 0.0 && tau2 < 0.0) || (Kh2 >= g.K2_bar && tau2 > 0.0)
                tau2 = 0.0;
            end
            ctrl_state.Kh1 = max(0.0, min(g.K1_bar, Kh1 + dt_ctrl * tau1));
            ctrl_state.Kh2 = max(0.0, min(g.K2_bar, Kh2 + dt_ctrl * tau2));

        case 'ABSMC_MatchedFixed'
            % Ablation: identical R0-R1 surface & (phi1, phi2) as ABSMC, FIXED at (K1_init, K2_init)
            eta_th = sin(eth) + g.mu * g.k2 * ey * cos(eth);
            sat1 = max(-1.0, min(1.0, ex / g.phi1));
            sat2 = max(-1.0, min(1.0, eta_th / g.phi2));
            vc = vd * cos(eth) + g.k1 * ex + g.K1_init * sat1;
            wc = wd + vd * (g.k2 * ey + g.k3 * sin(eth)) + g.K2_init * sat2;

        case 'ABSMC_MatchedCap'
            % Ablation: identical R0-R1 surface & (phi1, phi2) as ABSMC, FIXED at (K1_bar, K2_bar)
            eta_th = sin(eth) + g.mu * g.k2 * ey * cos(eth);
            sat1 = max(-1.0, min(1.0, ex / g.phi1));
            sat2 = max(-1.0, min(1.0, eta_th / g.phi2));
            vc = vd * cos(eth) + g.k1 * ex + g.K1_bar * sat1;
            wc = wd + vd * (g.k2 * ey + g.k3 * sin(eth)) + g.K2_bar * sat2;

        otherwise
            error('Unknown controller: %s', ctrl_name);
    end

    u_raw = [vc; wc];
    v_sat = max(limits.v_min, min(limits.v_max, vc));
    w_sat = max(-limits.w_max, min(limits.w_max, wc));
    u_cmd = [v_sat; w_sat];
    is_sat = (vc ~= v_sat) || (wc ~= w_sat);
end
