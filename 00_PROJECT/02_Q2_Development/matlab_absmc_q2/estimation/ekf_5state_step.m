function [x_hat, P, cam_accepted] = ekf_5state_step(x_hat, P, z_cam, has_cam, z_enc, dt, cfg)
% EKF_5STATE_STEP 5-state EKF for [x; y; theta; v; omega] at dt = dt_sens (0.050 s).
% Constant-velocity kinematic prediction + encoder velocity update + Mahalanobis-gated
% overhead AprilTag camera pose update.

    % --- 1. Predict ---
    th = x_hat(3);
    v  = x_hat(4);
    w  = x_hat(5);

    x_pred = [ ...
        x_hat(1) + v * cos(th) * dt; ...
        x_hat(2) + v * sin(th) * dt; ...
        atan2(sin(th + w * dt), cos(th + w * dt)); ...
        v; ...
        w];

    F = eye(5);
    F(1, 3) = -v * sin(th) * dt;  F(1, 4) = cos(th) * dt;
    F(2, 3) =  v * cos(th) * dt;  F(2, 4) = sin(th) * dt;
    F(3, 5) = dt;

    P_pred = F * P * F' + cfg.ekf.Q;
    P_pred = 0.5 * (P_pred + P_pred');

    % --- 2. Encoder velocity update: z_enc = [v; omega] ---
    H_enc = [0, 0, 0, 1, 0; 0, 0, 0, 0, 1];
    y_enc = z_enc - H_enc * x_pred;
    S_enc = H_enc * P_pred * H_enc' + cfg.ekf.R_enc;
    K_enc = (P_pred * H_enc') / S_enc;
    x_upd = x_pred + K_enc * y_enc;
    x_upd(3) = atan2(sin(x_upd(3)), cos(x_upd(3)));
    I5 = eye(5);
    P_upd = (I5 - K_enc * H_enc) * P_pred * (I5 - K_enc * H_enc)' + K_enc * cfg.ekf.R_enc * K_enc';
    P_upd = 0.5 * (P_upd + P_upd');

    % --- 3. Camera pose update with Mahalanobis chi2 outlier gating ---
    cam_accepted = false;
    if has_cam
        H_cam = [1, 0, 0, 0, 0; 0, 1, 0, 0, 0; 0, 0, 1, 0, 0];
        y_cam = z_cam - H_cam * x_upd;
        y_cam(3) = atan2(sin(y_cam(3)), cos(y_cam(3)));
        S_cam = H_cam * P_upd * H_cam' + cfg.ekf.R_cam;
        d2 = y_cam' * (S_cam \ y_cam);
        if d2 <= cfg.ekf.chi2_thresh
            K_cam = (P_upd * H_cam') / S_cam;
            x_upd = x_upd + K_cam * y_cam;
            x_upd(3) = atan2(sin(x_upd(3)), cos(x_upd(3)));
            P_upd = (I5 - K_cam * H_cam) * P_upd * (I5 - K_cam * H_cam)' + K_cam * cfg.ekf.R_cam * K_cam';
            P_upd = 0.5 * (P_upd + P_upd');
            cam_accepted = true;
        end
    end

    x_hat = x_upd;
    P = P_upd;
end
