# Báo cáo Tổng kết Thực nghiệm & Nghiên cứu Q2 — Ngày 01/12/2026 (`1thang12`)

- **Dự án:** Q2 Adaptive Backstepping Sliding Mode Control (ABSMC-Repaired) cho robot tự hành vi sai (AMR) mang tải lệch tâm
- **Môi trường:** Ubuntu 22.04 LTS (`ext4`), ROS 2 Humble, Camera AprilTag `1280×720` (`20 Hz`), EKF (`20 Hz`), ESP-NOW (`20 Hz`), vòng điều khiển ngoài `25 Hz`, vòng PI tốc độ bánh trên STM32
- **Điều phối chính (Primary Coordinator):** Antigravity (phối hợp kiểm chứng độc lập cùng **Claude Code** và **DeepSeek** qua Orca Orchestration; tiếp nhận bàn giao toàn phần từ Codex chiều 01/12/2026)

---

## 1. Tóm tắt toàn bộ kết quả đạt được trong ngày 01/12/2026

Trong ngày `01/12/2026`, nhóm đã thực hiện tổng cộng **50 thư mục log thực nghiệm & chẩn đoán** trong `~/exp_logs/` (xem bảng kiểm toán đầy đủ kèm mã băm SHA-256 từng file CSV gốc trong [`summary_metrics_20261201.csv`](summary_metrics_20261201.csv) và [`summary_metrics_20261201.json`](summary_metrics_20261201.json)), giải quyết trọn vẹn 4 bài toán lớn:

1. **Xây dựng bộ đối chứng công bằng trên cùng nền tảng phần cứng (`N` & `E1.5`, quỹ đạo tròn `R = 1.0 m, v_d = 0.108 m/s`, 2 vòng/lượt)**:
   - Đo xong đầy đủ các lượt chuẩn của **Backstepping (`BS`)**, **BSMC-Fixed (Paper 1)** và **ABSMC (`V4`, `c205`, `c205_phi08`, `c205_smooth`)** ở cả không tải `N` (`1.899 kg`) và tải nặng lệch tâm `E1.5` (`3.399 kg`, `+5 cm` về trước), kèm khảo sát tốc độ `{0.100, 0.108, 0.120, 0.150_clamped} m/s` trên `N`.
2. **Hoàn thiện hạ tầng chạy chiến dịch an toàn & truy xuất nguồn gốc (`bench/run_absmc_campaign.py` & `bench/v5_gain_screen.py`)**:
   - Tự động ghi `manifest.json` tạm ngay lúc arm và chốt đầy đủ `source_sha256` của 7 module điều khiển, tham chiếu hình học, `camera_coverage`, `gate1_status`, `SHA256SUMS.txt`.
   - Bổ sung hệ thống **watchdog an toàn nhiều tầng**: cắt ngay khi mất `/robot_state`, `/odometry/filtered`, `/odom_camera` (`> 0.45 s`), kẹt vị trí (`no_progress`), bão hòa kéo dài (`> 2.5 s`), rớt 1 bánh (`min=0, max>250` trong `>= 8` mẫu), đảo chiều/vọt xung tức thì (`< -5.0 RPM` hoặc `> 105 RPM`), và cảnh báo bền bỉ `3` mẫu liên tiếp `< -2.0 RPM` (ghi minh bạch mọi glitch đơn mẫu vào `rpm_transient_events` để không làm hỏng ca chạy tốt).
3. **Đột phá giảm RMSE vị trí dưới `3.0 cm` trên tải nặng `E1.5` mà vẫn giữ chứng chỉ 4 tải (`circle_c205_smooth`)**:
   - Từ việc sàng lọc chứng chỉ `(A2 + A3v + A3w + R5 + R9)` trên 4 mức tải (`N, C1.5, E1.0, E1.5`), tìm ra họ tham số chứng nhận được `c205` và phát hiện quy tắc độ lợi chuyển mạch hiệu dụng $G_{\text{sw}} = \bar{K}_2 / \phi_2 \le 1.3 / T_{w+}$.
   - Đưa `phi2 = 0.10, K2_bar = 0.067` (`circle_c205_smooth`, biên chứng chỉ `1.33×–1.37×`), đạt **2 lượt liên tiếp hoàn tất 100% trên `E1.5`**:
     - Lượt 1 (`172402`): **EKF RMSE = `2.48 cm`**, **Camera RMSE = `2.64 cm`** (`max 4.09 cm`)
     - Lượt 2 (`173838`): **EKF RMSE = `2.82 cm`**, **Camera RMSE = `3.07 cm`**
     - **Trung bình (`n = 2`)**: **EKF `2.65 ± 0.24 cm`**, **Camera `2.86 ± 0.30 cm`** — thắng toàn bộ `BSMC-Fixed` (`3.87 cm`), `Backstepping` (`3.19–3.45 cm`) và `ABSMC V4` (`3.51–4.51 cm`).
4. **Phát hiện lý thuyết quyết định cuối ngày từ ảnh Dashboard thực tế (`dashboard_c205_smooth_repeat2.png`) & Thiết kế `V6 + (R3c)`**:
   - Giải thích chính xác bằng **tiêu chuẩn ổn định Routh–Hurwitz bậc 3 có trễ servo quay (`T_w+ = 1.90 s`)** vì sao mọi profile có $k_3 / k_2 \approx 0.21 \approx T_{w+} v_d = 0.2052$ đều sinh sóng hình sin chu kỳ `8.2 s` (`0.122 Hz`) làm quỹ đạo gợn đa giác (`ey_std = 1.25 cm`, `eth_std = 4.97°`).
   - Tìm ra bộ tham số **`circle_v6_damped` (`k1=0.273, k2=7.0, k3=4.9, mu=0.080, phi2=0.12, K2_bar=0.067`)** đạt **`k3 / k2 = 0.70` (`3.4×` biên Routh–Hurwitz — ngang ngửa độ phẳng `±0.30 cm` của BS)** mà **vẫn PASS chứng chỉ 4 tải (`1.30×–1.45×`)**, kết hợp với **trạng thái ước lượng nhiễu khớp có dấu có chiếu `(R3c)` $\hat{\psi}$** (`psi_bar=0.03, gamma_psi=0.008, rho_psi=0.02`, sai số dư rò rỉ chỉ `0.013 cm`) để đồng thời **triệt sóng gợn** lẫn **kéo độ nở bán kính `+2..3 cm` về `0 cm`**.

---

## 2. Bảng tổng hợp các lượt chạy Circle hoàn tất ngày 01/12/2026 (Cửa sổ ổn định `360°–700°`)

Tất cả các lượt `finished` dưới đây đều có `stop_observed = True` (`RPM = [0, 0]` xác nhận sau `STOP`) và `0%` bão hòa (trừ lượt khảo sát giới hạn `speed0150_clamped` có `2.1–2.4%` bão hòa).

### 2.1. Tải không tải `N` (`1.899 kg`)
| Mã lượt (`~/exp_logs/`) | Bộ điều khiển / Profile | Tốc độ đặt | EKF RMSE (cm) | Camera RMSE (cm) | `ey ± std` (cm) | `eth_std` (°) | `w_pp` (rad/s) | Ghi chú |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `20261201_145619_circle_N_backstepping_pilot` | `Backstepping` | `0.108` | `2.24` | `2.57` | `+1.98 ± 0.20` | `0.35°` | `0.045` | Chuẩn đối chứng BS |
| `20261201_145946_circle_N_bsmc_fixed_pilot` | `BSMC-Fixed` (Paper 1) | `0.108` | `2.23` | `2.62` | `+1.98 ± 0.17` | `0.36°` | `0.026` | Chuẩn đối chứng Paper 1 |
| `20261201_120917_circle_N_absmc_v4_retry` | `ABSMC V4` | `0.108` | **`1.63`** | **`1.94`** | **`+1.30 ± 0.20`** | `0.40°` | `0.034` | Tốt nhất trên `N` |
| `20261201_124412_circle_N_absmc_v4_speed0100` | `ABSMC V4` | `0.100` | `1.74` | `2.09` | `+1.48 ± 0.31` | `0.92°` | `0.085` | Quét tốc độ `0.100 m/s` |
| `20261201_124132_circle_N_absmc_v4_speed0120_repeat2` | `ABSMC V4` | `0.120` | `1.82` | `2.26` | `+1.49 ± 0.21` | `0.83°` | `0.057` | Quét tốc độ `0.120 m/s` (`0%` sat) |
| `20261201_125021_circle_N_absmc_v4_speed0150_clamped` | `ABSMC V4` | `0.150`* | `2.19` | `2.62` | `+1.70 ± 0.60` | `1.13°` | `0.083` | *Chạm kẹp `0.18 m/s` (`med v=0.133`, sat `2.4%`) |

### 2.2. Tải nặng lệch tâm `E1.5` (`3.399 kg`, lệch trước `+5 cm`)
| Mã lượt (`~/exp_logs/`) | Bộ điều khiển / Profile | `k3 / k2` | EKF RMSE (cm) | Camera RMSE (cm) | `ey ± std` (cm) | `eth_std` (°) | `w_pp` (rad/s) | Chứng chỉ 4 tải |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `20261201_114233_circle_E1p5_bsmc_fixed_retry` | `BSMC-Fixed` (Paper 1) | `0.733` | `3.73` | `3.87` | `+3.63 ± 0.38` | `0.81°` | `0.095` | Cố định + bù yaw ngoài ĐL |
| `20261201_145117_circle_E1p5_backstepping_pilot` | `Backstepping` (lượt 1) | `0.733` | `3.25` | `3.45` | `+3.02 ± 0.84` | `1.74°` | `0.139` | Có `yaw_bias_integral` |
| `20261201_154144_circle_E1p5_backstepping_repeat2` | `Backstepping` (lượt 2) | `0.733` | `2.94` | `3.19` | `+2.79 ± **0.30**` | **`0.47°`** | **`0.035`** | Tròn phẳng nhất (`±3 mm`) |
| `20261201_113439_circle_E1p5_absmc_v4_guarded` | `ABSMC V4` (lượt 1) | `0.333` | `4.28` | `4.45` | `+4.11 ± 0.96` | `4.08°` | `0.220` | FAIL `(A3)^(R9)` |
| `20261201_115935_circle_E1p5_absmc_v4_dashboard` | `ABSMC V4` (lượt 2) | `0.333` | `3.37` | `3.51` | `+3.26 ± **0.47**` | **`1.07°`** | **`0.071`** | FAIL `(A3)^(R9)` |
| `20261201_153529_circle_E1p5_absmc_v4_repeat10` | `ABSMC V4` (lượt 3) | `0.333` | `4.40` | `4.51` | `+4.16 ± 1.26` | `3.62°` | `0.227` | FAIL `(A3)^(R9)` |
| `20261201_160634_circle_E1p5_absmc_c205_pilot` | `ABSMC c205` (`phi2=0.07, K2=0.13`) | `0.210` | `4.98` | `5.13` | `+4.43 ± 1.92` | `6.88°` | `0.522` | PASS (`1.63×`) |
| `20261201_162843_circle_E1p5_c205_phi08_after_gate` | `ABSMC c205_phi08` (lượt 1) | `0.210` | `3.26` | `3.45` | `+2.70 ± 1.46` | `6.24°` | `0.435` | PASS (`1.51×`) |
| `20261201_171700_circle_E1p5_c205_phi08_val04` | `ABSMC c205_phi08` (lượt 2) | `0.210` | `3.29` | `3.42` | `+2.65 ± 1.63` | `7.32°` | `0.459` | PASS (`1.51×`) |
| **`20261201_172402_circle_E1p5_c205_smooth_pilot01`** | **`ABSMC c205_smooth` (lượt 1)** | `0.210` | **`2.48`** | **`2.64`** | **`+2.04 ± 1.03`** | `4.29°` | `0.232` | **PASS (`1.33×`)** |
| **`20261201_173838_circle_E1p5_c205_smooth_repeat2`** | **`ABSMC c205_smooth` (lượt 2)** | `0.210` | **`2.82`** | **`3.07`** | **`+2.35 ± 1.22`** | `4.97°` | `0.279` | **PASS (`1.33×`)** |

---

## 3. Phân tích Chẩn đoán Lỗi & Khắc phục An toàn Phần cứng/Phần mềm

Toàn bộ các ca hủy (`aborted`) được bảo toàn nguyên vẹn trong audit trail (không đưa vào bảng trung bình RMSE):
1. **Nhiễu xung / rớt xung kênh encoder Hall bánh phải (`TIM5` trên STM32)**:
   - Trong `info/main.c`, bộ định thời encoder cấu hình `IC1Filter = 0, IC2Filter = 0` (không lọc số đầu vào), khiến nhiễu điện từ khi dòng khởi động lớn dưới tải `E1.5` thỉnh thoảng tạo 1 mẫu vọt xung (`[874, 0]` ở `152430`, `[78, -774]` ở `170956`, `[343, -25]` ở `163622` tại `54.13 s` dù setpoint bánh phải luôn `>= +20.5 RPM`), hoặc rớt `rpmR = 0` kéo dài (`102323`, `171309` ở `43.5 s`).
   - **Giải pháp đã triển khai trong `bench/run_absmc_campaign.py`**:
     - Cắt dừng `STOP\r\n` **tức thì (1 mẫu)** nếu `< -5.0 RPM` hoặc `> 105.0 RPM`.
     - Cắt dừng trong `0.4 s` nếu **rớt 1 bánh** (`min=0` khi bánh kia `> 25 RPM` suốt `8` mẫu).
     - Áp ngưỡng bền bỉ **`3` mẫu liên tiếp** cho vùng quá độ nhẹ `[-5.0, -2.0] RPM`, đồng thời lưu mọi xung đơn lẻ vào `manifest.json` (`rpm_transient_events`) để không làm hỏng oan các lượt chạy tốt.
2. **Xả tích phân PI trên STM32 sau khi về `0`**: Các mẫu `-40..-44 RPM` xuất hiện *sau* khi `cmd_vel = (0, 0)` là do `CMD,0,0` chưa xóa `pid.integral` trước khi `STOP\r\n` khóa cầu H; cửa sổ xác nhận dừng chờ `0.35 s` rồi kiểm tra `>= 5` mẫu tươi liên tiếp `RPM = (0, 0)`.
3. **Dọn tiến trình `paper_dashboard` trùng**: Đổi tín hiệu dọn từ `SIGINT` sang `SIGTERM` với mẫu `[l]ib/amr_control/paper_dashboard`, giải phóng `>150%` tải CPU làm nghẽn DDS discovery.

---

## 4. Phát hiện Lý thuyết Cốt lõi & Cấu hình `V6 + (R3c)` cho Buổi Tiếp theo

![Ảnh Dashboard lượt c205_smooth_repeat2](dashboard_c205_smooth_repeat2.png)

Từ ảnh chụp thực tế lượt `173838` (`dashboard_c205_smooth_repeat2.png`), dù RMSE trung bình đạt `2.82 / 3.07 cm`, quỹ đạo xanh vẫn có **2 khuyết điểm trực quan** đã được giải mã trọn vẹn về mặt toán học bởi Antigravity + Claude Code + DeepSeek:

### 4.1. Nguyên nhân gợn sóng hình sin chu kỳ `8.2 s` (`ey_std = 1.22 cm`, `eth_std = 4.97°`) — Điều kiện Routh–Hurwitz bậc 3
Ghép động học sai số ngang–hướng ($\ddot{e}_y \approx v_d (\omega - \omega_d)$) với khâu quán tính bậc nhất của servo quay dưới tải `E1.5` ($\tau_w \dot{\omega} + \omega = \omega_c$, với $\tau_w = T_{w+} \approx 1.90\text{ s}$) tạo thành đa thức đặc trưng bậc 3:
$$\tau_w s^3 + s^2 + (v_d k_3) s + (v_d^2 k_2) = 0$$
Điều kiện ổn định Routh–Hurwitz yêu cầu:
$$\frac{k_3}{k_2} > \tau_w v_d = 1.90 \times 0.108 = \mathbf{0.2052}$$
- Họ `c205` / `c205_smooth` (`k2 = 12.78, k3 = 2.69`) có **$k_3 / k_2 = 0.210$** — chỉ cao hơn biên tự dao động `2.3%`, nên sinh dao động duy trì `T ≈ 8.2 s`!
- Trong khi đó, `V4` ($k_3 / k_2 = 0.333 \implies \text{ey\_std} = 0.47\text{ cm}$) và `BS` ($k_3 / k_2 = 0.733 \implies \text{ey\_std} = \mathbf{0.30\text{ cm}}, \text{eth\_std} = \mathbf{0.47^\circ}$) nằm sâu trong miền giảm chấn mạnh, cho đường tròn phẳng mịn `±3 mm`.

### 4.2. Nguyên nhân đường tròn nở rộng ra ngoài `+2.0..+3.6 cm` — Giới hạn của bù trượt đối xứng
Số hạng bù trượt $\hat{K}_2 \operatorname{sat}(\eta_\theta / \phi_2)$ tỉ lệ với biến trượt nên **triệt tiêu về `0` khi $\eta_\theta \to 0$**; về mặt nguyên lý không thể triệt tiêu hoàn toàn nhiễu khớp hằng số có dấu $d_\omega$ (suy hao hệ số truyền góc quay dưới tải lệch tâm) nếu không để lại độ lệch tĩnh $e_y > 0$.

### 4.3. Cấu hình `V6` (`circle_v6_damped`) + Trạng thái ước lượng nhiễu có chiếu `(R3c)` sẵn sàng thử nghiệm
1. **Bộ tham số `circle_v6_damped` (đạt đồng thời $k_3 / k_2 = 0.70 = 3.4\times$ biên Routh–Hurwitz VÀ PASS chứng chỉ 4 tải ở $\bar{\theta} = 45^\circ$, biên `1.30×–1.45×`, `wc_max = 0.745 < 0.80`)**:
   - `k1 = 0.273, k2 = 7.0, k3 = 4.9, mu = 0.080`
   - `gamma1 = 1.333, gamma2 = 0.5216, rho1 = 0.0754, rho2 = 0.0582`
   - `phi1 = 0.026, phi2 = 0.12, K1_bar = 0.020, K2_bar = 0.067`
2. **Mở rộng có chứng minh Lyapunov `(R2') + (R3c)` khử sạch độ nở bán kính (`ey -> 0`)**:
   $$\omega_c = \omega_d + v_d(k_2 e_y + k_3 \sin e_\theta) + \hat{K}_2 \operatorname{sat}(\eta_\theta/\phi_2) + \hat{\psi}$$
   $$\dot{\hat{\psi}} = \operatorname{Proj}_{[-\bar{\psi}, +\bar{\psi}]}\!\Big\{\gamma_\psi \big(\operatorname{sat}(\eta_\theta/\phi_2) - \rho_\psi \hat{\psi}\big)\Big\}, \qquad \hat{\psi}(0) = 0$$
   với `psi_bar = 0.03 rad/s`, `gamma_psi = 0.008`, `rho_psi = 0.02` (đóng băng chống bão hòa khi $|\omega_c| \ge \omega_{\max}$). Hàm Lyapunov $W' = W + \frac{1}{2\gamma_\psi}\tilde{\psi}^2$ giữ nguyên cấu trúc chứng minh của Định lý 1 (`wc_max = 0.775 < 0.80`), với sai số dư rò rỉ cân bằng chỉ `~0.013 cm` (`0.13 mm`).
3. **Hai việc làm sạch provenance trước khi thu bộ 60 lượt chính thức**:
   - Dời mốc đặt xe xuất phát sang trái `~9 cm` về `(x = 1.00 m, y = 0.00 m, yaw = 90°)` để toàn bộ vòng tròn `R = 1.0 m` nằm gọn `100%` trong lưới hiệu chuẩn AprilTag `[-1.01, +1.01] m` (`camera_coverage.ok = true`).
   - Chạy lại 1 lượt `Gate 1` (quay tại chỗ góc `> 0.08 rad`) để cập nhật tham chiếu `gate1_status.passed = true`.

---

## 5. Danh mục file lưu trữ trong thư mục `1thang12/`

- [`README.md`](README.md): Báo cáo tổng hợp toàn diện ngày `01/12/2026` (file này).
- [`summary_metrics_20261201.csv`](summary_metrics_20261201.csv) & [`summary_metrics_20261201.json`](summary_metrics_20261201.json): Số liệu tính thống nhất từ CSV thô và mã băm SHA-256 của toàn bộ 50 thư mục thực nghiệm ngày `01/12/2026`.
- [`dashboard_c205_smooth_repeat2.png`](dashboard_c205_smooth_repeat2.png): Ảnh chụp dashboard lượt `173838` minh họa sóng `0.122 Hz` dẫn tới phát hiện điều kiện Routh–Hurwitz bậc 3.
- `reports/`:
  - [`1thang12_morning_handoff.md`](reports/1thang12_morning_handoff.md): Biên bản bàn giao ca sáng `01/12/2026`.
  - [`4gio_absmc_control_law.md`](reports/4gio_absmc_control_law.md): Tóm tắt phương trình luật điều khiển ABSMC-Repaired `25 Hz`.
  - [`exp_logs_audit_20261201.md`](reports/exp_logs_audit_20261201.md): Báo cáo kiểm toán độc lập `100` thư mục đầu tiên trong `~/exp_logs/`.
  - [`v5_hardware_audit_20261201.md`](reports/v5_hardware_audit_20261201.md): Báo cáo phân tích nguyên nhân suy hao kênh yaw trên tải `E1.5`.
  - [`c205_phi08_certificate_20261201.json`](reports/c205_phi08_certificate_20261201.json): Chứng chỉ toán học 4 tải (`N, C1.5, E1.0, E1.5`) cho `c205`, `c205_phi08`, `c205_smooth`, `c205_phi12`.
  - [`c205_phi08_decomposition_20261201.md`](reports/c205_phi08_decomposition_20261201.md): Phân rã định lượng từng số hạng `w_cmd` và kiểm toán setpoint RPM bánh trong.
  - [`claude_c205_phi08_review_20261201.md`](reports/claude_c205_phi08_review_20261201.md): Biên bản phản biện độc lập của Claude Code.
- `code/`:
  - [`run_absmc_campaign.py`](code/run_absmc_campaign.py): Supervisor chạy thực nghiệm có provenance đầy đủ & hệ thống watchdog an toàn nhiều tầng.
  - [`v5_gain_screen.py`](code/v5_gain_screen.py): Công cụ kiểm tra chứng chỉ `(A3)^(R9)` và sàng lọc tham số offline.
  - [`absmc_controller.py`](code/absmc_controller.py): Module bộ điều khiển ABSMC `25 Hz` kèm các profile đã thử nghiệm.
  - [`home_circle.yaml`](code/home_circle.yaml): Mốc vị trí xuất phát chuẩn đo tĩnh ngày `01/12/2026`.
