function state_next = step_plant_rk4(state, u_act, t, dt, p_load, cfg, pert)
% STEP_PLANT_RK4 Advances true DDWMR state [x; y; theta; v; omega] by one RK4 step.
% Implements v6 model.tex Eqs. (1), (5)-(6), (11)-(13):
%   M * dot(nu) + C(nu)*nu = [F; tau_O] + [F_ext; tau_ext]
%   with M = [m, -m*b; -m*b, JO], C*nu = [-m*a*omega^2; m*a*v*omega].
%   Prescribed acceleration disturbances added after solving dynamics (model.tex line 95).

    k1 = plant_rhs(state,                 u_act, t,            p_load, cfg, pert);
    k2 = plant_rhs(state + 0.5*dt*k1,     u_act, t + 0.5*dt,   p_load, cfg, pert);
    k3 = plant_rhs(state + 0.5*dt*k2,     u_act, t + 0.5*dt,   p_load, cfg, pert);
    k4 = plant_rhs(state + dt*k3,         u_act, t + dt,       p_load, cfg, pert);

    state_next = state + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4);
    state_next(3) = atan2(sin(state_next(3)), cos(state_next(3)));
end

function dx = plant_rhs(s, u_act, t, p_load, cfg, pert)
    th = s(3);
    v  = s(4);
    w  = s(5);
    v_cmd = u_act(1);
    w_cmd = u_act(2);

    % Effective servo bandwidth and command gain (with optional Sim-2 parameter drop)
    bw_scale   = pert.bw_scale;
    gain_scale = pert.gain_scale;
    kv0 = cfg.plant.kv0 * bw_scale;
    kw0 = cfg.plant.kw0 * bw_scale;
    gv  = cfg.plant.gv  * gain_scale;
    gw  = cfg.plant.gw  * gain_scale;

    % Equivalent force/torque servo + rolling resistance (model.tex Eqs. 11-13)
    Fr = cfg.plant.mu_roll * p_load.dm * cfg.plant.g * tanh(v / 0.01);
    F_servo   = cfg.plant.m0 * kv0 * (gv * v_cmd - v) - Fr;
    tau_servo = cfg.plant.J0 * kw0 * (gw * w_cmd - w);

    % External force/torque disturbance window (Sim-2: -0.12 N, +0.003 Nm over 20-30s)
    F_ext = 0.0; tau_ext = 0.0;
    if pert.enable_ext_ft && (t >= pert.ft_t0) && (t <= pert.ft_t1)
        F_ext   = pert.F_ext;
        tau_ext = pert.tau_ext;
    end

    % Coupled dynamics: M * dnu = rhs - C(nu)*nu
    % For b=0: m*dv = F_tot + m*a*w^2; JO*dw = tau_tot - m*a*v*w
    m  = p_load.m;
    a  = p_load.a;
    b  = p_load.b;
    JO = p_load.JO;
    M  = [m, -m*b; -m*b, JO];
    C_nu = [-m * a * w^2; m * a * v * w];
    dnu = M \ ([F_servo + F_ext; tau_servo + tau_ext] - C_nu);

    % Prescribed acceleration disturbances added after solving dynamics (model.tex line 95)
    if pert.enable_accel_dist
        da_v = cfg.dist.dv_bias + cfg.dist.dv_sin_amp * sin(2*pi*cfg.dist.dv_sin_hz * t);
        da_w = cfg.dist.dw_bias + cfg.dist.dw_sin_amp * sin(2*pi*cfg.dist.dw_sin_hz * t);
    else
        da_v = 0.0; da_w = 0.0;
    end

    dx = [v * cos(th); v * sin(th); w; dnu(1) + da_v; dnu(2) + da_w];
end
