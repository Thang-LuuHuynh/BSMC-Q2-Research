function fft_res = compute_fft_activity(t_ctrl, w_cmd, t_start, t_end)
% COMPUTE_FFT_ACTIVITY Computes one-sided amplitude spectrum of w_cmd(t) using base MATLAB fft.
% Control sampling rate fs = 25 Hz (dt_ctrl = 0.040 s), Nyquist = 12.5 Hz.

    idx = (t_ctrl >= t_start) & (t_ctrl <= t_end);
    w_seg = w_cmd(idx);
    w_seg = w_seg - mean(w_seg); % remove DC component
    L = numel(w_seg);
    dt = mean(diff(t_ctrl(idx)));
    fs = 1.0 / dt;

    Y = fft(w_seg);
    P2 = abs(Y / L);
    n_half = floor(L / 2) + 1;
    P1 = P2(1:n_half);
    if n_half > 2
        P1(2:end-1) = 2 * P1(2:end-1);
    end
    f = fs * (0:(n_half - 1)) / L;

    hf_mask = (f >= 2.0); % high-frequency band [2, 12.5] Hz
    fft_res.f_hz = f;
    fft_res.amp = P1;
    fft_res.hf_rms = sqrt(sum(P1(hf_mask).^2));
    fft_res.total_rms = sqrt(sum(P1.^2));
    fft_res.hf_ratio_pct = 100.0 * (fft_res.hf_rms^2) / (fft_res.total_rms^2 + eps);
end
