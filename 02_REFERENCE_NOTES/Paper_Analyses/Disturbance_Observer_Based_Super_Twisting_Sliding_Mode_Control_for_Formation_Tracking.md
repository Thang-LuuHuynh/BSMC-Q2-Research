# Phân Tích Paper: Disturbance observer–based super-twisting sliding mode control for formation tracking of multi-agent mobile robots

---

## 0. Thông tin chung
- **Tên bài báo:** Disturbance observer–based super-twisting sliding mode control for formation tracking of multi-agent mobile robots
- **Tác giả:** Guigang Zhang, Yun Wang, Jian Wang, Jiarong Chen, Dianwei Qian
- **Năm xuất bản:** 2020
- **Nơi đăng:** *Measurement and Control* (SAGE Publications), Vol. 53(5-6), pp. 908–921. DOI: 10.1177/0020294020909126
- **Mức độ liên quan:** **Cao**.
- **Lý do:** Đây là bài báo kết hợp trực tiếp giữa Disturbance Observer (DOB) và Super-Twisting Sliding Mode Control (ST-SMC) cho hệ thống Leader–Follower AGV vi sai chịu nhiễu và bất định thông số, rất sát với cấu trúc điều khiển NDO-ASTC của đề tài.

---

## 1. Bài toán và Giả thiết
- **Mô hình robot:** Robot bánh vi sai dạng Unicycle (Differential-drive/Unicycle-like robot).
  - *Mô hình động học lý tưởng* (Trang 909-910, Eq. 2–3):
    $$\dot{q} = \begin{bmatrix} \dot{x} \\ \dot{y} \\ \dot{\theta} \end{bmatrix} = \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} v \\ \omega \end{bmatrix} \tag{2}$$
    Ràng buộc không trượt (Non-holonomic constraint, Eq. 3):
    $$\dot{x}\sin\theta - \dot{y}\cos\theta = 0 \tag{3}$$
  - *Mô hình động lực học lý tưởng* (Trang 910, Eq. 4):
    $$\begin{bmatrix} \ddot{x} \\ \ddot{y} \\ \ddot{\theta} \end{bmatrix} = \begin{bmatrix} -\dot{y}\dot{\theta} \\ \dot{x}\dot{\theta} \\ 0 \end{bmatrix} + \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} u \tag{4}$$
    với $u = [\dot{v}, \dot{\omega}]^T$ là vector gia tốc dài và gia tốc góc (tín hiệu điều khiển là gia tốc, **chưa mô hình hóa tầng mô-men động cơ hay dòng điện**).
  - *Mô hình động lực học thực tế có nhiễu* (Trang 910, Eq. 5):
    $$\begin{bmatrix} \ddot{x} \\ \ddot{y} \\ \ddot{\theta} \end{bmatrix} = \begin{bmatrix} -\dot{y}\dot{\theta} \\ \dot{x}\dot{\theta} \\ 0 \end{bmatrix} + \begin{bmatrix} \cos\theta & 0 \\ \sin\theta & 0 \\ 0 & 1 \end{bmatrix} (u + \Delta u) + p(q, \dot{q}) \tag{5}$$
    trong đó $p(q, \dot{q}) = [p_x, p_y, p_\theta]^T$ là nhiễu gộp (ma sát, trượt bánh, drift); $\Delta = \operatorname{diag}(\epsilon, \epsilon_0)$ đại diện cho biến thiên khối lượng và quán tính của robot.
- **Nhiễu tác động ở đâu:** Nhiễu gộp $p(q, \dot{q})$ đi vào cả 3 tọa độ vị trí/hướng $(\ddot{x}, \ddot{y}, \ddot{\theta})$. Bất định tham số $\Delta u$ tác động trực tiếp vào kênh gia tốc. Khi quy đổi về động lực học sai số đội hình $\ddot{T}_{ik} = [\ddot{l}_{ik}, \ddot{\psi}_{ik}]^T$, toàn bộ gia tốc leader $u_i$, bất định tham số $(\Delta_i, \Delta_k)$ và nhiễu ngoài $(P_{ik}, F_{ik})$ được gộp vào vector nhiễu tương đối $D_{ik} \in \mathbb{R}^2$ (Eq. 10, trang 911).
- **Các giả thiết "mạnh" (Strong Assumptions):**
  1. *Không va chạm và không trễ:* "there are neither collisions nor communication delays" (Trang 910, cột 2).
  2. *Trạng thái đo hoàn hảo:* "the follower is well-known, that is, it knows its position and velocity, meanwhile, it can obtain the position and the velocity of the leader as well" (Trang 910, cột 2).
  3. *Giới hạn chặn của nhiễu (Assumption 1, Trang 911):* $D_{ik} = D_{ik0} + D_{ik1}$, với $\|D_{ik0}\|_\infty \le \bar{d}_1$ và $\|\dot{D}_{ik1}\|_\infty \le \bar{d}_2$ (cận $\bar{d}_1, \bar{d}_2$ chưa biết).
  4. *Nhiễu biến thiên chậm (Assumption 2, Trang 912):* Tốc độ biến thiên của nhiễu $D_{ik1}$ rất chậm so với động học bộ quan sát, nghĩa là $\dot{D}_{ik1} \approx 0$ đối với động học observer.
  5. *Sai số quan sát bị chặn (Assumption 3, Trang 913):* Sai số ước lượng $\|e_{Dik}\|_\infty \le \epsilon_D$ với $\epsilon_D > 0$ chưa biết.

---

## 2. Mô hình sai số
- **Hệ quy chiếu (Frame):** Hệ tọa độ quán tính toàn cục $x-y$ (Global coordinate frame).
- **Điểm bám của Follower:** Chọn tại bánh dẫn hướng phía trước (Front castor), cách tâm trục bánh dẫn động một khoảng $r$ (bán kính thân xe):
  $$\bar{x}_k = x_k + r\cos\theta_k, \quad \bar{y}_k = y_k + r\sin\theta_k \tag{6}$$
  *(Việc dời điểm điều khiển ra trước giúp tránh điểm kỳ dị không khả nghịch của xe vi sai).*
- **Định nghĩa sai số (Eq. 6–7, Trang 910 & Eq. 16, Trang 912):**
  - Khoảng cách tương đối $l_{ik}$:
    $$l_{ik} = \sqrt{(x_i - \bar{x}_k)^2 + (y_i - \bar{y}_k)^2} \tag{6}$$
  - Góc phương vị tương đối (bearing angle) $\psi_{ik}$:
    $$\psi_{ik} = \pi + \zeta_{ik} - \theta_i, \quad \text{với } \zeta_{ik} = \arctan\left(\frac{y_i - y_k - r\sin\theta_k}{x_i - x_k - r\cos\theta_k}\right) \tag{7}$$
  - Vector sai số đội hình (Tracking Error Vector):
    $$e_{ik} = \begin{bmatrix} l_{ik} \\ \psi_{ik} \end{bmatrix} - \begin{bmatrix} l_{ik}^d \\ \psi_{ik}^d \end{bmatrix} \tag{16}$$
    trong đó $l_{ik}^d, \psi_{ik}^d$ là khoảng cách và góc mong muốn cố định (cấu trúc hình học cố định so với Leader).
- **Dạng điểm bám:** Bám điểm cố định theo hệ tọa độ góc cực của Leader (Fixed point in Leader's polar frame). Không sử dụng look-ahead, không có breadcrumb (lịch sử quỹ đạo trễ), không có virtual target.

---

## 3. Luật điều khiển
- **Mặt trượt sửa đổi tích hợp ước lượng nhiễu** (Trang 913, Eq. 29):
  $$s_{ik} = \begin{bmatrix} s_{ik,1} \\ s_{ik,2} \end{bmatrix} = C_1 e_{ik} + C_2 \dot{e}_{ik} + \hat{D}_{ik} \tag{29}$$
  với $C_1 = c_1 I_2, C_2 = c_2 I_2$ là các ma trận đường chéo hằng số dương ($c_1, c_2 > 0$).
- **Luật điều khiển Super-Twisting SMC tích hợp Disturbance Observer** (Trang 913, Eq. 32):
  $$u_k = (C_2 G_{ik})^{-1} \left[ -\alpha_k \sqrt{\|s_{ik}\|_2} \operatorname{sgn}(s_{ik}) - \int_0^t \xi_k \operatorname{sgn}(s_{ik}) dt - C_2 \dot{\hat{D}}_{ik} - C_1 \dot{e}_{ik} \right] \tag{32}$$
  trong đó:
  $$G_{ik} = \begin{bmatrix} \cos\theta_{ik} & r\sin\theta_{ik} \\ -\frac{\sin\theta_{ik}}{l_{ik}} & \frac{r\cos\theta_{ik}}{l_{ik}} \end{bmatrix} \tag{10}$$
  với $\theta_{ik} = \psi_{ik} + \theta_i - \theta_k$. Ma trận $G_{ik}$ khả nghịch khi $l_{ik} > 0$ vì $\det(G_{ik}) = r / l_{ik} \ne 0$.
  Vector dấu: $\operatorname{sgn}(s_{ik}) = [\operatorname{sgn}(s_{ik,1}), \operatorname{sgn}(s_{ik,2})]^T$.
- **Gains cụ thể sử dụng trong mô phỏng** (Trang 915, cột 1):
  $$\alpha_2 = \alpha_3 = 18, \quad \xi_2 = \xi_3 = 80, \quad C_1 = 1600 I_2, \quad C_2 = 78 I_2$$
  *(Lưu ý: Các gain $\alpha_k, \xi_k$ là hằng số cố định chọn bằng tay, **chưa phải gain thích nghi (Adaptive Gain)** như đề tài ASTC yêu cầu).*

---

## 4. Observer / Estimator
- **Loại Observer:** Linear Luenberger-type Disturbance Observer (thiết kế trên không gian trạng thái tuyến tính từng phần của mô hình sai số đội hình).
- **Phương trình Observer** (Trang 913, Eq. 25):
  $$\dot{p}_{ik} = -L_{ik} B_{ik,2} p_{ik} - L_{ik} \left( B_{ik,2} L_{ik} x_{ik} + A_{ik} x_{ik} + B_{ik,1} u_k \right) \tag{25a}$$
  $$\hat{D}_{ik} = p_{ik} + L_{ik} x_{ik} \tag{25b}$$
  trong đó:
  - Trạng thái hệ thống: $x_{ik} = [l_{ik}, \dot{l}_{ik}, \psi_{ik}, \dot{\psi}_{ik}]^T \in \mathbb{R}^4$.
  - Biến phụ của observer: $p_{ik} \in \mathbb{R}^2$ (dùng để tránh phải tính vi phân đạo hàm bậc hai).
  - Ma trận hệ thống (Eq. 14, Trang 911):
    $$A_{ik} = \begin{bmatrix} 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 0 \end{bmatrix}, \quad B_{ik,2} = \begin{bmatrix} 0 & 0 \\ 1 & 0 \\ 0 & 0 \\ 0 & 1 \end{bmatrix}, \quad B_{ik,1} = \begin{bmatrix} 0 & 0 \\ \cos\theta_{ik} & r\sin\theta_{ik} \\ 0 & 0 \\ -\frac{\sin\theta_{ik}}{l_{ik}} & \frac{r\cos\theta_{ik}}{l_{ik}} \end{bmatrix}$$
  - Ma trận gain của observer: $L_{ik} \in \mathbb{R}^{2 \times 4}$.
- **Gains observer cụ thể** (Trang 915, cột 1):
  $$L_{12} = L_{13} = \begin{bmatrix} 0 & 2 & 0 & 2 \\ 0 & 2 & 0 & 2 \end{bmatrix}$$
- **Quan hệ với EKF/bộ lọc khác:** **KHÔNG NÊU TRONG PAPER**. Tác giả giả định đo trực tiếp chính xác $x_{ik}$ và $\dot{x}_{ik}$, không đề cập đến việc phối hợp hay lọc qua EKF.

---

## 5. Chứng minh ổn định
- **Hàm Lyapunov:** Chuẩn Euclid bậc 1 của mặt trượt (Trang 912, Eq. 23 & Trang 913, Eq. 35):
  $$V = \|s_{ik}\|_2 \tag{23}$$
- **Đạo hàm Lyapunov** (Trang 914, Eq. 39):
  $$\dot{V} \le \left[ -\alpha_k \sqrt{\|s_{ik}\|_2} - \xi_k \int_0^t dt + \|C_2 + H_{ik}\|_\infty \epsilon_D \right] \frac{\|s_{ik}\|_1}{\|s_{ik}\|_2} \tag{39}$$
  với $H_{ik} = L_{ik} B_{ik,2}$.
- **Kết luận ổn định:** Ổn định tiệm cận (Asymptotically Stable, Theorem 1, Trang 913–914). Không chứng minh được hữu hạn thời gian (Finite-time) vì số hạng chặn trên của nhiễu chỉ suy biến dần khi $t \to \infty$.
- **Điều kiện ràng buộc Gain** (Trang 913, Eq. 34):
  $$\alpha_k > \|C_2 + H_{ik}\|_\infty \epsilon_D, \quad \xi_k > 0 \tag{34}$$
- **Luật chạy thật có khớp luật đã chứng minh không:**
  - Trong chứng minh, tác giả phải dựa vào Assumption 2 ($\dot{D}_{ik1} \approx 0$) để khử $\dot{D}_{ik1}$ trong đạo hàm sai số quan sát $\dot{e}_{Dik} = -H_{ik} e_{Dik}$ (Eq. 27).
  - Tuy nhiên, trong mô phỏng (Trang 914–915, Eq. 41–42), nhiễu $p(t) = 0.3\sin(2\pi t)$ biến thiên liên tục với tần số $1\text{ Hz}$, nên $\dot{D}_{ik1} \ne 0$. Do đó sai số thực tế không triệt tiêu hoàn toàn về 0 mà chỉ dao động quanh 0 (Figure 10, Trang 919).

---

## 6. Thông tin Leader
- **Cách thu nhận thông tin:** Follower biết trực tiếp vị trí $(x_i, y_i, \theta_i)$ và vận tốc $(v_i, \omega_i)$ của Leader (Trang 910, cột 2).
- **Phương thức truyền:** KHÔNG NÊU TRONG PAPER (mô phỏng dùng chung bộ nhớ).
- **Xử lý trễ, mất đo, mất leader:** KHÔNG NÊU TRONG PAPER. Bị bỏ qua hoàn toàn bằng giả thiết: "there are neither collisions nor communication delays" (Trang 910).

---

## 7. Vật cản và An toàn
- **Ai tránh vật cản:** KHÔNG NÊU TRONG PAPER. Không có bất kỳ vật cản nào trong các kịch bản nghiên cứu.
- **Follower có biết vật cản không:** KHÔNG NÊU TRONG PAPER.
- **Tránh va chạm giữa 2 xe:** KHÔNG NÊU TRONG PAPER. Coi như không xảy ra va chạm do giả thiết (Trang 910).

---

## 8. Thực nghiệm và Đánh giá định lượng
- **Mức triển khai:** `[MÔ PHỎNG]` hoàn toàn.
- **Tần số điều khiển / bước tích phân:** KHÔNG NÊU TRONG PAPER.
- **Kịch bản mô phỏng:** 3 robot (1 Leader + 2 Follower tạo đội hình tam giác):
  1. Chạy đường thẳng (Straight line, Figure 4, Trang 915).
  2. Chạy đường tròn (Circular trajectory, Figure 11, Trang 919).
  3. Chạy quỹ đạo chữ U (U-shape trajectory, Figure 12, Trang 919).
- **Tải / Nhiễu áp dụng:**
  - Biến thiên tham số quán tính/khối lượng giả lập: $\bar{\Delta} = 0.33 \times \operatorname{rand}(0,1) - 0.2$ (Eq. 40, Trang 914).
  - Nhiễu ngoài giả lập: $p_1(t) = 0.5\sin(2\pi t)$ (Leader, Eq. 41) và $p_2(t) = p_3(t) = 0.3\sin(2\pi t)$ (Followers, Eq. 42).
- **Ground truth:** Trạng thái giải tích chính xác từ tích phân mô phỏng.
- **Chỉ số và Kết quả số liệu:**
  - **KHÔNG CÓ BẢNG SỐ LIỆU ĐỊNH LƯỢNG NÀO** (không có bảng thống kê RMSE, Max Error hay Control Effort). Toàn bộ kết quả chỉ được trình bày qua đồ thị (Figure 5, 6, 7, 8, 9, 10).
  - *Quan sát trên đồ thị:* Phương pháp đề xuất (ST-SMC-DoB) đạt sai số xác lập nhỏ hơn và giảm rung lắc tín hiệu điều khiển (chattering) so với SMC-DoB và ST-SMC thuần (Figure 6–7, Trang 917).
- **Độ công bằng của Baseline:** Cả 3 phương pháp (ST-SMC-DoB, ST-SMC, SMC-DoB) dùng chung mặt trượt, nhưng việc tinh chỉnh gain cho baseline có tối ưu hay không thì KHÔNG NÊU TRONG PAPER.

---

## 9. Bảng phân tích phần cứng và Bằng chứng cải thiện

| Thiết bị | Xe nào | Dùng để làm gì | Có ablation không | Kết quả cải thiện (số liệu, trang) | Chi phí / Độ phức tạp | Kết luận |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Positioning sensor tại front castor** | Cả 2 xe | Đo vị trí $(x, y, \theta)$ | Không | KHÔNG NÊU TRONG PAPER (Chỉ nêu khái niệm lý thuyết tại Trang 909) | Khái niệm mô hình hóa | **CHƯA CHỨNG MINH** |
| **Động cơ DC truyền động độc lập** | Cả 2 xe | Tạo vận tốc và chuyển động | Không | KHÔNG NÊU TRONG PAPER (Mô phỏng phương trình vi phân) | Thành phần bắt buộc của robot vi sai | **CẦN** (Mặc định $H_0$) |
| **Module truyền thông không dây** | Leader $\to$ Follower | Truyền pose và vận tốc | Không | KHÔNG NÊU TRONG PAPER (Giả định truyền thông tức thời, không trễ) | Chưa thử nghiệm phần cứng | **CHƯA CHỨNG MINH** |
| **Camera / AprilTag** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **LiDAR** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong phạm vi bài) |
| **AGV thứ 2 thật** | Không có | Đội hình 3 xe | Không | 100% mô phỏng số | 0 USD (Mô phỏng máy tính) | **CHƯA CHỨNG MINH** |

- **Nhận xét cốt lõi về phần cứng:**
  Bài báo này **hoàn toàn là nghiên cứu mô phỏng lý thuyết**, không cung cấp bất kỳ bằng chứng thực nghiệm nào cho cấu hình phần cứng tối thiểu $H_0$ hay thiết bị mở rộng. Không thể dùng bài báo này làm minh chứng thực nghiệm để đòi hỏi thêm cảm biến (như LiDAR hay Camera).

---

## 10. Soi 8 Rủi ro Triển khai

| STT | Rủi ro | Trạng thái | Phân tích chi tiết và cách xử lý trong bài | Mức triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **a** | Vẩy đuôi/cắt góc khi leader xoay/rẽ gấp | **Không xử lý** | Follower bám góc phương vị cố định $\psi_{ik}^d$ và khoảng cách $l_{ik}^d$ so với tâm Leader (Eq. 6–7, Trang 910). Khi Leader quay tại chỗ hoặc rẽ gấp chữ U (Figure 12), Follower bị ép quét một góc quét lớn, không có cơ chế bám trễ theo vết bánh xe Leader. | `[MÔ PHỎNG]` |
| **b** | Nhiễu unmatched (hệ thiếu cơ cấu chấp hành) | **Có xử lý (bằng phép biến đổi tọa độ)** | Chuyển điểm quan tâm ra bánh trước xe Follower: $\bar{x}_k = x_k + r\cos\theta_k$ (Eq. 6, Trang 910). Phép dịch này làm ma trận điều khiển $G_{ik}$ vuông $2 \times 2$ với $\det(G_{ik}) = r/l_{ik} \ne 0$ (Eq. 10, Trang 911), đưa bậc tương đối về 1 và biến toàn bộ nhiễu thành matched disturbance. | `[MÔ PHỎNG]` |
| **c** | Bounded derivative & lọc vi phân vận tốc | **Không xử lý (dùng giả thiết mạnh)** | Đặt Assumption 2 coi $\dot{D}_{ik1} \approx 0$ (Trang 912) và Assumption 1 coi gia tốc bị chặn (Trang 911). Không có bộ lọc vi phân (differentiator/tracking differentiator) nào để lọc vận tốc hoặc gia tốc của Leader. | `[CHỈ LÝ THUYẾT]` |
| **d** | Tương tác giữa EKF và Disturbance Observer | **Không nêu** | Bài báo không sử dụng EKF; giả thiết các trạng thái tương đối $x_{ik}$ đo được hoàn hảo không có nhiễu Gaussian hay trễ. | `[CHỈ LÝ THUYẾT]` |
| **e** | Bão hòa cơ cấu chấp hành, windup | **Không xử lý** | Đồ thị đầu vào điều khiển (Figure 6–7, Trang 917) cho thấy gia tốc góc ban đầu vọt lố lên tới gần $15\text{ rad/s}^2$ và gia tốc dài lên tới $4\text{ m/s}^2$. Không có khâu bão hòa (saturation limiter) hay chống tích phân tràn (anti-windup) cho khâu tích phân của Super-Twisting. | `[MÔ PHỎNG]` |
| **f** | Nhiễu/mơ hồ pose từ marker/đo tương đối | **Không nêu** | Trạng thái khoảng cách và góc được tính thuần túy giải tích từ tọa độ tuyệt đối lý tưởng (Eq. 6–7, Trang 910). | `[CHỈ LÝ THUYẾT]` |
| **g** | Giới hạn tầm nhìn (FOV) & mất leader | **Không nêu** | Giả định hệ thống quan sát vô hạn, không có ràng buộc về góc nhìn hay khoảng cách tối đa giữa 2 xe. | `[CHỈ LÝ THUYẾT]` |
| **h** | Trễ/mất gói truyền thông | **Không xử lý (né tránh bằng giả thiết)** | Tuyên bố thẳng thừng tại Trang 910: "there are neither collisions nor communication delays". | `[CHỈ LÝ THUYẾT]` |

---

## 11. Điểm đáng học (Tối đa 3 kỹ thuật)

1. **Đưa trực tiếp ước lượng nhiễu vào định nghĩa mặt trượt (Extended Sliding Surface Design):**
   - *Cách làm:* Định nghĩa $s_{ik} = C_1 e_{ik} + C_2 \dot{e}_{ik} + \hat{D}_{ik}$ (Eq. 29, Trang 913) thay vì chỉ cộng bù $\hat{D}_{ik}$ ở đầu ra điều khiển. Khi đạo hàm mặt trượt $\dot{s}_{ik}$, thành phần $\dot{\hat{D}}_{ik}$ xuất hiện trực tiếp trong phương trình vi phân và được triệt tiêu hoàn toàn bởi số hạng $-C_2 \dot{\hat{D}}_{ik}$ trong luật điều khiển $u_k$ (Eq. 32).
   - *Điều kiện áp dụng:* Đạo hàm ước lượng nhiễu $\dot{\hat{D}}_{ik}$ phải tính được giải tích từ trạng thái observer mà không cần lấy đạo hàm số: $\dot{\hat{D}}_{ik} = -H_{ik}(\hat{D}_{ik} - D_{ik})$ (Eq. 36).
   - *Phần cứng tối thiểu:* Cấu hình $H_0$ (tính toán giải tích thuần túy trên vi điều khiển STM32 hoặc IPC).

2. **Dời điểm bám ra bánh trước (Front-Castor Shift) để triệt tiêu tính phi holonomic (Unmatched dynamics):**
   - *Cách làm:* Bám theo điểm $\bar{x}_k = x_k + r\cos\theta_k, \bar{y}_k = y_k + r\sin\theta_k$ (Eq. 6, Trang 910) với offset $r > 0$. Điều này làm ma trận phân phối điều khiển $G_{ik}$ luôn khả nghịch ($\det(G_{ik}) = r/l_{ik} \ne 0$), hóa giải hoàn toàn điểm kỳ dị toán học của robot vi sai khi tính nghịch đảo ma trận điều khiển.
   - *Điều kiện áp dụng:* Bán kính offset $r > 0$ và khoảng cách giữa 2 robot $l_{ik} > 0$.
   - *Phần cứng tối thiểu:* $H_0$ (thuần túy công thức phần mềm).

3. **Biến phụ $p_{ik}$ trong Observer để tránh vi phân gia tốc:**
   - *Cách làm:* Dùng $\hat{D}_{ik} = p_{ik} + L_{ik} x_{ik}$ với $\dot{p}_{ik}$ cập nhật theo sai số và tín hiệu điều khiển (Eq. 25, Trang 913), giúp ước lượng nhiễu động lực học mà không cần đo hay lấy vi phân gia tốc bậc hai $\ddot{l}_{ik}, \ddot{\psi}_{ik}$.
   - *Điều kiện áp dụng:* Cần đo hoặc ước lượng được trạng thái bậc một $x_{ik} = [l_{ik}, \dot{l}_{ik}, \psi_{ik}, \dot{\psi}_{ik}]^T$.
   - *Phần cứng tối thiểu:* $H_0$ (ước lượng từ encoder + IMU thông qua EKF).

---

## 12. Sai lầm / Bẫy cần tránh (Điểm yếu của bài báo)

1. **LỖI TOÁN HỌC NGHIÊM TRỌNG TRONG CHỌN GAIN CỦA BỘ QUAN SÁT (Observer Gain Trap):**
   - Ở Trang 913, tác giả yêu cầu: *"Select $L_{ik}$ so that all the eigenvalues of $H_{ik}$ are positive"* để đảm bảo sai số quan sát hội tụ số mũ về 0 ($\dot{e}_{Dik} = -H_{ik} e_{Dik}$).
   - Tuy nhiên, trong phần mô phỏng (Trang 915, cột 1), tác giả lại chọn:
     $$L_{12} = L_{13} = \begin{bmatrix} 0 & 2 & 0 & 2 \\ 0 & 2 & 0 & 2 \end{bmatrix}$$
   - Nhân với ma trận $B_{ik,2} = \begin{bmatrix} 0 & 0 \\ 1 & 0 \\ 0 & 0 \\ 0 & 1 \end{bmatrix}$ (từ Eq. 14, Trang 911), ta tính được:
     $$H_{ik} = L_{ik} B_{ik,2} = \begin{bmatrix} 2 & 2 \\ 2 & 2 \end{bmatrix}$$
   - Ma trận này có $\det(H_{ik}) = 2 \times 2 - 2 \times 2 = 0$! Trị riêng của nó là $\lambda_1 = 4$ và **$\lambda_2 = 0$**. Vì có một trị riêng bằng 0, ma trận $H_{ik}$ **không xác định dương**, sai số ước lượng theo hướng vector riêng tương ứng **không thể hội tụ về 0 theo hàm mũ**. Sự việc này xuất phát từ việc chọn thông số ma trận $L_{ik}$ trong bài báo, nhóm **không nên sao chép ma trận gain này mà cần chọn lại ma trận $L_{ik}$ sao cho $H_{ik}$ có toàn bộ trị riêng thực dương**.
2. **Gain Super-Twisting là gain cố định (Fixed Gain), chưa phải thích nghi (Adaptive):**
   - Tiêu đề bài báo là Super-Twisting nhưng các hệ số $\alpha_k = 18, \xi_k = 80$ (Trang 915) là các hằng số cố định rất lớn được chọn bằng tay (overestimated). Do không có luật thích nghi gain (adaptive law), tín hiệu điều khiển gia tốc ban đầu bị giật cực mạnh (vọt lố tới $15\text{ rad/s}^2$), dễ gây trượt bánh và bão hòa động cơ trong thực tế. Đề tài của nhóm hướng tới ASTC là chính xác để khắc phục nhược điểm này.
3. **Giả thiết "phi thực tế" về thông tin Leader và môi trường:**
   - Việc giả định "neither collisions nor communication delays" và follower "knows the position and velocity of the leader" biến bài toán thành bám quỹ đạo số thuần túy. Nếu nhóm viết bài báo Q1 mà giữ các giả thiết này mà không mô hình hóa trễ truyền thông hay mất dấu camera thì chắc chắn sẽ bị Reviewer từ chối.
4. **Không có bảng số liệu định lượng (No Quantitative Tables):**
   - Bài báo hoàn toàn không cung cấp bảng so sánh RMSE, Max Error, TV (Total Variation) hay RMS Control Effort mà chỉ dùng đồ thị trực quan. Bài báo của nhóm cần có các bảng số liệu chi tiết để đảm bảo tính thuyết phục khoa học.

---

## 13. Ba vị trí cần tự kiểm chứng đối chiếu với PDF

1. **Trang 910, cột 2, đoạn cuối mục "A leader–follower pair":** Đối chiếu 2 giả thiết lý tưởng: *(1) there are neither collisions nor communication delays; (2) the follower is well-known... obtain the position and velocity of the leader as well*.
2. **Trang 913, phương trình (29) & (32):** Đối chiếu công thức mặt trượt đưa $\hat{D}_{ik}$ vào $s_{ik}$ và sự xuất hiện của số hạng đạo hàm $-C_2 \dot{\hat{D}}_{ik}$ trong luật điều khiển $u_k$.
3. **Trang 915, cột 1, cuối mục "Platform" & Ma trận Gain $L_{12}$:** Đối chiếu thông số $L_{12} = L_{13} = \begin{bmatrix} 0 & 2 & 0 & 2 \\ 0 & 2 & 0 & 2 \end{bmatrix}$ để tự nhân lại với $B_{ik,2}$ kiểm tra lỗi trị riêng $\lambda = 0$.

