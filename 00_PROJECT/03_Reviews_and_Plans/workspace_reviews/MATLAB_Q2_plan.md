# Kế Hoạch Triển Khai Mô Phỏng MATLAB Tái Lập Cho Bản Thảo ABSMC Q2 (`MATLAB_Q2_plan.md`)

- **Tài liệu nguồn đối chiếu:**
  - `D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx` (Draft Q2)
  - `D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md` (Định lý 1 đã phê duyệt, luật `ABSMC-Repaired` R0–R3b)
  - `D:/AA1-phanmeM/orca/test1/00_PROJECT/01_Current_Paper/BSMC_v6_content_revised.pdf` (`v6` PDF, 17 trang)
  - Gói LaTeX snapshot `07/11/2026` (lưu ý: không phải mã nguồn biên dịch chính xác ra `v6` 17 trang): `00_PROJECT/01_Current_Paper/source_v6/paper/sections/{model.tex, simulation_protocol.tex}` và `tables/{scenario_parameters.csv, simulation_metrics.csv}`.
- **Phạm vi:** Chỉ thiết kế và kiểm định **mô phỏng số trên MATLAB** (simulation only). **Không đưa ra bất kỳ tuyên bố nào về kết quả thực nghiệm phần cứng** và không chỉnh sửa tệp nguồn bài báo gốc.

---

## 1. Kiểm Kê Môi Trường MATLAB & Tình Trạng Mã Nguồn Gốc

1. **Môi trường MATLAB khả dụng trên máy:**
   - Đường dẫn thực thi: `D:\AA-phanmem\MAtLABBbbbbBB\bin\matlab.exe` (hỗ trợ chạy không giao diện `matlab -batch "..."`).
   - Phiên bản: **MATLAB 9.14 (R2023a)**.
   - Các toolbox chính đã cài đặt: `Signal Processing Toolbox 9.2`, `Statistics and Machine Learning Toolbox 12.5`, `Control System Toolbox 10.13`, `Parallel Computing Toolbox 7.8`, `Robotics System Toolbox 4.2`, `Optimization Toolbox 9.5`.
   - **Nguyên tắc lập trình:** Toàn bộ lõi động học, động lực học, EKF, 4 bộ điều khiển, FFT (`fft`), thống kê ghép cặp và xuất đồ thị sẽ được viết bằng **base MATLAB thuần** (zero-toolbox dependency) để đảm bảo tính tái lập trên mọi máy MATLAB; chỉ dùng `parfor` (tùy chọn có cờ bật/tắt `use_parallel`) để tăng tốc Monte Carlo 20 seeds.
2. **Tình trạng mã nguồn mô phỏng gốc trong `00_PROJECT`:**
   - Kiểm tra toàn bộ cây thư mục `00_PROJECT` xác nhận **không có mã nguồn mô phỏng gốc** (`sim.py` hay `.m`).
   - Thư mục `source_v6/paper/analysis/` chỉ chứa 5 script Python dựng hình/bảng hậu kỳ (`build_assets.py`, `build_integrated.py`, `build_supplement.py`, `build_architecture.py`, `build_amr_clean.py`) cùng các tệp CSV kết quả đã lưu (`simulation_metrics.csv`, `legacy_simulation_metrics.csv`, `startup_metrics.csv`, `scenario_parameters.csv`).
   - **Hệ quả thiết kế:** Bộ mô phỏng MATLAB sẽ được xây dựng sạch từ đầu (*clean-room*) theo đúng phương trình `v6` (`model.tex`, `simulation_protocol.tex`) và luật đã sửa (`ABSMC_Q2_Lyapunov.md`), sau đó chạy bước đối chiếu định lượng (`Sim-0`) với `simulation_metrics.csv` (`seed = 20260721`) để xác minh độ bám sát trước khi chạy mở rộng 20 seeds.

---

## 2. Phân Tách Tường Minh: Lý Thuyết Liên Tục vs Triển Khai Rời Rạc & Tham Số Có Nguồn vs Giả Định

### 2.1. Khác biệt giữa mô hình lý thuyết (`ABSMC_Q2_Lyapunov.md`) và mô phỏng rời rạc
| Khía cạnh | Khung chứng minh Định lý 1 (`ABSMC_Q2_Lyapunov.md`) | Mô phỏng số rời rạc MATLAB (theo `v6` Mục IV) |
|---|---|---|
| Thời gian | Thời gian liên tục, nghiệm chiếu Carathéodory (a.e.) | Đa nhịp rời rạc: plant RK4 `0.005 s`, controller `0.040 s` (`25 Hz`), sensor & actuator `0.050 s` (`20 Hz`) |
| Quỹ đạo tham chiếu | $v_d(t) \ge v_{\min} > 0$ (loại trừ ramp khởi động & dừng) | Có ramp khởi động (`2 s` Circle, `2.5 s` Square, `12 s` Eight) từ $v_d(0) = 0$; Square có góc vuông bất liên tục |
| Phản hồi trạng thái | Phản hồi tư thế chính xác $(x, y, \theta)$ | Ước lượng qua EKF 5 trạng thái từ camera AprilTag có nhiễu, dropout `0.5%`, outlier `0.2%` và encoder |
| Cắt ngưỡng & servo | Không cắt ngưỡng lệnh (A3); giả thiết ngoại sinh (A2) | Cắt ngưỡng $v_{\text{cmd}} \in [0, 0.18]\text{ m/s}$, $|\omega_{\text{cmd}}| \le 0.85\text{ rad/s}$; servo có $g_v = 0.98, g_\omega = 0.96$ và lực cản lăn $F_r$ |

> Vì vậy, kế hoạch tách riêng **hai chế độ kiểm chứng**: (i) **Kiểm chứng lý thuyết thuần (`Sim-0a`)** trên mô hình lý tưởng không ramp để xác nhận trực tiếp $\dot W \le -\alpha W + \Delta$ và tính bất biến của $\Omega_W$; và (ii) **Đánh giá hiệu năng rời rạc đầy đủ (`Sim-0b`, `Sim-1` đến `Sim-5`)** với EKF, trễ servo, ramp và cắt ngưỡng.

### 2.2. Bảng phân loại tham số: Có nguồn (`Sourced`) vs Giả định / Thiết kế (`Assumed / Proposed`)
| Nhóm | Tham số & Giá trị | Nguồn / Trạng thái |
|---|---|---|
| **Khối lượng & Hình học** | $m_0 = 1.55\text{ kg}$, $L_0 = 0.22\text{ m}, W_0 = 0.17\text{ m}$, $L_p = 0.16\text{ m}, W_p = 0.12\text{ m}$, $J_0 = 0.009984583\text{ kg}\cdot\text{m}^2$, $g = 9.81\text{ m/s}^2$, $\mu_{\text{roll}} = 0.01$ | **Sourced** (`model.tex` Bảng 1 & `scenario_parameters.csv`; lưu ý $L_0, W_0, L_p, W_p, \mu_{\text{roll}}$ là giả định mô phỏng của `v6`, không phải quán tính đo phần cứng) |
| **7 cấu hình tải** | `N, C0.5, C1.0, C1.5` ($d_x = 0$) và `E0.5, E1.0, E1.5` ($d_x = 0.05\text{ m}$), $m \in [1.55, 3.05]\text{ kg}$, $J_O \in [9.985, 18.735]\times 10^{-3}\text{ kg}\cdot\text{m}^2$, $a \in [0, 2.459]\text{ cm}$ | **Sourced** (`scenario_parameters.csv` & `model.tex` Bảng 2) |
| **Servo tương đương** | $k_{v0} = 3.38\text{ s}^{-1}$, $k_{\omega 0} = 1.56\text{ s}^{-1}$, $g_v = 0.98$, $g_\omega = 0.96$, $F_r = \mu_{\text{roll}}\Delta m g\tanh(v/0.01)$ | **Sourced** (`model.tex` PT (11)–(13) & Bảng 1) |
| **Chu kỳ lấy mẫu & Đầu** | `dt_plant = 0.005 s`, `dt_ctrl = 0.040 s`, `dt_act = dt_sens = 0.050 s`; $e(0) = [0.03\text{ m}, -0.02\text{ m}, 3^\circ]^\top$; giới hạn $v_{\text{cmd}} \in [0, 0.18]\text{ m/s}$, $|\omega_{\text{cmd}}| \le 0.85\text{ rad/s}$ | **Sourced** (`simulation_protocol.tex` dòng 18 & `v6` Bảng III) |
| **Nhiễu cảm biến & gia tốc** | Camera $\sigma_{xy} = 0.06\text{ m}$, $\sigma_\theta = 3^\circ$, dropout `0.005`, outlier `0.002`; Encoder $\sigma_v = 0.010\text{ m/s}$, $\sigma_\omega = 0.030\text{ rad/s}$; Nhiễu gia tốc bias `0.004 m/s^2`, `0.012 rad/s^2` + sin `0.010 m/s^2 @ 0.20 Hz`, `0.025 rad/s^2 @ 0.17 Hz` | **Sourced** (`simulation_protocol.tex` dòng 20) |
| **Gain BS / SMC / BSMC-Fixed** | Toàn bộ bộ gain cho Circle (`tab:simgains`) và Square / Figure-eight (`tab:pathgains`) | **Sourced** (`simulation_protocol.tex` Bảng 1–2 / `v6` Bảng III–IV) |
| **Chi tiết EKF & Outlier** | Ma trận hiệp phương sai $Q_{\text{EKF}}, R_{\text{EKF}}, P_0$, biên độ outlier camera (ví dụ $\pm 0.25\text{ m}$, $\pm 20^\circ$) và cổng loại trừ Mahalanobis ($\chi^2_{3, 0.99} = 11.34$) | **Assumed** (không ghi trong `v6`; phải cố định tường minh trong `config_sim.m` và giữ giống hệt cho cả 4 bộ điều khiển) |
| **Siêu tham số `ABSMC-Repaired`** | $\mu$ theo điều kiện (R5) (`mu = 0.057347` cho Circle), $\gamma_1, \gamma_2$, $\rho_1, \rho_2$, trần chiếu $\bar K_{s1}, \bar K_{s2}$, lớp biên $\phi_1, \phi_2$ và $\hat K_{si}(0)$ | **Proposed / Assumed** (chọn 1 bộ cố định cho mỗi quỹ đạo từ điều kiện (R5)/(R9) trên tập tuning tách biệt; không đổi theo tải) |
| **19 seeds Monte Carlo mới** | `seeds = [20260721, 20260722, ..., 20260740]` (20 paired seeds; tách riêng 2–3 seeds hiệu chỉnh nếu cần chọn $\gamma_i, \rho_i$) | **Proposed** (mở rộng từ seed gốc `20260721` của `v6`) |

---

## 3. Kiến Trúc Mã Nguồn MATLAB Đề Xuất (`matlab_absmc_q2/`)

```text
matlab_absmc_q2/
├── config_sim.m                  % Tập trung mọi tham số Sourced vs Assumed/Proposed
├── trajectories/
│   └── eval_reference.m          % 3 quỹ đạo: circle (R=1, Omega=0.108), square (2m), figure-eight (arc-length)
├── plant/
│   ├── payload_params.m          % 7 mức tải khớp 100% scenario_parameters.csv + hỗ trợ step load tại t=25s
│   └── step_plant_rk4.m          % Tích phân RK4 (dt=0.005s) cho động học (1), động lực học M,C (5)-(6), servo (28)-(30)
├── estimation/
│   ├── generate_noise_stream.m   % Sinh trước chuỗi nhiễu/dropout/outlier theo seed (Common Random Numbers)
│   └── ekf_5state_step.m         % EKF 5 trạng thái [x, y, theta, v, omega]^T + gating outlier
├── controllers/
│   ├── ctrl_backstepping.m       % BS danh định
│   ├── ctrl_smc.m                % SMC lớp biên (v6 PT 25-26, bảo vệ mẫu số D = 1 + lambda2*ex)
│   ├── ctrl_bsmc_fixed.m         % BSMC cố định (v6 PT 13-15)
│   └── ctrl_absmc_repaired.m     % ABSMC-Repaired (R0-R3b: eta_theta, sigma-mod, Proj_[0, K_bar])
├── metrics/
│   ├── compute_metrics.m         % Ep, Emax, Etheta, IAE, ISE, Av, Aw, sat%, và 0-10s (E0, Epk10, IAE10, P5, T5_10)
│   ├── compute_fft_activity.m    % Phổ FFT một phía của omega_cmd(t) (20-55s, fs=25Hz, Nyquist=12.5Hz)
│   └── compute_paired_stats.m    % Mean ± SD, Median [IQR], 95% paired bootstrap CI (B=2000)
├── run_one_simulation.m          % Bộ mô phỏng lõi cho 1 cấu hình (path, load, controller, seed, scenario)
├── run_sim0_validation.m         % Sim-0a (Lyapunov lý tưởng) + Sim-0b (đối chiếu v6 simulation_metrics.csv)
├── run_sim1_montecarlo.m         % Sim-1: 20 paired seeds x 7 tải x 4 ctrl (Circle) + 20 seeds x 3 quỹ đạo (N)
├── run_sim2_perturbations.m      % Sim-2: Nhiễu lực/mô-men (-0.12N, +0.003Nm, 20-30s) & -30% BW / -10% gain
├── run_sim3_step_load.m          % Sim-3: In-motion step load (N -> E1.5 tại t=25s), log hat_K_s1(t), hat_K_s2(t)
├── run_sim4_recovery_fft.m       % Sim-4: Pose jump 0.15m + Sim-5: FFT & zoom 20-25s ở E1.5
├── plot_all_figures.m            % Xuất hình PDF/PNG vector sạch, thống nhất bảng màu/legend (không /CropBox)
└── run_all.m                     % Kịch bản chạy toàn bộ và kiểm tra tự động
```

---

## 4. Đặc Tả Chi Tiết Các Kịch Bản & Chỉ Số Kiểm Định

1. **`Sim-0` — Kiểm định chéo (`Validation`):**
   - `Sim-0a (Ideal Lyapunov Check)`: Chạy `ABSMC-Repaired` trên mô hình động học lý tưởng (không ramp, $v_d = 0.108$, $|\tilde v| \le 0.01$, $|\tilde\omega| \le 0.02$) với điều kiện đầu trong $\Omega_W$ ($W(0) \le h = 0.0095$). Xác nhận tự động: $\hat K_{si}(t) \in [0, \bar K_{si}]$, $|e_\theta(t)| < 45^\circ$, $W(t) \le h$, và $W(t) \le W(0)e^{-\alpha t} + \frac{\Delta}{\alpha}(1 - e^{-\alpha t})$ tại mọi bước thời gian.
   - `Sim-0b (v6 Baseline Check)`: Chạy `BS, SMC, BSMC-Fixed` ở `seed = 20260721` trên 7 mức tải Circle và so sánh sai lệch với `simulation_metrics.csv` (kiểm tra thứ tự xếp hạng và độ lớn $E_p, E_\theta, A_\omega$; ghi nhận mọi khác biệt do chi tiết EKF/outlier chưa được lưu trong `v6`).
2. **`Sim-1` — Monte Carlo 20 Paired Seeds (Ma trận đầy đủ 1,680 runs độc lập):**
   - **Ma trận đầy đủ 3 quỹ đạo × 7 mức tải × 4 bộ điều khiển × 20 paired seeds = 1,680 unique baseline runs** (đã cập nhật theo yêu cầu điều phối; không rút gọn còn 720 runs).
   - Dùng **Common Random Numbers (paired seeds)**: cùng một ma trận nhiễu/dropout/outlier cho cả 4 bộ điều khiển trên mỗi `(path, seed)` để tính chính xác hiệu cặp đôi `ABSMC − BS`, `ABSMC − BSMC-Fixed`, `ABSMC − SMC`.
3. **`Sim-2` — Kịch bản nhiễu ngoại sinh & bất định tham số (mở rộng `v6` Bảng VII):**
   - `20 seeds × 2 quỹ đạo (Circle, Eight) × 2 kịch bản × 4 bộ điều khiển = 320 runs`:
     - Kịch bản A (Force/Torque): thêm lực dọc `-0.12 N` và mô-men `+0.003 N·m` trong `20–30 s`.
     - Kịch bản B (Parameter drop): giảm `30%` băng thông servo ($k_{v0}, k_{\omega 0}$) và giảm `10%` hệ số lệnh ($g_v, g_\omega$).
4. **`Sim-3` — Tải trọng biến thiên khi đang chạy (`In-Motion Step Load`):**
   - `20 seeds × 4 bộ điều khiển = 80 runs` trên quỹ đạo tròn (`0–60 s`): `0–25 s` ở cấu hình `N`, tại `t = 25 s` chuyển bậc thang sang `E1.5` (tăng $\Delta m = 1.5\text{ kg}, d_x = 0.05\text{ m}$; có tùy chọn bật/tắt giảm 30% băng thông để tách riêng hiệu ứng quán tính và băng thông).
   - Lưu đầy đủ lịch sử $\hat K_{s1}(t), \hat K_{s2}(t)$, sai số $e_p(t)$, thời gian hồi phục sau `t = 25 s` và độ vọt lố đỉnh.
5. **`Sim-4` & `Sim-5` — Phục hồi dịch chuyển tư thế & Phân tích FFT độ mượt lệnh:**
   - `Sim-4`: Nhảy vị trí cưỡng bức `0.15 m` vào trong như `v6` Bảng VIII (`20 seeds × 4 bộ điều khiển = 80 runs`).
   - `Sim-5`: Tính $A_v, A_\omega$ và phổ biên độ FFT một phía của $\omega_{\text{cmd}}(t)$ trên đoạn ổn định `20–55 s` ($f_s = 25\text{ Hz}$, dải `0–12.5 Hz`) tại tải `E1.5`, kèm năng lượng phổ tần cao (ví dụ `> 2 Hz`) và đồ thị zoom `20–25 s`.

---

## 5. Đầu Ra (Outputs) và Ước Lượng Thời Gian Chạy (Runtime)

### 5.1. Danh mục tệp đầu ra (`matlab_absmc_q2/outputs/`)
- **Dữ liệu số (`CSV` & `MAT`):**
  - `sim0_lyapunov_check.csv`, `sim0_v6_comparison.csv`
  - `sim1_circle_7loads_20seeds_raw.csv` và `sim1_circle_7loads_summary.csv` (`Mean ± SD`, `Median [IQR]`, `95% paired bootstrap CI`)
  - `sim1_3paths_20seeds_summary.csv` (Circle, Square, Eight)
  - `sim1_startup_0_10s_20seeds.csv` ($E_0, E_{\text{pk},10}, \mathrm{IAE}_{10}, P_5, T_{5,10}$)
  - `sim2_perturbations_20seeds.csv`
  - `sim3_step_load_summary.csv` + `sim3_gain_histories.mat` ($\hat K_{s1}(t), \hat K_{s2}(t)$)
  - `sim4_pose_recovery_20seeds.csv`
  - `sim5_fft_activity_E1p5.csv`
- **Hình vẽ vector (`PDF` & `PNG 300 dpi`, xuất độc lập không dùng `/CropBox`, thống nhất bảng màu cho 4 bộ điều khiển):**
  - `fig_sim_payload_rmse.pdf`: RMSE vị trí & góc theo khối lượng tải (Centered & Offset 5 cm) kèm dải sai số 20 seeds.
  - `fig_sim_startup_10s.pdf`: Quá độ khởi động `0–10 s` cho `N, C1.0, C1.5, E1.5` (mean ± IQR).
  - `fig_sim_step_load_adaptive.pdf`: 3 subplot cho `Sim-3`: (a) $e_p(t)$, (b) $\hat K_{s1}(t), \hat K_{s2}(t)$, (c) $\omega_{\text{cmd}}(t)$.
  - `fig_sim_fft_chattering.pdf`: Zoom $\omega_{\text{cmd}}(t)$ đoạn `20–25 s` và phổ FFT `0–12.5 Hz` ở `E1.5`.
  - `fig_sim_lyapunov_check.pdf`: Kiểm chứng $W(t)$ và cận trên (R10) trong `Sim-0a`.

### 5.2. Ước lượng thời gian chạy trên MATLAB R2023a
- Tổng số lượt mô phỏng: `2,189 unique runs` (`1,680` cho `Sim-1` đầy đủ 3 quỹ đạo × 7 tải × 4 bộ điều khiển × 20 seeds + `320` cho `Sim-2` + `80` cho `Sim-3` + `80` cho `Sim-4` + `29` cho `Sim-0`).
- Với `dt_plant = 0.005 s` (~12,000–17,000 bước RK4 mỗi run 59–85 s), mỗi run viết bằng MATLAB thuần (preallocated arrays, không gọi `ode45`) ước tính mất `0.05–0.15 s`.
- **Tổng thời gian chạy dự kiến:** khoảng **2–5 phút** chạy tuần tự (hoặc nhanh hơn khi bật `parfor`), cộng thêm `~15–20 giây` xuất toàn bộ bảng CSV và hình PDF/PNG.
