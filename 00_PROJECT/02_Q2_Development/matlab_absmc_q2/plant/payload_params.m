function p = payload_params(load_name, cfg)
% PAYLOAD_PARAMS Returns mass, CoM shift (a, b), and yaw inertia J_O for the 7 loads.
% Matches scenario_parameters.csv and model.tex Eqs. (3)-(6) to machine precision.

    switch load_name
        case 'N',    dm = 0.0; dx = 0.00;
        case 'C0.5', dm = 0.5; dx = 0.00;
        case 'C1.0', dm = 1.0; dx = 0.00;
        case 'C1.5', dm = 1.5; dx = 0.00;
        case 'E0.5', dm = 0.5; dx = 0.05;
        case 'E1.0', dm = 1.0; dx = 0.05;
        case 'E1.5', dm = 1.5; dx = 0.05;
        otherwise
            error('Unknown load case: %s', load_name);
    end
    dy = 0.0;
    m0 = cfg.plant.m0;
    J0 = cfg.plant.J0;
    Jp = dm * (cfg.plant.Lp^2 + cfg.plant.Wp^2) / 12.0;

    m  = m0 + dm;
    a  = (dm * dx) / m;
    b  = (dm * dy) / m;
    JO = J0 + Jp + dm * (dx^2 + dy^2);
    JG = JO - m * (a^2 + b^2);

    p.name = load_name;
    p.dm = dm;
    p.dx = dx;
    p.dy = dy;
    p.m  = m;
    p.a  = a;
    p.b  = b;
    p.Jp = Jp;
    p.JO = JO;
    p.JG = JG;
end
