# Phân Tích Paper: Leader-Follower Formation Tracking for Differential-Drive Wheeled Mobile Robots with Uncertainties and Disturbances based on Immune Fuzzy Quasi-Sliding Mode Control

---

## 0. Thông tin chung
- **Tên bài báo:** Leader-Follower Formation Tracking for Differential-Drive Wheeled Mobile Robots with Uncertainties and Disturbances based on Immune Fuzzy Quasi-Sliding Mode Control
- **Tác giả:** Willy John Nakamura Goto, Nardênio Martins
- **Năm xuất bản:** 2023 (Posted Date: July 19th, 2023)
- **Nơi đăng:** *Research Square* (Preprint), DOI: 10.21203/rs.3.rs-3092729/v1
- **Mức độ liên quan:** **Cao**.
- **Lý do:** Khảo sát đầy đủ cấu trúc điều khiển hai vòng (vòng động lực học mô-men bánh xe PD + vòng động học bám đội hình trượt SMC/IFQSMC) cho AGV vi sai (DWMR), có khảo sát rõ ràng tác động của biến thiên khối lượng, moment quán tính và ma sát.

---

## 1. Bài toán và Giả thiết
- **Mô hình robot:** Robot bánh vi sai (Differential-Drive Wheeled Mobile Robot - DWMR) dạng đóng (closed platform) dựa trên thông số thực tế của PowerBot DWMR.
  - *Mô hình động học & động lực học không gian trạng thái* (Trang 3, Eq. 1–2) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
    $$\begin{bmatrix} \dot{q} \\ \dot{v} \end{bmatrix} = \begin{bmatrix} J(q)v \\ -M^{-1}(q)(Hv + \tau_b) \end{bmatrix} + \begin{bmatrix} 0 \\ M^{-1}(q)E(q) \end{bmatrix}\tau \tag{1}$$
    với $q = [x, y, \theta]^T$ là vector tư thế, $v = [v_l, \omega_a]^T$ là vận tốc dài và vận tốc góc; $\tau = [\tau_r, \tau_l]^T$ là mô-men hai bánh xe.
    Các ma trận thành phần:
    $$J(q) = \begin{bmatrix} \cos\theta & -d\sin\theta \\ \sin\theta & d\cos\theta \\ 0 & 1 \end{bmatrix}, \quad M = \begin{bmatrix} m & 0 \\ 0 & -md^2 + I \end{bmatrix}, \quad H(q, \dot{q}) = \begin{bmatrix} 0 & -dm\dot{\theta} \\ dm\dot{\theta} & 0 \end{bmatrix}, \quad E = \begin{bmatrix} \frac{r}{2} & \frac{r}{2} \\ \frac{r}{2b} & -\frac{r}{2b} \end{bmatrix} \tag{2}$$
    trong đó: $m$ là khối lượng; $I$ là moment quán tính; $d$ là khoảng cách từ trọng tâm đến giao điểm trục đối xứng và trục bánh xe; $b$ là khoảng cách từ tâm bánh xe đến trục đối xứng; $r$ là bán kính bánh xe.
  - *Mô hình nhiễu động lực học và biến thiên tải trọng* (Trang 3, Eq. 3) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
    $$\tau_b = \Delta M(q)\dot{v} + \Delta H(q, \dot{q})v + \tau_d \tag{3}$$
    đại diện cho sai số nhận dạng tham số vật lý ($\Delta M, \Delta H$), động lực học chưa mô hình hóa và nhiễu ngoài $\tau_d$.
  - *Tầng chấp hành mô-men động cơ vòng trong (PD Dynamic Controller)* (Trang 5, Eq. 5):
    $$\tau = E(q)^{-1} u \tag{5}$$
    trong miền thời gian được biểu diễn dưới dạng $\tau = E(q)^{-1}(k_d \dot{v}_e + k_p v_e)$ với $v_e = v_c - v$ là sai số bám vận tốc.
  - *Động lực học sai số động học vòng ngoài có nhiễu dư* (Trang 6, Eq. 14):
    $$\dot{q}_e = A_0(q_e, t) + B_0(q_e, t)v_c(t) + d_b(q, t) \tag{14}$$
    với $\tilde{d}_0 = [\tilde{d}_{0v}, \tilde{d}_{0\omega}]^T$ là sai số bám vận tốc dư thừa từ tầng động lực học dội ngược lên tầng động học, được giả định bị chặn bởi $\|\tilde{d}_0\| \le \tilde{d}_{0M}$.
- **Nhiễu tác động ở đâu:**
  1. Ở tầng động lực học: Biến thiên tải trọng $\Delta M$ và ma sát $\Delta H, \tau_d$ tác động vào kênh gia tốc/mô-men $\dot{v}$.
  2. Ở tầng động học: Sai số bám vận tốc do đáp ứng trễ của động cơ chuyển thành nhiễu $\tilde{d}_0$ đi vào phương trình đạo hàm sai số tư thế $\dot{q}_e$.
- **Các giả thiết "mạnh" (Strong Assumptions):**
  1. *Không trượt (Pure rolling and no-slipping):* Ràng buộc không trượt $\dot{x}\sin\theta - \dot{y}\cos\theta = 0$ được thỏa mãn tuyệt đối (Trang 3).
  2. *Thông tin Leader đầy đủ:* Follower đo được trực tiếp khoảng cách $L_{ij}$, góc phương vị $\Psi_{ij}$, và nhận được góc hướng $\theta_i$ cùng vận tốc $v_{li}, \omega_{ai}$ của Leader (Trang 10–11, Eq. 33–41).
  3. *Không xét trễ truyền thông và mất gói:* Toàn bộ tín hiệu chia sẻ giữa các xe coi như tức thời (Trang 10–12).
  4. *Nhiễu kinematic bị chặn:* $\|\tilde{d}_0\| \le \tilde{d}_{0M}$ với $\tilde{d}_{0M}$ là hằng số dương (Trang 6).

---

## 2. Mô hình sai số
- **Hệ quy chiếu (Frame):** Hệ tọa độ gắn trên thân robot (Robot body-fixed frame) chuyển đổi từ hệ quán tính toàn cục qua ma trận quay Euler 2D (Trang 5, Eq. 10).
- **Điểm bám của Follower:**
  Khoảng cách $L_{ij}$ được đo từ tâm trục bánh xe của Leader ($x_{iaxis}, y_{iaxis}$) tới điểm chính giữa đầu xe của Follower ($x_{jfront}, y_{jfront}$) (Trang 10, Eq. 33–34) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$L_{ijx} = x_i - d_i \cos\theta_i - x_j, \quad L_{ijy} = y_i - d_i \sin\theta_i - y_j \tag{34}$$
  $$L_{ij} = \sqrt{L_{ijx}^2 + L_{ijy}^2}, \quad \Psi_{ij} = \arctan\left(\frac{L_{ijy}}{L_{ijx}}\right) - \theta_i + \pi \tag{33}$$
- **Định nghĩa sai số tư thế bám đội hình** (Trang 10, Eq. 38–39):
  $$q_{ej} = \begin{bmatrix} x_{ej} \\ y_{ej} \\ \theta_{ej} \end{bmatrix} = \begin{bmatrix} \cos\theta_j & \sin\theta_j & 0 \\ -\sin\theta_j & \cos\theta_j & 0 \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x_{jr} - x_j \\ y_{jr} - y_j \\ \theta_{jr} - \theta_j \end{bmatrix} \tag{38}$$
  $$q_{ej} = \begin{bmatrix} L_{ijd}\cos(\Psi_{ijd} + \theta_{ij}) - L_{ij}\cos(\Psi_{ij} + \theta_{ij}) \\ L_{ijd}\sin(\Psi_{ijd} + \theta_{ij}) - L_{ij}\sin(\Psi_{ij} + \theta_{ij}) \\ \theta_{jr} - \theta_j \end{bmatrix} \tag{39}$$
  với $\theta_{ij} = \theta_i - \theta_j$.
- **Xử lý ràng buộc quay vòng (Auxiliary Reference Velocity):**
  Vì xe có ràng buộc phi holonomic và khoảng cách tâm khối $d_j \ne 0$, góc hướng của follower không thể luôn bằng góc hướng của leader khi vào cua ($\theta_{jr} \ne \theta_i$). Tác giả thiết lập vận tốc góc phụ trợ từ động học nghịch đảo (Trang 10, Eq. 41) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\omega_{ajr}^* = \frac{1}{d_j} \left( v_{li}\sin\theta_{ej}^* + L_{ijd}\omega_{ai}\cos(\Psi_{ijd} + \theta_{ej}^*) \right) \tag{41}$$
  với $\theta_{ej}^* = \theta_{jr}^* - \theta_j$.

---

## 3. Luật điều khiển
- **Mặt trượt sửa đổi khử kỳ dị (Nonsingular Sliding Surface)** (Trang 6, Eq. 15 & Eq. 17; Trang 11, Eq. 43–44) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  Do ma trận $B_{0\sigma}$ thông thường bị kỳ dị khi chuyển động thẳng, tác giả dùng mặt trượt chuyển vị $\sigma_j^* = B_{0\sigma}^T \sigma_j$:
  $$\sigma_j = \begin{bmatrix} \sigma_{vj} \\ \sigma_{\omega j} \end{bmatrix} = \begin{bmatrix} \Lambda_1 x_{ej} \\ \Lambda_2 y_{ej} + \Lambda_3 \theta_{ej}^* \end{bmatrix} \tag{43}$$
  $$\sigma_j^* = \begin{bmatrix} \sigma_{vj}^* \\ \sigma_{\omega j}^* \end{bmatrix} = \begin{bmatrix} -\Lambda_1^2 x_{ej} \\ \Lambda_1^2 y_{ej} x_{ej} - [\Lambda_2(d_j + x_{ej}) + \Lambda_3](\Lambda_2 y_{ej} + \Lambda_3 \theta_{ej}^*) \end{bmatrix} \tag{44}$$
  với $\Lambda_1, \Lambda_2, \Lambda_3 > 0$ là các hằng số thiết kế.
- **Luật điều khiển động học Immune Fuzzy Quasi-SMC (IFQSMC)** (Trang 8, Eq. 27 & Trang 11) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$v_{cj} = -B_{0\sigma}^{-1} A_{0\sigma} - G_{\text{AIS}} \operatorname{sat}(\sigma_j^*) - P \sigma_j^* \tag{27}$$
  trong đó:
  - Thành phần điều khiển tương đương (Equivalent Control):
    $$A_{0\sigma} = \begin{bmatrix} \Lambda_1 [v_{li}\cos\theta_{ij} - \omega_{ai}L_{ijd}\sin(\Psi_{ijd} + \theta_{ij})] \\ \Lambda_2 [v_{li}\sin\theta_{ij} - \omega_{ai}L_{ijd}\cos(\Psi_{ijd} + \theta_{ij})] + \Lambda_3 \omega_{ajr}^* \end{bmatrix} \tag{Trang 11}$$
    $$B_{0\sigma}^{-1} = \begin{bmatrix} -\frac{1}{\Lambda_1} & -\frac{y_{ej}}{\Lambda_2(d_j + x_{ej}) + \Lambda_3} \\ 0 & -\frac{1}{\Lambda_2(d_j + x_{ej}) + \Lambda_3} \end{bmatrix} \tag{21}$$
  - Thành phần Reaching Mode: $P = \operatorname{diag}(p_v, p_\omega) > 0$.
  - Thành phần bão hòa dải biên mờ (Fuzzy Boundary Layer Saturation):
    $$\operatorname{sat}(\sigma_n^*) = \begin{cases} \operatorname{sgn}(\sigma_n^*) & \text{nếu } |\sigma_n^*| > \beta_n \\ \frac{\sigma_n^*}{\beta_n} & \text{nếu } |\sigma_n^*| \le \beta_n \end{cases} \tag{28}$$
    với $\beta_n$ là độ dày dải biên thích nghi được nội suy trực tuyến từ hệ mờ Mamdani FIS (Trang 8–9).
  - Gain thích nghi miễn dịch (Artificial Immune System Gain):
    $$g_{n\text{AIS}} = k_{hn}[1 - \eta_n f_n(\sigma_n^*, \dot{\sigma}_n^*)] \tag{26}$$
    với $f_n(\cdot)$ là hàm phi tuyến được sinh từ hệ mờ mô phỏng cơ chế ức chế kháng thể tế bào T (Trang 7–8).
- **Gains cụ thể sử dụng trong mô phỏng** (Trang 12–13, Table 6, 7, 8):
  - Tham số robot: $d_{\text{leader}} = 0.1\text{ m}, d_{\text{follower}} = 0.4\text{ m}$.
  - Gains SMC: $\Lambda_1 = 1.2, \Lambda_2 = 0.6, \Lambda_3 = 1.1, p_v = 0.1, p_\omega = 0.1$.
  - Gains IFQSMC: $k_{hv} = 0.10, \eta_v = 2.50, k_{h\omega} = 0.10, \eta_\omega = 5.50$.
  - Gains PD động lực học: $k_{pv} = 40, k_{p\omega} = 40, k_{dv} = 20, k_{d\omega} = 20, N_v = 10, N_\omega = 10$.

---

## 4. Observer / Estimator
- **Loại Observer:** **KHÔNG CÓ OBSERVER**.
- Tác giả không dùng bất kỳ bộ quan sát nhiễu (DOB/NDO/ESO) nào. Toàn bộ nhiễu ma sát, biến thiên tải trọng $\Delta M$ và nhiễu ngoài $\tau_d$ được PD động lực học chịu một phần, phần dư $\tilde{d}_0$ được hệ thống mờ thích nghi miễn dịch (AIS + Fuzzy Saturation) hấp thu thông qua việc co giãn dải biên $\beta_n(t)$ và tự điều chỉnh gain $g_{n\text{AIS}}(t)$.
- **Quan hệ với EKF/lọc khác:** **KHÔNG NÊU TRONG PAPER**. Các trạng thái giả định đo chính xác.

---

## 5. Chứng minh ổn định
- **Hàm Lyapunov:** Tổng hợp 2 cấp cho toàn bộ đội hình gồm Leader và $h$ Followers (Trang 11, Eq. 45) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$V_{ij} = (V_i + V_{iPD}) + \sum_{j=1}^h (V_j + V_{jPD}) \tag{45}$$
  trong đó:
  - Tầng động lực học (Eq. 6): $V_{PD} = \frac{1}{2} v_e^T M(q) v_e + \frac{1}{2} v_e^T k_d v_e > 0$.
  - Tầng động học (Eq. 18): $V = \frac{1}{2}\sigma^T \sigma > 0$.
- **Đạo hàm Lyapunov** (Trang 6, Eq. 22 & Trang 11, Eq. 46):
  $$\dot{V}_{PD} = -v_e^T (k_p + H) v_e + v_e^T \tau_b \le 0 \quad \text{(khi } k_p \text{ đủ lớn)}$$
  $$\dot{V} = \sigma^T \dot{\sigma} \le -\sigma^{*T} P \sigma^* - (\lambda_{\min}\{G\} - \tilde{d}_{0M})\|\sigma^*\| \le 0 \tag{22}$$
  khi $\lambda_{\min}\{G\} > \tilde{d}_{0M}$.
  Khi thay bằng hàm bão hòa dải biên $\operatorname{sat}(\sigma^*)$, hệ thống hội tụ vào một vùng lân cận đóng xác định bởi độ dày dải biên $\beta$ (Quasi-sliding mode, UUB - Uniformly Ultimately Bounded).
- **Kết luận:** Hệ thống đạt tính ổn định tiệm cận nếu dùng SMC thuần với $G$ đủ lớn; đạt ổn định bị chặn đều cuối cùng (UUB) khi dùng hàm bão hòa mờ (IFQSMC).
- **Tính nhất quán giữa lý thuyết và mô phỏng:** Luật điều khiển mô phỏng khớp với phương trình đã phân tích, tuy nhiên chứng minh ổn định coi các thông số mờ là bị chặn mà chưa chứng minh chặt tính ổn định vi phân của toàn bộ hệ mờ Mamdani.

---

## 6. Thông tin Leader
- **Cách thu nhận thông tin:** Follower đo trực tiếp khoảng cách $L_{ij}$, góc kẹp $\Psi_{ij}$ và nhận thông tin góc hướng $\theta_i$, vận tốc $v_{li}, \omega_{ai}$ từ Leader (Trang 10, Eq. 33, 41).
- **Phương thức truyền:** KHÔNG NÊU TRONG PAPER (mô phỏng chia sẻ biến trong Simulink).
- **Xử lý trễ, mất đo, mất leader:** KHÔNG NÊU TRONG PAPER. Bị bỏ qua trong bài toán.

---

## 7. Vật cản và An toàn
- **Ai tránh vật cản:** KHÔNG NÊU TRONG PAPER. Trong phần kết luận (Section 7, Trang 19), tác giả khẳng định việc xử lý tránh vật cản là "hướng nghiên cứu mở rộng trong tương lai" (*"treatment of obstacle avoidance"*).
- **Follower có biết vật cản không:** KHÔNG NÊU TRONG PAPER.
- **Tránh va chạm giữa 2 xe:** Dựa trên việc duy trì khoảng cách mong muốn $L_{ijd} = 1.0\text{ m}$ (Table 5, Trang 12). Không có cảm biến an toàn hay thuật toán can thiệp nếu 2 xe tiến sát nhau.

---

## 8. Thực nghiệm và Đánh giá định lượng
- **Mức triển khai:** `[MÔ PHỎNG]` trên MATLAB/Simulink R2020b, giải thuật Dormand-Prince, thời gian chạy 200s (Trang 11).
- **Tần số điều khiển:** Chu kỳ lấy mẫu của tầng động lực học PD là **5 ms (200 Hz)**, mô phỏng đúng đặc tính phần cứng PowerBot DWMR (Trang 11, cột 2).
- **Kịch bản mô phỏng:** 3 robot (1 Leader + 2 Followers) bám quỹ đạo hình số 8 (Eight-shape trajectory, Eq. 47, Trang 11–12), vận tốc biến thiên liên tục từ $0.33\text{ m/s}$ đến $1.05\text{ m/s}$, góc quay từ $-0.18\text{ rad/s}$ đến $0.18\text{ rad/s}$.
- **Tải / Nhiễu áp dụng:**
  - *Biến thiên khối lượng & quán tính (Load variations):* Đột ngột thay đổi tải từ giây thứ 40 đến giây 160 ($t \in [40, 160]\text{ s}$) (Trang 13).
  - *Ma sát chưa mô hình hóa (Unmodeled friction):* Áp dụng liên tục trong suốt 200s (Trang 13).
  - *Nhiễu ngoài biến thiên:* Nhiễu sin ở các khoảng $[3, 20]\text{ s}$ và $[100, 120]\text{ s}$; nhiễu hằng số ở các khoảng $[50, 70]\text{ s}$ và $[150, 170]\text{ s}$ (Trang 13–14).
- **Ground truth:** Tọa độ quỹ đạo giải tích số 8.
- **Chỉ số và Bảng số liệu định lượng (Table 12, Trang 14) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:**

| Robot | Thuật toán | RMS($x_e$) [m] | RMS($y_e$) [m] | RMS($\theta_e$) [rad] |
| :--- | :--- | :--- | :--- | :--- |
| **Leader** | SMC thuần | 1.1220 | 0.9061 | 0.2138 |
| | **IFQSMC (Đề xuất)** | **0.1398** | **0.1478** | **0.0320** |
| **Follower 1** | SMC thuần | 0.3718 | 1.3660 | 0.2157 |
| | **IFQSMC (Đề xuất)** | **0.1528** | **0.3061** | **0.0412** |
| **Follower 2** | SMC thuần | 0.3502 | 1.2570 | 0.2148 |
| | **IFQSMC (Đề xuất)** | **0.1116** | **0.1826** | **0.0263** |

*Cải thiện định lượng:* IFQSMC giảm sai số RMS từ 4 đến 8 lần so với SMC kinh điển và triệt tiêu gần như hoàn toàn chattering (Figure 18 vs Figure 28, Trang 18).
- **Độ công bằng của Baseline:** Cả hai thuật toán dùng chung cấu trúc mặt trượt $\sigma_j^*$, nhưng SMC kinh điển dùng gain cố định nhỏ ($g_v = g_\omega = 0.1$, Table 7) nên khi có nhiễu tải trọng lớn không đủ lực bù, dẫn đến sai số vọt lên cao.

---

## 9. Bảng phân tích phần cứng và Bằng chứng cải thiện

| Thiết bị | Xe nào | Dùng để làm gì | Có ablation không | Kết quả cải thiện (số liệu, trang) | Chi phí / Độ phức tạp | Kết luận |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Động cơ DC + Bộ điều khiển PD tích hợp** | Cả 2 xe | Khóa tốc độ và truyền động bánh xe | Không | KHÔNG NÊU TRONG PAPER (Tham số mô hình hóa PowerBot) | Thành phần bắt buộc của robot vi sai ($H_0$) | **CẦN** (Mặc định $H_0$) |
| **Cảm biến đo khoảng cách/góc ($L_{ij}, \Psi_{ij}$)** | Follower | Đo vị trí tương đối so với Leader | Không | KHÔNG NÊU TRONG PAPER (Giả định đo giải tích) | Chưa kiểm chứng phần cứng cụ thể | **CHƯA CHỨNG MINH** |
| **Module truyền thông telemetry** | Cả 2 xe | Nhận vận tốc ($v_{li}, \omega_{ai}$) và góc Leader | Không | KHÔNG NÊU TRONG PAPER (Mô phỏng chia sẻ biến) | Chưa thử nghiệm thực tế | **CHƯA CHỨNG MINH** |
| **Camera / AprilTag** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **LiDAR** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **Xe thứ 2 thật** | Không có | Mô phỏng 1 Leader + 2 Follower | Không | 100% mô phỏng số | 0 USD (Simulink) | **CHƯA CHỨNG MINH** |

- **Nhận xét cốt lõi về phần cứng:**
  Bài báo là **nghiên cứu mô phỏng số 100%**, dù mô phỏng bám sát thông số của nền tảng thương mại PowerBot. **CHƯA CÓ BẰNG CHỨNG THỰC NGHIỆM** cho các thiết bị đo tương đối hay truyền thông. Tuy nhiên, bài báo cung cấp minh chứng mô phỏng quan trọng: **cấu trúc điều khiển 2 vòng (PD động lực học ở tần số 200 Hz + Kinematic SMC ở tầng trên)** là hoàn toàn khả thi để kháng tải biến thiên mà chưa cần thêm phần cứng đắt tiền.

---

## 10. Soi 8 Rủi ro Triển khai

| STT | Rủi ro | Trạng thái | Phân tích chi tiết và cách xử lý trong bài | Mức triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **a** | Vẩy đuôi/cắt góc khi leader xoay/rẽ gấp | **Không xử lý** | Follower duy trì khoảng cách $L_{ijd}$ và góc kẹp $\Psi_{ijd} = \pm \frac{3}{4}\pi\text{ rad}$ cố định so với tâm trục Leader (Table 5, Trang 12). Khi Leader lượn số 8 gấp, 2 Follower bị vung rộng ra 2 bên sườn, không có cơ chế bám hành lang an toàn (breadcrumb). | `[MÔ PHỎNG]` |
| **b** | Nhiễu unmatched (hệ thiếu cơ cấu chấp hành) | **Có xử lý (bằng mặt trượt chuyển vị)** | Ma trận $B_{0\sigma}$ nguyên bản không vuông và có thể bị suy biến khi chuyển động thẳng. Tác giả giải quyết bằng cách định nghĩa mặt trượt sửa đổi $\sigma^* = B_{0\sigma}^T \sigma$ (Eq. 17, Trang 6), giúp hệ thống luôn khả nghịch và đưa tín hiệu điều khiển trực tiếp vào mọi kênh sai số. | `[MÔ PHỎNG]` |
| **c** | Bounded derivative & lọc vi phân vận tốc | **Có xử lý một phần** | Vận tốc góc tham chiếu của follower $\omega_{ajr}^*$ được suy biến giải tích qua phương trình động học nghịch (Eq. 41, Trang 10) thay vì lấy vi phân số thô. Tuy nhiên, đạo hàm sai số mặt trượt $\dot{\sigma}^*$ trong luật mờ vẫn đòi hỏi đo được gia tốc hoặc tính sai phân. | `[MÔ PHỎNG]` |
| **d** | Tương tác giữa EKF và Disturbance Observer | **Không nêu** | Bài báo không sử dụng EKF và không có Disturbance Observer. | `[CHỈ LÝ THUYẾT]` |
| **e** | Bão hòa cơ cấu chấp hành, windup | **Có xử lý một phần** | Tác giả thiết kế tầng PD động lực học với bộ lọc vi phân $N_v = 10, N_\omega = 10$ để giảm rung và hạn chế vọt lố (Trang 5, 11). Đồng thời khâu mờ AIS làm mịn tín hiệu điều khiển $v_c$ qua dải biên bão hòa $\operatorname{sat}(\sigma^*)$, tránh sốc vận tốc. | `[MÔ PHỎNG]` |
| **f** | Nhiễu/mơ hồ pose từ marker/đo tương đối | **Không nêu** | Tọa độ tương đối $L_{ij}, \Psi_{ij}$ lấy trực tiếp từ biến mô phỏng. | `[CHỈ LÝ THUYẾT]` |
| **g** | Giới hạn tầm nhìn (FOV) & mất leader | **Không nêu** | Không mô hình hóa cảm biến thị giác hay giới hạn góc nhìn. | `[CHỈ LÝ THUYẾT]` |
| **h** | Trễ/mất gói truyền thông | **Không xử lý (bỏ qua)** | Giả định toàn bộ thông tin truyền giữa Leader và Follower tức thời và liên tục. | `[CHỈ LÝ THUYẾT]` |

---

## 11. Điểm đáng học (Tối đa 3 kỹ thuật)

1. **Cấu trúc điều khiển phân tầng thực tế (Two-Loop Architecture: Dynamic PD + Kinematic SMC):**
   - *Cách làm:* Tách bài toán điều khiển thành 2 cấp (Trang 3–5): Vòng ngoài (Kinematic Layer) tính toán vận tốc dài và góc yêu cầu $v_c = [v_{lc}, \omega_{ac}]^T$; vòng trong (Dynamic Layer) sử dụng bộ điều khiển PD vận tốc khóa chặt mô-men động cơ $\tau = E(q)^{-1}(k_d \dot{v}_e + k_p v_e)$ ở tần số cao (200 Hz / 5 ms).
   - *Ứng dụng cho nhóm:* Đây chính là kiến trúc mà nhóm đã vạch ra trong `huongdi1.md` (STM32 chạy PID vận tốc tầng thấp, IPC chạy NDO-ASTC tầng cao). Bài báo này cung cấp chứng minh Lyapunov hoàn chỉnh cho sự kết hợp 2 vòng này ($V_{ij} = V_{kinematic} + V_{dynamic}$).
   - *Phần cứng tối thiểu:* Cấu hình $H_0$ (STM32 nhận lệnh $v_c, \omega_c$ qua UART và chạy PID encoder ở tần số 100–200 Hz).

2. **Kỹ thuật tính vận tốc góc phụ trợ $\omega_{ajr}^*$ qua động học nghịch tránh lệch hướng khi rẽ:**
   - *Cách làm:* Khi Leader chuyển hướng, do ràng buộc phi holonomic và khoảng cách $d_j \ne 0$, góc hướng Follower không thể gán bằng góc Leader ($\theta_{jr} \ne \theta_i$). Công thức giải tích (Eq. 41, Trang 10) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
     $$\omega_{ajr}^* = \frac{1}{d_j} \left( v_{li}\sin\theta_{ej}^* + L_{ijd}\omega_{ai}\cos(\Psi_{ijd} + \theta_{ej}^*) \right)$$
     giúp tính chính xác vận tốc góc tham chiếu của Follower chỉ từ vận tốc Leader và sai số góc hiện tại, tránh hiện tượng giật khi vào cua.
   - *Phần cứng tối thiểu:* $H_0$ (nhận $v_{li}, \omega_{ai}$ qua telemetry hoặc ước lượng từ camera).

3. **Mặt trượt sửa đổi $\sigma^* = B_{0\sigma}^T \sigma$ để xử lý điểm kỳ dị:**
   - *Cách làm:* Khi ma trận phân phối điều khiển $B_{0\sigma}$ suy biến ở một số cấu hình hình học, nhân thêm ma trận chuyển vị $B_{0\sigma}^T$ vào vector mặt trượt (Eq. 17, Trang 6) giúp luật điều khiển luôn tồn tại nghiệm nghịch đảo $B_{0\sigma}^{-1}$ (Eq. 21, Trang 7).
   - *Phần cứng tối thiểu:* $H_0$ (xử lý thuật toán phần mềm).

---

## 12. Sai lầm / Bẫy cần tránh (Điểm yếu của bài báo)

1. **Độ phức tạp tính toán quá cao của hệ mờ Mamdani FIS trong vòng lặp thời gian thực:**
   - Thuật toán IFQSMC sử dụng 2 hệ mờ Mamdani: một hệ mờ tính hàm ức chế miễn dịch $f(\sigma^*, \dot{\sigma}^*)$ và một hệ mờ tính độ dày dải biên $\beta(\sigma^*, \dot{\sigma}^*)$ (Trang 8–9). Việc giải mờ (defuzzification) liên tục ở mỗi bước lấy mẫu trên vi điều khiển nhúng (như STM32) sẽ tiêu tốn tài nguyên chu kỳ xung nhịp rất lớn và khó đảm bảo tính tiền định (determinism) về thời gian so với các luật thích nghi giải tích thuần túy (như ASTC dạng giải tích của bài Qian 2019).
   - *Khuyến nghị cho nhóm:* Giữ hướng đi ASTC dùng phương trình vi phân thích nghi giải tích hoặc hàm Barrier, không nên dùng hệ mờ Mamdani phức tạp.
2. **Thiếu hoàn toàn cơ chế tránh vật cản:**
   - Mặc dù hệ thống chạy quỹ đạo số 8 rất tốt khi có biến thiên tải trọng, nhưng việc duy trì góc phương vị cố định $\Psi_{ijd}$ khiến 2 xe follower quét ra ngoài cung đường của Leader. Nếu gặp vật cản, cấu trúc này chắc chắn sẽ dẫn đến va chạm.
3. **Mô phỏng chưa có độ trễ truyền thông:**
   - Công thức tính $\omega_{ajr}^*$ (Eq. 41) đòi hỏi nhận chính xác tức thời vận tốc góc $\omega_{ai}$ của Leader. Trong thực tế qua mạng không dây (WiFi/telemetry), tín hiệu này luôn bị trễ và có nhiễu jitter, nếu không có bộ lọc (như EKF) thì Follower sẽ bị giật tay lái liên tục.

---

## 13. Ba vị trí cần tự kiểm chứng đối chiếu với PDF

1. **Trang 3, phương trình (1), (2), (3):** Kiểm tra mô hình không gian trạng thái động học + động lực học có biến thiên khối lượng $m$, moment quán tính $I$ và khoảng cách lệch tâm $d$.
2. **Trang 10, phương trình (41):** Đối chiếu công thức tính vận tốc góc phụ trợ $\omega_{ajr}^*$ của Follower theo vận tốc Leader $(v_{li}, \omega_{ai})$.
3. **Trang 14, Bảng 12 (Table 12):** Đối chiếu trực tiếp bảng số liệu RMS sai số giữa SMC và IFQSMC trên cả 3 robot trong kịch bản có tải biến thiên và nhiễu ngoài.

