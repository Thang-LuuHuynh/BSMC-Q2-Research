function ref = eval_reference(path_name, t_vec)
% EVAL_REFERENCE Precomputes smooth reference trajectory [xd, yd, thd, vd, wd] on t_vec.
% Sourced from v6 simulation_protocol.tex Eqs. (1)-(2):
%   - circle: R=1.0 m, Omega=0.108 rad/s, 2 s linear ramp
%   - square: 4-edge 2.0 m square, straight 0.10 m/s, corner 0.04 m/s, 2.5 s ramp
%   - eight:  rotated (-pi/4) [sin(q); 0.5*sin(2q)], arc-length scheduled, 0.10 m/s, 12 s ramp

    N = numel(t_vec);
    xd  = zeros(1, N);
    yd  = zeros(1, N);
    thd = zeros(1, N);
    vd  = zeros(1, N);
    wd  = zeros(1, N);

    switch path_name
        case 'circle'
            R = 1.0;
            Om = 0.108;
            Tr = 2.0;
            for k = 1:N
                t = t_vec(k);
                v = R * Om * min(t / Tr, 1.0);
                w = v / R;
                if t <= Tr
                    psi = 0.5 * (Om / Tr) * t^2;
                else
                    psi = 0.5 * Om * Tr + Om * (t - Tr);
                end
                xd(k)  = R * sin(psi);
                yd(k)  = R * (1.0 - cos(psi));
                thd(k) = atan2(sin(psi), cos(psi));
                vd(k)  = v;
                wd(k)  = w;
            end

        case 'square'
            % 4 edges of length L=2.0 m, CCW starting from (0,0) heading 0
            L = 2.0;
            Tr = 2.5;
            v_str = 0.10;
            v_cor = 0.04;
            d_cor = 0.25; % corner slowdown zone [m] (ASSUMED smooth speed schedule)
            s = 0.0;
            for k = 1:N
                t = t_vec(k);
                ramp = min(t / Tr, 1.0);
                s_mod = mod(s, 4 * L);
                edge_idx = floor(s_mod / L);
                u = s_mod - edge_idx * L; % distance along current edge [0, L]
                dist_corner = min(u, L - u);
                if dist_corner < d_cor
                    v_base = v_cor + (v_str - v_cor) * (dist_corner / d_cor);
                else
                    v_base = v_str;
                end
                v = ramp * v_base;
                switch edge_idx
                    case 0, x = u;     y = 0;     th = 0.0;
                    case 1, x = L;     y = u;     th = pi/2;
                    case 2, x = L - u; y = L;     th = pi;
                    otherwise, x = 0;  y = L - u; th = -pi/2;
                end
                xd(k) = x; yd(k) = y; thd(k) = th; vd(k) = v; wd(k) = 0.0;
                if k < N
                    s = s + v * (t_vec(k+1) - t);
                end
            end

        case 'eight'
            % Build dense arc-length lookup table for q in [0, 4*pi]
            q_grid = linspace(0, 4*pi, 40001);
            ca = cos(-pi/4); sa = sin(-pi/4);
            ux = sin(q_grid);        uy = 0.5 * sin(2*q_grid);
            dux = cos(q_grid);       duy = cos(2*q_grid);
            d2ux = -sin(q_grid);     d2uy = -2.0 * sin(2*q_grid);
            ds_dq = sqrt(dux.^2 + duy.^2);
            s_grid = cumtrapz(q_grid, ds_dq);

            Tr = 12.0;
            v_nom = 0.10;
            s = 0.0;
            for k = 1:N
                t = t_vec(k);
                v = v_nom * min(t / Tr, 1.0);
                q = interp1(s_grid, q_grid, s, 'linear', 'extrap');
                x0 = sin(q); y0 = 0.5 * sin(2*q);
                dx0 = cos(q); dy0 = cos(2*q);
                d2x0 = -sin(q); d2y0 = -2.0 * sin(2*q);

                % Rotate by alpha = -pi/4
                xd(k) = ca * x0 - sa * y0;
                yd(k) = sa * x0 + ca * y0;
                dxr = ca * dx0 - sa * dy0;
                dyr = sa * dx0 + ca * dy0;
                d2xr = ca * d2x0 - sa * d2y0;
                d2yr = sa * d2x0 + ca * d2y0;

                speed_q = sqrt(dxr^2 + dyr^2);
                kappa = (dxr * d2yr - dyr * d2xr) / (speed_q^3);
                thd(k) = atan2(dyr, dxr);
                vd(k)  = v;
                wd(k)  = kappa * v;

                if k < N
                    s = s + v * (t_vec(k+1) - t);
                end
            end
        otherwise
            error('Unknown trajectory: %s', path_name);
    end

    ref.t = t_vec;
    ref.xd = xd; ref.yd = yd; ref.thd = thd;
    ref.vd = vd; ref.wd = wd;
end
