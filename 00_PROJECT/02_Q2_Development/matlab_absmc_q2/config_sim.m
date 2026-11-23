function cfg = config_sim()
% CONFIG_SIM Centralized configuration for reproducible ABSMC Q2 MATLAB simulations.
% Explicitly separates SOURCED parameters (from v6 model.tex / simulation_protocol.tex /
% scenario_parameters.csv) from ASSUMED / PROPOSED parameters (EKF tuning, outlier
% amplitude, ABSMC-Repaired hyperparameters from ABSMC_Q2_Lyapunov.md).

    % --- 1. SOURCED PLANT & SERVO PARAMETERS (v6 model.tex Table 1 & Eqs. 11-13) ---
    cfg.plant.m0 = 1.55;              % [kg] measured unloaded mass (SOURCED)
    cfg.plant.L0 = 0.22;              % [m] assumed chassis length (SOURCED from v6)
    cfg.plant.W0 = 0.17;              % [m] assumed chassis width (SOURCED from v6)
    cfg.plant.Lp = 0.16;              % [m] assumed payload length (SOURCED from v6)
    cfg.plant.Wp = 0.12;              % [m] assumed payload width (SOURCED from v6)
    cfg.plant.J0 = cfg.plant.m0 * (cfg.plant.L0^2 + cfg.plant.W0^2) / 12.0; % 0.009984583 kg*m^2
    cfg.plant.g  = 9.81;              % [m/s^2] gravity (SOURCED)
    cfg.plant.mu_roll = 0.01;         % [--] assumed rolling resistance coeff (SOURCED from v6)
    cfg.plant.kv0 = 3.38;             % [s^-1] prescribed linear servo bandwidth (SOURCED)
    cfg.plant.kw0 = 1.56;             % [s^-1] prescribed angular servo bandwidth (SOURCED)
    cfg.plant.gv  = 0.98;             % [--] prescribed linear command gain (SOURCED)
    cfg.plant.gw  = 0.96;             % [--] prescribed angular command gain (SOURCED)

    % --- 2. SOURCED TIMING, INITIAL ERROR & COMMAND LIMITS (v6 simulation_protocol.tex & Table III) ---
    cfg.time.dt_plant = 0.005;        % [s] RK4 integration step (200 Hz) (SOURCED)
    cfg.time.dt_ctrl  = 0.040;        % [s] controller period (25 Hz, every 8 plant steps) (SOURCED)
    cfg.time.dt_sens  = 0.050;        % [s] sensor period (20 Hz, every 10 plant steps) (SOURCED)
    cfg.time.dt_act   = 0.050;        % [s] actuator ZOH period (20 Hz, every 10 plant steps) (SOURCED)
    cfg.time.ctrl_steps = round(cfg.time.dt_ctrl / cfg.time.dt_plant);
    cfg.time.sens_steps = round(cfg.time.dt_sens / cfg.time.dt_plant);
    cfg.time.act_steps  = round(cfg.time.dt_act  / cfg.time.dt_plant);

    cfg.init.e0 = [0.03; -0.02; deg2rad(3.0)]; % [m, m, rad] initial body-frame error (SOURCED)

    cfg.limits.v_min = 0.0;           % [m/s] (SOURCED v6 Table III)
    cfg.limits.v_max = 0.18;          % [m/s] (SOURCED v6 Table III)
    cfg.limits.w_max = 0.85;          % [rad/s] (SOURCED v6 Table III)

    % --- 3. SOURCED SENSOR NOISE & ACCELERATION DISTURBANCES (v6 simulation_protocol.tex) ---
    cfg.sensor.sig_cam_xy = 0.06;          % [m] (SOURCED)
    cfg.sensor.sig_cam_th = deg2rad(3.0);  % [rad] (SOURCED)
    cfg.sensor.p_dropout  = 0.005;         % per sample (SOURCED)
    cfg.sensor.p_outlier  = 0.002;         % per sample (SOURCED)
    cfg.sensor.sig_enc_v  = 0.010;         % [m/s] (SOURCED)
    cfg.sensor.sig_enc_w  = 0.030;         % [rad/s] (SOURCED)

    cfg.dist.dv_bias    = 0.004;           % [m/s^2] (SOURCED)
    cfg.dist.dw_bias    = 0.012;           % [rad/s^2] (SOURCED)
    cfg.dist.dv_sin_amp = 0.010;           % [m/s^2] (SOURCED)
    cfg.dist.dv_sin_hz  = 0.20;            % [Hz] (SOURCED)
    cfg.dist.dw_sin_amp = 0.025;           % [rad/s^2] (SOURCED)
    cfg.dist.dw_sin_hz  = 0.17;            % [Hz] (SOURCED)

    % --- 4. ASSUMED EKF & OUTLIER PARAMETERS (Not specified in v6; fixed identically for all controllers) ---
    cfg.sensor.outlier_xy = 0.25;          % [m] ASSUMED outlier jump std
    cfg.sensor.outlier_th = deg2rad(20.0); % [rad] ASSUMED outlier yaw jump std
    cfg.ekf.Q  = diag([1e-5, 1e-5, 1e-5, 5e-4, 2e-3]); % ASSUMED process noise
    cfg.ekf.R_cam = diag([cfg.sensor.sig_cam_xy^2, cfg.sensor.sig_cam_xy^2, cfg.sensor.sig_cam_th^2]);
    cfg.ekf.R_enc = diag([cfg.sensor.sig_enc_v^2, cfg.sensor.sig_enc_w^2]);
    cfg.ekf.P0 = diag([0.02^2, 0.02^2, deg2rad(2.0)^2, 0.02^2, 0.05^2]); % ASSUMED initial cov
    cfg.ekf.chi2_thresh = 11.3449;         % ASSUMED Mahalanobis gate (chi2_3, 0.99)

    % --- 5. SOURCED CONTROLLER GAINS (v6 Table III & Table IV) ---
    % Circle
    cfg.gains.circle.BS = struct('k1', 0.3500, 'k2', 12.8544, 'k3', 4.6899);
    cfg.gains.circle.SMC = struct('lam1', 0.3000, 'lam2', 2.0011, ...
        'Ks1', 0.01086, 'Ks2', 0.21125, 'phi1', 0.06138, 'phi2', 0.12002, 'D_min', 0.20);
    cfg.gains.circle.BSMC_Fixed = struct('k1', 0.3500, 'k2', 12.8544, 'k3', 4.6899, ...
        'c', 2.0000, 'Ks1', 0.01164, 'Ks2', 0.01841, 'phi1', 0.12893, 'phi2', 0.21354);
    % PROPOSED ABSMC-Repaired (R0-R3b from ABSMC_Q2_Lyapunov.md; fixed across all 7 loads)
    cfg.gains.circle.ABSMC = struct('k1', 0.3500, 'k2', 12.8544, 'k3', 4.6899, ...
        'mu', 0.057347, 'gamma1', 1.5, 'gamma2', 1.5, 'rho1', 0.05, 'rho2', 0.05, ...
        'phi1', 0.05, 'phi2', 0.08, 'K1_bar', 0.05, 'K2_bar', 0.12, ...
        'K1_init', 0.01164, 'K2_init', 0.01841);

    % Square
    cfg.gains.square.BS = struct('k1', 0.708, 'k2', 33.917, 'k3', 16.433);
    cfg.gains.square.SMC = struct('lam1', 0.443, 'lam2', 4.115, ...
        'Ks1', 0.01969, 'Ks2', 0.43821, 'phi1', 0.03488, 'phi2', 0.24559, 'D_min', 0.20);
    cfg.gains.square.BSMC_Fixed = struct('k1', 0.708, 'k2', 33.917, 'k3', 16.433, ...
        'c', 1.214, 'Ks1', 0.00850, 'Ks2', 0.05184, 'phi1', 0.06378, 'phi2', 0.35000);
    cfg.gains.square.ABSMC = struct('k1', 0.708, 'k2', 33.917, 'k3', 16.433, ...
        'mu', 0.025, 'gamma1', 1.5, 'gamma2', 1.5, 'rho1', 0.05, 'rho2', 0.05, ...
        'phi1', 0.05, 'phi2', 0.10, 'K1_bar', 0.05, 'K2_bar', 0.15, ...
        'K1_init', 0.00850, 'K2_init', 0.05184);

    % Figure-eight
    cfg.gains.eight.BS = struct('k1', 0.457, 'k2', 20.238, 'k3', 21.478);
    cfg.gains.eight.SMC = struct('lam1', 0.795, 'lam2', 1.880, ...
        'Ks1', 0.01699, 'Ks2', 0.15147, 'phi1', 0.09105, 'phi2', 0.02584, 'D_min', 0.20);
    cfg.gains.eight.BSMC_Fixed = struct('k1', 0.457, 'k2', 20.238, 'k3', 21.478, ...
        'c', 0.617, 'Ks1', 0.00500, 'Ks2', 0.13701, 'phi1', 0.25000, 'phi2', 0.19086);
    cfg.gains.eight.ABSMC = struct('k1', 0.457, 'k2', 20.238, 'k3', 21.478, ...
        'mu', 0.030, 'gamma1', 1.5, 'gamma2', 1.5, 'rho1', 0.05, 'rho2', 0.05, ...
        'phi1', 0.06, 'phi2', 0.10, 'K1_bar', 0.05, 'K2_bar', 0.20, ...
        'K1_init', 0.00500, 'K2_init', 0.13701);

    % --- 6. TRAJECTORY LIST, LOADS, CONTROLLERS & 20 PAIRED SEEDS ---
    cfg.paths = {'circle', 'square', 'eight'};
    cfg.loads = {'N', 'C0.5', 'C1.0', 'C1.5', 'E0.5', 'E1.0', 'E1.5'};
    cfg.controllers = {'BS', 'SMC', 'BSMC_Fixed', 'ABSMC'};
    cfg.seeds_20 = 20260721:20260740;  % 20 paired seeds starting from v6 seed 20260721

    cfg.duration.circle = 59.18;       % [s] 1 lap with 2 s ramp (SOURCED)
    cfg.duration.square = 85.00;       % [s] 4 x 2 m edges with 2.5 s ramp & corner slowdowns
    cfg.duration.eight  = 67.00;       % [s] 1 full rotated figure-eight loop with 12 s ramp
end
