function run_all_experiments(mode)
% RUN_ALL_EXPERIMENTS Master reproducible runner for Sim-0 through Sim-5.
% Usage:
%   run_all_experiments('pilot')  % 2 seeds quick validation
%   run_all_experiments('full')   % Full 20 paired seeds (Sim-1 = 1680 unique runs)

    if nargin < 1, mode = 'full'; end
    root_dir = fileparts(mfilename('fullpath'));
    addpath(root_dir, fullfile(root_dir, 'plant'), fullfile(root_dir, 'trajectories'), ...
        fullfile(root_dir, 'estimation'), fullfile(root_dir, 'controllers'), fullfile(root_dir, 'metrics'));

    cfg = config_sim();
    if strcmp(mode, 'pilot')
        seeds = cfg.seeds_20(1:2);
        out_dir = fullfile(root_dir, 'outputs_pilot');
    else
        seeds = cfg.seeds_20;
        out_dir = fullfile(root_dir, 'outputs');
    end
    if ~exist(out_dir, 'dir'), mkdir(out_dir); end

    t_total = tic;
    fprintf('=== Starting ABSMC Q2 MATLAB Suite (%s mode, %d seeds) ===\n', mode, numel(seeds));

    % --- SIM-0: Validation & Unit Tests ---
    val = run_sim0_validation(cfg, out_dir);
    assert(val.unit1_plant_signs_pass, 'Unit Test 1 (Plant signs) FAILED');
    assert(val.unit2_unbiased_pass,    'Unit Test 2 (CRN unbiased) FAILED');
    assert(val.unit3_sat_proj_pass,    'Unit Test 3 (Sat & Projection) FAILED');
    assert(val.unit4_no_gt_leakage_pass, 'Unit Test 4 (No GT leakage) FAILED');
    assert(val.sim0a_pass,             'Sim-0a (Ideal Lyapunov Theorem 1) FAILED');

    % Precompute reference trajectories and CRN noise streams per (path, seed)
    refs = struct();
    noise_bank = struct();
    for pi = 1:numel(cfg.paths)
        pn = cfg.paths{pi};
        N_steps = round(cfg.duration.(pn) / cfg.time.dt_plant);
        t_vec = (0:N_steps) * cfg.time.dt_plant;
        refs.(pn) = eval_reference(pn, t_vec);
        N_sens = floor(N_steps / cfg.time.sens_steps) + 1;
        for si = 1:numel(seeds)
            noise_bank.(pn){si} = generate_noise_stream(N_sens, seeds(si), cfg);
        end
    end

    % --- SIM-1: FULL 3 paths x 7 loads x 4 controllers x N_seeds (= 1680 runs in full mode) ---
    t_s1 = tic;
    n_p = numel(cfg.paths); n_l = numel(cfg.loads); n_c = numel(cfg.controllers); n_sd = numel(seeds);
    n_s1 = n_p * n_l * n_c * n_sd;
    fprintf('Running Sim-1: %d unique baseline runs...\n', n_s1);

    % Prepare broadcast cells for parfor-safe deterministic execution
    refs_cell = cell(1, n_p);
    noise_cell = cell(n_p, n_sd);
    for pi = 1:n_p
        pn = cfg.paths{pi};
        refs_cell{pi} = refs.(pn);
        for si = 1:n_sd
            noise_cell{pi, si} = noise_bank.(pn){si};
        end
    end

    p_idx = zeros(n_s1, 1); l_idx = zeros(n_s1, 1); s_idx = zeros(n_s1, 1); c_idx = zeros(n_s1, 1);
    idx = 0;
    for pi = 1:n_p
        for li = 1:n_l
            for si = 1:n_sd
                for ci = 1:n_c
                    idx = idx + 1;
                    p_idx(idx) = pi; l_idx(idx) = li; s_idx(idx) = si; c_idx(idx) = ci;
                end
            end
        end
    end

    paths_list = cfg.paths;
    loads_list = cfg.loads;
    ctrls_list = cfg.controllers;
    s1_num = zeros(n_s1, 13);
    wcmd_capture = cell(n_s1, 1);
    t_ctrl_capture = cell(n_s1, 1);

    parfor k = 1:n_s1
        pi = p_idx(k); li = l_idx(k); si = s_idx(k); ci = c_idx(k);
        pn = paths_list{pi}; ld = loads_list{li}; cn = ctrls_list{ci}; sd = seeds(si);
        opts = struct('ref', refs_cell{pi}, 'noise_stream', noise_cell{pi, si});
        r = run_one_simulation(pn, ld, cn, sd, cfg, opts);
        m = r.metrics;
        s1_num(k, :) = [m.Ep_cm, m.Emax_cm, m.Etheta_deg, m.IAE_m_s, m.ISE_m2_s, ...
            m.Av_m_s2, m.Aw_rad_s2, m.sat_pct, m.E0_cm, m.Epk10_cm, m.IAE10_m_s, m.P5_pct, m.T5_10_s];
        if pi == 1 && li == 7
            wcmd_capture{k} = r.u_cmd_hist(2, :);
            t_ctrl_capture{k} = r.t_ctrl;
        end
    end

    % Assemble Sim-1 table and capture Sim-5 E1.5 Circle angular command histories
    N_ctrl_c = floor(round(cfg.duration.circle / cfg.time.dt_plant) / cfg.time.ctrl_steps) + 1;
    e15_wcmd = struct();
    for ci = 1:n_c
        e15_wcmd.(ctrls_list{ci}) = zeros(n_sd, N_ctrl_c);
    end
    t_ctrl_c = [];
    s1_rows = cell(n_s1, 17);
    for k = 1:n_s1
        pn = paths_list{p_idx(k)}; ld = loads_list{l_idx(k)}; cn = ctrls_list{c_idx(k)}; sd = seeds(s_idx(k));
        s1_rows(k, :) = {pn, ld, cn, sd, s1_num(k,1), s1_num(k,2), s1_num(k,3), s1_num(k,4), ...
            s1_num(k,5), s1_num(k,6), s1_num(k,7), s1_num(k,8), s1_num(k,9), s1_num(k,10), ...
            s1_num(k,11), s1_num(k,12), s1_num(k,13)};
        if p_idx(k) == 1 && l_idx(k) == 7
            e15_wcmd.(cn)(s_idx(k), :) = wcmd_capture{k};
            if isempty(t_ctrl_c), t_ctrl_c = t_ctrl_capture{k}; end
        end
    end
    T_s1 = cell2table(s1_rows, 'VariableNames', {'Path', 'Load', 'Controller', 'Seed', ...
        'Ep_cm', 'Emax_cm', 'Etheta_deg', 'IAE_m_s', 'ISE_m2_s', 'Av_m_s2', 'Aw_rad_s2', ...
        'Sat_pct', 'E0_cm', 'Epk10_cm', 'IAE10_m_s', 'P5_pct', 'T5_10_s'});
    writetable(T_s1, fullfile(out_dir, sprintf('sim1_raw_%dseeds.csv', numel(seeds))));

    % Summarize Sim-1 (Mean +- SD, Median [IQR])
    sum_rows = {};
    for pi = 1:numel(cfg.paths)
        pn = cfg.paths{pi};
        for li = 1:numel(cfg.loads)
            ld = cfg.loads{li};
            for ci = 1:numel(cfg.controllers)
                cn = cfg.controllers{ci};
                sub = T_s1(strcmp(T_s1.Path, pn) & strcmp(T_s1.Load, ld) & strcmp(T_s1.Controller, cn), :);
                sum_rows(end+1, :) = {pn, ld, cn, height(sub), ...
                    mean(sub.Ep_cm), std(sub.Ep_cm), median(sub.Ep_cm), iqr_base(sub.Ep_cm), ...
                    mean(sub.Emax_cm), mean(sub.Etheta_deg), mean(sub.Aw_rad_s2), std(sub.Aw_rad_s2), ...
                    mean(sub.Sat_pct), mean(sub.Epk10_cm), mean(sub.IAE10_m_s), mean(sub.P5_pct), ...
                    mean(sub.T5_10_s, 'omitnan')}; %#ok<AGROW>
            end
        end
    end
    T_s1_sum = cell2table(sum_rows, 'VariableNames', {'Path', 'Load', 'Controller', 'N_seeds', ...
        'Ep_mean_cm', 'Ep_sd_cm', 'Ep_med_cm', 'Ep_iqr_cm', 'Emax_mean_cm', 'Etheta_mean_deg', ...
        'Aw_mean_rad_s2', 'Aw_sd_rad_s2', 'Sat_mean_pct', 'Epk10_mean_cm', 'IAE10_mean_m_s', ...
        'P5_mean_pct', 'T5_10_mean_s'});
    writetable(T_s1_sum, fullfile(out_dir, sprintf('sim1_summary_%dseeds.csv', numel(seeds))));

    % Paired bootstrap 95% CI differences (ABSMC minus baseline, plus relative % reduction)
    rs_boot = RandStream('mt19937ar', 'Seed', 20260721);
    baselines = {'BS', 'SMC', 'BSMC_Fixed'};
    diff_rows = {};
    for pi = 1:numel(cfg.paths)
        pn = cfg.paths{pi};
        for li = 1:numel(cfg.loads)
            ld = cfg.loads{li};
            sub_a = T_s1(strcmp(T_s1.Path, pn) & strcmp(T_s1.Load, ld) & strcmp(T_s1.Controller, 'ABSMC'), :);
            for bi = 1:numel(baselines)
                bn = baselines{bi};
                sub_b = T_s1(strcmp(T_s1.Path, pn) & strcmp(T_s1.Load, ld) & strcmp(T_s1.Controller, bn), :);
                d_ep = sub_a.Ep_cm - sub_b.Ep_cm;
                d_aw = sub_a.Aw_rad_s2 - sub_b.Aw_rad_s2;
                [ep_lo, ep_hi] = boot_ci95(d_ep, rs_boot, 2000);
                [aw_lo, aw_hi] = boot_ci95(d_aw, rs_boot, 2000);
                % Paired relative % reduction: (baseline - ABSMC) / baseline * 100%
                rel_pt = 100.0 * (mean(sub_b.Ep_cm) - mean(sub_a.Ep_cm)) / mean(sub_b.Ep_cm);
                [rel_lo, rel_hi] = boot_rel_ci95(sub_b.Ep_cm, sub_a.Ep_cm, rs_boot, 2000);
                diff_rows(end+1, :) = {pn, ld, sprintf('ABSMC-%s', bn), bn, ...
                    mean(sub_b.Ep_cm), mean(sub_a.Ep_cm), mean(d_ep), ep_lo, ep_hi, ...
                    rel_pt, rel_lo, rel_hi, mean(d_aw), aw_lo, aw_hi}; %#ok<AGROW>
            end
        end
    end
    T_s1_diff = cell2table(diff_rows, 'VariableNames', {'Path', 'Load', 'Comparison', 'Denominator', ...
        'Base_Ep_mean_cm', 'ABSMC_Ep_mean_cm', 'dEp_mean_cm', 'dEp_ci95_lo', 'dEp_ci95_hi', ...
        'RelRed_pct', 'RelRed_ci95_lo', 'RelRed_ci95_hi', 'dAw_mean_rad_s2', 'dAw_ci95_lo', 'dAw_ci95_hi'});
    writetable(T_s1_diff, fullfile(out_dir, sprintf('sim1_paired_diffs_%dseeds.csv', numel(seeds))));
    rt_s1 = toc(t_s1);
    fprintf('Sim-1 (%d runs) completed in %.2f s.\n', n_s1, rt_s1);

    % --- SIM-2: Perturbations (Circle & Eight x Force/Torque & BW/Gain drop x 4 ctrls x N_seeds) ---
    t_s2 = tic;
    pert_paths = {'circle', 'eight'};
    pert_p_map = [1, 3]; % index in cfg.paths: circle=1, eight=3
    pert_names = {'ForceTorque', 'ParamDrop'};
    n_s2 = numel(pert_paths) * numel(pert_names) * n_c * n_sd;
    fprintf('Running Sim-2: %d perturbation runs...\n', n_s2);
    s2_pi = zeros(n_s2, 1); s2_pti = zeros(n_s2, 1); s2_si = zeros(n_s2, 1); s2_ci = zeros(n_s2, 1);
    idx = 0;
    for pi = 1:numel(pert_paths)
        for pti = 1:numel(pert_names)
            for si = 1:n_sd
                for ci = 1:n_c
                    idx = idx + 1;
                    s2_pi(idx) = pi; s2_pti(idx) = pti; s2_si(idx) = si; s2_ci(idx) = ci;
                end
            end
        end
    end
    s2_num = zeros(n_s2, 5);
    parfor k = 1:n_s2
        pi = s2_pi(k); pti = s2_pti(k); si = s2_si(k); ci = s2_ci(k);
        pn = pert_paths{pi}; p_full = pert_p_map(pi); cn = ctrls_list{ci};
        pert = struct('bw_scale', 1.0, 'gain_scale', 1.0, 'enable_ext_ft', false, ...
            'ft_t0', 20.0, 'ft_t1', 30.0, 'F_ext', -0.12, 'tau_ext', 0.003, 'enable_accel_dist', true);
        if pti == 1
            pert.enable_ext_ft = true;
        else
            pert.bw_scale = 0.70;
            pert.gain_scale = 0.90;
        end
        opts = struct('ref', refs_cell{p_full}, 'noise_stream', noise_cell{p_full, si}, 'pert', pert);
        r = run_one_simulation(pn, 'N', cn, seeds(si), cfg, opts);
        m = r.metrics;
        s2_num(k, :) = [m.Ep_cm, m.Emax_cm, m.Etheta_deg, m.Aw_rad_s2, m.sat_pct];
    end
    s2_rows = cell(n_s2, 9);
    for k = 1:n_s2
        s2_rows(k, :) = {pert_paths{s2_pi(k)}, pert_names{s2_pti(k)}, ctrls_list{s2_ci(k)}, ...
            seeds(s2_si(k)), s2_num(k,1), s2_num(k,2), s2_num(k,3), s2_num(k,4), s2_num(k,5)};
    end
    T_s2 = cell2table(s2_rows, 'VariableNames', {'Path', 'Scenario', 'Controller', 'Seed', ...
        'Ep_cm', 'Emax_cm', 'Etheta_deg', 'Aw_rad_s2', 'Sat_pct'});
    writetable(T_s2, fullfile(out_dir, sprintf('sim2_perturbations_raw_%dseeds.csv', numel(seeds))));
    s2_sum = {};
    for pi = 1:numel(pert_paths)
        for pti = 1:numel(pert_names)
            for ci = 1:numel(cfg.controllers)
                sub = T_s2(strcmp(T_s2.Path, pert_paths{pi}) & strcmp(T_s2.Scenario, pert_names{pti}) & strcmp(T_s2.Controller, cfg.controllers{ci}), :);
                s2_sum(end+1, :) = {pert_paths{pi}, pert_names{pti}, cfg.controllers{ci}, ...
                    mean(sub.Ep_cm), std(sub.Ep_cm), median(sub.Ep_cm), iqr_base(sub.Ep_cm), ...
                    mean(sub.Emax_cm), mean(sub.Aw_rad_s2), std(sub.Aw_rad_s2), mean(sub.Sat_pct)}; %#ok<AGROW>
            end
        end
    end
    writetable(cell2table(s2_sum, 'VariableNames', {'Path','Scenario','Controller', ...
        'Ep_mean_cm','Ep_sd_cm','Ep_med_cm','Ep_iqr_cm','Emax_mean_cm','Aw_mean_rad_s2','Aw_sd_rad_s2','Sat_mean_pct'}), ...
        fullfile(out_dir, sprintf('sim2_summary_%dseeds.csv', numel(seeds))));
    rt_s2 = toc(t_s2);
    fprintf('Sim-2 (%d runs) completed in %.2f s.\n', n_s2, rt_s2);

    % --- SIM-3: In-Motion Step Load (Circle N -> E1.5 at t=25s + 30% BW drop, 4 ctrls x N_seeds) ---
    t_s3 = tic;
    n_s3 = numel(cfg.controllers) * numel(seeds);
    fprintf('Running Sim-3: %d in-motion step load runs...\n', n_s3);
    s3_rows = cell(n_s3, 8);
    ep_accum = struct(); wcmd_rep = struct();
    for ci = 1:numel(cfg.controllers)
        ep_accum.(cfg.controllers{ci}) = zeros(numel(seeds), N_ctrl_c);
    end
    Kh1_accum = zeros(numel(seeds), N_ctrl_c);
    Kh2_accum = zeros(numel(seeds), N_ctrl_c);
    idx = 0;
    for si = 1:numel(seeds)
        opts = struct('ref', refs.circle, 'noise_stream', noise_bank.circle{si}, ...
            'step_load_enable', true, 'step_load_t', 25.0, 'step_load_to', 'E1.5', 'step_bw_scale', 0.70);
        for ci = 1:numel(cfg.controllers)
            cn = cfg.controllers{ci};
            idx = idx + 1;
            r = run_one_simulation('circle', 'N', cn, seeds(si), cfg, opts);
            ep_accum.(cn)(si, :) = r.ep_true;
            if si == 1, wcmd_rep.(cn) = r.u_cmd_hist(2, :); end
            if strcmp(cn, 'ABSMC')
                Kh1_accum(si, :) = r.Kh_hist(1, :);
                Kh2_accum(si, :) = r.Kh_hist(2, :);
            end
            % Post-step metrics (t >= 25 s)
            idx_post = (r.t_ctrl >= 25.0);
            ep_post = r.ep_true(idx_post);
            ep_post_rmse = 100 * sqrt(mean(ep_post.^2));
            ep_post_peak = 100 * max(ep_post);
            m = r.metrics;
            s3_rows(idx, :) = {cn, seeds(si), m.Ep_cm, ep_post_rmse, ep_post_peak, m.Aw_rad_s2, ...
                max(r.Kh_hist(1,:)), max(r.Kh_hist(2,:))};
        end
    end
    T_s3 = cell2table(s3_rows, 'VariableNames', {'Controller', 'Seed', 'Ep_full_cm', ...
        'Ep_post25_cm', 'Peak_post25_cm', 'Aw_rad_s2', 'Kh1_max', 'Kh2_max'});
    writetable(T_s3, fullfile(out_dir, sprintf('sim3_step_load_raw_%dseeds.csv', numel(seeds))));
    s3_sum = {};
    for ci = 1:numel(cfg.controllers)
        sub = T_s3(strcmp(T_s3.Controller, cfg.controllers{ci}), :);
        s3_sum(end+1, :) = {cfg.controllers{ci}, mean(sub.Ep_full_cm), std(sub.Ep_full_cm), ...
            mean(sub.Ep_post25_cm), std(sub.Ep_post25_cm), mean(sub.Peak_post25_cm), std(sub.Peak_post25_cm), ...
            mean(sub.Aw_rad_s2), std(sub.Aw_rad_s2), mean(sub.Kh1_max), mean(sub.Kh2_max)}; %#ok<AGROW>
    end
    writetable(cell2table(s3_sum, 'VariableNames', {'Controller','Ep_full_mean','Ep_full_sd', ...
        'Ep_post25_mean','Ep_post25_sd','Peak_post25_mean','Peak_post25_sd','Aw_mean','Aw_sd','Kh1_max_mean','Kh2_max_mean'}), ...
        fullfile(out_dir, sprintf('sim3_summary_%dseeds.csv', numel(seeds))));
    ep_mean = struct();
    for ci = 1:numel(cfg.controllers)
        cn = cfg.controllers{ci};
        ep_mean.(cn) = mean(ep_accum.(cn), 1);
    end
    Kh1_mean = mean(Kh1_accum, 1);
    Kh2_mean = mean(Kh2_accum, 1);
    t_ctrl = t_ctrl_c; %#ok<NASGU>
    save(fullfile(out_dir, 'sim3_step_load_traces.mat'), 't_ctrl', 'ep_mean', 'Kh1_mean', 'Kh2_mean', 'wcmd_rep');
    rt_s3 = toc(t_s3);
    fprintf('Sim-3 (%d runs) completed in %.2f s.\n', n_s3, rt_s3);

    % --- SIM-4: 0.15 m Inward Pose Jump Recovery (Circle N, t=20s, 4 ctrls x N_seeds) ---
    t_s4 = tic;
    n_s4 = numel(cfg.controllers) * numel(seeds);
    fprintf('Running Sim-4: %d pose-jump recovery runs...\n', n_s4);
    s4_rows = cell(n_s4, 6);
    idx = 0;
    for si = 1:numel(seeds)
        opts = struct('ref', refs.circle, 'noise_stream', noise_bank.circle{si}, ...
            'pose_jump_enable', true, 'pose_jump_t', 20.0, 'pose_jump_m', 0.15);
        for ci = 1:numel(cfg.controllers)
            cn = cfg.controllers{ci};
            idx = idx + 1;
            r = run_one_simulation('circle', 'N', cn, seeds(si), cfg, opts);
            idx_rec = (r.t_ctrl >= 20.0) & (r.t_ctrl <= 30.0);
            t_rec = r.t_ctrl(idx_rec) - 20.0;
            ep_rec = r.ep_true(idx_rec);
            pk_cm = 100 * max(ep_rec);
            iae10 = trapz(t_rec, ep_rec);
            % 5-cm, 1-s dwell recovery criterion (v6 Sec. V-D)
            rec_s = NaN;
            dwell_n = round(1.0 / cfg.time.dt_ctrl);
            for kk = 1:(numel(ep_rec) - dwell_n)
                if all(ep_rec(kk:(kk + dwell_n)) <= 0.05)
                    rec_s = t_rec(kk);
                    break;
                end
            end
            s4_rows(idx, :) = {cn, seeds(si), pk_cm, iae10, rec_s, r.metrics.Aw_rad_s2};
        end
    end
    T_s4 = cell2table(s4_rows, 'VariableNames', {'Controller', 'Seed', 'Peak_cm', 'IAE10_m_s', 'Recovery_s', 'Aw_rad_s2'});
    writetable(T_s4, fullfile(out_dir, sprintf('sim4_pose_recovery_raw_%dseeds.csv', numel(seeds))));
    s4_sum = {};
    for ci = 1:numel(cfg.controllers)
        sub = T_s4(strcmp(T_s4.Controller, cfg.controllers{ci}), :);
        s4_sum(end+1, :) = {cfg.controllers{ci}, mean(sub.Peak_cm), std(sub.Peak_cm), ...
            mean(sub.IAE10_m_s), std(sub.IAE10_m_s), mean(sub.Recovery_s, 'omitnan'), ...
            std(sub.Recovery_s, 'omitnan'), sum(isnan(sub.Recovery_s)), mean(sub.Aw_rad_s2), std(sub.Aw_rad_s2)}; %#ok<AGROW>
    end
    writetable(cell2table(s4_sum, 'VariableNames', {'Controller','Peak_mean_cm','Peak_sd_cm', ...
        'IAE10_mean','IAE10_sd','Rec_mean_s','Rec_sd_s','Rec_fail_count','Aw_mean','Aw_sd'}), ...
        fullfile(out_dir, sprintf('sim4_summary_%dseeds.csv', numel(seeds))));
    rt_s4 = toc(t_s4);
    fprintf('Sim-4 (%d runs) completed in %.2f s.\n', n_s4, rt_s4);

    % --- SIM-5: FFT & Command Activity on E1.5 Circle (20-55 s) ---
    t_s5 = tic;
    s5_rows = {};
    fft_mean = struct(); wcmd_rep_s5 = struct();
    for ci = 1:numel(cfg.controllers)
        cn = cfg.controllers{ci};
        hf_rms_vec = zeros(1, numel(seeds));
        hf_rat_vec = zeros(1, numel(seeds));
        amp_all = [];
        for si = 1:numel(seeds)
            fr = compute_fft_activity(t_ctrl_c, e15_wcmd.(cn)(si, :), 20.0, 55.0);
            hf_rms_vec(si) = fr.hf_rms;
            hf_rat_vec(si) = fr.hf_ratio_pct;
            amp_all = [amp_all; fr.amp]; %#ok<AGROW>
            f_hz = fr.f_hz;
        end
        fft_mean.(cn) = mean(amp_all, 1);
        wcmd_rep_s5.(cn) = e15_wcmd.(cn)(1, :);
        s5_rows(end+1, :) = {cn, mean(hf_rms_vec), std(hf_rms_vec), mean(hf_rat_vec), std(hf_rat_vec)}; %#ok<AGROW>
    end
    T_s5 = cell2table(s5_rows, 'VariableNames', {'Controller', 'HF_RMS_mean', 'HF_RMS_sd', 'HF_Ratio_mean_pct', 'HF_Ratio_sd_pct'});
    writetable(T_s5, fullfile(out_dir, sprintf('sim5_fft_E1p5_%dseeds.csv', numel(seeds))));
    wcmd_rep = wcmd_rep_s5; %#ok<NASGU>
    save(fullfile(out_dir, 'sim5_fft_traces.mat'), 't_ctrl', 'f_hz', 'fft_mean', 'wcmd_rep');
    rt_s5 = toc(t_s5);

    % --- Plot figures (full mode or pilot) ---
    t_plt = tic;
    if strcmp(mode, 'full')
        plot_all_figures(out_dir);
    end
    rt_plt = toc(t_plt);
    rt_tot = toc(t_total);

    % Save runtime & exact execution vs reused history accounting
    rt_rows = { ...
        'Sim-0 (Numerical consistency + 28 v6 check runs)', 29, 0, val.runtime_s; ...
        'Sim-1 (3 paths x 7 loads x 4 ctrls x seeds)', n_s1, 0, rt_s1; ...
        'Sim-2 (Perturbations)', n_s2, 0, rt_s2; ...
        'Sim-3 (In-Motion Step Load)', n_s3, 0, rt_s3; ...
        'Sim-4 (Pose-Jump Recovery)', n_s4, 0, rt_s4; ...
        'Sim-5 (FFT Analysis on E1.5, reused from Sim-1)', 0, numel(cfg.controllers)*numel(seeds), rt_s5; ...
        'Figure Export (5 standalone PDF/PNG)', 0, 0, rt_plt; ...
        'TOTAL', 29 + n_s1 + n_s2 + n_s3 + n_s4, numel(cfg.controllers)*numel(seeds), rt_tot};
    T_rt = cell2table(rt_rows, 'VariableNames', {'Stage', 'New_Sim_Executions', 'Reused_Histories', 'Runtime_s'});
    writetable(T_rt, fullfile(out_dir, 'runtime_summary.csv'));
    disp(T_rt);
    fprintf('=== ALL DONE (%s mode) in %.2f s ===\n', mode, rt_tot);
    p_cur = gcp('nocreate');
    if ~isempty(p_cur), delete(p_cur); end
end

function q = iqr_base(x)
% Base MATLAB IQR without requiring Statistics Toolbox
    xs = sort(x(:));
    n = numel(xs);
    if n < 2, q = 0; return; end
    p25 = interp1(linspace(0, 1, n), xs, 0.25);
    p75 = interp1(linspace(0, 1, n), xs, 0.75);
    q = p75 - p25;
end

function [lo, hi] = boot_ci95(x, rs, B)
% Base MATLAB percentile bootstrap 95% CI for the mean
    x = x(:);
    n = numel(x);
    if n < 2
        lo = mean(x); hi = mean(x); return;
    end
    idx = randi(rs, n, n, B);
    bm = sort(mean(x(idx), 1));
    lo = bm(max(1, round(0.025 * B)));
    hi = bm(min(B, round(0.975 * B)));
end

function [lo, hi] = boot_rel_ci95(base_x, prop_x, rs, B)
% Paired percentile bootstrap 95% CI for relative % reduction: (mean(base)-mean(prop))/mean(base)*100
    base_x = base_x(:); prop_x = prop_x(:);
    n = numel(base_x);
    if n < 2
        v = 100.0 * (mean(base_x) - mean(prop_x)) / mean(base_x);
        lo = v; hi = v; return;
    end
    idx = randi(rs, n, n, B);
    mb = mean(base_x(idx), 1);
    mp = mean(prop_x(idx), 1);
    br = sort(100.0 * (mb - mp) ./ mb);
    lo = br(max(1, round(0.025 * B)));
    hi = br(min(B, round(0.975 * B)));
end
