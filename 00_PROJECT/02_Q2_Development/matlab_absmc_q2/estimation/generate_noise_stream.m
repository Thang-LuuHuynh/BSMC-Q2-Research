function ns = generate_noise_stream(N_sens, seed, cfg)
% GENERATE_NOISE_STREAM Pre-generates unbiased Common Random Numbers (CRN) for a seed.
% Shared identically across all 4 controllers on the same (path, load, seed) so paired
% controller comparisons are completely free of Monte Carlo pairing noise.

    s_rng = rng(seed, 'twister'); %#ok<NASGU>
    ns.seed = seed;
    ns.N_sens = N_sens;

    % Camera Gaussian noise: [x; y; theta]
    ns.cam_noise = [ ...
        cfg.sensor.sig_cam_xy * randn(1, N_sens); ...
        cfg.sensor.sig_cam_xy * randn(1, N_sens); ...
        cfg.sensor.sig_cam_th * randn(1, N_sens)];

    % Camera dropout & outlier masks (independent Bernoulli draws)
    ns.cam_dropout = rand(1, N_sens) < cfg.sensor.p_dropout;
    ns.cam_outlier = (~ns.cam_dropout) & (rand(1, N_sens) < cfg.sensor.p_outlier);

    % Outlier additive jumps (ASSUMED zero-mean symmetric jump magnitude)
    ns.cam_out_jump = [ ...
        cfg.sensor.outlier_xy * randn(1, N_sens); ...
        cfg.sensor.outlier_xy * randn(1, N_sens); ...
        cfg.sensor.outlier_th * randn(1, N_sens)];

    % Encoder Gaussian noise: [v; omega]
    ns.enc_noise = [ ...
        cfg.sensor.sig_enc_v * randn(1, N_sens); ...
        cfg.sensor.sig_enc_w * randn(1, N_sens)];
end
