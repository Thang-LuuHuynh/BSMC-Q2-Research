# Phân Tích Paper: Leader–Follower Formation and Disturbance Rejection Control for Omnidirectional Mobile Robots

---

## 0. Thông tin chung
- **Tên bài báo:** Leader–Follower Formation and Disturbance Rejection Control for Omnidirectional Mobile Robots
- **Tác giả:** Mario Ramírez-Neria, Jaime González-Sierra, Rafal Madonski, Rodrigo Ramírez-Juárez, Eduardo Gamaliel Hernandez-Martinez, Guillermo Fernández-Anaya
- **Năm xuất bản:** 2023 (Published: 24 August 2023)
- **Nơi đăng:** *Robotics* (MDPI), Vol. 12, Iss. 5, 122. DOI: 10.3390/robotics12050122
- **Mức độ liên quan:** **Trung bình**.
- **Lý do:** Mặc dù đối tượng là robot đa hướng (Omnidirectional - holonomic 3 bậc tự do, khác AGV vi sai non-holonomic của đề tài), bài báo này là **bằng chứng thực nghiệm phòng lab hiếm hoi** triển khai thành công 2 robot thật bám Leader–Follower sử dụng bộ quan sát nhiễu GPIO + ADRC và hệ thống Motion Capture (VICON) làm ground truth.

---

## 1. Bài toán và Giả thiết
- **Mô hình robot:** Robot đa hướng 3 bánh xe omni (Omnidirectional mobile robot với 3 động cơ bố trí lệch nhau $120^\circ$, bánh xe lệch góc $\delta = \pi/6\text{ rad}$).
  - *Mô hình động lực học cấp hai* (Trang 3–4, Eq. 1–2) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
    $$M_s(q_s) \ddot{q}_s + C_s(q_s, \dot{q}_s) \dot{q}_s = B_s(q_s)\tau_s - F_{vs}(q_s)\dot{q}_s - F_{cs}(q_s, \dot{q}_s) - F_{es} \tag{1}$$
    $$\ddot{q}_s = M_s^{-1} B_s \tau_s + \psi_s, \quad s \in \{F, L\} \tag{2}$$
    với $q_s = [x_s, y_s, \theta_s]^T \in \mathbb{R}^3$ là vector tọa độ và góc hướng trong hệ quán tính; $\tau_s = [\tau_{s1}, \tau_{s2}, \tau_{s3}]^T$ là mô-men 3 động cơ bánh xe; $\psi_s = -M_s^{-1}[C_s \dot{q}_s + F_{vs}\dot{q}_s + F_{cs} + F_{es}]$ là tổng nhiễu gộp (ma sát nhớt, ma sát Coulomb, lực Coriolis và ngoại lực cản).
    Các ma trận thành phần (Trang 4) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
    $$M_s = \begin{bmatrix} m_s + \frac{3I_{ws}}{2r_s^2} & 0 & 0 \\ 0 & m_s + \frac{3I_{ws}}{2r_s^2} & 0 \\ 0 & 0 & I_{0s} + \frac{3I_{ws}D^2}{2r_s^2} \end{bmatrix}, \quad B_s = \frac{1}{r_s} \begin{bmatrix} -\sin(\delta + \theta_s) & -\sin(\delta - \theta_s) & \cos\theta_s \\ \cos(\delta + \theta_s) & -\cos(\delta - \theta_s) & \sin\theta_s \\ -D & -D & -D \end{bmatrix}$$
    với $m_s$ là khối lượng; $I_{0s}$ là quán tính robot; $I_{ws}$ là quán tính bánh xe; $r_s$ là bán kính bánh xe; $D$ là khoảng cách từ tâm robot đến mỗi bánh xe.
  - *Đặc tính hệ thống:* Robot đa hướng là hệ holonomic đầy đủ cơ cấu chấp hành (3 đầu vào mô-men $\tau_1, \tau_2, \tau_3$ điều khiển độc lập 3 bậc tự do $x, y, \theta$), **không bị ràng buộc phi holonomic** như AGV vi sai.
- **Nhiễu tác động ở đâu:** Nhiễu gộp $\psi_s$ đi thẳng vào phương trình gia tốc cấp hai $\ddot{q}_s$. Khi lập mô hình động lực học tương đối giữa Leader và Follower (Eq. 7–8, Trang 5), toàn bộ mô-men và động lực học Leader chuyển thành thành phần nhiễu gộp $\Psi_{LF}$ tác động lên kênh gia tốc sai số khoảng cách và góc $\ddot{\eta}_{LF} = [\ddot{d}_{LF}, \ddot{\alpha}_{LF}, \ddot{\theta}_F]^T$.
- **Các giả thiết "mạnh" (Strong Assumptions):**
  1. *Giả thiết đa thức Taylor về nhiễu (Assumption 1, Trang 6):* Tổng nhiễu $\Psi_L$ và $\Psi_{LF}$ có thể mô hình hóa bằng chuỗi Taylor bậc hữu hạn $(h-1)$, thỏa mãn $\frac{d^h}{dt^h}\Psi \approx 0$ (nghĩa là đạo hàm bậc cao của nhiễu triệt tiêu hoặc biến thiên rất chậm).
  2. *Đo lường vị trí/hướng hoàn hảo từ hệ thống bên ngoài:* Tọa độ $(x, y, \theta)$ của cả 2 xe được cung cấp tức thời và chính xác bởi dàn 10 camera VICON bên ngoài ở tần số 200 Hz (Trang 12–13).
  3. *Không trễ truyền thông:* Tín hiệu từ máy tính chủ điều khiển truyền xuống xe qua Bluetooth/ESP32 coi như trễ không đáng kể.

---

## 2. Mô hình sai số
- **Hệ quy chiếu (Frame):** Hệ quán tính toàn cục $X-Y$ kết hợp hệ tọa độ gắn trên thân Follower.
- **Điểm bám của Follower:**
  Khoảng cách $d_{LF}$ đo trực tiếp giữa tâm hình học Leader và tâm hình học Follower (Trang 4, Eq. 3a–3b) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$d_{LF} = \sqrt{(x_L - x_F)^2 + (y_L - y_F)^2} \tag{3a}$$
  $$\alpha_{LF} = \theta_F - \arctan\left(\frac{y_L - y_F}{x_L - x_F}\right) \tag{3b}$$
  với $d_{LF}$ là khoảng cách tương đối, $\alpha_{LF}$ là góc phương vị đội hình (formation angle) đo từ vector khoảng cách đến trục tọa độ cục bộ của Follower; $\theta_F$ là góc hướng tuyệt đối của Follower.
- **Vector sai số bám đội hình (Trang 7, Eq. 16):**
  $$e_\eta = \eta_{LF} - \eta^*(t) = \begin{bmatrix} d_{LF} - d^* \\ \alpha_{LF} - \alpha^* \\ \theta_F - \theta_F^* \end{bmatrix} \tag{16}$$
  với $d^*, \alpha^*, \theta_F^*$ là khoảng cách, góc tạo đội hình và góc hướng mong muốn cố định của Follower.
- **Động lực học sai số cấp hai** (Trang 7, Eq. 17) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\ddot{e}_\eta = \bar{A}_F \tau_F + \Psi_{LF} \tag{17}$$
  với $\bar{A}_F = A_F M_F^{-1} B_F$ là ma trận phân phối điều khiển khả nghịch ($3 \times 3$), và $\Psi_{LF}$ là vector tổng nhiễu gộp quy đổi.

---

## 3. Luật điều khiển
- **Luật điều khiển Active Disturbance Rejection Control (ADRC) cho Follower** (Trang 8, Eq. 21) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\tau_F = -\bar{A}_F^{-1} \left( K_{pF} e_\eta + K_{dF} \hat{e}_{2\eta} + \hat{z}_{1\eta} \right) \tag{21}$$
  trong đó:
  - $\bar{A}_F^{-1}$ là nghịch đảo ma trận phân phối điều khiển.
  - $K_{pF} = \operatorname{diag}(k_{p1F}, k_{p2F}, k_{p3F}) > 0$ là ma trận gain vị trí tỷ lệ.
  - $K_{dF} = \operatorname{diag}(k_{d1F}, k_{d2F}, k_{d3F}) > 0$ là ma trận gain đạo hàm vận tốc.
  - $\hat{e}_{2\eta}$ là ước lượng vận tốc sai số $\dot{e}_\eta$ sinh ra từ bộ quan sát GPIO (không cần lấy đạo hàm tín hiệu đo).
  - $\hat{z}_{1\eta}$ là ước lượng tổng nhiễu $\Psi_{LF}$ sinh ra từ bộ quan sát GPIO.
- **Tầng ánh xạ mô-men thành PWM trên vi điều khiển STM32** (Trang 12, Eq. 22) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\text{PWM}_i = 72.7802\tau_i + 10.917\operatorname{sgn}(\tau_i), \quad i = 1, 2, 3 \tag{22}$$
  trong đó số hạng thứ hai ($+10.917\operatorname{sgn}$) dùng để bù vùng chết (deadzone) của hộp số động cơ.
- **Gains cụ thể sử dụng trong thực nghiệm** (Trang 9, 13):
  - Tầng quan sát GPIO: Bố trí cực Hurwitz với tần số cắt $w_{0\eta} = [15, 15, 15]\text{ rad/s}$, hệ số tắt dần $z_{0\eta} = [0.8, 0.8, 0.8]$, vị trí cực thực $p_{0\eta} = [10, 10, 10]$.
  - Tầng điều khiển ADRC: $K_{pF} = \operatorname{diag}(25, 25, 25), K_{dF} = \operatorname{diag}(10, 10, 10)$.
  - Giới hạn mô-men bão hòa: $\tau \in [-1.4, 1.4]\text{ N}\cdot\text{m}$.

---

## 4. Observer / Estimator
- **Loại Observer:** Generalized Proportional Integral Observer (GPIO) mở rộng bậc 3 (Trang 8, Eq. 18–19).
- **Phương trình Observer cho Follower** (Trang 8, Eq. 19) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\dot{\hat{e}}_{1\eta} = \hat{e}_{2\eta} + \Lambda_{2F}(e_\eta - \hat{e}_{1\eta})$$
  $$\dot{\hat{e}}_{2\eta} = \bar{A}_F \tau_F + \hat{z}_{1\eta} + \Lambda_{1F}(e_\eta - \hat{e}_{1\eta})$$
  $$\dot{\hat{z}}_{1\eta} = \Lambda_{0F}(e_\eta - \hat{e}_{1\eta})$$
  trong đó:
  - $\hat{e}_{1\eta}$ là ước lượng sai số tư thế $e_\eta$.
  - $\hat{e}_{2\eta}$ là ước lượng vận tốc sai số $\dot{e}_\eta$.
  - $\hat{z}_{1\eta}$ là ước lượng tổng nhiễu gộp $\Psi_{LF}$.
- **Tính toán Ma trận Gain Observer theo đa thức Hurwitz** (Trang 8):
  $$\Lambda_{2F} = 2Z_{O\eta} W_{O\eta} + P_{O\eta}$$
  $$\Lambda_{1F} = 2P_{O\eta} Z_{O\eta} W_{O\eta} + W_{O\eta}^2$$
  $$\Lambda_{0F} = P_{O\eta} W_{O\eta}^2$$
  với các ma trận đường chéo $Z_{O\eta}, P_{O\eta}, W_{O\eta} > 0$.
- **Quan hệ với EKF/lọc khác:** GPIO hoạt động độc lập như một bộ lọc trạng thái kiêm quan sát nhiễu từ tín hiệu vị trí đo được; trong thực nghiệm, vận tốc để vẽ đồ thị đối chứng được tính qua đạo hàm kết hợp bộ lọc thông thấp Butterworth bậc 1 tần số cắt $12\pi\text{ rad/s}$ (Trang 14).

---

## 5. Chứng minh ổn định
- **Hàm Lyapunov:** Dạng toàn phương sai số trạng thái mở rộng (Trang 7, Theorem 1):
  $$V_L = e_L^T P_L e_L, \quad P_L = P_L^T > 0$$
- **Đạo hàm Lyapunov:**
  $$\dot{V}_L = e_L^T (P_L \hat{A}_L + \hat{A}_L^T P_L)e_L + 2e_L^T P_L \Gamma_L(\tilde{e}_{2L}, \tilde{z}_{1L})$$
  Vì $\hat{A}_L$ là ma trận Hurwitz, $P_L \hat{A}_L + \hat{A}_L^T P_L = -Q_L < 0$. Khi sai số quan sát $\Gamma_L$ hội tụ về 0, $\dot{V}_L < -\lambda_{\min}(Q_L)\|e_L\|^2 < 0$.
- **Kết luận:** Hệ thống đạt ổn định tiệm cận (Asymptotic Stability, $\lim_{t\to\infty} e_\eta = 0$).
- **Tính nhất quán giữa lý thuyết và thực nghiệm:** Trong lý thuyết, đạo hàm bậc cao của nhiễu giả định $\dot{r} \approx 0$ (Assumption 1), nhưng trên thực tế khi robot đi lên dốc $10^\circ$, thành phần trọng lực thay đổi dạng hàm nấc khiến sai số ước lượng nhiễu dao động xác lập quanh 0 chứ không triệt tiêu tuyệt đối (Figure 16, 21).

---

## 6. Thông tin Leader
- **Cách thu nhận thông tin:** Không có truyền thông trực tiếp giữa 2 robot! Cả 2 robot đều được dàn camera VICON trên trần đo tọa độ tuyệt đối $(x_L, y_L, \theta_L)$ và $(x_F, y_F, \theta_F)$ rồi truyền về máy tính chủ MATLAB (Trang 12–13).
- **Phương thức truyền:** Máy tính chủ tính toán lệnh điều khiển từ dữ liệu VICON rồi bắn lệnh mô-men qua Bluetooth tới ESP32 trên từng xe (Trang 12).
- **Xử lý trễ, mất đo, mất leader:** KHÔNG NÊU TRONG PAPER. Nếu marker bị che khuất khỏi tầm nhìn VICON, hệ thống sẽ mất hoàn toàn thông tin bám.

---

## 7. Vật cản và An toàn
- **Ai tránh vật cản:** KHÔNG NÊU TRONG PAPER. Không có bất kỳ vật cản nào trong không gian thử nghiệm $5 \times 4\text{ m}^2$.
- **Follower có biết vật cản không:** KHÔNG NÊU TRONG PAPER.
- **Tránh va chạm giữa 2 xe:** Duy trì thông qua khoảng cách mong muốn $d^* = 0.4\text{ m}$. Không có tầng an toàn (Safety layer) hay cơ cấu ngắt va chạm tự động trên xe.

---

## 8. Thực nghiệm và Đánh giá định lượng
- **Mức triển khai:** `[THỰC NGHIỆM PHÒNG LAB]`.
- **Tần số điều khiển:** Hệ thống camera VICON lấy mẫu ở **200 Hz (chu kỳ 5 ms)** (Trang 12).
- **Kịch bản thực nghiệm:** 2 xe omni thật chạy trong phòng lab $5 \times 4\text{ m}^2$:
  - *Case study 1 (Mặt phẳng ngang):* Leader chạy đường tròn bán kính $0.5\text{ m}$, Follower giữ $d^* = 0.4\text{ m}, \alpha^* = \pi/4\text{ rad}, \theta_F^* = 0\text{ rad}$ (Trang 13).
  - *Case study 2 (Nhiễu mặt phẳng nghiêng):* Robot chạy qua một tấm ván nghiêng góc $10^\circ$ trong khoảng thời gian $t \in [5, 28]\text{ s}$ (Figure 8 & Figure 15, Trang 16–17) để tạo thành phần trọng lực bất định $m g \sin(10^\circ)$.
- **Ground truth:** Dàn 10 camera hồng ngoại VICON Bonita, độ chính xác $0.5\text{ mm}$ (Trang 12).
- **Chỉ số và Kết quả số liệu:**
  - Bài báo sử dụng chỉ số tích phân bình phương sai số $J(e_d, e_\alpha, e_\theta) = \int_0^t (e_d^2 + e_\alpha^2 + e_\theta^2) dt$ và tích phân năng lượng mô-men $J(\tau) = \int_0^t \sum \tau_i^2 dt$ (Trang 11–12).
  - **Không có bảng số liệu RMS dạng số cụ thể trong bài báo**, toàn bộ thể hiện qua đồ thị tích phân năng lượng $J$ (Figure 6, Figure 7, Figure 20).
  - *Kết quả định tính:* Bộ quan sát GPIO cho sai số tích phân $J(e)$ nhỏ hơn Sliding Mode Observer (SMO) trong mô phỏng (Figure 6), nhưng tiêu tốn năng lượng mô-men lớn hơn do gain quan sát cao sinh ra dao động tần số cao (Figure 7, 12, 17).
- **Độ công bằng của Baseline:** Trong mô phỏng so sánh giữa GPIO và SMO, các cực của SMO được thiết kế tương đương, nhưng chi tiết thông số SMO không được trình bày chi tiết.

---

## 9. Bảng phân tích phần cứng và Bằng chứng cải thiện

| Thiết bị | Xe nào | Dùng để làm gì | Có ablation không | Kết quả cải thiện (số liệu, trang) | Chi phí / Độ phức tạp | Kết luận |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hệ thống camera trần VICON (10 camera Bonita)** | Cả 2 xe | Đo vị trí, góc $(x, y, \theta)$ toàn cục ở 200 Hz | **Không** (chỉ dùng duy nhất VICON làm nguồn đo, không so sánh có/không có) | KHÔNG NÊU TRONG PAPER (Không có ablation) | Rất đắt tiền (> 20.000 USD), chỉ dùng trong phòng lab | **CHƯA CHỨNG MINH** (cho xe tự hành độc lập) |
| **Động cơ Pololu 37D + Encoder 64 CPR** | Cả 2 xe | Truyền động 3 bánh omni độc lập | Không | KHÔNG NÊU TRONG PAPER | Phần cứng cơ bản ($H_0$) | **CẦN** (Mặc định) |
| **Board STM32F4 Discovery** | Cả 2 xe | Xuất PWM và bù deadzone hộp số (Eq. 22) | Không | KHÔNG NÊU TRONG PAPER | Giá rẻ (~20 USD), độ phức tạp thấp | **CẦN** (Tầng thấp $H_0$) |
| **Module ESP32 (Bluetooth)** | Cả 2 xe | Nhận lệnh điều khiển mô-men từ máy tính chủ | Không | KHÔNG NÊU TRONG PAPER | Giá rẻ (~5 USD), độ trễ thấp | **CẦN** (nếu tính toán ngoài xe) |
| **LiDAR trên xe** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong bài này) |
| **Camera trên xe (onboard)** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong bài này) |
| **Xe thứ 2 thật** | Xe Follower | Kiểm chứng thuật toán bám 2 xe thật | **Không** (không so sánh với leader ảo) | Thực nghiệm chạy được 2 xe thật giữ khoảng cách 0.4 m | Tốn gấp đôi chi phí chế tạo robot | **CHƯA CHỨNG MINH** (về mặt ablation so với virtual leader) |

- **Nhận xét cốt lõi về phần cứng:**
  Bài báo này minh chứng rằng: **Để kiểm chứng thuật toán điều khiển động lực học và bộ quan sát nhiễu (GPIO/NDO) trên robot thật trong phòng lab, hoàn toàn có thể dùng hệ thống đo ngoài (VICON mocap) và máy tính ngoài truyền Bluetooth xuống STM32 mà KHÔNG CẦN trang bị camera hay LiDAR đắt tiền trên xe!** Tuy nhiên, do dùng VICON 100%, bài báo **hoàn toàn không có bằng chứng cải thiện (Ablation)** cho bất kỳ cảm biến trên xe nào.

---

## 10. Soi 8 Rủi ro Triển khai

| STT | Rủi ro | Trạng thái | Phân tích chi tiết và cách xử lý trong bài | Mức triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **a** | Vẩy đuôi/cắt góc khi leader xoay/rẽ gấp | **Không xử lý (không áp dụng)** | Robot là hệ đa hướng (Omnidirectional), có thể di chuyển tịnh tiến theo bất kỳ hướng nào mà không cần quay thân xe, nên không bị hiện tượng vẩy đuôi non-holonomic như AGV vi sai. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **b** | Nhiễu unmatched (hệ thiếu cơ cấu chấp hành) | **Không áp dụng** | Robot đa hướng 3 bánh có 3 động cơ độc lập cho 3 bậc tự do ($x, y, \theta$), ma trận $B_s$ luôn vuông và khả nghịch ($\det(B_s) \ne 0$), nên hệ thống hoàn toàn matched. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **c** | Bounded derivative & lọc vi phân vận tốc | **Có xử lý (bằng GPIO)** | Tác giả không dùng vi phân số thô từ vị trí VICON để đưa vào bộ điều khiển, mà dùng trạng thái mở rộng $\hat{e}_{2\eta}$ từ GPIO (Eq. 21). Riêng tín hiệu vận tốc để vẽ đồ thị được lọc qua bộ lọc thông thấp Butterworth bậc 1 ($12\pi\text{ rad/s}$) (Trang 14). | `[THỰC NGHIỆM PHÒNG LAB]` |
| **d** | Tương tác giữa EKF và Disturbance Observer | **Không nêu** | Hệ thống không sử dụng EKF; vị trí lấy trực tiếp từ VICON với sai số cực nhỏ ($0.5\text{ mm}$). | `[THỰC NGHIỆM PHÒNG LAB]` |
| **e** | Bão hòa cơ cấu chấp hành, windup | **Có xử lý một phần** | Mô-men động cơ được giới hạn bão hòa cứng tại $\tau \in [-1.4, 1.4]\text{ N}\cdot\text{m}$ (Trang 14). Đồ thị Figure 12 cho thấy tín hiệu chạm ngưỡng bão hòa ở giai đoạn đầu khi sai số lớn. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **f** | Nhiễu/mơ hồ pose từ marker/đo tương đối | **Không áp dụng (dùng VICON)** | Dùng pattern nhiều marker phản xạ hồng ngoại gắn trên khung xe, phần mềm TRACKER nhận dạng mẫu hình học 3D nên không bị hiện tượng mơ hồ góc/khoảng cách như marker đơn AprilTag. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **g** | Giới hạn tầm nhìn (FOV) & mất leader | **Không áp dụng** | Dàn 10 camera VICON bao phủ toàn bộ không gian phòng lab $5 \times 4\text{ m}^2$, không có góc chết FOV. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **h** | Trễ/mất gói truyền thông | **Không xử lý** | Dùng Bluetooth thông thường qua ESP32. Đồ thị điều khiển có rung lắc tần số cao (Figure 12, 17) một phần do gain cao và jitter truyền thông Bluetooth. | `[THỰC NGHIỆM PHÒNG LAB]` |

---

## 11. Điểm đáng học (Tối đa 3 kỹ thuật)

1. **Khâu bù vùng chết động cơ (Deadzone Compensation) trên STM32:**
   - *Cách làm:* Tác giả thực nghiệm xây dựng hàm chuyển đổi thực nghiệm từ mô-men mong muốn $\tau_i$ sang giá trị PWM (Trang 12, Eq. 22) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
     $$\text{PWM}_i = 72.7802\tau_i + 10.917\operatorname{sign}(\tau_i)$$
     Số hạng $10.917\operatorname{sign}(\tau_i)$ đóng vai trò mồi áp để vượt qua ma sát tĩnh và khe hở bánh răng của hộp giảm tốc tỉ số truyền lớn (1:70).
   - *Ứng dụng cho nhóm:* Nhóm có thể áp dụng trực tiếp kỹ thuật mồi PWM này vào firmware STM32 của Thắng khi chạy tầng điều khiển mô-men/tốc độ động cơ, giúp loại bỏ hiện tượng trễ đáp ứng khi đảo chiều quay.
   - *Phần cứng tối thiểu:* Cấu hình $H_0$ (lập trình trong timer PWM của STM32).

2. **Thiết kế kịch bản thực nghiệm mặt sàn nghiêng $10^\circ$ để tạo nhiễu trọng lực thật:**
   - *Cách làm:* Thay vì chỉ thêm nhiễu giả lập trên máy tính, tác giả cho robot chạy từ mặt sàn phẳng lên một tấm ván nghiêng $10^\circ$ (Figure 8 & 15, Trang 16–17). Khi đi lên dốc, thành phần trọng lực $m g \sin(10^\circ)$ tác động tức thời như một nhiễu bậc thang (step disturbance) tác động lên robot.
   - *Ứng dụng cho nhóm:* Đây là một kịch bản thực nghiệm xuất sắc và chi phí cực rẻ (chỉ cần một tấm ván nghiêng trong phòng lab) để chứng minh tính bền vững của bộ quan sát nhiễu NDO và bộ điều khiển ASTC khi có ngoại lực cản thật, rất thuyết phục Reviewer.
   - *Phần cứng tối thiểu:* Tấm ván gỗ/dốc nghiêng trong lab, không tốn chi phí cảm biến.

3. **Cấu trúc GPIO ước lượng đồng thời vận tốc và tổng nhiễu gộp:**
   - *Cách làm:* Sử dụng GPIO bậc 3 (Eq. 19, Trang 8) để lấy đạo hàm trơn $\hat{e}_{2\eta}$ thay vì vi phân số tín hiệu đo vị trí, đồng thời ước lượng trực tiếp tổng nhiễu $\hat{z}_{1\eta}$.
   - *Phần cứng tối thiểu:* Tính toán được trên IPC hoặc vi điều khiển tốc độ cao.

---

## 12. Sai lầm / Bẫy cần tránh (Điểm yếu của bài báo)

1. **Phụ thuộc 100% vào hạ tầng đắt tiền (VICON Mocap System):**
   - Robot không hề có khả năng tự hành độc lập vì không có bất kỳ cảm biến nào trên thân xe (onboard sensors). Toàn bộ vị trí dựa vào dàn 10 camera VICON gắn trần trị giá hàng chục nghìn USD và máy tính chủ xử lý. Nếu đưa robot ra khỏi phòng lab hoặc mất tín hiệu VICON, hệ thống lập tức sụp đổ. Nhóm sinh viên không nên thiết kế bài báo hội nghị phụ thuộc hoàn toàn vào mocap nếu mục tiêu là AGV tự hành độc lập.
2. **Gain Observer quá cao gây dao động tần số cao trên tín hiệu mô-men:**
   - Để đạt độ bám chính xác cao, tác giả đặt tần số dải thông observer lên tới $\omega_0 = 15\text{ rad/s}$. Đồ thị mô-men thực nghiệm (Figure 12, 17, Trang 14, 17) bị rung lắc tần số cao rất dữ dội (chattering-like oscillations), làm động cơ nóng và tiêu hao năng lượng lớn (Figure 7, 20).
   - *Bài học cho nhóm:* Khi thiết kế NDO-ASTC, cần cân bằng giữa tốc độ hội tụ của NDO và dải thông của động cơ; không nên đẩy gain observer lên quá cao làm khuếch đại nhiễu đo.
3. **Mô hình không thể chuyển giao trực tiếp cho AGV vi sai:**
   - Robot omni có 3 bậc tự do điều khiển trực tiếp, không có điểm kỳ dị vận tốc góc như AGV vi sai. Nhóm không được lấy nguyên si ma trận phân phối điều khiển hay phương trình động lực học tương đối của bài báo này áp cho AGV differential-drive.

---

## 13. Ba vị trí cần tự kiểm chứng đối chiếu với PDF

1. **Trang 3–4, phương trình (1) & (2):** Đối chiếu mô hình động lực học cấp hai của robot đa hướng 3 bánh xe omni có ma sát nhớt, ma sát Coulomb và lực Coriolis.
2. **Trang 8, phương trình (19) & (21):** Kiểm tra cấu trúc phương trình trạng thái của bộ quan sát GPIO và luật điều khiển ADRC cho Follower.
3. **Trang 12, phương trình (22) và Mục 5.2:** Đối chiếu công thức bù deadzone mô-men sang PWM trên STM32 và mô tả dàn 10 camera hồng ngoại VICON Bonita indoor.

