# Ghi Chú Lý Thuyết Sẵn Sàng Bài Báo & Gói Tích Hợp Phần Cứng Ngoại Tuyến 25 Hz cho ABSMC-Repaired (Q2 — Bản Hiệu Đính)

- **Thư mục dự án:** `D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/`
- **Gói tích hợp ngoại tuyến tự chứa:** [absmc_hw_integration/](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/)
- **Phân tách rạch ròi nguồn gốc tham số & đại lượng đo:**
  - **Hằng số thời gian servo ĐO (không tải) vs MÔ HÌNH HÓA (có tải):** Người dùng xác nhận $T_v = 0.296\text{ s}$ ($k_{v0} = 3.38\text{ s}^{-1}$) và $T_w = 0.642\text{ s}$ ($k_{w0} = 1.56\text{ s}^{-1}$) được đo ở trạng thái **không tải (unloaded)** — ghi nhận xuất xứ thuộc về nhóm nghiên cứu (*team-attributed*; dữ liệu step-test thô không còn lưu trên đĩa). Mọi hằng số thời gian hiệu dụng dưới tải như $T_{v,\text{eff}} = 0.582\text{ s}$ và $T_{w,\text{eff}} = 1.203\text{ s}$ ở `E1.5` là **giá trị suy ra từ mô hình động lực học (`step_plant_rk4.m`)**, chưa được đo trực tiếp bằng step-test có tải.
  - **Sai số vận tốc VẬT LÝ vs ƯỚC LƯỢNG:** Định lý 1, đệ quy ZOH và smoke-test ngoại tuyến xét **sai số vận tốc vật lý** $\tilde\nu_{\text{phys}} = \nu_c - \nu_{\text{true}}$. Ngược lại, số liệu thực nghiệm trong `load/set01` và `bsmc_load_set01` (52 cột, thiếu `rpm_l_x10, rpm_r_x10, gyro_z_x1000`) là **sai số vận tốc ước lượng** $\tilde\nu_{\text{est}} = \text{cmd} - \text{odom}_{\text{EKF}}$, phản ánh đồng thời sai số bám cơ khí, trễ 2 tầng lọc EMA (`0.30` trên STM32 + `0.60` trên `state_bridge.py`) và lọc EKF 5 trạng thái (`20 Hz`, `use_imu_w = false`).
- **Ràng buộc an toàn:** Bảo toàn nguyên vẹn toàn bộ cấu hình/kết quả MATLAB đã công bố; **không nạp firmware, không chạy chuyển động thật, không sửa tệp gốc**.

---

## 1. Đối Chiếu 3 Tầng: Luật `R0`–`R14`, Hệ Số MATLAB Theo Quỹ Đạo, Hồ Sơ Commissioning & Cầu Nối ROS2/STM32

| Thành phần | Định lý 1 Mục 5 ([ABSMC_Q2_Lyapunov.md](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md)) | **Hồ sơ Commissioning bảo thủ (`Circle_Commissioning`)** | MATLAB `Circle` ([config_sim.m](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2/config_sim.m)) | MATLAB `Square` / `Eight` (`config_sim.m`) | Legacy ROS2 [bsmc_circle.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/bsmc_circle.py) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Biến trượt góc | $\eta_\theta = \sin e_\theta + \mu k_2 e_y \cos e_\theta$ | $\eta_\theta$ | $\eta_\theta$ | $\eta_\theta$ | $\sigma_2 = e_\theta + c e_y$ |
| $(k_1, k_2, k_3)$ | `(0.3500, 12.8544, 4.6899)` | `(0.3500, 12.8544, 4.6899)` | `(0.3500, 12.8544, 4.6899)` | `Sq: (0.708, 33.917, 16.433)`<br>`Ei: (0.457, 20.238, 21.478)` | Mặc định `(1.163, 4.499, 3.300)` |
| $\mu$ | `0.057347` | `0.057347` | `0.057347` | `0.025` / `0.030` | Không có (`c = 1.0`) |
| $(\phi_1, \phi_2)$ | `(0.02, 0.02)` | **`(0.02, 0.02)`** | `(0.05, 0.08)` | `(0.05, 0.10)` / `(0.06, 0.10)` | `(1.0, 1.5)` |
| $(\gamma_1, \gamma_2), (\rho_1, \rho_2)$ | `(2.0, 2.0)`, `(0.05, 0.05)` | **`(2.0, 2.0)`, `(0.05, 0.05)`** | `(1.5, 1.5)`, `(0.05, 0.05)` | `(1.5, 1.5)`, `(0.05, 0.05)` | Không thích nghi |
| $(K_{1,\text{init}}, K_{2,\text{init}})$ | `(0.005, 0.010)` | **`(0.01164, 0.01841)`** | `(0.01164, 0.01841)` | `(0.00850, 0.05184)` / `(0.00500, 0.13701)` | `Ks1, Ks2` hằng số |
| Trần chiếu $(\bar K_{s1}, \bar K_{s2})$ | `(0.02, 0.10)` | **`(0.025, 0.10)`** | `(0.05, 0.12)` | `(0.05, 0.15)` / `(0.05, 0.20)` | Không có |
| Giới hạn lệnh | `[0, 0.18]`, `[-0.85, 0.85]` | `[0, 0.18]`, `[-0.85, 0.85]` | `[0, 0.18]`, `[-0.85, 0.85]` | `[0, 0.18]`, `[-0.85, 0.85]` | `[0, 0.18]`, `[-0.85, 0.85]` |

- **Bảo toàn luật đã kiểm thử:** [absmc_controller.py](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/absmc_controller.py) giữ nguyên 100% các bộ gain công bố `MATLAB_GAINS_BY_PATH` và bổ sung hồ sơ độc lập `CIRCLE_COMMISSIONING_GAINS` (`get_commissioning_gains("circle_commissioning")`), loại bỏ các heuristic không nằm trong chứng minh của `bsmc_circle.py` (`yaw_bias_gain`, `radius_position_gain`, `radius_feedback_gain`).

---

## 2. Dẫn Xuất Đệ Quy Sai Số Servo Lấy Mẫu / ZOH Có Điều Kiện Dưới Ghép Tải

### 2.1 Mô hình ghép tải 2-DOF & điều kiện tách kênh
Từ [step_plant_rk4.m](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2/plant/step_plant_rk4.m) với $m = m_0 + \Delta m$, $(a, b) = \frac{\Delta m}{m}(d_x, d_y)$, $J_O = J_0 + J_p + \Delta m(d_x^2 + d_y^2)$ và servo hiệu chuẩn không tải ($m_0 = 1.55\text{ kg}$, $J_0 = 0.0099846\text{ kg}\cdot\text{m}^2$, $k_{v0} = 3.38\text{ s}^{-1}$, $k_{w0} = 1.56\text{ s}^{-1}$, $g_v = 0.98$, $g_w = 0.96$):
$$M\dot\nu + C(\nu)\nu = \begin{bmatrix} m_0 k_{v0}(g_v v_c - v) - F_r(v) \\ J_0 k_{w0}(g_w \omega_c - \omega) \end{bmatrix} + M\begin{bmatrix} d_{a,v}(t) \\ d_{a,\omega}(t) \end{bmatrix}, \quad M = \begin{bmatrix} m & -mb \\ -mb & J_O \end{bmatrix}, \quad C(\nu)\nu = \begin{bmatrix} -ma\omega^2 \\ mav\omega \end{bmatrix}. \tag{S1}$$
Khi lệch tâm thuần dọc trục ($d_y = 0 \implies b = 0$, đúng cho cả 7 cấu hình `N..E1.5`), $M = \operatorname{diag}(m, J_O)$ tách hai kênh với **băng thông hiệu dụng mô hình hóa**:
$$k_{v,\text{eff}} := \frac{m_0}{m}k_{v0}, \quad d_{v,\text{eff}} := a\omega^2 - \frac{F_r(v)}{m} + d_{a,v}(t); \qquad k_{w,\text{eff}} := \frac{J_0}{J_O}k_{w0}, \quad d_{w,\text{eff}} := -\frac{ma}{J_O}v\omega + d_{a,\omega}(t). \tag{S2}$$
*(Nếu $b \neq 0$, $M^{-1}$ ghép chéo $v$ và $\omega$ trong ma trận suy giảm $A_e = -M^{-1}\operatorname{diag}(m_0 k_{v0}, J_0 k_{w0})$, nên các công thức vô hướng (S3)–(S5) chỉ hợp lệ khi $b = 0$; khi $b \neq 0$ cần thay bằng chuẩn ma trận $\|e^{A_e h_a}\|_2$ trên hệ 2×2).*

### 2.2 Đệ quy ZOH chính xác trên chu kỳ STM32 TIM10 $h_a = 0.050\text{ s}$ (`20 Hz`)
Với $\alpha_v := e^{-k_{v,\text{eff}} h_a}$, $\alpha_w := e^{-k_{w,\text{eff}} h_a}$, bước nhảy lệnh $\Delta v_{c,j+1} = v_{c,j+1} - v_{c,j}$, $\Delta\omega_{c,j+1} = \omega_{c,j+1} - \omega_{c,j}$ và sai số vật lý ngay sau chốt lệnh $\tilde v_j := v_{c,j} - v(t_j)$, $\tilde\omega_j := \omega_{c,j} - \omega(t_j)$:
$$\tilde v_{j+1} = \alpha_v \tilde v_j + (1 - \alpha_v)(1 - g_v)v_{c,j} + \Delta v_{c,j+1} - \int_{t_j}^{t_{j+1}} e^{-k_{v,\text{eff}}(t_{j+1}-\tau)} d_{v,\text{eff}}(\tau)\,d\tau, \tag{S3a}$$
$$\tilde\omega_{j+1} = \alpha_w \tilde\omega_j + (1 - \alpha_w)(1 - g_w)\omega_{c,j} + \Delta\omega_{c,j+1} - \int_{t_j}^{t_{j+1}} e^{-k_{w,\text{eff}}(t_{j+1}-\tau)} d_{w,\text{eff}}(\tau)\,d\tau. \tag{S3b}$$
Dưới giả thiết bị chặn có điều kiện $|\Delta v_{c,j+1}| \le J_v := L_v h_a$, $|\Delta\omega_{c,j+1}| \le J_w := L_w h_a$, $|d_{v,\text{eff}}| \le \bar d_v$, $|d_{w,\text{eff}}| \le \bar d_w$ trên tập làm việc compact:
$$|\tilde v_j| \le \alpha_v^j |\tilde v_0| + (1 - \alpha_v^j)\, D_{v,\text{ZOH}}^\infty, \qquad D_{v,\text{ZOH}}^\infty := (1 - g_v)v_{\max,\text{op}} + \frac{\bar d_v}{k_{v,\text{eff}}} + \frac{J_v}{1 - \alpha_v}, \tag{S4a}$$
$$|\tilde\omega_j| \le \alpha_w^j |\tilde\omega_0| + (1 - \alpha_w^j)\, D_{w,\text{ZOH}}^\infty, \qquad D_{w,\text{ZOH}}^\infty := (1 - g_w)\omega_{\max,\text{op}} + \frac{\bar d_w}{k_{w,\text{eff}}} + \frac{J_w}{1 - \alpha_w}, \tag{S4b}$$
và cận đỉnh liên mẫu $\sup_{t \in [t_j, t_{j+1})} |\tilde v(t)| \le \max(|\tilde v_0|, D_{v,\text{ZOH}}^\infty)$ (tương tự cho $\tilde\omega$).

| Tải | $T_{v,\text{eff}}$ / $T_{w,\text{eff}}$ *(Nguồn)* | $\alpha_v$ / $\alpha_w$ | $D_{v,\text{ZOH}}^\infty$ / $D_{w,\text{ZOH}}^\infty$ *(Circle steady)* | $D_{v,\text{ZOH}}^\infty$ / $D_{w,\text{ZOH}}^\infty$ *(Full cap `[0.18, 0.85]`)* |
| :--- | :---: | :---: | :---: | :---: |
| **`N`** | `0.296 s` / `0.641 s` *(đo không tải — team-attributed)* | `0.8445` / `0.9250` | `0.0127 m/s` / `0.0947 rad/s` | `0.0399 m/s` / `0.3909 rad/s` |
| **`C1.5`** | `0.582 s` / `0.962 s` *(mô hình hóa từ (S2))* | `0.9177` / `0.9494` | `0.0505 m/s` / `0.1386 rad/s` | `0.1006 m/s` / `0.5632 rad/s` |
| **`E1.5`** | `0.582 s` / `1.203 s` *(mô hình hóa từ (S2))* | `0.9177` / `0.9593` | `0.0507 m/s` / `0.2278 rad/s` | `0.1109 m/s` / `1.4292 rad/s` |

- **Khởi động từ vận tốc 0 ($v_d(0) = 0$, ramp $0\text{–}2\text{ s}$):** Vi phạm `(A1)` ($v_d \ge v_{\min} > 0$), triệt tiêu số hạng tiêu tán $e_y, e_\theta$ và tạo xung khởi đầu lớn; Định lý 1 chỉ áp dụng hậu khởi động khi $v_d \ge v_{\min} > 0$ và trạng thái đã vào $\Omega_W$.
- **EKF vs phản hồi lý tưởng:** EKF 5 trạng thái (`20 Hz`, `use_imu_w=false`, camera $\sigma_{xy}=0.06\text{ m}, \sigma_\theta=3^\circ$ + 2 tầng EMA `0.30/0.60`) đưa nhiễu ước lượng vào $(e_x, e_y, e_\theta, \eta_\theta)$, đẩy $\hat K_{si}$ cao hơn trạng thái không nhiễu.

---

## 3. Đối Soát Căn Chỉnh Dấu Thời Gian CSV Cũ & Cửa Sổ Xác Lập (`N` và `E1.5`)

Tái lập từ [reconcile_csv_and_certificates.py](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/reconcile_csv_and_certificates.py) → [reconciliation_and_certificates.json](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/reconciliation_and_certificates.json) *(lưu ý: mọi sai số dưới đây là **sai số ước lượng** `|cmd - odom_EKF|`)*:

| Tập CSV / Bộ điều khiển | `cmd - odom` trung vị (`ms`) | `steady >= t_m0+5s` **Row-aligned** `\|\tilde w_{\text{est}}\|` MAE / P95 / MAX | `steady >= t_m0+5s` **Stamp-interp** `\|\tilde w_{\text{est}}\|` MAE / P95 / MAX | `steady >= t_m0+10s` **Stamp-interp** `\|\tilde w_{\text{est}}\|` MAE / P95 / MAX | `lag_w` tối ưu (`ms`) & MAE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `load/set01/nominal/BSMC` | `+18.7` | `0.0123 / 0.0326 / 0.0542` | `0.0123 / 0.0322 / 0.0532` | `0.0122 / 0.0320 / 0.0532` | `+600 ms` (`0.0099`) |
| `load/set01/nominal/Backstepping` | `+26.7` | `0.0106 / 0.0259 / 0.0457` | `0.0105 / 0.0258 / 0.0452` | `0.0103 / 0.0251 / 0.0440` | `+600 ms` (`0.0088`) |
| `load/set01/nominal/SMC` | `+26.5` | `0.0052 / 0.0126 / 0.0283` | `0.0052 / 0.0125 / 0.0278` | `0.0052 / 0.0126 / 0.0278` | `+600 ms` (`0.0051`) |
| `load/set01/m1p5_offset_5cm/BSMC` | `+21.9` | `0.0242 / 0.0666 / 0.2012` | `0.0241 / 0.0664 / 0.1966` | `0.0240 / 0.0676 / 0.1966` | `+600 ms` (`0.0197`) |
| `load/set01/m1p5_offset_5cm/Backstepping` | `+22.3` | `0.0261 / 0.0690 / 0.3765` | `0.0260 / 0.0682 / 0.3739` | **`0.0204 / 0.0597 / 0.1799`** | `+600 ms` (`0.0202`) |
| `load/set01/m1p5_offset_5cm/SMC` | `+23.8` | `0.0077 / 0.0187 / 0.1119` | `0.0077 / 0.0186 / 0.1116` | `0.0077 / 0.0188 / 0.1116` | `+600 ms` (`0.0075`) |
| `bsmc_load_set01/m1p5_offset_5cm/BSMC` | `+16.1` | `0.0173 / 0.0417 / 0.1925` | `0.0171 / 0.0416 / 0.1908` | `0.0169 / 0.0403 / 0.1908` | `+600 ms` (`0.0134`) |

- **Kết luận đối soát:** Nội suy `odom` về đúng `cmd_stamp` làm đổi MAE/P95 `< 0.0008 rad/s`, chứng minh độ lệch ghi log `16–27 ms` **không phải** nguyên nhân gây sai số lớn. Đổi cửa sổ `+5s -> +10s` cắt được đuôi khởi động tại `t = 9.05 s` của `E1.5 Backstepping` (`0.3739 -> 0.1799 rad/s`), nhưng không làm đổi đỉnh `0.1966 rad/s` (`t = 149.44 s`) của `E1.5 BSMC`.

---

## 4. Bao Khoảng Xác Minh Trên Miền Mức Ghép $\Omega_W(h)$, Nhân Chứng Khả Thi (`W <= h`), Hồ Sơ Commissioning & So Sánh Smoke

### 4.1 Bao khoảng xác minh (Verified Interval Enclosure — không có sai số giữa lưới) & Kịch bản nhiễu có điều kiện

Để loại trừ hoàn toàn sai số giữa các điểm lưới `linspace`, [coupled_sublevel_and_commissioning.py](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/coupled_sublevel_and_commissioning.py) (→ [coupled_certificates_and_smoke.json](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/coupled_certificates_and_smoke.json)) phủ kín miền $[-\bar\theta, +\bar\theta] \times [0, \bar K_{si}]$ bằng lưới **ô khoảng đóng liên tiếp** (`400 × 200` ô). Trên mỗi ô $[\theta_{\text{lo}}, \theta_{\text{hi}}] \times [K_{\text{lo}}, K_{\text{hi}}]$, sử dụng tính đơn điệu chính xác của $\cos e_\theta$, $\sin e_\theta$ và $W_{y\theta,\min}(e_\theta) = \frac{1-\cos e_\theta}{k_2} - \frac{1}{2}\mu^2\sin^2 e_\theta$ (đơn điệu tăng theo $|e_\theta|$ trên $[0, \pi/2]$ với mọi $\mu \le \frac{1}{2\sqrt{k_2}}$) để tính **bao khoảng toán học chắc chắn** `[vc_lo_enc, vc_hi_enc]` và `wc_hi_enc` bao trùm **mọi điểm kể cả điểm nằm giữa lưới** trên $\Omega_W(h)$.

> **Lưu ý thống kê bắt buộc (Không dùng P95 hay đỉnh mẫu EKF làm chặn chắc chắn mọi thời điểm):** Các cặp $(D_v, D_\omega)$ dưới đây lấy từ `load/set01` (`n = 1` lượt chạy/cấu hình, sai số ước lượng EKF `|cmd - odom_EKF|`) là các **kịch bản nhiễu có điều kiện (conditional disturbance scenarios)** để kiểm tra độ dự trữ của hồ sơ commissioning — **tuyệt đối không phải** chặn chắc chắn mọi thời điểm (*all-time physical bound*). Dưới đây trình bày rõ **độ phủ thực nghiệm (empirical coverage)** cùng **đỉnh xác lập & đỉnh toàn phần** quan sát được.

| Hồ sơ & Kịch bản nhiễu có điều kiện `(D_v, D_w)` | Độ phủ EKF steady *(đỉnh steady / moving)* | Kết quả bao khoảng | Mức $h$ xác minh ($h/(\Delta/\alpha)$) | **Bao khoảng xác minh** `v_c` (`(0, 0.18)`) | **Bao khoảng xác minh** `\|\omega_c\|` (`< 0.85`) | Nhân chứng khả thi `W <= h` (khi FAIL) / Ghi chú |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`MATLAB_Circle` (công bố)** `(0.01, 0.02)` | *Minh họa* | **FAIL** | `h = 0.00433208` (`D/a = 0.004247`) | `[+0.0275, +0.1885]` | **`0.4179`** *(PASS)* | **Nhân chứng `W < h`:** `(ex=0.08716, ey=0, eth=0, Kh1=0.05, Kh2=0.02)` cho `W = 0.00433177 < h = 0.00433208` nhưng **`vc = 0.188506 > 0.18`** *(JSON gốc: `ex = 0.0871636`, `vc = 0.188507`)* |
| **`MATLAB_Square` (công bố)** `(0.01, 0.02)` | *Minh họa* | **FAIL** | `D/a = 0.00891 > h_max = 0.00369` | — | — | `(R9)` bất khả thi trên toàn miền |
| **`MATLAB_Eight` (công bố)** `(0.01, 0.02)` | *Minh họa* | **FAIL** | `D/a = 0.00621 > h_max = 0.00618` | — | — | `(R9)` bất khả thi trên toàn miền |
| **`Circle_Commissioning`** `(0.01, 0.02)` | *Minh họa* | **PASS** | **`h = 0.00885` (`5.44×`)** | `[+0.0366, +0.1794]` | **`0.4835`** | Bao khoảng đảm bảo (0 sai số giữa lưới) |
| **`Circle_Commissioning`** Kịch bản `N` P95-scale `(0.008, 0.033)` | `91.67%` joint (`v:95.85%, w:95.38%`)<br>*(đỉnh st: `0.0138/0.0542`, mv: `0.1442/0.1597`)* | **PASS** *(có điều kiện)* | **`h = 0.00883` (`5.86×`)** | `[+0.0367, +0.1793]` | **`0.4839`** | Chỉ hiệu lực khi sai số thực nằm trong `(0.008, 0.033)` |
| **`Circle_Commissioning`** Kịch bản `N` Peak-scale `(0.014, 0.054)` | `99.98%` joint (`v:100%, w:99.98%`)<br>*(đỉnh st: `0.0138/0.0542`, mv: `0.1442/0.1597`)* | **PASS** *(có điều kiện)* | **`h = 0.00896` (`3.31×`)** | `[+0.0362, +0.1798]` | **`0.4865`** | Không bao phủ pha khởi động (`mv peak 0.1442/0.1597`) |
| **`Circle_Commissioning`** Kịch bản `E1.5` P95-scale `(0.011, 0.067)` | `91.08%` joint (`v:95.66%, w:95.05%`)<br>*(đỉnh st: `0.0307/0.2012`, mv: `0.0630/0.2012`)* | **PASS** *(có điều kiện)* | **`h = 0.00894` (`3.61×`)** | `[+0.0363, +0.1797]` | **`0.4865`** | `8.92%` mẫu EKF steady vượt kịch bản này (đỉnh `0.2012`) |
| **`Circle_Commissioning`** Kịch bản `E1.5` Peak-scale `(0.031, 0.201)` | `99.98%` joint (`v:100%, w:99.98%`)<br>*(đỉnh st/mv: `0.0307/0.2012`)* | **FAIL** | `h = 0.00913` (`D/a = 0.00895`) | `[+0.0357, +0.1803]` | `0.4848` | Vi phạm trực tiếp `(A2)` (`0.031 > 0.025`, `0.201 > 0.10`) và `(A3v)` |

- **Đánh đổi định lượng trung thực:** Bao khoảng xác minh trên $\Omega_W(h)$ (không sai số giữa lưới) khẳng định hồ sơ bảo thủ `Circle_Commissioning` (`K1_bar = 0.025, K2_bar = 0.10, phi = 0.02, gamma = 2.0, h = 0.0085`) thỏa mãn toàn bộ Định lý 1 dưới các kịch bản có điều kiện lên tới `(0.014, 0.054)` (phủ `99.98%` mẫu EKF steady ở `N`) và `(0.011, 0.067)` (phủ `91.08%` mẫu EKF steady ở `E1.5`). Để phủ luôn đỉnh hiếm gặp `E1.5` `(0.031, 0.201)` buộc phải nâng $\bar K_{s1} \ge 0.031$ và $\bar K_{s2} \ge 0.201$, làm mất biên dự trữ không bão hòa $0.18 - 0.108 - \bar K_{s1}$ của Định lý 1.

### 4.2 So sánh Smoke Tracking Ngoại Tuyến (`200 Hz RK4 / 25 Hz Ctrl / 20 Hz ZOH`, sai số vật lý)

| Tải | Hồ sơ điều khiển | `Ep` RMSE (`cm`) | `Ep` MAX (`cm`) | `e_theta` RMSE (`deg`) | Bão hòa steady | `max \|\tilde v_{\text{phys}}\|` (`m/s`) | `max \|\tilde w_{\text{phys}}\|` (`rad/s`) | `(Kh1, Kh2)` cuối |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`N`** | `MATLAB_Circle_Published` | `0.440` | `1.055` | `0.75` | `0.00%` | `0.0046` | `0.0291` | `(0.0027, 0.0440)` |
| **`N`** | **`Circle_Commissioning`** | **`0.516`** | `1.434` | **`0.42`** | **`0.00%`** | `0.0046` | `0.0273` | `(0.0042, 0.0401)` |
| **`E1.5`** | `MATLAB_Circle_Published` | `2.151` | `2.645` | `1.63` | `0.00%` | `0.0371` | `0.1049` | `(0.0500, 0.1200)` |
| **`E1.5`** | **`Circle_Commissioning`** | **`2.121`** | `3.839` | **`1.21`** | **`0.00%`** | `0.0380` | `0.1030` | `(0.0250, 0.0995)` |

---

## 5. Kiểm Toán Mã Nguồn STM32 `main.c` & `robot_serial_bridge.py`, Giảm Thiểu Ngoại Tuyến & Kết Quả Kiểm Thử

### 5.1 Xác minh lỗi tích phân âm (`integral wind-down`) & watchdog trực tiếp trên mã nguồn gốc
1. **Xác nhận lỗi trong [main.c](file:///D:/AA1-phanmeM/orca/test1/info/main.c) (`8de6ddb94c5c`):**
   - **Tích phân âm không chặn về 0 (D684–686, D703–705):** `pidL.integral` và `pidR.integral` bị kẹp đối xứng trong `[-999/Ki, +999/Ki]` (`[-41.45, +41.45]`) dù `setpoint >= 0`, `rpm >= 0` và `output >= 0` (D692, D711). Khi bánh đang trôi và nhận `CMD,0.0000,0.0000`, `err = 0 - rpm < 0` làm tích phân âm sâu.
   - **Không reset tích phân khi đảo chiều (D756–760):** Chuyển `dirL`/`dirR` giữa `+1` và `-1` không xóa `pid.integral`.
   - **Chỉ lệnh `"STOP"` mới reset tích phân (D767–775):** Nhưng [robot_serial_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/robot_serial_bridge.py) **không bao giờ gửi `"STOP"`** — cả `watchdog_callback` (D188) lẫn `finally` (D208) đều chỉ gửi `"CMD,0.0000,0.0000\r\n"`.
2. **Xác nhận cơ chế định thời cầu nối ([robot_serial_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/robot_serial_bridge.py)):**
   - `cmd_callback` (D150–165) ghi thẳng UART ngay khi nhận `/cmd_vel` (`25 Hz`), còn timer `0.05 s` (`20 Hz`, D68) chỉ là watchdog kiểm tra `cmd_timeout = 0.25 s`. Việc chốt ZOH `20 Hz` thực sự diễn ra ở ngắt `TIM10` (`TS = 0.05 s`) trên STM32.
3. **Các biện pháp giảm thiểu phạm vi ngoại tuyến đã triển khai & kiểm thử trong [ros2_legacy_adapter.py](file:///D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/absmc_hw_integration/ros2_legacy_adapter.py):**
   - `format_stm32_stop()` (`"STOP\r\n"`) + `WatchdogBridgeSimulator(use_stop_frame_on_zero=True)`: gửi `"STOP\r\n"` khi lệnh `(0, 0)` hoặc watchdog vượt `0.25 s` để xả `pid.integral` trên STM32.
   - Tùy chọn `prevent_wheel_reversal=True` *(mặc định `False` để bảo toàn luật MATLAB)*: giới hạn $|\omega_{\text{pub}}| \le \frac{2}{L}v_{\text{pub}}$ đảm bảo $v_L, v_R \ge 0$, tránh đảo chiều không reset tích phân.
   - Đóng băng đồng thời cả `(Kh1, Kh2)` lẫn đồng hồ quỹ đạo `t_track` khi `set_enabled(False)` (giống `pause`), ngăn nhảy điểm tham chiếu khi bật lại.

### 5.2 Kết quả Kiểm thử Phần mềm Ngoại tuyến (`Software Checks` — **12/12 PASS**) vs Nghiệm thu Trên Robot Thật (`On-Robot` — **CHƯA CHẠY**)

- **Kiểm tra Phần mềm Ngoại tuyến (ĐÃ CHẠY):** `python -m unittest discover -s "D:\AA1-phanmeM\orca\test1\00_PROJECT\02_Q2_Development\absmc_hw_integration" -v` → **`Ran 12 tests in 2.175s — OK`**:
  - `test_01..05`: Khớp tuyệt đối `< 1e-12` với 38 ca đơn bước + 50 bước rollout `25 Hz` sinh trực tiếp từ MATLAB R2023a (`compute_control.m`, `config_sim.m`).
  - `test_06..08`: `enable/disable`, `pause`, EKF stale `> 0.15 s`, `reset`, và đóng khung `CMD,{v:.4f},{w:.4f}\r\n` + đảo dấu `angular_scale = -1.0`.
  - `test_09`: Xác minh bao khoảng xác minh (không sai số giữa lưới) cho hồ sơ `Circle_Commissioning` dưới các kịch bản có điều kiện `(0.01, 0.02)`, `(0.014, 0.054)`, `(0.011, 0.067)`, đồng thời xác minh trực tiếp nhân chứng khả thi `W <= h` nhưng `vc > 0.18` trên `MATLAB_Circle`.
  - `test_10`: Smoke tracking ngoại tuyến `N` và `E1.5` (`0.00%` bão hòa, `Ep_rmse < 3.0 cm`).
  - `test_11..12`: Xác minh `STOP\r\n` watchdog `> 0.25 s`, chặn đảo chiều bánh xe `v_L, v_R >= 0`, và đóng băng đồng hồ quỹ đạo khi tắt/bật lại `enabled`.
- **Nghiệm thu Trên Robot Thật còn lại (CHƯA CHẠY — không flash/không chuyển động trong phạm vi tác vụ này):**
  1. Bench test nâng bánh: kiểm tra `angular_scale = -1.0`, gửi `"STOP\r\n"` khi pause/timeout, xác minh ngắt an toàn khi EKF stale `> 0.15 s`.
  2. Đo lại step-test thân xe có lưu CSV gốc (`N` và `E1.5`) **kèm `rpm_l_x10, rpm_r_x10, gyro_z_x1000`** để kiểm chứng trực tiếp $T_{v,\text{eff}}, T_{w,\text{eff}}$ vật lý và tách trễ EMA 2 tầng.
  3. Chạy thử có dây với hồ sơ `Circle_Commissioning` (`K1_bar = 0.025, K2_bar = 0.10`) trên `N` rồi `E1.5` (`n >= 5` lần lặp) trước khi xem xét mở trần hoặc vá firmware `main.c` (`pid.integral >= 0`, reset khi đảo chiều).
