function plot_all_figures(out_dir)
% PLOT_ALL_FIGURES Generates standalone publication-quality PDF + 300-dpi PNG figures.
% Consistent color/line convention across ALL 4 controllers, zero /CropBox clipping.

    set(0, 'DefaultFigureVisible', 'off');
    cols = struct( ...
        'BS',         [0.00, 0.45, 0.74], ...
        'SMC',        [0.85, 0.33, 0.10], ...
        'BSMC_Fixed', [0.00, 0.62, 0.45], ...
        'ABSMC',      [0.49, 0.18, 0.56]);
    lstyles = struct('BS', '--', 'SMC', ':', 'BSMC_Fixed', '-.', 'ABSMC', '-');
    labels = {'BS', 'SMC', 'BSMC-Fixed', 'ABSMC-Repaired'};
    ctrls  = {'BS', 'SMC', 'BSMC_Fixed', 'ABSMC'};

    % --- FIG 1: Sim-0a Lyapunov Theorem 1 Verification ---
    f_lyap = fullfile(out_dir, 'sim0a_lyapunov_traces.mat');
    if exist(f_lyap, 'file')
        S = load(f_lyap);
        fig = figure('Units', 'centimeters', 'Position', [2, 2, 16, 7]);
        subplot(1, 2, 1); hold on; grid on; box on;
        plot(S.t_id, S.W_hist, 'Color', cols.ABSMC, 'LineWidth', 1.6, 'DisplayName', 'W(t) simulated');
        plot(S.t_id, S.W_bound, '--k', 'LineWidth', 1.3, 'DisplayName', 'Theorem 1 upper bound (R10)');
        yline(S.h_thm, ':r', 'LineWidth', 1.2, 'DisplayName', sprintf('Invariant h = %.4f', S.h_thm));
        xlabel('Time (s)'); ylabel('Lyapunov W(t)'); title('(a) Strict Lyapunov Decay & Invariance');
        legend('Location', 'northeast', 'FontSize', 8);

        subplot(1, 2, 2); hold on; grid on; box on;
        plot(S.t_id, S.Kh_id(1,:), 'Color', cols.BS, 'LineWidth', 1.4, 'DisplayName', 'K_{s1,hat}(t)');
        plot(S.t_id, S.Kh_id(2,:), 'Color', cols.ABSMC, 'LineWidth', 1.4, 'DisplayName', 'K_{s2,hat}(t)');
        xlabel('Time (s)'); ylabel('Adaptive gains'); title('(b) Projected Adaptive Gains');
        legend('Location', 'best', 'FontSize', 8);

        exportgraphics(fig, fullfile(out_dir, 'fig_sim0a_lyapunov.pdf'), 'ContentType', 'vector');
        exportgraphics(fig, fullfile(out_dir, 'fig_sim0a_lyapunov.png'), 'Resolution', 300);
        close(fig);
    end

    % --- FIG 2: Sim-1 Circle Payload RMSE (Centered & Offset 5 cm, 20 seeds Mean ± SD) ---
    f_s1 = fullfile(out_dir, 'sim1_summary_20seeds.csv');
    if exist(f_s1, 'file')
        T = readtable(f_s1);
        masses = [0.0, 0.5, 1.0, 1.5];
        c_loads = {'N', 'C0.5', 'C1.0', 'C1.5'};
        e_loads = {'N', 'E0.5', 'E1.0', 'E1.5'};

        fig = figure('Units', 'centimeters', 'Position', [2, 2, 17, 7.5]);
        for p_idx = 1:2
            subplot(1, 2, p_idx); hold on; grid on; box on;
            ld_list = c_loads; ttl = '(a) Circle: Centered Payload (20 seeds)';
            if p_idx == 2, ld_list = e_loads; ttl = '(b) Circle: 5-cm Forward Offset (20 seeds)'; end
            for ci = 1:numel(ctrls)
                cn = ctrls{ci};
                mu_y = zeros(1, 4); sd_y = zeros(1, 4);
                for mi = 1:4
                    row = T(strcmp(T.Path, 'circle') & strcmp(T.Load, ld_list{mi}) & strcmp(T.Controller, cn), :);
                    mu_y(mi) = row.Ep_mean_cm(1);
                    sd_y(mi) = row.Ep_sd_cm(1);
                end
                errorbar(masses, mu_y, sd_y, 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                    'LineWidth', 1.5, 'Marker', 'o', 'MarkerSize', 4.5, 'DisplayName', labels{ci});
            end
            xlabel('Added mass (kg)'); ylabel('Position RMSE (cm)'); title(ttl);
            xlim([-0.08, 1.58]); xticks(masses);
            legend('Location', 'northwest', 'FontSize', 8);
        end
        exportgraphics(fig, fullfile(out_dir, 'fig_sim1_payload_rmse.pdf'), 'ContentType', 'vector');
        exportgraphics(fig, fullfile(out_dir, 'fig_sim1_payload_rmse.png'), 'Resolution', 300);
        close(fig);
    end

    % --- FIG 3: Sim-3 In-Motion Step Load (N -> E1.5 at t=25s) & Adaptive Gain Histories ---
    f_s3 = fullfile(out_dir, 'sim3_step_load_traces.mat');
    if exist(f_s3, 'file')
        S = load(f_s3);
        fig = figure('Units', 'centimeters', 'Position', [2, 2, 16, 13]);
        subplot(3, 1, 1); hold on; grid on; box on;
        for ci = 1:numel(ctrls)
            cn = ctrls{ci};
            plot(S.t_ctrl, 100 * S.ep_mean.(cn), 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                'LineWidth', 1.4, 'DisplayName', labels{ci});
        end
        xline(25.0, '--k', 'LineWidth', 1.1, 'DisplayName', 'Step N \rightarrow E1.5');
        ylabel('Position error (cm)'); title('(a) Mean Position Error Under In-Motion Step Load (20 seeds)');
        ylim([0, 15.0]);
        legend('Location', 'northwest', 'NumColumns', 3, 'FontSize', 8);

        subplot(3, 1, 2); hold on; grid on; box on;
        plot(S.t_ctrl, S.Kh1_mean, 'Color', cols.BS, 'LineWidth', 1.5, 'DisplayName', 'K_{s1,hat}(t) [m/s]');
        plot(S.t_ctrl, S.Kh2_mean, 'Color', cols.ABSMC, 'LineWidth', 1.5, 'DisplayName', 'K_{s2,hat}(t) [rad/s]');
        xline(25.0, '--k', 'LineWidth', 1.1, 'HandleVisibility', 'off');
        ylabel('Adaptive gains'); title('(b) ABSMC-Repaired Online Projected Gain Histories (mean over 20 seeds)');
        ylim([0, 0.135]);
        legend('Location', 'southeast', 'FontSize', 8);

        subplot(3, 1, 3); hold on; grid on; box on;
        for ci = 1:numel(ctrls)
            cn = ctrls{ci};
            plot(S.t_ctrl, S.wcmd_rep.(cn), 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                'LineWidth', 1.1, 'DisplayName', labels{ci});
        end
        xline(25.0, '--k', 'LineWidth', 1.1, 'HandleVisibility', 'off');
        xlabel('Time (s)'); ylabel('\omega_{cmd} (rad/s)'); title('(c) Representative Angular Command History (seed 20260721)');
        xlim([20, 40]);

        exportgraphics(fig, fullfile(out_dir, 'fig_sim3_step_load_adaptive.pdf'), 'ContentType', 'vector');
        exportgraphics(fig, fullfile(out_dir, 'fig_sim3_step_load_adaptive.png'), 'Resolution', 300);
        close(fig);
    end

    % --- FIG 4: Sim-5 Command Zoom (20-25s) & One-Sided FFT Spectrum at E1.5 ---
    f_s5 = fullfile(out_dir, 'sim5_fft_traces.mat');
    if exist(f_s5, 'file')
        S = load(f_s5);
        fig = figure('Units', 'centimeters', 'Position', [2, 2, 19, 7.8]);
        subplot(1, 2, 1); hold on; grid on; box on;
        idx_z = (S.t_ctrl >= 20.0) & (S.t_ctrl <= 25.0);
        for ci = 1:numel(ctrls)
            cn = ctrls{ci};
            plot(S.t_ctrl(idx_z), S.wcmd_rep.(cn)(idx_z), 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                'LineWidth', 1.2, 'DisplayName', labels{ci});
        end
        xlabel('Time (s)'); ylabel('\omega_{cmd} (rad/s)'); title('(a) E1.5 \omega_{cmd} Zoom (20-25 s)', 'FontSize', 10);
        legend('Location', 'northwest', 'FontSize', 8);

        subplot(1, 2, 2); hold on; grid on; box on;
        for ci = 1:numel(ctrls)
            cn = ctrls{ci};
            plot(S.f_hz, S.fft_mean.(cn), 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                'LineWidth', 1.3, 'DisplayName', labels{ci});
        end
        xline(2.0, ':k', 'LineWidth', 1.0, 'DisplayName', '2 Hz HF threshold');
        xlabel('Frequency (Hz)'); ylabel('Mean FFT Amplitude (rad/s)'); title('(b) One-Sided FFT Spectrum (20-55 s, 20 seeds)', 'FontSize', 10);
        xlim([0, 12.5]);
        legend('Location', 'northeast', 'FontSize', 8);

        exportgraphics(fig, fullfile(out_dir, 'fig_sim5_fft_chattering.pdf'), 'ContentType', 'vector');
        exportgraphics(fig, fullfile(out_dir, 'fig_sim5_fft_chattering.png'), 'Resolution', 300);
        close(fig);
    end

    % --- FIG 5: Sim-1 Startup Transient 0-10 s (Circle: N, C1.0, C1.5, E1.5, Median + IQR) ---
    f_st = fullfile(out_dir, 'sim1_startup_traces.mat');
    if exist(f_st, 'file')
        S = load(f_st);
        ld_names = {'N', 'C1.0', 'C1.5', 'E1.5'};
        ld_fields = {'N', 'C1p0', 'C1p5', 'E1p5'};
        fig = figure('Units', 'centimeters', 'Position', [2, 2, 18, 12.5]);
        for li = 1:4
            subplot(2, 2, li); hold on; grid on; box on;
            lf = ld_fields{li};
            for ci = 1:numel(ctrls)
                cn = ctrls{ci};
                E_mat = 100 * S.ep_start.(lf).(cn); % [N_seeds x N_t] in cm
                q50 = median(E_mat, 1);
                q25 = quantile_base(E_mat, 0.25);
                q75 = quantile_base(E_mat, 0.75);
                fill([S.t_start, fliplr(S.t_start)], [q25, fliplr(q75)], cols.(cn), ...
                    'FaceAlpha', 0.15, 'EdgeColor', 'none', 'HandleVisibility', 'off');
                plot(S.t_start, q50, 'LineStyle', lstyles.(cn), 'Color', cols.(cn), ...
                    'LineWidth', 1.4, 'DisplayName', labels{ci});
            end
            yline(5.0, ':k', 'LineWidth', 1.0, 'DisplayName', '5 cm threshold');
            xlabel('Time (s)'); ylabel('Position error (cm)');
            title(sprintf('(%c) Circle Startup 0-10 s: %s (Median & IQR)', 'a' + li - 1, ld_names{li}), 'FontSize', 9.5);
            xlim([0, 10]); ylim([0, 10.5]);
            if li == 1
                legend('Location', 'northeast', 'FontSize', 7.5);
            end
        end
        exportgraphics(fig, fullfile(out_dir, 'fig_sim1_startup_10s.pdf'), 'ContentType', 'vector');
        exportgraphics(fig, fullfile(out_dir, 'fig_sim1_startup_10s.png'), 'Resolution', 300);
        close(fig);
    end
end

function q = quantile_base(M, p)
% Column-wise quantile without requiring Statistics Toolbox
    Ms = sort(M, 1);
    n = size(Ms, 1);
    if n == 1, q = Ms; return; end
    idx = 1 + p * (n - 1);
    i0 = floor(idx); i1 = ceil(idx);
    w = idx - i0;
    q = (1 - w) * Ms(i0, :) + w * Ms(i1, :);
end
