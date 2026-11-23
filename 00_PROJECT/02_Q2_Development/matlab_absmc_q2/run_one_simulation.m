function res = run_one_simulation(path_name, load_name, ctrl_name, seed, cfg, opts)
% RUN_ONE_SIMULATION Executes one reproducible DDWMR simulation run.
% Supports:
%   - Baseline (Sim-1): fixed load, EKF feedback, CRN noise stream
%   - Perturbations (Sim-2): external force/torque or BW/gain drop
%   - In-motion step load (Sim-3): N -> E1.5 at t = step_load_t (25 s)
%   - Pose jump recovery (Sim-4): 0.15 m inward jump at t = jump_t (20 s)

    if nargin < 6, opts = struct(); end
    if ~isfield(opts, 'pert')
        opts.pert = struct('bw_scale', 1.0, 'gain_scale', 1.0, ...
            'enable_ext_ft', false, 'ft_t0', 20.0, 'ft_t1', 30.0, ...
            'F_ext', -0.12, 'tau_ext', 0.003, 'enable_accel_dist', true);
    end
    if ~isfield(opts, 'step_load_enable'), opts.step_load_enable = false; end
    if ~isfield(opts, 'step_load_t'),      opts.step_load_t = 25.0; end
    if ~isfield(opts, 'step_load_to'),     opts.step_load_to = 'E1.5'; end
    if ~isfield(opts, 'step_bw_scale'),    opts.step_bw_scale = 1.0; end
    if ~isfield(opts, 'pose_jump_enable'), opts.pose_jump_enable = false; end
    if ~isfield(opts, 'pose_jump_t'),      opts.pose_jump_t = 20.0; end
    if ~isfield(opts, 'pose_jump_m'),      opts.pose_jump_m = 0.15; end
    if ~isfield(opts, 'keep_traces'),      opts.keep_traces = false; end

    dt = cfg.time.dt_plant;
    T_end = cfg.duration.(path_name);
    if isfield(opts, 'T_end'), T_end = opts.T_end; end
    N_steps = round(T_end / dt);
    t_vec = (0:N_steps) * dt;

    % Reference trajectory (optionally precomputed in opts.ref)
    if isfield(opts, 'ref') && ~isempty(opts.ref)
        ref = opts.ref;
    else
        ref = eval_reference(path_name, t_vec);
    end

    % Load parameters
    p_load_init = payload_params(load_name, cfg);
    p_load_step = p_load_init;
    if opts.step_load_enable
        p_load_step = payload_params(opts.step_load_to, cfg);
    end

    % Pre-generated Common Random Numbers stream (optionally passed via opts.noise_stream)
    N_sens = floor(N_steps / cfg.time.sens_steps) + 1;
    if isfield(opts, 'noise_stream') && ~isempty(opts.noise_stream)
        ns = opts.noise_stream;
    else
        ns = generate_noise_stream(N_sens, seed, cfg);
    end

    % Initial true pose from initial body-frame error e0 = [0.03; -0.02; 3 deg]
    % e = R(th)^T * (q_d - q) -> th = th_d - e_th; q_xy = q_d_xy - R(th)*e_xy
    e0 = cfg.init.e0;
    th0 = atan2(sin(ref.thd(1) - e0(3)), cos(ref.thd(1) - e0(3)));
    R0  = [cos(th0), -sin(th0); sin(th0), cos(th0)];
    xy0 = [ref.xd(1); ref.yd(1)] - R0 * e0(1:2);
    state_true = [xy0(1); xy0(2); th0; 0.0; 0.0];

    % Initialize EKF at true initial pose (unbiased start, no leakage thereafter)
    x_hat = state_true;
    P_ekf = cfg.ekf.P0;

    % Controller gains & internal adaptive state
    if strncmp(ctrl_name, 'ABSMC', 5)
        g = cfg.gains.(path_name).ABSMC;
    else
        g = cfg.gains.(path_name).(ctrl_name);
    end
    ctrl_state = struct('Kh1', 0.0, 'Kh2', 0.0);
    if strcmp(ctrl_name, 'ABSMC')
        ctrl_state.Kh1 = g.K1_init;
        ctrl_state.Kh2 = g.K2_init;
    elseif strcmp(ctrl_name, 'ABSMC_MatchedFixed')
        ctrl_state.Kh1 = g.K1_init;
        ctrl_state.Kh2 = g.K2_init;
    elseif strcmp(ctrl_name, 'ABSMC_MatchedCap')
        ctrl_state.Kh1 = g.K1_bar;
        ctrl_state.Kh2 = g.K2_bar;
    end

    % Storage at controller rate (25 Hz)
    N_ctrl = floor(N_steps / cfg.time.ctrl_steps) + 1;
    t_ctrl      = zeros(1, N_ctrl);
    ep_true     = zeros(1, N_ctrl);
    eth_true    = zeros(1, N_ctrl);
    u_cmd_hist  = zeros(2, N_ctrl);
    is_sat_hist = false(1, N_ctrl);
    Kh_hist     = zeros(2, N_ctrl);
    if opts.keep_traces
        q_true_hist = zeros(3, N_ctrl);
        q_ref_hist  = zeros(3, N_ctrl);
    end

    u_cmd = [0.0; 0.0];
    u_act = [0.0; 0.0];
    c_idx = 0;
    s_idx = 0;
    jump_done = false;
    pert_now = opts.pert;

    for k = 0:N_steps
        t = t_vec(k + 1);

        % Optional in-motion step load at t = step_load_t
        if opts.step_load_enable && (t >= opts.step_load_t)
            p_load = p_load_step;
            pert_now.bw_scale = opts.pert.bw_scale * opts.step_bw_scale;
        else
            p_load = p_load_init;
            pert_now.bw_scale = opts.pert.bw_scale;
        end

        % Optional inward 0.15 m pose jump (Sim-4, circle centered at (0, 1))
        if opts.pose_jump_enable && ~jump_done && (t >= opts.pose_jump_t)
            center = [0.0; 1.0];
            v_in = center - state_true(1:2);
            v_in = v_in / (norm(v_in) + eps);
            state_true(1:2) = state_true(1:2) + opts.pose_jump_m * v_in;
            % EKF observes jump via camera (also reset EKF xy to reflect global reloc or let EKF track)
            jump_done = true;
        end

        % Sensor & EKF update every sens_steps (20 Hz)
        if mod(k, cfg.time.sens_steps) == 0
            s_idx = s_idx + 1;
            z_enc = state_true(4:5) + ns.enc_noise(:, s_idx);
            has_cam = ~ns.cam_dropout(s_idx);
            z_cam = state_true(1:3) + ns.cam_noise(:, s_idx);
            if ns.cam_outlier(s_idx)
                z_cam = z_cam + ns.cam_out_jump(:, s_idx);
            end
            z_cam(3) = atan2(sin(z_cam(3)), cos(z_cam(3)));
            if k > 0
                [x_hat, P_ekf] = ekf_5state_step(x_hat, P_ekf, z_cam, has_cam, z_enc, cfg.time.dt_sens, cfg);
            end
        end

        % Controller update every ctrl_steps (25 Hz) using ONLY x_hat(1:3)
        if mod(k, cfg.time.ctrl_steps) == 0
            c_idx = c_idx + 1;
            ref_pt = [ref.xd(k+1); ref.yd(k+1); ref.thd(k+1); ref.vd(k+1); ref.wd(k+1)];
            [u_cmd, ~, ctrl_state, is_sat] = compute_control( ...
                ctrl_name, x_hat(1:3), ref_pt, ctrl_state, cfg.time.dt_ctrl, g, cfg.limits);

            % Record TRUE tracking errors for evaluation
            t_ctrl(c_idx)      = t;
            ep_true(c_idx)     = hypot(ref_pt(1) - state_true(1), ref_pt(2) - state_true(2));
            eth_true(c_idx)    = atan2(sin(ref_pt(3) - state_true(3)), cos(ref_pt(3) - state_true(3)));
            u_cmd_hist(:, c_idx) = u_cmd;
            is_sat_hist(c_idx) = is_sat;
            Kh_hist(:, c_idx)  = [ctrl_state.Kh1; ctrl_state.Kh2];
            if opts.keep_traces
                q_true_hist(:, c_idx) = state_true(1:3);
                q_ref_hist(:, c_idx)  = ref_pt(1:3);
            end
        end

        % Actuator ZOH latch every act_steps (20 Hz)
        if mod(k, cfg.time.act_steps) == 0
            u_act = u_cmd;
        end

        % Advance true plant by dt_plant (200 Hz RK4)
        if k < N_steps
            state_true = step_plant_rk4(state_true, u_act, t, dt, p_load, cfg, pert_now);
        end
    end

    res.metrics = compute_metrics(t_ctrl, ep_true, eth_true, u_cmd_hist, is_sat_hist);
    res.t_ctrl = t_ctrl;
    res.ep_true = ep_true;
    res.u_cmd_hist = u_cmd_hist;
    res.Kh_hist = Kh_hist;
    if opts.keep_traces
        res.q_true_hist = q_true_hist;
        res.q_ref_hist  = q_ref_hist;
    end
end
