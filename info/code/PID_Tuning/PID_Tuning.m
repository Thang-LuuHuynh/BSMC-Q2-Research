clear; clc; close all

%% =========================================================
% PID_Tuning.m
% - Doc toan bo file test_pwm_*_done.csv / .xlsx
% - Tu dong chen zero vao dau de giam warning cua procest
% - Uoc luong mo hinh dong co tu du lieu vong ho
% - Tune PI va PIDF cho tung muc PWM
% - Xuat bang tong hop ket qua
%% =========================================================

%% ====== CAU HINH ======
folder = pwd;                  % Thu muc hien tai
useSmooth = true;              % Loc nhe cot rpm
smoothWindow = 3;              % Cua so movmean
makePlots = true;              % Ve plot compare tung file
savePlots = true;              % Luu anh vao folder ket qua
resultFolder = fullfile(folder, "PID_Result");

% ====== SO MAU ZERO CHEN VAO DAU ======
% Neu Ts = 0.01s thi:
% nPad = 20  -> 0.2s
% nPad = 30  -> 0.3s
% nPad = 50  -> 0.5s
nPad = 20;

if ~exist(resultFolder, 'dir')
    mkdir(resultFolder);
end

fprintf('Thu muc du lieu: %s\n', folder);

%% ====== TIM FILE ======
files = [dir(fullfile(folder, "test_pwm_*_done*.csv")); ...
         dir(fullfile(folder, "test_pwm_*_done*.xlsx"))];

if isempty(files)
    error('Khong tim thay file test_pwm_*_done*.csv hoac .xlsx trong thu muc hien tai.');
end

fprintf('Tim thay %d file.\n', numel(files));
disp({files.name}')

%% ====== BANG KET QUA ======
result = table( ...
    strings(0,1), ...   % File
    zeros(0,1), ...     % PWM
    zeros(0,1), ...     % Ts
    zeros(0,1), ...     % FitPercent
    zeros(0,1), ...     % PlantDCGain
    zeros(0,1), ...     % Kp_PI
    zeros(0,1), ...     % Ki_PI
    zeros(0,1), ...     % Kp_PID
    zeros(0,1), ...     % Ki_PID
    zeros(0,1), ...     % Kd_PID
    strings(0,1), ...   % ModelType
    'VariableNames', {'File','PWM','Ts','FitPercent','PlantDCGain', ...
                      'Kp_PI','Ki_PI','Kp_PID','Ki_PID','Kd_PID','ModelType'});

models = cell(numel(files),1);
datas  = cell(numel(files),1);
allExp = [];

%% ====== CHAY TUNG FILE ======
for k = 1:numel(files)
    fprintf('\n=====================================================\n');
    fprintf('Dang xu ly file %d/%d: %s\n', k, numel(files), files(k).name);

    fn = fullfile(files(k).folder, files(k).name);

    %% --- DOC FILE ---
    try
        T = readtable(fn);
    catch ME
        warning('Khong doc duoc file %s. Bo qua. Loi: %s', files(k).name, ME.message);
        continue;
    end

    % Chuan hoa ten cot
    T.Properties.VariableNames = matlab.lang.makeValidName(T.Properties.VariableNames);
    vn = string(T.Properties.VariableNames);

    % Tim cot
    idx_t   = find(strcmpi(vn, "t_sec"), 1);
    idx_pwm = find(strcmpi(vn, "pwm"), 1);
    idx_rpm = find(strcmpi(vn, "rpm"), 1);

    if isempty(idx_t) || isempty(idx_pwm) || isempty(idx_rpm)
        warning('File %s thieu cot t_sec / pwm / rpm. Bo qua.', files(k).name);
        continue;
    end

    t = T{:, idx_t};
    u = T{:, idx_pwm};
    y = T{:, idx_rpm};

    t = t(:);
    u = u(:);
    y = y(:);

    %% --- LAM SACH DU LIEU ---
    idxValid = ~(isnan(t) | isnan(u) | isnan(y) | isinf(t) | isinf(u) | isinf(y));
    t = t(idxValid);
    u = u(idxValid);
    y = y(idxValid);

    if numel(t) < 10
        warning('File %s co qua it mau hop le. Bo qua.', files(k).name);
        continue;
    end

    % Loai time trung
    [t, ia] = unique(t, 'stable');
    u = u(ia);
    y = y(ia);

    % Dua time ve 0
    t = t - t(1);

    % Tinh Ts
    dt = diff(t);
    dt = dt(dt > 0);

    if isempty(dt)
        warning('File %s khong tinh duoc Ts. Bo qua.', files(k).name);
        continue;
    end

    Ts = median(dt);

    % Loc nhe RPM
    if useSmooth
        try
            y = smoothdata(y, 'movmean', smoothWindow);
        catch
            y = movmean(y, smoothWindow);
        end
    end

    %% --- TACH PWM TU TEN FILE ---
    token = regexp(files(k).name, 'test_pwm_(\d+)_', 'tokens', 'once');

    if ~isempty(token)
        pwmFromName = str2double(token{1});
    else
        pwmFromName = median(u(~isnan(u)));
    end

    if isnan(pwmFromName)
        pwmFromName = median(u);
    end

    %% --- TU DONG CHEN ZERO VAO DAU ---
    % Y nghia vat ly:
    % truoc khi cap PWM thi he dang o trang thai can bang:
    % input = 0, output = 0
    % Sau do moi step len PWM muc can test

    u_pad = [zeros(nPad,1); u];
    y_pad = [zeros(nPad,1); y];

    % iddata chi can input-output va Ts
    try
        data = iddata(y_pad, u_pad, Ts, 'TimeUnit', 's');
    catch
        data = iddata(y_pad, u_pad, Ts);
    end

    datas{k} = data;

    %% --- UOC LUONG MO HINH ---
    sys = [];
    modelType = "";

    try
        sys = procest(data, 'P1D');
        modelType = "procest_P1D";
    catch
        try
            sys = procest(data, 'P1');
            modelType = "procest_P1";
        catch
            try
                sys = tfest(data, 1);
                modelType = "tfest_1pole";
            catch ME
                warning('Khong fit duoc model cho %s. Loi: %s', files(k).name, ME.message);
                continue;
            end
        end
    end

    models{k} = sys;

    %% --- DANH GIA DO KHOP ---
    fitPercent = NaN;
    try
        [~, fitInfo] = compare(data, sys);
        if isnumeric(fitInfo)
            fitPercent = fitInfo(1);
        elseif isstruct(fitInfo) && isfield(fitInfo, 'FitPercent')
            fitPercent = fitInfo.FitPercent;
            if numel(fitPercent) > 1
                fitPercent = fitPercent(1);
            end
        end
    catch
        fitPercent = NaN;
    end

    %% --- GAIN DC CUA PLANT ---
    plantGain = NaN;
    try
        plantGain = dcgain(sys);
    catch
    end

    %% --- TUNE PI / PIDF ---
    Kp_PI  = NaN; Ki_PI  = NaN;
    Kp_PID = NaN; Ki_PID = NaN; Kd_PID = NaN;

    try
        Cpi = pidtune(sys, 'PI');
        Kp_PI = Cpi.Kp;
        Ki_PI = Cpi.Ki;
    catch ME
        warning('Khong tune duoc PI cho %s. Loi: %s', files(k).name, ME.message);
    end

    try
        Cpid = pidtune(sys, 'PIDF');
        Kp_PID = Cpid.Kp;
        Ki_PID = Cpid.Ki;
        Kd_PID = Cpid.Kd;
    catch ME
        warning('Khong tune duoc PIDF cho %s. Loi: %s', files(k).name, ME.message);
    end

    %% --- THEM VAO BANG KET QUA ---
    newRow = table( ...
        string(files(k).name), ...
        pwmFromName, ...
        Ts, ...
        fitPercent, ...
        plantGain, ...
        Kp_PI, Ki_PI, ...
        Kp_PID, Ki_PID, Kd_PID, ...
        modelType, ...
        'VariableNames', result.Properties.VariableNames);

    result = [result; newRow];

    %% --- GOM NHIEU THI NGHIEM ---
    try
        if isempty(allExp)
            allExp = data;
        else
            allExp = merge(allExp, data);
        end
    catch
        warning('Khong merge duoc file %s vao allExp.', files(k).name);
    end

    %% --- VE PLOT TUNG FILE ---
    if makePlots
        try
            fig = figure('Name', files(k).name, 'Visible', 'off');
            compare(data, sys);
            grid on
            title(sprintf('%s | PWM=%g | Fit=%.2f%%', files(k).name, pwmFromName, fitPercent), ...
                  'Interpreter', 'none');

            if savePlots
                outPng = fullfile(resultFolder, sprintf('compare_%03d.png', round(pwmFromName)));
                saveas(fig, outPng);
            end
            close(fig);
        catch
        end
    end
end

%% ====== SAP XEP KET QUA ======
if isempty(result)
    error('Khong co ket qua hop le nao duoc tao ra.');
end

result = sortrows(result, 'PWM');

fprintf('\n================ BANG KET QUA ================\n');
disp(result)

%% ====== XUAT FILE KET QUA ======
outCsv  = fullfile(resultFolder, 'PID_summary_all_files.csv');
outXlsx = fullfile(resultFolder, 'PID_summary_all_files.xlsx');

try
    writetable(result, outCsv);
catch
    warning('Khong ghi duoc file CSV tong hop.');
end

try
    writetable(result, outXlsx);
catch
    warning('Khong ghi duoc file XLSX tong hop.');
end

%% ====== VE GAIN THEO PWM ======
try
    fig1 = figure('Visible', 'off');
    plot(result.PWM, result.Kp_PI, '-o', 'LineWidth', 1.2); grid on
    xlabel('PWM'); ylabel('Kp'); title('Kp (PI) theo PWM');
    saveas(fig1, fullfile(resultFolder, 'Kp_PI_vs_PWM.png'));
    close(fig1);

    fig2 = figure('Visible', 'off');
    plot(result.PWM, result.Ki_PI, '-o', 'LineWidth', 1.2); grid on
    xlabel('PWM'); ylabel('Ki'); title('Ki (PI) theo PWM');
    saveas(fig2, fullfile(resultFolder, 'Ki_PI_vs_PWM.png'));
    close(fig2);

    fig3 = figure('Visible', 'off');
    plot(result.PWM, result.Kp_PID, '-o', 'LineWidth', 1.2); grid on
    xlabel('PWM'); ylabel('Kp'); title('Kp (PIDF) theo PWM');
    saveas(fig3, fullfile(resultFolder, 'Kp_PID_vs_PWM.png'));
    close(fig3);

    fig4 = figure('Visible', 'off');
    plot(result.PWM, result.Ki_PID, '-o', 'LineWidth', 1.2); grid on
    xlabel('PWM'); ylabel('Ki'); title('Ki (PIDF) theo PWM');
    saveas(fig4, fullfile(resultFolder, 'Ki_PID_vs_PWM.png'));
    close(fig4);

    fig5 = figure('Visible', 'off');
    plot(result.PWM, result.Kd_PID, '-o', 'LineWidth', 1.2); grid on
    xlabel('PWM'); ylabel('Kd'); title('Kd (PIDF) theo PWM');
    saveas(fig5, fullfile(resultFolder, 'Kd_PID_vs_PWM.png'));
    close(fig5);
catch
    warning('Khong ve/luu duoc mot so do thi gain.');
end

%% ====== MODEL GLOBAL ======
sys_global = [];
Cpi_global = [];
Cpid_global = [];
fit_global = NaN;

if ~isempty(allExp)
    fprintf('\n================ GLOBAL MODEL ================\n');

    try
        sys_global = procest(allExp, 'P1D');
    catch
        try
            sys_global = procest(allExp, 'P1');
        catch
            try
                sys_global = tfest(allExp, 1);
            catch
                warning('Khong tao duoc global model.');
            end
        end
    end

    if ~isempty(sys_global)
        try
            [~, fitInfoG] = compare(allExp, sys_global);
            if isnumeric(fitInfoG)
                fit_global = fitInfoG(1);
            elseif isstruct(fitInfoG) && isfield(fitInfoG, 'FitPercent')
                fit_global = fitInfoG.FitPercent;
                if numel(fit_global) > 1
                    fit_global = fit_global(1);
                end
            end
        catch
        end

        try
            Cpi_global = pidtune(sys_global, 'PI');
        catch
        end

        try
            Cpid_global = pidtune(sys_global, 'PIDF');
        catch
        end

        disp(sys_global)
        fprintf('Fit global: %.2f %%\n', fit_global);

        if ~isempty(Cpi_global)
            fprintf('PI global   : Kp = %.6f, Ki = %.6f\n', ...
                Cpi_global.Kp, Cpi_global.Ki);
        end

        if ~isempty(Cpid_global)
            fprintf('PIDF global : Kp = %.6f, Ki = %.6f, Kd = %.6f\n', ...
                Cpid_global.Kp, Cpid_global.Ki, Cpid_global.Kd);
        end

        try
            figG = figure('Visible', 'off');
            compare(allExp, sys_global);
            grid on
            title(sprintf('Global model | Fit = %.2f%%', fit_global));
            saveas(figG, fullfile(resultFolder, 'compare_global.png'));
            close(figG);
        catch
        end
    end
end

%% ====== GOI Y 1 BO GAIN DE THU ======
idxUse = result.PWM >= 600 & result.PWM <= 900;

suggested = table;

if any(idxUse)
    suggested.Kp_PI  = mean(result.Kp_PI(idxUse),  'omitnan');
    suggested.Ki_PI  = mean(result.Ki_PI(idxUse),  'omitnan');
    suggested.Kp_PID = mean(result.Kp_PID(idxUse), 'omitnan');
    suggested.Ki_PID = mean(result.Ki_PID(idxUse), 'omitnan');
    suggested.Kd_PID = mean(result.Kd_PID(idxUse), 'omitnan');
else
    suggested.Kp_PI  = mean(result.Kp_PI,  'omitnan');
    suggested.Ki_PI  = mean(result.Ki_PI,  'omitnan');
    suggested.Kp_PID = mean(result.Kp_PID, 'omitnan');
    suggested.Ki_PID = mean(result.Ki_PID, 'omitnan');
    suggested.Kd_PID = mean(result.Kd_PID, 'omitnan');
end

disp('================ GOI Y GAIN TRUNG BINH DE THU ================')
disp(suggested)

try
    writetable(suggested, fullfile(resultFolder, 'PID_suggested_gain.csv'));
    writetable(suggested, fullfile(resultFolder, 'PID_suggested_gain.xlsx'));
catch
end

%% ====== LUU MAT ======
try
    save(fullfile(resultFolder, 'identified_models.mat'), ...
         'models', 'datas', 'result', 'allExp', ...
         'sys_global', 'Cpi_global', 'Cpid_global', 'suggested');
catch
    warning('Khong save duoc file MAT.');
end

fprintf('\nHoan tat.\n');
fprintf('Ket qua nam trong folder: %s\n', resultFolder);