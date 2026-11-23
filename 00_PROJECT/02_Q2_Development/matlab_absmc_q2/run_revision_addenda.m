function run_revision_addenda()
% RUN_REVISION_ADDENDA Executes targeted reviewer-requested addenda against outputs/:
%   1. Sim-0 numerical consistency + actual static/call-graph GT dependency audit
%   2. Exact relative % reductions with denominator & paired 20-seed bootstrap 95% CIs
%   3. Sim-1 startup 0-10 s traces (Circle N, C1.0, C1.5, E1.5) & fig_sim1_startup_10s.{pdf,png}
%   4. Sim-3 per-seed ep_all/Kh_all traces + post-step recovery time (5 cm, 1 s dwell, censored at 34.18 s)
%   5. Matched-nominal ablation (ABSMC_MatchedFixed & ABSMC_MatchedCap) on Sim-1, Sim-3, Sim-4
%   6. Corrected runtime_summary.csv (New_Sim_Executions vs Reused_Histories)

    root_dir = fileparts(mfilename('fullpath'));
    addpath(root_dir, fullfile(root_dir, 'plant'), fullfile(root_dir, 'trajectories'), ...
        fullfile(root_dir, 'estimation'), fullfile(root_dir, 'controllers'), fullfile(root_dir, 'metrics'));
    cfg = config_sim();
    out_dir = fullfile(root_dir, 'outputs');
    seeds = cfg.seeds_20;
    n_sd = numel(seeds);

    fprintf('=== Running Revision Addenda ===\n');

    % --- 1. Sim-0 Numerical Consistency & Actual GT Dependency Audit ---
    val = run_sim0_validation(cfg, out_dir);
    assert(val.unit1_plant_signs_pass && val.unit2_unbiased_pass && ...
           val.unit3_sat_proj_pass && val.unit4_no_gt_leakage_pass && val.sim0a_pass, ...
           'Sim-0 numerical consistency check failed!');
    fprintf('GT Audit: ctrl_no_gt_ref=%d, run_passes_xhat=%d, run_no_gt_to_ctrl=%d, k0_init_disclosed=%d\n', ...
        val.unit4_ctrl_no_gt_ref, val.unit4_run_passes_xhat, val.unit4_run_no_gt_to_ctrl, val.unit4_k0_init_disclosed);

    % --- 2. Audit ALL Sim-1 Relative Reductions with Denominator & Paired Bootstrap 95% CI ---
    T_s1 = readtable(fullfile(out_dir, 'sim1_raw_20seeds.csv'));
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
    writetable(T_s1_diff, fullfile(out_dir, 'sim1_paired_diffs_20seeds.csv'));

    % Print headline C1.5 and E1.5 relative reductions across all 3 paths & all 3 denominators
    fprintf('\n--- HEADLINE AUDIT: Relative Ep Reductions at C1.5 and E1.5 ---\n');
    mask_hl = strcmp(T_s1_diff.Load, 'C1.5') | strcmp(T_s1_diff.Load, 'E1.5');
    disp(T_s1_diff(mask_hl, {'Path','Load','Denominator','Base_Ep_mean_cm','ABSMC_Ep_mean_cm','RelRed_pct','RelRed_ci95_lo','RelRed_ci95_hi'}));

    % Precompute references and CRN noise streams
    refs_cell = cell(1, 3);
    noise_cell = cell(3, n_sd);
    for pi = 1:3
        pn = cfg.paths{pi};
        N_steps = round(cfg.duration.(pn) / cfg.time.dt_plant);
        t_vec = (0:N_steps) * cfg.time.dt_plant;
        refs_cell{pi} = eval_reference(pn, t_vec);
        N_sens = floor(N_steps / cfg.time.sens_steps) + 1;
        for si = 1:n_sd
            noise_cell{pi, si} = generate_noise_stream(N_sens, seeds(si), cfg);
        end
    end

    % --- 3. Capture Sim-1 Startup 0-10 s Traces (Circle: N, C1.0, C1.5, E1.5 x 4 ctrls x 20 seeds) ---
    t_st = tic;
    st_loads = {'N', 'C1.0', 'C1.5', 'E1.5'};
    st_fields = {'N', 'C1p0', 'C1p5', 'E1p5'};
    ctrls = cfg.controllers;
    N_st_steps = round(10.0 / cfg.time.dt_plant);
    N_st_ctrl = floor(N_st_steps / cfg.time.ctrl_steps) + 1;
    t_start = (0:(N_st_ctrl-1)) * cfg.time.dt_ctrl; %#ok<NASGU>
    ep_start = struct();
    for li = 1:4
        ld = st_loads{li}; lf = st_fields{li};
        for ci = 1:4
            cn = ctrls{ci};
            mat = zeros(n_sd, N_st_ctrl);
            parfor si = 1:n_sd
                opts = struct('ref', refs_cell{1}, 'noise_stream', noise_cell{1, si}, 'T_end', 10.0);
                r = run_one_simulation('circle', ld, cn, seeds(si), cfg, opts);
                mat(si, :) = r.ep_true;
            end
            ep_start.(lf).(cn) = mat;
        end
    end
    save(fullfile(out_dir, 'sim1_startup_traces.mat'), 't_start', 'ep_start');
    rt_st = toc(t_st);
    fprintf('Sim-1 startup 0-10 s traces (320 short runs) captured in %.2f s.\n', rt_st);

    % --- 4. Sim-3 Per-Seed Traces + Step Recovery Time (5 cm, 1 s dwell, censored at 34.18 s) ---
    t_s3 = tic;
    N_ctrl_c = floor(round(cfg.duration.circle / cfg.time.dt_plant) / cfg.time.ctrl_steps) + 1;
    ep_all = struct(); wcmd_rep = struct();
    Kh1_all = zeros(n_sd, N_ctrl_c);
    Kh2_all = zeros(n_sd, N_ctrl_c);
    s3_rows = cell(4 * n_sd, 10);
    t_ctrl = (0:(N_ctrl_c-1)) * cfg.time.dt_ctrl;
    dwell_n = round(1.0 / cfg.time.dt_ctrl); % 25 samples = 1.0 s dwell
    post_win_s = cfg.duration.circle - 25.0; % 34.18 s post-step window
    idx = 0;
    for ci = 1:4
        cn = ctrls{ci};
        ep_mat = zeros(n_sd, N_ctrl_c);
        kh1_m = zeros(n_sd, N_ctrl_c);
        kh2_m = zeros(n_sd, N_ctrl_c);
        w_m   = zeros(n_sd, N_ctrl_c);
        s3_num = zeros(n_sd, 8);
        parfor si = 1:n_sd
            opts = struct('ref', refs_cell{1}, 'noise_stream', noise_cell{1, si}, ...
                'step_load_enable', true, 'step_load_t', 25.0, 'step_load_to', 'E1.5', 'step_bw_scale', 0.70);
            r = run_one_simulation('circle', 'N', cn, seeds(si), cfg, opts);
            ep_mat(si, :) = r.ep_true;
            kh1_m(si, :) = r.Kh_hist(1, :);
            kh2_m(si, :) = r.Kh_hist(2, :);
            w_m(si, :) = r.u_cmd_hist(2, :);
            idx_post = (r.t_ctrl >= 25.0);
            t_post = r.t_ctrl(idx_post) - 25.0;
            ep_post = r.ep_true(idx_post);
            ep_post_rmse = 100 * sqrt(mean(ep_post.^2));
            ep_post_peak = 100 * max(ep_post);
            % Recovery time: first time t >= 25 s after peak excursion (or immediately if never > 5 cm)
            % where ep_true <= 0.05 m holds for 1.0 s dwell; right-censored (NaN) if never satisfied.
            rec_s = NaN;
            ever_gt5 = any(ep_post > 0.05);
            if ~ever_gt5
                rec_s = 0.0; % stayed <= 5 cm throughout post-step window
            else
                [~, pk_i] = max(ep_post);
                for kk = pk_i:(numel(ep_post) - dwell_n)
                    if all(ep_post(kk:(kk + dwell_n)) <= 0.05)
                        rec_s = t_post(kk);
                        break;
                    end
                end
            end
            s3_num(si, :) = [r.metrics.Ep_cm, ep_post_rmse, ep_post_peak, rec_s, double(ever_gt5), ...
                r.metrics.Aw_rad_s2, max(r.Kh_hist(1,:)), max(r.Kh_hist(2,:))];
        end
        ep_all.(cn) = ep_mat;
        ep_mean.(cn) = mean(ep_mat, 1);
        wcmd_rep.(cn) = w_m(1, :);
        if strcmp(cn, 'ABSMC')
            Kh1_all = kh1_m; Kh2_all = kh2_m;
            Kh1_mean = mean(kh1_m, 1); Kh2_mean = mean(kh2_m, 1);
        end
        for si = 1:n_sd
            idx = idx + 1;
            s3_rows(idx, :) = {cn, seeds(si), s3_num(si,1), s3_num(si,2), s3_num(si,3), ...
                s3_num(si,4), s3_num(si,5), s3_num(si,6), s3_num(si,7), s3_num(si,8)};
        end
    end
    T_s3 = cell2table(s3_rows, 'VariableNames', {'Controller', 'Seed', 'Ep_full_cm', ...
        'Ep_post25_cm', 'Peak_post25_cm', 'Rec_post25_s', 'Exceeded_5cm', 'Aw_rad_s2', 'Kh1_max', 'Kh2_max'});
    writetable(T_s3, fullfile(out_dir, 'sim3_step_load_raw_20seeds.csv'));
    s3_sum = {};
    for ci = 1:4
        sub = T_s3(strcmp(T_s3.Controller, ctrls{ci}), :);
        n_ex = sum(sub.Exceeded_5cm);
        n_cen = sum(isnan(sub.Rec_post25_s));
        n_rec = n_sd - n_cen;
        s3_sum(end+1, :) = {ctrls{ci}, mean(sub.Ep_full_cm), std(sub.Ep_full_cm), ...
            mean(sub.Ep_post25_cm), std(sub.Ep_post25_cm), mean(sub.Peak_post25_cm), std(sub.Peak_post25_cm), ...
            n_ex, n_rec, n_cen, mean(sub.Rec_post25_s, 'omitnan'), std(sub.Rec_post25_s, 'omitnan'), ...
            median(sub.Rec_post25_s, 'omitnan'), post_win_s, mean(sub.Aw_rad_s2), std(sub.Aw_rad_s2), ...
            mean(sub.Kh1_max), mean(sub.Kh2_max)}; %#ok<AGROW>
    end
    T_s3_sum = cell2table(s3_sum, 'VariableNames', {'Controller','Ep_full_mean','Ep_full_sd', ...
        'Ep_post25_mean','Ep_post25_sd','Peak_post25_mean','Peak_post25_sd', ...
        'N_exceeded_5cm','N_recovered','N_censored','Rec_mean_s','Rec_sd_s','Rec_med_s','Censor_window_s', ...
        'Aw_mean','Aw_sd','Kh1_max_mean','Kh2_max_mean'});
    writetable(T_s3_sum, fullfile(out_dir, 'sim3_summary_20seeds.csv'));
    save(fullfile(out_dir, 'sim3_step_load_traces.mat'), 't_ctrl', 'ep_all', 'ep_mean', 'Kh1_all', 'Kh2_all', 'Kh1_mean', 'Kh2_mean', 'wcmd_rep');
    rt_s3 = toc(t_s3);
    fprintf('Sim-3 per-seed traces & recovery metrics completed in %.2f s.\n', rt_s3);
    disp(T_s3_sum(:, {'Controller','Ep_post25_mean','Peak_post25_mean','N_exceeded_5cm','N_recovered','N_censored','Rec_mean_s','Rec_med_s'}));

    % Compute Sim-3 paired relative % reductions for ABSMC vs all 3 baselines
    sub_a3 = T_s3(strcmp(T_s3.Controller, 'ABSMC'), :);
    s3_rel_rows = {};
    for bi = 1:3
        bn = baselines{bi};
        sub_b3 = T_s3(strcmp(T_s3.Controller, bn), :);
        rel_pt = 100.0 * (mean(sub_b3.Ep_post25_cm) - mean(sub_a3.Ep_post25_cm)) / mean(sub_b3.Ep_post25_cm);
        [rel_lo, rel_hi] = boot_rel_ci95(sub_b3.Ep_post25_cm, sub_a3.Ep_post25_cm, rs_boot, 2000);
        s3_rel_rows(end+1, :) = {bn, mean(sub_b3.Ep_post25_cm), mean(sub_a3.Ep_post25_cm), rel_pt, rel_lo, rel_hi}; %#ok<AGROW>
    end
    T_s3_rel = cell2table(s3_rel_rows, 'VariableNames', {'Denominator','Base_Ep_post25','ABSMC_Ep_post25','RelRed_pct','RelRed_ci95_lo','RelRed_ci95_hi'});
    writetable(T_s3_rel, fullfile(out_dir, 'sim3_paired_diffs_20seeds.csv'));
    disp(T_s3_rel);

    % --- 5. Matched-Nominal Ablation (ABSMC_MatchedFixed & ABSMC_MatchedCap) ---
    % Isolates: (a) surface+phi change (BSMC_Fixed -> ABSMC_MatchedFixed),
    %           (b) adaptive-law-only benefit (ABSMC_MatchedFixed -> ABSMC),
    %           (c) online adaptation vs fixed cap (ABSMC vs ABSMC_MatchedCap).
    t_abl = tic;
    abl_ctrls = {'ABSMC_MatchedFixed', 'ABSMC_MatchedCap'};
    abl_loads = {'N', 'C1.5', 'E1.5'};
    n_abl_s1 = 3 * numel(abl_loads) * numel(abl_ctrls) * n_sd; % 360 runs
    a_pi = zeros(n_abl_s1, 1); a_li = zeros(n_abl_s1, 1); a_si = zeros(n_abl_s1, 1); a_ci = zeros(n_abl_s1, 1);
    idx = 0;
    for pi = 1:3
        for li = 1:numel(abl_loads)
            for si = 1:n_sd
                for ci = 1:numel(abl_ctrls)
                    idx = idx + 1;
                    a_pi(idx) = pi; a_li(idx) = li; a_si(idx) = si; a_ci(idx) = ci;
                end
            end
        end
    end
    paths_list = cfg.paths;
    a_num = zeros(n_abl_s1, 4);
    parfor k = 1:n_abl_s1
        pi = a_pi(k); li = a_li(k); si = a_si(k); ci = a_ci(k);
        opts = struct('ref', refs_cell{pi}, 'noise_stream', noise_cell{pi, si});
        r = run_one_simulation(paths_list{pi}, abl_loads{li}, abl_ctrls{ci}, seeds(si), cfg, opts);
        m = r.metrics;
        a_num(k, :) = [m.Ep_cm, m.Emax_cm, m.Aw_rad_s2, m.sat_pct];
    end
    a_rows = cell(n_abl_s1, 8);
    for k = 1:n_abl_s1
        a_rows(k, :) = {paths_list{a_pi(k)}, abl_loads{a_li(k)}, abl_ctrls{a_ci(k)}, seeds(a_si(k)), ...
            a_num(k,1), a_num(k,2), a_num(k,3), a_num(k,4)};
    end
    T_abl_raw = cell2table(a_rows, 'VariableNames', {'Path','Load','Controller','Seed','Ep_cm','Emax_cm','Aw_rad_s2','Sat_pct'});
    writetable(T_abl_raw, fullfile(out_dir, 'ablation_matched_nominal_raw_20seeds.csv'));

    % Build side-by-side ablation summary comparing BSMC_Fixed, ABSMC_MatchedFixed, ABSMC, ABSMC_MatchedCap
    abl_sum = {};
    for pi = 1:3
        pn = paths_list{pi};
        for li = 1:numel(abl_loads)
            ld = abl_loads{li};
            sub_bf = T_s1(strcmp(T_s1.Path, pn) & strcmp(T_s1.Load, ld) & strcmp(T_s1.Controller, 'BSMC_Fixed'), :);
            sub_ab = T_s1(strcmp(T_s1.Path, pn) & strcmp(T_s1.Load, ld) & strcmp(T_s1.Controller, 'ABSMC'), :);
            sub_mf = T_abl_raw(strcmp(T_abl_raw.Path, pn) & strcmp(T_abl_raw.Load, ld) & strcmp(T_abl_raw.Controller, 'ABSMC_MatchedFixed'), :);
            sub_mc = T_abl_raw(strcmp(T_abl_raw.Path, pn) & strcmp(T_abl_raw.Load, ld) & strcmp(T_abl_raw.Controller, 'ABSMC_MatchedCap'), :);
            rel_whole = 100.0 * (mean(sub_bf.Ep_cm) - mean(sub_ab.Ep_cm)) / mean(sub_bf.Ep_cm);
            rel_adapt = 100.0 * (mean(sub_mf.Ep_cm) - mean(sub_ab.Ep_cm)) / mean(sub_mf.Ep_cm);
            [ra_lo, ra_hi] = boot_rel_ci95(sub_mf.Ep_cm, sub_ab.Ep_cm, rs_boot, 2000);
            abl_sum(end+1, :) = {pn, ld, ...
                mean(sub_bf.Ep_cm), mean(sub_mf.Ep_cm), mean(sub_ab.Ep_cm), mean(sub_mc.Ep_cm), ...
                mean(sub_bf.Aw_rad_s2), mean(sub_mf.Aw_rad_s2), mean(sub_ab.Aw_rad_s2), mean(sub_mc.Aw_rad_s2), ...
                rel_whole, rel_adapt, ra_lo, ra_hi}; %#ok<AGROW>
        end
    end
    T_abl_sum = cell2table(abl_sum, 'VariableNames', {'Path','Load', ...
        'Ep_BSMC_Fixed','Ep_MatchedFixed','Ep_ABSMC','Ep_MatchedCap', ...
        'Aw_BSMC_Fixed','Aw_MatchedFixed','Aw_ABSMC','Aw_MatchedCap', ...
        'Whole_RelRed_vs_BSMCFixed_pct','AdaptOnly_RelRed_vs_MatchedFixed_pct','AdaptOnly_ci95_lo','AdaptOnly_ci95_hi'});
    writetable(T_abl_sum, fullfile(out_dir, 'ablation_matched_nominal_summary_20seeds.csv'));
    disp(T_abl_sum);

    % Ablation on Sim-3 (40 runs) and Sim-4 (40 runs)
    s34_rows = {};
    for ci = 1:numel(abl_ctrls)
        cn = abl_ctrls{ci};
        ep3 = zeros(n_sd, 1); pk3 = zeros(n_sd, 1); aw3 = zeros(n_sd, 1);
        pk4 = zeros(n_sd, 1); iae4 = zeros(n_sd, 1); rec4 = nan(n_sd, 1); aw4 = zeros(n_sd, 1);
        parfor si = 1:n_sd
            opts3 = struct('ref', refs_cell{1}, 'noise_stream', noise_cell{1, si}, ...
                'step_load_enable', true, 'step_load_t', 25.0, 'step_load_to', 'E1.5', 'step_bw_scale', 0.70);
            r3 = run_one_simulation('circle', 'N', cn, seeds(si), cfg, opts3);
            ep_p = r3.ep_true(r3.t_ctrl >= 25.0);
            ep3(si) = 100 * sqrt(mean(ep_p.^2));
            pk3(si) = 100 * max(ep_p);
            aw3(si) = r3.metrics.Aw_rad_s2;

            opts4 = struct('ref', refs_cell{1}, 'noise_stream', noise_cell{1, si}, ...
                'pose_jump_enable', true, 'pose_jump_t', 20.0, 'pose_jump_m', 0.15);
            r4 = run_one_simulation('circle', 'N', cn, seeds(si), cfg, opts4);
            idx_r = (r4.t_ctrl >= 20.0) & (r4.t_ctrl <= 30.0);
            t_r = r4.t_ctrl(idx_r) - 20.0; ep_r = r4.ep_true(idx_r);
            pk4(si) = 100 * max(ep_r);
            iae4(si) = trapz(t_r, ep_r);
            aw4(si) = r4.metrics.Aw_rad_s2;
            rs4 = NaN;
            for kk = 1:(numel(ep_r) - dwell_n)
                if all(ep_r(kk:(kk + dwell_n)) <= 0.05)
                    rs4 = t_r(kk); break;
                end
            end
            rec4(si) = rs4;
        end
        s34_rows(end+1, :) = {cn, mean(ep3), std(ep3), mean(pk3), mean(aw3), ...
            mean(pk4), mean(iae4), mean(rec4,'omitnan'), std(rec4,'omitnan'), sum(isnan(rec4)), mean(aw4)}; %#ok<AGROW>
    end
    T_abl_s34 = cell2table(s34_rows, 'VariableNames', {'Controller', ...
        'Sim3_Ep_post25_mean','Sim3_Ep_post25_sd','Sim3_Peak_post25','Sim3_Aw_mean', ...
        'Sim4_Peak_cm','Sim4_IAE10','Sim4_Rec_mean_s','Sim4_Rec_sd_s','Sim4_Fail_10s','Sim4_Aw_mean'});
    writetable(T_abl_s34, fullfile(out_dir, 'ablation_sim3_sim4_summary_20seeds.csv'));
    disp(T_abl_s34);
    rt_abl = toc(t_abl);
    fprintf('Matched-nominal ablation (440 runs) completed in %.2f s.\n', rt_abl);

    % --- 6. Export ALL 5 standalone figures (including new fig_sim1_startup_10s) ---
    t_plt = tic;
    plot_all_figures(out_dir);
    rt_plt = toc(t_plt);

    % --- 7. Update runtime_summary.csv with exact New_Sim_Executions vs Reused_Histories ---
    % Preserve original Sim-1, Sim-2, Sim-4, Sim-5 runtimes from full run + updated stages
    T_rt_old = readtable(fullfile(out_dir, 'runtime_summary.csv'));
    rt_s1 = T_rt_old.Runtime_s(2);
    rt_s2 = T_rt_old.Runtime_s(3);
    rt_s4 = T_rt_old.Runtime_s(5);
    rt_s5 = T_rt_old.Runtime_s(6);
    rt_rows = { ...
        'Sim-0 (Numerical consistency + GT audit + 28 v6 check runs)', 29, 0, val.runtime_s; ...
        'Sim-1 (3 paths x 7 loads x 4 ctrls x 20 seeds)', 1680, 0, rt_s1; ...
        'Sim-1 Startup Traces (4 Circle loads x 4 ctrls x 20 seeds, 0-10 s)', 320, 0, rt_st; ...
        'Sim-2 (Perturbations: 2 paths x 2 scenarios x 4 ctrls x 20 seeds)', 320, 0, rt_s2; ...
        'Sim-3 (In-Motion Step Load + per-seed traces & recovery)', 80, 0, rt_s3; ...
        'Sim-4 (Pose-Jump Recovery)', 80, 0, rt_s4; ...
        'Sim-5 (FFT Analysis on E1.5, reused from Sim-1)', 0, 80, rt_s5; ...
        'Ablation (MatchedFixed & MatchedCap on Sim-1/3/4, 20 seeds)', 440, 0, rt_abl; ...
        'Figure Export (5 standalone PDF/PNG)', 0, 0, rt_plt; ...
        'TOTAL', 29 + 1680 + 320 + 320 + 80 + 80 + 440, 80, ...
        val.runtime_s + rt_s1 + rt_st + rt_s2 + rt_s3 + rt_s4 + rt_s5 + rt_abl + rt_plt};
    T_rt_new = cell2table(rt_rows, 'VariableNames', {'Stage', 'New_Sim_Executions', 'Reused_Histories', 'Runtime_s'});
    writetable(T_rt_new, fullfile(out_dir, 'runtime_summary.csv'));
    disp(T_rt_new);

    p_cur = gcp('nocreate');
    if ~isempty(p_cur), delete(p_cur); end
    fprintf('=== REVISION ADDENDA COMPLETE ===\n');
end

function [lo, hi] = boot_ci95(x, rs, B)
    x = x(:); n = numel(x);
    if n < 2, lo = mean(x); hi = mean(x); return; end
    idx = randi(rs, n, n, B);
    bm = sort(mean(x(idx), 1));
    lo = bm(max(1, round(0.025 * B)));
    hi = bm(min(B, round(0.975 * B)));
end

function [lo, hi] = boot_rel_ci95(base_x, prop_x, rs, B)
    base_x = base_x(:); prop_x = prop_x(:); n = numel(base_x);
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
