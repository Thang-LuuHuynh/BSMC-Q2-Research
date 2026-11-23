clear; clc; close all;

%% ================== USER SETTINGS ==================
scriptDir = fileparts(mfilename('fullpath'));
if isempty(scriptDir)
    dataFolder = pwd;
else
    dataFolder = scriptDir;
end

cd(dataFolder);   % cho chắc là đứng đúng thư mục script

filePattern = 'test_pwm_*.csv';

ss_tail_ratio   = 0.20;   % 20% cuoi file de lay RPM xac lap
smooth_win      = 5;      % cua so lam muot
min_rpm_for_tau = 15;     % bo qua test qua nho de tinh tau
Ud_scan         = 0:1:500;

use_working_range = false;
pwm_min_fit = 300;
pwm_max_fit = 900;

%% ================== FIND FILES ==================
files = dir(fullfile(dataFolder, filePattern));

if isempty(files)
    error('Khong tim thay file nao dang %s trong thu muc %s', filePattern, dataFolder);
end

fprintf('Tim thay %d file CSV\n', length(files));
fprintf('Thu muc dang dung: %s\n', dataFolder);

%% ================== PREALLOC ==================
all_pwm  = [];
all_rss  = [];
all_tau  = [];
all_y0   = [];
all_file = {};

figure('Name','Open-loop responses','Color','w');
hold on; grid on;
title('Open-loop RPM responses');
xlabel('Time (s)');
ylabel('RPM');

%% ================== READ EACH FILE ==================
for k = 1:length(files)

    fn = fullfile(dataFolder, files(k).name);
    fprintf('Dang doc: %s\n', fn);

    T = readtable(fn);

    vars = T.Properties.VariableNames;

    idx_t   = find(strcmpi(vars, 't_sec'), 1);
    idx_pwm = find(strcmpi(vars, 'pwm'),   1);
    idx_rpm = find(strcmpi(vars, 'rpm'),   1);

    if isempty(idx_t) || isempty(idx_pwm) || isempty(idx_rpm)
        warning('Bo qua file %s vi thieu cot t_sec / pwm / rpm', files(k).name);
        continue;
    end

    t   = T{:, idx_t};
    pwm = T{:, idx_pwm};
    rpm = T{:, idx_rpm};

    ok = isfinite(t) & isfinite(pwm) & isfinite(rpm);
    t   = t(ok);
    pwm = pwm(ok);
    rpm = rpm(ok);

    if length(t) < 10
        warning('Bo qua file %s vi qua it mau', files(k).name);
        continue;
    end

    % sort theo thoi gian
    [t, ord] = sort(t);
    pwm = pwm(ord);
    rpm = rpm(ord);

    pwm_cmd = round(median(pwm));

    % lam muot bang moving average tu che
    kernel = ones(smooth_win,1) / smooth_win;
    rpm_f = conv(rpm, kernel, 'same');

    n = length(rpm_f);
    n_tail = max(5, round(ss_tail_ratio * n));

    y0  = mean(rpm_f(1:min(5,n)));
    yss = mean(rpm_f(n-n_tail+1:n));

    if yss < min_rpm_for_tau
        tau = NaN;
    else
        % he bac 1: y(t) = y0 + (yss-y0)*(1-exp(-t/tau))
        y63 = y0 + 0.632 * (yss - y0);

        idx63 = find(rpm_f >= y63, 1, 'first');

        if isempty(idx63) || idx63 == 1
            tau = NaN;
        else
            t1 = t(idx63-1);
            t2 = t(idx63);
            y1 = rpm_f(idx63-1);
            y2 = rpm_f(idx63);

            if abs(y2 - y1) < 1e-12
                tau = t(idx63);
            else
                tau = t1 + (y63 - y1) * (t2 - t1) / (y2 - y1);
            end
        end
    end

    % luu
    all_pwm(end+1,1) = pwm_cmd;
    all_rss(end+1,1) = yss;
    all_tau(end+1,1) = tau;
    all_y0(end+1,1)  = y0;
    all_file{end+1,1} = files(k).name;

    % plot
    plot(t, rpm_f, 'DisplayName', sprintf('PWM %d', pwm_cmd));
end

legend('show', 'Location', 'eastoutside');

%% ================== SORT DATA ==================
[all_pwm, ord] = sort(all_pwm);
all_rss  = all_rss(ord);
all_tau  = all_tau(ord);
all_y0   = all_y0(ord);
all_file = all_file(ord);

resultTable = table(all_pwm, all_rss, all_tau, all_file, ...
    'VariableNames', {'PWM','RPM_ss','Tau_sec','FileName'});

disp('===== BANG KET QUA TUNG FILE =====');
disp(resultTable);

%% ================== OPTIONAL WORKING RANGE ==================
fit_mask = true(length(all_pwm), 1);

if use_working_range
    fit_mask = (all_pwm >= pwm_min_fit) & (all_pwm <= pwm_max_fit);
end

pwm_fit = all_pwm(fit_mask);
rss_fit = all_rss(fit_mask);
tau_fit = all_tau(fit_mask);

%% ================== FIT STATIC MODEL WITH DEAD ZONE ==================
% rpm_ss = Ku * max(0, pwm - Ud)

bestSSE  = inf;
bestUd   = NaN;
bestKu   = NaN;

for Ud = Ud_scan
    ue = max(0, pwm_fit - Ud);

    if sum(ue > 0) < 2
        continue;
    end

    Ku = (ue' * rss_fit) / (ue' * ue);
    yhat = Ku * ue;
    sse = sum((rss_fit - yhat).^2);

    if sse < bestSSE
        bestSSE = sse;
        bestUd  = Ud;
        bestKu  = Ku;
    end
end

Ud = bestUd;
Ku = bestKu;

%% ================== FIT DYNAMIC PARAMETER ==================
ue_all = max(0, pwm_fit - Ud);
tau_valid_mask = isfinite(tau_fit) & (ue_all > 0) & (rss_fit > min_rpm_for_tau);

tau_valid = tau_fit(tau_valid_mask);

if isempty(tau_valid)
    error('Khong tim duoc tau hop le. Xem lai du lieu.');
end

tau_mean   = mean(tau_valid);
tau_median = median(tau_valid);

% dung median cho robust hon
tau = tau_median;

%% ================== CONTINUOUS MODEL ==================
a = 1 / tau;
b = Ku / tau;

%% ================== SAMPLE TIME ==================
Ts_list = [];

for k = 1:length(files)
    fn = fullfile(dataFolder, files(k).name);
    T = readtable(fn);

    vars = T.Properties.VariableNames;
    idx_t = find(strcmpi(vars, 't_sec'), 1);

    if isempty(idx_t)
        continue;
    end

    t = T{:, idx_t};
    t = t(isfinite(t));

    dt = diff(t);
    dt = dt(isfinite(dt) & dt > 0);

    if ~isempty(dt)
        Ts_list(end+1,1) = median(dt);
    end
end

if isempty(Ts_list)
    Ts = NaN;
    alpha = NaN;
    beta  = NaN;
else
    Ts = median(Ts_list);
    alpha = exp(-Ts / tau);
    beta  = Ku * (1 - alpha);
end

%% ================== DISPLAY RESULTS ==================
fprintf('\n================ MODEL IDENTIFICATION RESULT ================\n');
fprintf('Static model:\n');
fprintf('    rpm_ss = Ku * max(0, pwm - Ud)\n');
fprintf('    Ud = %.3f PWM\n', Ud);
fprintf('    Ku = %.6f rpm/PWM\n', Ku);

fprintf('\nDynamic model:\n');
fprintf('    tau * drpm/dt + rpm = Ku * ue\n');
fprintf('    tau_mean   = %.6f s\n', tau_mean);
fprintf('    tau_median = %.6f s\n', tau);

fprintf('\nContinuous-time form:\n');
fprintf('    drpm/dt = -a*rpm + b*ue\n');
fprintf('    a = %.6f 1/s\n', a);
fprintf('    b = %.6f rpm/(PWM*s)\n', b);

fprintf('\nDiscrete-time form:\n');
fprintf('    rpm[k+1] = alpha*rpm[k] + beta*ue[k]\n');
fprintf('    Ts    = %.6f s\n', Ts);
fprintf('    alpha = %.6f\n', alpha);
fprintf('    beta  = %.6f\n', beta);
fprintf('=============================================================\n');

%% ================== PLOTS ==================
figure('Name','Static fit','Color','w');
plot(all_pwm, all_rss, 'o', 'LineWidth', 1.5, 'MarkerSize', 7);
hold on; grid on;

pwm_grid = linspace(min(all_pwm), max(all_pwm), 500)';
rpm_hat_grid = Ku * max(0, pwm_grid - Ud);

plot(pwm_grid, rpm_hat_grid, 'r-', 'LineWidth', 2);
xlabel('PWM');
ylabel('Steady-state RPM');
title('Static fit: RPMss = Ku * max(0, PWM - Ud)');
legend('Data', sprintf('Fit: Ud=%.1f, Ku=%.4f', Ud, Ku), 'Location', 'best');

figure('Name','Tau per test','Color','w');
plot(all_pwm, all_tau, 's-', 'LineWidth', 1.5, 'MarkerSize', 7);
grid on;
xlabel('PWM');
ylabel('Tau (s)');
title(sprintf('Estimated tau per test, chosen tau = %.4f s', tau));

%% ================== SAVE ==================
out.resultTable = resultTable;
out.Ud = Ud;
out.Ku = Ku;
out.tau = tau;
out.a = a;
out.b = b;
out.Ts = Ts;
out.alpha = alpha;
out.beta = beta;

save(fullfile(dataFolder, 'identified_motor_model.mat'), 'out');
writetable(resultTable, fullfile(dataFolder, 'identified_per_file.csv'));

fprintf('\nDa luu:\n');
fprintf('  - %s\n', fullfile(dataFolder, 'identified_motor_model.mat'));
fprintf('  - %s\n', fullfile(dataFolder, 'identified_per_file.csv'));