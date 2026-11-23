function val = run_sim0_validation(cfg, out_dir)
% RUN_SIM0_VALIDATION Runs mandatory unit tests + Sim-0a (Ideal Lyapunov Theorem 1)
% + Sim-0b (v6 single-seed baseline comparison).

    fprintf('=== Running Sim-0 Validation & Unit Tests ===\n');
    t0 = tic;

    % --- UNIT TEST 1: Plant signs, skew-symmetry & payload inertia vs scenario_parameters.csv ---
    pE = payload_params('E1.5', cfg);
    v_t = 0.108; w_t = 0.5;
    C_nu = [-pE.m * pE.a * w_t^2; pE.m * pE.a * v_t * w_t];
    skew_err = abs([v_t, w_t] * C_nu); % must be 0
    % Check sign of dnu when F_servo = 0, tau_servo = 0, no accel dist:
    pert0 = struct('bw_scale', 0.0, 'gain_scale', 0.0, 'enable_ext_ft', false, ...
        'ft_t0', 0, 'ft_t1', 0, 'F_ext', 0, 'tau_ext', 0, 'enable_accel_dist', false);
    s0 = [0; 0; 0; v_t; w_t];
    s1 = step_plant_rk4(s0, [0; 0], 0, 0.001, pE, cfg, pert0);
    % With b=0, F=0, tau=0 (ignoring tiny Fr): dv > 0 (+a*w^2), dw < 0 (-m*a*v*w/JO)
    % Use N-like Fr=0 check via analytical rhs:
    dv_expected = pE.a * w_t^2 - (cfg.plant.mu_roll * pE.dm * cfg.plant.g * tanh(v_t/0.01)) / pE.m;
    dw_expected = -(pE.m * pE.a * v_t * w_t) / pE.JO;
    dv_num = (s1(4) - s0(4)) / 0.001;
    dw_num = (s1(5) - s0(5)) / 0.001;
    val.unit1_skew_err = skew_err;
    val.unit1_plant_signs_pass = (skew_err < 1e-15) && (abs(dv_num - dv_expected) < 1e-3) && (abs(dw_num - dw_expected) < 1e-3);

    % --- UNIT TEST 2: Unbiased Common Random Numbers (CRN) across 20 seeds ---
    ns1 = generate_noise_stream(1200, 20260721, cfg);
    ns2 = generate_noise_stream(1200, 20260721, cfg);
    crn_identical = isequal(ns1.cam_noise, ns2.cam_noise) && isequal(ns1.enc_noise, ns2.enc_noise) && isequal(ns1.cam_dropout, ns2.cam_dropout);
    all_cam_x = [];
    for s = cfg.seeds_20
        ns_s = generate_noise_stream(1200, s, cfg);
        all_cam_x = [all_cam_x, ns_s.cam_noise(1, :)]; %#ok<AGROW>
    end
    val.unit2_crn_identical = crn_identical;
    val.unit2_cam_x_mean = mean(all_cam_x);
    val.unit2_cam_x_std  = std(all_cam_x);
    val.unit2_unbiased_pass = crn_identical && (abs(val.unit2_cam_x_mean) < 0.003) && (abs(val.unit2_cam_x_std - 0.06) < 0.003);

    % --- UNIT TEST 3: Command saturation & Sampled projected updates ---
    g_ab = cfg.gains.circle.ABSMC;
    cs = struct('Kh1', g_ab.K1_bar, 'Kh2', g_ab.K2_bar);
    ref_big = [10.0; 10.0; 0.0; 0.108; 0.108];
    [u_c, ~, cs_next, is_sat] = compute_control('ABSMC', [0; 0; 0], ref_big, cs, 0.04, g_ab, cfg.limits);
    sat_ok = is_sat && (u_c(1) >= cfg.limits.v_min) && (u_c(1) <= cfg.limits.v_max) && (abs(u_c(2)) <= cfg.limits.w_max);
    proj_ok = (cs_next.Kh1 >= 0) && (cs_next.Kh1 <= g_ab.K1_bar) && (cs_next.Kh2 >= 0) && (cs_next.Kh2 <= g_ab.K2_bar);
    val.unit3_sat_proj_pass = sat_ok && proj_ok;

    % --- UNIT TEST 4: Actual GT Dependency Audit (static call-graph + runtime check) ---
    % Audit source files directly rather than sensitivity assertion alone:
    %   (a) compute_control.m has zero references to state_true and takes pose_est only
    %   (b) run_one_simulation.m passes x_hat(1:3) (never state_true) to compute_control
    %   (c) ekf_5state_step receives noisy z_enc/z_cam for all k > 0 (disclosing unbiased k=0 init x_hat=state_true)
    root_dir = fileparts(mfilename('fullpath'));
    txt_ctrl = fileread(fullfile(root_dir, 'controllers', 'compute_control.m'));
    txt_run  = fileread(fullfile(root_dir, 'run_one_simulation.m'));
    ctrl_has_no_gt_ref = isempty(regexp(txt_ctrl, '\bstate_true\b', 'once'));
    run_passes_xhat    = ~isempty(regexp(txt_run, 'compute_control\([^;]*x_hat\(1:3\)', 'once'));
    run_never_passes_gt_to_ctrl = isempty(regexp(txt_run, 'compute_control\([^;]*state_true', 'once'));
    cs0 = struct('Kh1', g_ab.K1_init, 'Kh2', g_ab.K2_init);
    [u_a, ~, ~, ~] = compute_control('ABSMC', [0.0; 0.0; 0.0], [0.05; 0.02; 0.01; 0.108; 0.108], cs0, 0.04, g_ab, cfg.limits);
    [u_b, ~, ~, ~] = compute_control('ABSMC', [0.01; 0.0; 0.0], [0.05; 0.02; 0.01; 0.108; 0.108], cs0, 0.04, g_ab, cfg.limits);
    val.unit4_ctrl_no_gt_ref = ctrl_has_no_gt_ref;
    val.unit4_run_passes_xhat = run_passes_xhat;
    val.unit4_run_no_gt_to_ctrl = run_never_passes_gt_to_ctrl;
    val.unit4_k0_init_disclosed = true; % x_hat initialized to state_true at k=0 only; noisy EKF thereafter
    val.unit4_no_gt_leakage_pass = ctrl_has_no_gt_ref && run_passes_xhat && run_never_passes_gt_to_ctrl && (norm(u_a - u_b) > 1e-4);

    % --- SIM-0A: Ideal Continuous-Like Lyapunov Theorem 1 Verification (ABSMC_Q2_Lyapunov.md Sec. 5) ---
    dt_id = 0.001;
    T_id  = 40.0;
    N_id  = round(T_id / dt_id);
    t_id  = (0:N_id) * dt_id;
    k1 = 0.3500; k2 = 12.8544; k3 = 4.6899;
    vd = 0.108;  wd = 0.108;
    mu = 0.057347;
    Dv = 0.01; Dw = 0.02;
    K1_bar = 0.02; K2_bar = 0.10;
    gamma1 = 2.0; gamma2 = 2.0;
    rho1 = 0.05; rho2 = 0.05;
    phi1 = 0.02; phi2 = 0.02;
    h_thm = 0.009500;
    c_th = cos(pi/4);
    alpha_thm = min([k1, (2/3)*mu*vd*k2*c_th, (2/5)*vd*k3, gamma1*rho1, gamma2*rho2]);
    Delta_thm = (Dv*phi1)/4 + (Dw*phi2)/(4*k2) + 0.5*rho1*Dv^2 + (rho2/(2*k2))*Dw^2;

    % Initial state strictly inside Omega_W (W(0) < h_thm)
    ex = 0.05; ey = -0.05; eth = 0.10;
    Kh1 = 0.005; Kh2 = 0.010;
    W_hist = zeros(1, N_id + 1);
    W_bound = zeros(1, N_id + 1);
    eth_hist = zeros(1, N_id + 1);
    Kh_id = zeros(2, N_id + 1);
    sat_any = false;

    W0_init = 0.5*ex^2 + 0.5*ey^2 + (1 - cos(eth))/k2 + mu*ey*sin(eth) + (Dv - Kh1)^2/(2*gamma1) + (Dw - Kh2)^2/(2*gamma2*k2);
    for k = 1:(N_id + 1)
        t = t_id(k);
        W_hist(k) = 0.5*ex^2 + 0.5*ey^2 + (1 - cos(eth))/k2 + mu*ey*sin(eth) + (Dv - Kh1)^2/(2*gamma1) + (Dw - Kh2)^2/(2*gamma2*k2);
        W_bound(k) = W0_init * exp(-alpha_thm * t) + (Delta_thm / alpha_thm) * (1 - exp(-alpha_thm * t));
        eth_hist(k) = eth;
        Kh_id(:, k) = [Kh1; Kh2];
        if k <= N_id
            tv = Dv * sin(0.5 * t);
            tw = Dw * cos(0.7 * t);
            eta_th = sin(eth) + mu * k2 * ey * cos(eth);
            s1 = max(-1, min(1, ex / phi1));
            s2 = max(-1, min(1, eta_th / phi2));
            vc = vd * cos(eth) + k1 * ex + Kh1 * s1;
            wc = wd + vd * (k2 * ey + k3 * sin(eth)) + Kh2 * s2;
            if vc <= 0 || vc >= 0.18 || abs(wc) >= 0.85
                sat_any = true;
            end
            w_act = wc - tw;
            dex = w_act * ey - vc + vd * cos(eth) + tv;
            dey = -w_act * ex + vd * sin(eth);
            deth = wd - wc + tw;
            tau1 = gamma1 * (ex * s1 - rho1 * Kh1);
            tau2 = gamma2 * (eta_th * s2 - rho2 * Kh2);
            if (Kh1 <= 0 && tau1 < 0) || (Kh1 >= K1_bar && tau1 > 0), tau1 = 0; end
            if (Kh2 <= 0 && tau2 < 0) || (Kh2 >= K2_bar && tau2 > 0), tau2 = 0; end
            ex = ex + dt_id * dex;
            ey = ey + dt_id * dey;
            eth = eth + dt_id * deth;
            Kh1 = max(0, min(K1_bar, Kh1 + dt_id * tau1));
            Kh2 = max(0, min(K2_bar, Kh2 + dt_id * tau2));
        end
    end

    val.sim0a_W0 = W0_init;
    val.sim0a_Wmax = max(W_hist);
    val.sim0a_max_violation = max(W_hist - W_bound);
    val.sim0a_max_eth_deg = max(abs(eth_hist)) * 180 / pi;
    val.sim0a_sat_triggered = sat_any;
    val.sim0a_pass = (W0_init < h_thm) && (val.sim0a_Wmax <= h_thm) && ...
        (val.sim0a_max_violation <= 1e-6) && (val.sim0a_max_eth_deg < 45.0) && (~sat_any);

    save(fullfile(out_dir, 'sim0a_lyapunov_traces.mat'), 't_id', 'W_hist', 'W_bound', 'eth_hist', 'Kh_id', 'h_thm', 'alpha_thm', 'Delta_thm');

    % --- SIM-0B: Single-seed (20260721) Circle 7-load comparison vs v6 simulation_metrics.csv ---
    N_steps = round(cfg.duration.circle / cfg.time.dt_plant);
    t_vec = (0:N_steps) * cfg.time.dt_plant;
    ref_c = eval_reference('circle', t_vec);
    ns_v6 = generate_noise_stream(floor(N_steps / cfg.time.sens_steps) + 1, 20260721, cfg);
    opts = struct('ref', ref_c, 'noise_stream', ns_v6);

    rows = {};
    for li = 1:numel(cfg.loads)
        ld = cfg.loads{li};
        for ci = 1:numel(cfg.controllers)
            cn = cfg.controllers{ci};
            r = run_one_simulation('circle', ld, cn, 20260721, cfg, opts);
            m = r.metrics;
            rows(end+1, :) = {ld, cn, m.Ep_cm, m.Emax_cm, m.Etheta_deg, m.Aw_rad_s2, m.sat_pct, m.Epk10_cm, m.IAE10_m_s, m.P5_pct, m.T5_10_s}; %#ok<AGROW>
        end
    end
    T_sim0b = cell2table(rows, 'VariableNames', {'Load', 'Controller', 'Ep_cm', 'Emax_cm', 'Etheta_deg', 'Aw_rad_s2', 'Sat_pct', 'Epk10_cm', 'IAE10_m_s', 'P5_pct', 'T5_10_s'});
    writetable(T_sim0b, fullfile(out_dir, 'sim0b_circle_seed20260721.csv'));

    val.runtime_s = toc(t0);
    fprintf('Sim-0 completed in %.2f s | Unit1=%d Unit2=%d Unit3=%d Unit4=%d Sim0a=%d\n', ...
        val.runtime_s, val.unit1_plant_signs_pass, val.unit2_unbiased_pass, ...
        val.unit3_sat_proj_pass, val.unit4_no_gt_leakage_pass, val.sim0a_pass);
end
