function m = compute_metrics(t_ctrl, ep_true, eth_true, u_cmd_hist, is_sat_hist)
% COMPUTE_METRICS Computes all v6 evaluation metrics (simulation_protocol.tex Eqs. 3-6 & v6 Eqs. 33-39):
%   - Steady-state (t >= 5.0 s, true pose): Ep_cm, Emax_cm, Etheta_deg, IAE_m_s, ISE_m2_s, Av, Aw, sat_pct
%   - Startup (0 <= t <= 10.0 s, true pose): E0_cm, Epk10_cm, IAE10_m_s, P5_pct, T5_10_s (NaN = NR)

    % --- 1. Steady-state window (t >= 5.0 s) ---
    idx_ss = (t_ctrl >= 5.0);
    t_ss   = t_ctrl(idx_ss);
    ep_ss  = ep_true(idx_ss);
    eth_ss = eth_true(idx_ss);
    v_ss   = u_cmd_hist(1, idx_ss);
    w_ss   = u_cmd_hist(2, idx_ss);

    m.Ep_cm       = 100.0 * sqrt(mean(ep_ss.^2));
    m.Emax_cm     = 100.0 * max(ep_ss);
    m.Etheta_deg  = (180.0 / pi) * sqrt(mean(eth_ss.^2));
    m.IAE_m_s     = trapz(t_ss, ep_ss);
    m.ISE_m2_s    = trapz(t_ss, ep_ss.^2);
    dur_ss        = t_ss(end) - t_ss(1);
    m.Av_m_s2     = sum(abs(diff(v_ss))) / dur_ss;
    m.Aw_rad_s2   = sum(abs(diff(w_ss))) / dur_ss;
    m.sat_pct     = 100.0 * mean(is_sat_hist(idx_ss));

    % --- 2. Startup window (0 <= t <= 10.0 s) ---
    idx_st = (t_ctrl <= 10.0 + 1e-9);
    t_st   = t_ctrl(idx_st);
    ep_st  = ep_true(idx_st);

    m.E0_cm     = 100.0 * ep_st(1);
    m.Epk10_cm  = 100.0 * max(ep_st);
    m.IAE10_m_s = trapz(t_st, ep_st);
    m.P5_pct    = 100.0 * mean(ep_st <= 0.05);

    % T5_10 = min{t in [2, 9] : ep(tau) <= 0.05 for all tau in [t, 10]}
    T5_10 = NaN;
    for k = 1:numel(t_st)
        if t_st(k) >= 2.0 - 1e-9 && t_st(k) <= 9.0 + 1e-9
            if all(ep_st(k:end) <= 0.05)
                T5_10 = t_st(k);
                break;
            end
        end
    end
    m.T5_10_s = T5_10;
end
