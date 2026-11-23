# Phân Tích Paper: Coordinated Formation Design of Multi-Robot Systems via an Adaptive-Gain Super-Twisting Sliding Mode Method

---

## 0. Thông tin chung
- **Tên bài báo:** Coordinated Formation Design of Multi-Robot Systems via an Adaptive-Gain Super-Twisting Sliding Mode Method
- **Tác giả:** Dianwei Qian, Guigang Zhang, Jiarong Chen, Jian Wang, Zhimin Wu
- **Năm xuất bản:** 2019
- **Nơi đăng:** *Applied Sciences* (MDPI), Vol. 9, Iss. 20, 4315. DOI: 10.3390/app9204315
- **Mức độ liên quan:** **Cao**.
- **Lý do:** Đây là bài báo cung cấp trực tiếp thuật toán thích nghi gain hai chiều (Adaptive-Gain) cho bộ điều khiển Super-Twisting Sliding Mode Control (ASTC) trên hệ thống Leader–Follower AGV vi sai, giải quyết bài toán triệt tiêu hiện tượng đánh giá quá cao gain (overestimation) của Super-Twisting kinh điển.

---

## 1. Bài toán và Giả thiết
- **Mô hình robot:** Robot vi sai bánh xe dạng Unicycle (Unicycle-like robot) hai bánh dẫn động độc lập.
  - *Động học lý tưởng* (Trang 3, Eq. 2–3):
    $$\dot{q} = \begin{bmatrix} \dot{x} \\ \dot{y} \\ \dot{\theta} \end{bmatrix} = \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} v \\ \omega \end{bmatrix} \tag{2}$$
    Ràng buộc không trượt (Non-holonomic constraint, Eq. 3):
    $$\dot{x}\sin\theta - \dot{y}\cos\theta = 0 \tag{3}$$
  - *Động lực học lý tưởng ở mức gia tốc* (Trang 3, Eq. 4):
    $$\begin{bmatrix} \ddot{x} \\ \ddot{y} \\ \ddot{\theta} \end{bmatrix} = \begin{bmatrix} -\dot{y}\dot{\theta} \\ \dot{x}\dot{\theta} \\ 0 \end{bmatrix} + \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} u \tag{4}$$
    với $u = [\dot{v}, \dot{\omega}]^T$ là vector gia tốc dài và gia tốc góc (tầng chấp hành mô-men động cơ/dòng điện **chưa được mô hình hóa**).
  - *Động lực học thực tế có bất định tham số và nhiễu* (Trang 4, Eq. 5):
    $$\begin{bmatrix} \ddot{x} \\ \ddot{y} \\ \ddot{\theta} \end{bmatrix} = \begin{bmatrix} -\dot{y}\dot{\theta} \\ \dot{x}\dot{\theta} \\ 0 \end{bmatrix} + \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} (u + \Delta u) + \pi(q, \dot{q}) \tag{5}$$
    trong đó $\pi(q, \dot{q}) = [\pi_x, \pi_y, \pi_\theta]^T$ là nhiễu gộp; $\Delta = \operatorname{diag}(\epsilon, \epsilon')$ là biến thiên khối lượng và quán tính của robot.
- **Nhiễu tác động ở đâu:** Nhiễu gộp $\pi(q, \dot{q})$ đi vào cả 3 tọa độ vị trí và hướng; biến thiên quán tính/khối lượng $\Delta$ đi vào kênh gia tốc. Trong động lực học sai số đội hình (Trang 5, Eq. 8–9), toàn bộ gia tốc của Leader $u_i$, biến thiên tham số của Leader $\Delta_i$, nhiễu ngoài của cả Leader và Follower được gộp thành vector nhiễu tương đối $d_{ik} \in \mathbb{R}^4$ (Eq. 9, Trang 5).
- **Các giả thiết "mạnh" (Strong Assumptions):**
  1. *Không va chạm và không trễ:* "There are neither collisions nor communication delay" (Trang 5, cột 1).
  2. *Đo trạng thái hoàn hảo:* "the follower is well-known, that is, it knows its position and velocity, meanwhile, it can obtain the position and velocity of the leader as well" (Trang 5, cột 1).
  3. *Ma trận phân phối điều khiển khả nghịch và bất định bị chặn (Assumption 1, Trang 6):* $b(x_{ik}, \Delta_k, t) = b_0(x_{ik}, t) + \Delta b(x_{ik}, \Delta_k, t)$, với $b_0$ xác định dương và $\|\Delta b \cdot b_0^{-1}\|_2 \le \gamma_1 < 1$ ($\gamma_1$ chưa biết).
  4. *Nhiễu hệ thống có cận trên bị chặn (Assumption 2, Trang 6):* $a(x_{ik}, d_{ik}, t) = a_1(x_{ik}, t) + a_2(x_{ik}, d_{ik}, t)$, trong đó $\|a_1\|_\infty \le \delta_1 \sqrt{\|s_{ik}\|_2}$ và $\|\dot{a}_2\|_\infty \le \delta_2$ ($\delta_1, \delta_2$ chưa biết).
  5. *Đạo hàm thành phần tích phân và các gain bị chặn (Assumption 3 & 4, Trang 7):* $\|\dot{b}_1 \varpi_{k2}\|_\infty \le \delta_3 \implies |\beta_k| \le \beta^*$ và $|\alpha_k| \le \alpha^*$ ($\alpha^*, \beta^*$ chưa biết).

---

## 2. Mô hình sai số
- **Hệ quy chiếu (Frame):** Hệ tọa độ quán tính toàn cục $X-Y$ (Global coordinate frame).
- **Điểm bám của Follower:** Chọn tại bánh dẫn hướng phía trước (Front castor), cách tâm trục bánh dẫn động một khoảng $r$ (bán kính thân xe):
  $$\bar{x}_k = x_k + r\cos\theta_k, \quad \bar{y}_k = y_k + r\sin\theta_k \tag{6}$$
  *(Dời điểm điều khiển ra trước trục bánh dẫn động để tránh điểm kỳ dị không khả nghịch).*
- **Định nghĩa sai số (Eq. 6–7, Trang 4 & Eq. 10, Trang 6):**
  - Khoảng cách tương đối $l_{ik}$:
    $$l_{ik} = \sqrt{(x_i - \bar{x}_k)^2 + (y_i - \bar{y}_k)^2} \tag{6}$$
  - Góc phương vị tương đối $\psi_{ik}$:
    $$\psi_{ik} = \pi + \zeta_{ik} - \theta_i, \quad \text{với } \zeta_{ik} = \arctan\left(\frac{y_i - y_k - r\sin\theta_k}{x_i - x_k - r\cos\theta_k}\right) \tag{7}$$
  - Vector sai số đội hình (Tracking Error Vector, Eq. 10):
    $$e_{ik} = \begin{bmatrix} l_{ik} \\ \psi_{ik} \end{bmatrix} - \begin{bmatrix} l_{ik}^d \\ \psi_{ik}^d \end{bmatrix}$$
    với $l_{ik}^d, \psi_{ik}^d$ là khoảng cách và góc phương vị mong muốn cố định.
- **Dạng điểm bám:** Bám điểm cố định theo hệ tọa độ góc cực của Leader (Fixed point in Leader's polar frame). Không dùng look-ahead, không có breadcrumb (lịch sử quỹ đạo trễ), không có virtual target.

---

## 3. Luật điều khiển
- **Mặt trượt kinh điển** (Trang 6, Eq. 10):
  $$s_{ik} = \begin{bmatrix} s_{ik,1} \\ s_{ik,2} \end{bmatrix} = C_1 \left( \begin{bmatrix} l_{ik} \\ \psi_{ik} \end{bmatrix} - \begin{bmatrix} l_{ik}^d \\ \psi_{ik}^d \end{bmatrix} \right) + C_2 \left( \begin{bmatrix} \dot{l}_{ik} \\ \dot{\psi}_{ik} \end{bmatrix} - \begin{bmatrix} \dot{l}_{ik}^d \\ \dot{\psi}_{ik}^d \end{bmatrix} \right) \tag{10}$$
  với $C_1, C_2$ là các ma trận đường chéo $2 \times 2$ xác định dương.
- **Phương trình đầu vào - đầu ra** (Trang 6–7, Eq. 11 & Eq. 17):
  $$\dot{s}_{ik} = a(x_{ik}, d_{ik}, t) + b_1(x_{ik}, \Delta_k, t) \varpi_k \tag{17}$$
  với $\varpi_k = b_0(x_{ik}, t) u_k \implies u_k = b_0^{-1}(x_{ik}, t) \varpi_k$, trong đó:
  $$b_0(x_{ik}, t) = C_2 G_{ik}, \quad G_{ik} = \begin{bmatrix} \cos\phi_{ik} & r\sin\phi_{ik} \\ -\frac{\sin\phi_{ik}}{l_{ik}} & \frac{r\cos\phi_{ik}}{l_{ik}} \end{bmatrix} \tag{Trang 5}$$
  với $\phi_{ik} = \psi_{ik} + \theta_i - \theta_k$. Ma trận $b_0$ luôn khả nghịch khi $l_{ik} > 0$ vì $\det(G_{ik}) = r / l_{ik} \ne 0$.
- **Luật điều khiển Adaptive Super-Twisting (AST-SMC)** (Trang 7, Eq. 18):
  $$\varpi_k = \varpi_{k1} + \varpi_{k2} \tag{18}$$
  $$\varpi_{k1} = -\alpha_k \sqrt{\|s_{ik}\|_2} \operatorname{sgn}(s_{ik})$$
  $$\dot{\varpi}_{k2} = -\frac{\beta_k}{2} \operatorname{sgn}(s_{ik})$$
  với $\operatorname{sgn}(s_{ik}) = [\operatorname{sgn}(s_{ik,1}), \operatorname{sgn}(s_{ik,2})]^T$.
- **Luật thích nghi Gains (Adaptive Laws)** (Trang 8, Eq. 24):
  $$\dot{\alpha}_k = \begin{cases} \xi \sqrt{\frac{\gamma_1}{2}} \operatorname{sgn}(\|s_{ik}\|_2 - \mu) & \text{khi } \alpha_k > \alpha_m \\ \eta & \text{khi } \alpha_k \le \alpha_m \end{cases} \tag{24a}$$
  $$\beta_k = 2\epsilon \alpha_k \tag{24b}$$
  trong đó $\epsilon, \xi, \eta > 0$ là các hằng số dương tùy chọn; $\mu > 0$ là bán kính lân cận mặt trượt mong muốn; $\alpha_m > 0$ là ngưỡng gain tối thiểu để tránh gain bị giảm về 0.
- **Gains và thông số cụ thể sử dụng trong mô phỏng** (Trang 12, cột 2):
  $$\epsilon = 1, \quad \gamma_1 = 2, \quad \xi = 2, \quad \mu = 0.7, \quad \alpha_m = 0.01, \quad \eta = \alpha_m = 0.01$$
  $$C_1 = \begin{bmatrix} 400 & 0 \\ 0 & 400 \end{bmatrix}, \quad C_2 = \begin{bmatrix} 56 & 0 \\ 0 & 56 \end{bmatrix}$$
  Giá trị khởi tạo: $\alpha_2(0) = 19, \alpha_3(0) = 21, \varpi_{22}(0) = \varpi_{32}(0) = 2$.

---

## 4. Observer / Estimator
- **Loại Observer:** **KHÔNG CÓ OBSERVER**.
- Bài báo hoàn toàn **không sử dụng bất kỳ bộ quan sát nhiễu (DOB/NDO/ESO) nào**. Toàn bộ bất định mô hình, ma sát, trượt bánh và gia tốc của Leader đều được coi là nhiễu gộp chưa biết và bị đè bẹp (dominate) trực tiếp bởi các gain thích nghi $\alpha_k(t), \beta_k(t)$ của bộ điều khiển Super-Twisting.
- **Quan hệ với EKF/lọc khác:** **KHÔNG NÊU TRONG PAPER**. Tác giả giả định đo trực tiếp chính xác toàn bộ biến trạng thái.

---

## 5. Chứng minh ổn định
- **Hàm Lyapunov:** Sử dụng dạng toàn phương của vector trạng thái mở rộng (Trang 8–9, Eq. 26 & Eq. 32):
  $$Z = \begin{bmatrix} Z_1 \\ Z_2 \end{bmatrix} = \begin{bmatrix} \sqrt{\|s_{ik}\|_2} \operatorname{sgn}(s_{ik}) \\ \varpi_k^* \end{bmatrix} \in \mathbb{R}^4 \tag{26}$$
  $$V_0 = Z^T P Z \tag{32}$$
  với $P = \begin{bmatrix} (\lambda + 4\epsilon^2)I_2 & -2\epsilon I_2 \\ -2\epsilon I_2 & I_2 \end{bmatrix}$ là ma trận $4 \times 4$ đối xứng xác định dương ($\lambda > 0, \epsilon > 0$).
  Hàm Lyapunov tổng quát cho cả thích nghi gain (Trang 9, Eq. 38):
  $$V = V_0 + \frac{1}{\gamma_1}(\alpha_k - \alpha^*)^2 + \frac{1}{\gamma_2}(\beta_k - \beta^*)^2 \tag{38}$$
- **Đạo hàm Lyapunov** (Trang 9, Eq. 37 & Trang 10, Eq. 42):
  Khi $\|s_{ik}\|_2 > \mu$, chứng minh được:
  $$\dot{V}_0 \le -\frac{\epsilon \lambda_{\min}^{1/2}(P)}{\lambda_{\max}(P)} V_0^{1/2} \tag{37}$$
  $$\dot{V} \le -\eta_0 V^{1/2} - |\epsilon_\alpha|\left(\frac{1}{\gamma_1}\dot{\alpha}_k - \frac{\xi_1}{\sqrt{2\gamma_1}}\right) - |\epsilon_\beta|\left(\frac{1}{\gamma_2}\dot{\beta}_k - \frac{\xi_2}{\sqrt{2\gamma_2}}\right) \tag{42}$$
- **Kết luận ổn định (Theorem 1, Trang 8):**
  - Mặt trượt hội tụ hữu hạn thời gian (Finite-time convergence) vào một lân cận lồi: $\|s_{ik}\|_2 \le \eta_1$ và $\|\dot{s}_{ik}\|_2 \le \eta_2$ với $\eta_1 > \mu$.
  - Cả hai gain $\alpha_k(t)$ và $\beta_k(t)$ đều bị chặn hữu hạn.
  - **Không hội tụ tiệm cận về đúng 0** mà dao động trong lân cận $\mu$ (Practical finite-time stability / Quasi-sliding mode).
- **Điều kiện ràng buộc Gain** (Trang 8, Eq. 25):
  $$\alpha_k > \frac{\delta_1(\lambda + 4\epsilon^2) - \epsilon(4\delta_4 + 1)}{\lambda(1 - \gamma_1)} + \frac{[2\epsilon\delta_1 - 2\delta_4 - \lambda - 4\epsilon^2]^2}{12\epsilon\lambda(1 - \gamma_1)} \tag{25}$$
- **Luật chạy thật có khớp luật đã chứng minh không:**
  Khớp về cấu trúc luật điều khiển và thích nghi gain (Eq. 24). Tuy nhiên, trong chứng minh, tác giả phải giả thiết các cận $\delta_1, \delta_4, \gamma_1, \alpha^*, \beta^*$ tồn tại và bị chặn hữu hạn (Assumptions 1–4).

---

## 6. Thông tin Leader
- **Cách thu nhận thông tin:** Follower biết trực tiếp vị trí $(x_i, y_i, \theta_i)$ và vận tốc $(v_i, \omega_i)$ của Leader (Trang 5, cột 1).
- **Phương thức truyền:** KHÔNG NÊU TRONG PAPER (mô phỏng dùng biến số trực tiếp).
- **Xử lý trễ, mất đo, mất leader:** KHÔNG NÊU TRONG PAPER. Bị loại trừ bằng giả thiết: "There are neither collisions nor communication delay" (Trang 5).

---

## 7. Vật cản và An toàn
- **Ai tránh vật cản:** KHÔNG NÊU TRONG PAPER. Không có bất kỳ vật cản nào trong nghiên cứu.
- **Follower có biết vật cản không:** KHÔNG NÊU TRONG PAPER.
- **Tránh va chạm giữa 2 xe:** KHÔNG NÊU TRONG PAPER (giả định không xảy ra va chạm, Trang 5).

---

## 8. Thực nghiệm và Đánh giá định lượng
- **Mức triển khai:** `[MÔ PHỎNG]` hoàn toàn.
- **Tần số điều khiển / bước tích phân:** KHÔNG NÊU TRONG PAPER.
- **Kịch bản mô phỏng:** Đội hình 3 robot (1 Leader + 2 Follower di chuyển theo đội hình hàng dọc / String formation):
  1. Quỹ đạo tròn (Circular trajectory, Figure 3, Trang 13): $v_1 = 0.5\text{ m/s}, \omega_1 = 1\text{ rad/s}$.
  2. Quỹ đạo chữ S (S-shape trajectory, Figure 9, Trang 16).
  3. Quỹ đạo đường thẳng (Straight trajectory, Figure 10, Trang 17).
- **Tải / Nhiễu áp dụng:**
  - Biến thiên thông số quán tính/khối lượng: $\Delta_1 = \Delta_2 = \Delta_3 = \operatorname{diag}(\bar{\Delta}, \bar{\Delta})$ với $\bar{\Delta} = 0.3 \times \operatorname{rand}(0,1) - 0.2$ (Eq. 56, Trang 12).
  - Nhiễu ngoài sin: $\pi_1(t) = 0.5\sin(2\pi t)$ (Leader) và $\pi_2(t) = \pi_3(t) = 0.3\sin(2\pi t)$ (Followers) (Eq. 57, Trang 12).
- **Ground truth:** Trạng thái giải tích chính xác từ bộ giải phương trình vi phân mô phỏng.
- **Chỉ số và Kết quả số liệu:**
  - **KHÔNG CÓ BẢNG SỐ LIỆU ĐỊNH LƯỢNG NÀO** (không có bảng thống kê RMSE, Max Error hay Control Effort). Toàn bộ kết quả thể hiện qua đồ thị (Figure 4, 5, 6, 7, 8).
  - *Quan sát trên đồ thị:* Phương pháp đề xuất (AST-SMC) hội tụ sai số khoảng cách và góc về dải hẹp quanh 0 nhanh hơn so với DI-TSMC và ST-SMC không thích nghi (Figure 4, Trang 13). Tín hiệu điều khiển ít chattering hơn ST-SMC cố định gain (Figure 5–6, Trang 14).
- **Độ công bằng của Baseline:** So sánh với DI-TSMC [14] và ST-SMC cố định gain. ST-SMC dùng cùng mặt trượt (Eq. 10), nhưng giá trị gain cụ thể của ST-SMC và DI-TSMC có được tối ưu hóa tương đương hay không thì KHÔNG NÊU TRONG PAPER.

---

## 9. Bảng phân tích phần cứng và Bằng chứng cải thiện

| Thiết bị | Xe nào | Dùng để làm gì | Có ablation không | Kết quả cải thiện (số liệu, trang) | Chi phí / Độ phức tạp | Kết luận |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Positioning sensor tại front castor** | Cả 2 xe | Đo vị trí $(x, y, \theta)$ | Không | KHÔNG NÊU TRONG PAPER (Chỉ nêu khái niệm hình học tại Trang 3, Figure 1) | Khái niệm mô hình hóa | **CHƯA CHỨNG MINH** |
| **Động cơ DC truyền động độc lập** | Cả 2 xe | Tạo gia tốc chuyển động | Không | KHÔNG NÊU TRONG PAPER (Mô phỏng toán học) | Cơ cấu chấp hành bắt buộc ($H_0$) | **CẦN** (Mặc định $H_0$) |
| **Module truyền thông không dây** | Leader $\to$ Follower | Truyền pose và vận tốc | Không | KHÔNG NÊU TRONG PAPER (Giả định không trễ, không mất gói) | Chưa thử nghiệm thực tế | **CHƯA CHỨNG MINH** |
| **Camera / Marker (AprilTag)** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **LiDAR** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **AGV thứ 2 thật** | Không có | Đội hình 3 xe | Không | 100% mô phỏng số | 0 USD (Mô phỏng máy tính) | **CHƯA CHỨNG MINH** |

- **Nhận xét cốt lõi về phần cứng:**
  Tương tự bài báo 1, bài báo này là **nghiên cứu mô phỏng lý thuyết 100%**, không có bất kỳ thực nghiệm nào trên phần cứng thật. Toàn bộ claim chỉ chứng minh thuật toán thích nghi gain hoạt động trên mô phỏng số. **CHƯA CÓ BẰNG CHỨNG THỰC NGHIỆM** cho bất kỳ cảm biến nào vượt ngoài cấu hình tối thiểu $H_0$.

---

## 10. Soi 8 Rủi ro Triển khai

| STT | Rủi ro | Trạng thái | Phân tích chi tiết và cách xử lý trong bài | Mức triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **a** | Vẩy đuôi/cắt góc khi leader xoay/rẽ gấp | **Không xử lý** | Điểm bám là góc phương vị $\psi_{ik}^d$ và khoảng cách $l_{ik}^d$ cố định trong hệ cực của Leader (Eq. 6–7, Trang 4). Khi Leader quay tại chỗ hoặc rẽ chữ S (Figure 9), Follower bị kéo văng đuôi ra ngoài, không có cơ chế bám theo vết bánh xe trễ (breadcrumb). | `[MÔ PHỎNG]` |
| **b** | Nhiễu unmatched (hệ thiếu cơ cấu chấp hành) | **Có xử lý (bằng phép biến đổi tọa độ)** | Dời điểm bám ra bánh trước: $\bar{x}_k = x_k + r\cos\theta_k$ (Eq. 6, Trang 4). Nhờ đó ma trận phân phối điều khiển $b_0(x_{ik}, t) = C_2 G_{ik}$ vuông $2 \times 2$ có $\det(G_{ik}) = r/l_{ik} \ne 0$ (Trang 5–6), đưa bậc tương đối về 1 và biến các bất định thành matched. | `[MÔ PHỎNG]` |
| **c** | Bounded derivative & lọc vi phân vận tốc | **Không xử lý (dùng giả thiết mạnh)** | Đặt Assumption 2 coi $\|\dot{a}_2\|_\infty \le \delta_2$ (Trang 6) và Assumption 3 coi $\|\dot{b}_1 \varpi_{k2}\|_\infty \le \delta_3$ (Trang 7). Gia tốc Leader $u_i$ và đạo hàm của nó bị ngầm định là bị chặn trơn; không có bộ lọc vi phân (differentiator) nào được triển khai. | `[CHỈ LÝ THUYẾT]` |
| **d** | Tương tác giữa EKF và Disturbance Observer | **Không nêu** | Bài báo không dùng EKF và cũng không dùng Observer; đo trạng thái hoàn hảo. | `[CHỈ LÝ THUYẾT]` |
| **e** | Bão hòa cơ cấu chấp hành, windup | **Không xử lý** | Đồ thị đầu vào điều khiển (Figure 5–6, Trang 14) cho thấy gia tốc vọt lố ban đầu rất lớn (gia tốc dài lên tới $12\text{ m/s}^2$ và gia tốc góc vọt tới $20\text{ rad/s}^2$). Không có khâu bão hòa hay anti-windup cho tích phân $\varpi_{k2} = -\int \frac{\beta_k}{2}\operatorname{sgn}(s) dt$. | `[MÔ PHỎNG]` |
| **f** | Nhiễu/mơ hồ pose từ marker/đo tương đối | **Không nêu** | Vị trí và góc tương đối được tính giải tích từ tọa độ tuyệt đối lý tưởng (Eq. 6–7, Trang 4). | `[CHỈ LÝ THUYẾT]` |
| **g** | Giới hạn tầm nhìn (FOV) & mất leader | **Không nêu** | Giả định tầm nhìn và giao tiếp vô hạn, không có ràng buộc FOV. | `[CHỈ LÝ THUYẾT]` |
| **h** | Trễ/mất gói truyền thông | **Không xử lý (né tránh bằng giả thiết)** | Tuyên bố trực tiếp tại Trang 5: "There are neither collisions nor communication delay". | `[CHỈ LÝ THUYẾT]` |

---

## 11. Điểm đáng học (Tối đa 3 kỹ thuật)

1. **Luật thích nghi Gain hai chiều (Bidirectional Gain Adaptation) tránh Overestimation:**
   - *Cách làm:* Sử dụng dải phân định $\mu > 0$ để điều khiển chiều biến thiên của gain (Eq. 24, Trang 8):
     $$\dot{\alpha}_k = \begin{cases} \xi \sqrt{\frac{\gamma_1}{2}} \operatorname{sgn}(\|s_{ik}\|_2 - \mu) & \text{khi } \alpha_k > \alpha_m \\ \eta & \text{khi } \alpha_k \le \alpha_m \end{cases}$$
     Khi trạng thái ở xa mặt trượt ($\|s_{ik}\|_2 > \mu$), $\dot{\alpha}_k > 0$ giúp tăng gain nhanh để kéo hệ thống về; khi đã vào trong lân cận mặt trượt ($\|s_{ik}\|_2 \le \mu$), $\dot{\alpha}_k < 0$ giúp giảm gain để triệt tiêu chattering.
   - *Điều kiện áp dụng:* Cần chọn trước bán kính lân cận $\mu$ phù hợp với độ nhiễu đo của cảm biến; $\alpha_m > 0$ để tránh gain suy giảm về 0 làm mất tính ổn định.
   - *Phần cứng tối thiểu:* Cấu hình $H_0$ (tính toán thuần túy đại số trong code điều khiển trên STM32/IPC).

2. **Khóa quan hệ tuyến tính giữa hai Gain $\beta_k = 2\epsilon \alpha_k$:**
   - *Cách làm:* Thay vì phải thiết kế 2 luật thích nghi độc lập cho $\alpha_k$ và $\beta_k$ (dễ gây mất đồng bộ pha và phức tạp hóa chứng minh ổn định), tác giả cố định tỉ lệ $\beta_k = 2\epsilon \alpha_k$ (Eq. 24b, Trang 8).
   - *Ưu điểm:* Giảm 50% khối lượng tính toán tích phân thích nghi trong hệ thống nhúng, đồng thời đảm bảo ma trận $Q$ trong đạo hàm Lyapunov luôn xác định dương (Eq. 33, Trang 9).
   - *Phần cứng tối thiểu:* $H_0$.

3. **Kỹ thuật phân tích Lyapunov bằng ma trận trạng thái mở rộng $Z^T P Z$ cho hệ Super-Twisting bậc cao:**
   - *Cách làm:* Đặt vector mở rộng $Z = [\sqrt{\|s_{ik}\|_2}\operatorname{sgn}(s_{ik})^T, (\varpi_k^*)^T]^T \in \mathbb{R}^4$ (Eq. 26, Trang 8) và xây dựng ma trận đối xứng xác định dương $P$ (Eq. 32, Trang 9). Kỹ thuật này giúp chuyển phương trình vi phân phi tuyến bậc hai của Super-Twisting về dạng giả tuyến tính $\dot{Z} = A(Z) Z$, từ đó chứng minh được tốc độ hội tụ hữu hạn $\dot{V}_0 \le -c V_0^{1/2}$.
   - *Áp dụng cho nhóm:* Rất hữu ích để viết phần phân tích ổn định Lyapunov (Chương Mathematical Model & Controller Formulation) cho bài báo của nhóm.

---

## 12. Sai lầm / Bẫy cần tránh (Điểm yếu của bài báo)

1. **BẪY DAO ĐỘNG GAIN QUANH NGƯỠNG $\mu$ (Gain Chattering / Limit Cycles):**
   - Bản chất của luật thích nghi (Eq. 24) là dùng hàm dấu $\operatorname{sgn}(\|s_{ik}\|_2 - \mu)$. Khi hệ thống dao động quanh ngưỡng $\mu$, gain $\alpha_k(t)$ liên tục chuyển đổi giữa tăng và giảm, tạo ra các chu trình giới hạn (limit cycles) khiến gain không bao giờ hội tụ về một hằng số xác lập (Figure 8, Trang 15). Trong thực tế, việc gain dao động liên tục sẽ kích thích các mode dao động bậc cao của khung xe và động cơ.
   - *Khắc phục cho nhóm:* Cần sử dụng cơ chế vùng chết (deadzone) hoặc cơ chế hàm Barrier (Barrier Function) để gain dừng lại khi sai số đã đủ nhỏ.
2. **Gánh nặng quá tải dồn lên Adaptive Gain do THIẾU Disturbance Observer:**
   - Vì không có bộ quan sát nhiễu (NDO) để ước lượng và bù trước các thành phần tải trọng $\Delta$, ma sát và gia tốc Leader $u_i$, bộ điều khiển Super-Twisting buộc phải tăng gain lên rất cao ($\alpha_k \approx 20 - 30$, Figure 8, Trang 15) để "đè bẹp" toàn bộ nhiễu.
   - Hậu quả trực tiếp: Tín hiệu gia tốc điều khiển ban đầu bị vọt lố khổng lồ (lên tới $12\text{ m/s}^2$ và $20\text{ rad/s}^2$, Figures 5–6, Trang 14), vượt xa giới hạn vật lý của động cơ AGV thực tế.
   - *Bài học sống còn cho đề tài:* Đây chính là bằng chứng lý thuyết mạnh mẽ nhất khẳng định **sự cần thiết của cấu trúc kết hợp NDO + ASTC**: NDO sẽ gánh phần lớn nhiễu tải trọng và ma sát xác lập, giúp ASTC chỉ cần dùng gain nhỏ để triệt tiêu sai số dư, tránh vọt lố gia tốc.
3. **Thiếu khâu chống bão hòa (Anti-windup / Actuator Saturation):**
   - Thành phần tích phân $\varpi_{k2} = -\int \frac{\beta_k}{2}\operatorname{sgn}(s_{ik}) dt$ trong Super-Twisting không hề có cơ chế chống tràn (anti-windup). Khi có sai số ban đầu lớn hoặc động cơ bị bão hòa mô-men, tích phân này sẽ bị tích lũy gây vọt lố nghiêm trọng.
4. **Không có số liệu định lượng (No Quantitative Tables):**
   - Giống bài báo 1, bài báo này hoàn toàn không có bảng số liệu thống kê RMSE, Max Error hay Control Effort. Nhóm không được lặp lại cách trình bày thiếu định lượng này.

---

## 13. Ba vị trí cần tự kiểm chứng đối chiếu với PDF

1. **Trang 5, cột 1, đoạn cuối mục 2.2:** Kiểm tra 2 giả thiết lý tưởng: *(1) There are neither collisions nor communication delay; (2) the follower is well-known... obtain position and velocity of leader*.
2. **Trang 8, phương trình (24) & (25):** Kiểm tra luật thích nghi gain 2 chiều của Super-Twisting $\dot{\alpha}_k$ dựa trên dải $\mu$ và biểu thức chặn dưới của $\alpha_k$ trong Theorem 1.
3. **Trang 14–15, Hình 5, 6 và Hình 8:** Kiểm tra biên độ vọt lố gia tốc của bộ điều khiển (lên tới $12\text{ m/s}^2$ và $20\text{ rad/s}^2$) và đồ thị gain $\alpha_2, \beta_2$ dao động không hội tụ quanh giá trị 20–30.

