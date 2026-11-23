# Phân Tích Paper: Leader–Follower Approach for Non-Holonomic Mobile Robots Based on Extended Kalman Filter Sensor Data Fusion and Extended On-Board Camera Perception Controlled with Behavior Tree

---

## 0. Thông tin chung
- **Tên bài báo:** Leader–Follower Approach for Non-Holonomic Mobile Robots Based on Extended Kalman Filter Sensor Data Fusion and Extended On-Board Camera Perception Controlled with Behavior Tree
- **Tác giả:** Arpit Joon, Wojciech Kowalczyk
- **Năm xuất bản:** 2023 (Published: 1 November 2023)
- **Nơi đăng:** *Sensors* (MDPI), Vol. 23, Iss. 21, 8886. DOI: 10.3390/s23218886
- **Mức độ liên quan:** **Cao**.
- **Lý do:** Bài báo giải quyết trực tiếp bài toán tầng nhận thức (Perception) và hợp nhất dữ liệu cảm biến (Sensor Fusion qua EKF) giữa Camera/Marker, IMU 9 trục và Encoder trên hệ thống 2 robot vi sai thật (Leader–Follower), cung cấp bằng chứng thực nghiệm quan trọng để đánh giá giả thuyết phần cứng Camera/Marker so với cấu hình tối thiểu $H_0$.

---

## 1. Bài toán và Giả thiết
- **Mô hình robot:** 2 robot vi sai bánh xe phi holonomic (Differentially-driven non-holonomic mobile robots).
  - *Mô hình động học bánh vi sai* (Trang 12–13, Eq. 47) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
    $$\begin{bmatrix} \dot{x}_i \\ \dot{y}_i \\ \dot{\theta}_i \end{bmatrix} = \begin{bmatrix} \cos\theta_i & 0 \\ \sin\theta_i & 0 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} v_i \\ \omega_i \end{bmatrix}, \quad i \in \{1, 2\} \tag{47}$$
    với $i=1$ là Leader, $i=2$ là Follower; $u_i = [v_i, \omega_i]^T$ là vận tốc dài và vận tốc góc điều khiển (mô hình thuần động học Kinematic, **không mô hình hóa tầng động lực học mô-men/dòng điện**).
  - *Ràng buộc cơ học:* Vận tốc bị giới hạn vật lý: $v \in [-0.8, 0.8]\text{ m/s}$, $\omega \in [-0.2, 0.2]\text{ rad/s}$ (Trang 14).
- **Nhiễu tác động ở đâu:**
  - Nhiễu đo lường cảm biến: Trôi dạt tích phân odometry của encoder (Odometry drift), nhiễu con quay hồi chuyển và gia tốc kế IMU MPU9255, nhiễu bắt góc và khoảng cách marker ArUco do rung lắc và sai số dán nhãn marker (Trang 14).
  - Nhiễu quá trình (Process noise): Trượt bánh xe vi sai trên mặt sàn phòng lab được mô hình hóa dưới dạng nhiễu Gaussian $w(k) \sim \mathcal{N}(0, Q(k))$ trong EKF (Trang 10, Eq. 22).
- **Các giả thiết:**
  1. *Mặt sàn phẳng không vật cản:* Thí nghiệm tiến hành trong phòng lab kín không có vật cản (Trang 14: *"The experiments with real robots are performed in an environment without obstacles"*).
  2. *Độ chiếu sáng đủ để nhận dạng quang học:* Camera RealSense luôn phát hiện được ArUco marker khi marker nằm trong tầm quan sát ($0.3\text{ m} \le d \le 3.0\text{ m}$) (Trang 3).
  3. *Mạng không dây ổn định:* Cả 2 robot và PC chủ kết nối cùng mạng Wi-Fi cục bộ để đồng bộ ROS master/slave (Trang 14).

---

## 2. Mô hình sai số
- **Hệ quy chiếu (Frame):** Hệ tọa độ quán tính toàn cục (Global frame) kết hợp hệ tọa độ gắn trên thân robot (Robot-fixed frame).
- **Điểm bám của Follower:**
  Follower bám theo một độ lệch vị trí cố định $[d_{2x}, d_{2y}]^T$ so với vị trí Leader (Trang 13, Eq. 49–51) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$x_{2d} = x_1 + d_{2x}, \quad y_{2d} = y_1 + d_{2y}, \quad \theta_{2d} = \theta_1 \tag{49–50}$$
  với $d_{2x} = 0.5\text{ m}, d_{2y} = 0\text{ m}$ (Follower bám sau Leader $0.5\text{ m}$).
  Sai số trong hệ tọa độ thân xe Follower:
  $$\begin{bmatrix} e_{ix} \\ e_{iy} \\ e_{i\theta} \end{bmatrix} = \begin{bmatrix} \cos\theta_i & \sin\theta_i & 0 \\ -\sin\theta_i & \cos\theta_i & 0 \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x_{id} - x_i \\ y_{id} - y_i \\ \theta_{id} - \theta_i \end{bmatrix} \tag{52}$$
- **Xử lý góc nhìn hẹp của Camera (Rotating Platform):**
  Camera Intel RealSense D435 được gắn trên một trục xoay độc lập điều khiển bằng động cơ servo Dynamixel AX-12A (độ phân giải $0.29^\circ$). Góc xoay camera $\theta_c$ được điều khiển độc lập bằng bộ điều khiển PID (Eq. 45–46, Trang 12) để camera luôn chĩa thẳng vào tâm marker của Leader, giúp mở rộng trường nhìn (FOV) hiệu dụng từ góc cố định lên tới $300^\circ$.

---

## 3. Luật điều khiển
- **Thuật toán điều khiển bám quỹ đạo VFO (Vector Field Orientation / Samson-type Kinematic Controller)** (Trang 13, Eq. 53) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  Áp dụng thuật toán bám phi tuyến kinh điển của de Wit, Khennouf, Samson, Sordalen (1994):
  $$v_i = v_{i-1} \cos e_{i\theta} + k_1 e_{ix} \tag{53a}$$
  $$\omega_i = \omega_{i-1} + k_2 \operatorname{sgn}(v_{i-1}) e_{iy} + k_3 e_{i\theta} \tag{53b}$$
  với $v_{i-1}, \omega_{i-1}$ là vận tốc của xe đi trước (với Leader thì là Virtual Leader; với Follower thì là Leader); $k_1, k_2, k_3 > 0$ là các hệ số gain điều khiển.
  Hàm dấu: $\operatorname{sgn}(\xi) = 1$ nếu $\xi > 0$, $-1$ nếu $\xi < 0$, $0$ nếu $\xi = 0$.
- **Gains cụ thể sử dụng trong thực nghiệm** (Trang 14, Mục 7):
  - Bộ điều khiển Leader (bám Virtual Leader): $k_1 = 0.15, k_2 = 2.0, k_3 = 2.0$.
  - Bộ điều khiển Follower (bám Leader): $k_1 = 0.25, k_2 = 1.5, k_3 = 1.5$.
  *(Các gain này được tinh chỉnh bằng tay trong thực nghiệm).*

---

## 4. Observer / Estimator (Cấu trúc Hợp nhất EKF)
- **Hệ thống gồm 3 bộ lọc EKF chạy đồng thời** (Trang 9–11, Figure 9 & 10):
  1. *EKF trên Leader:* Hợp nhất dữ liệu Encoder bánh xe + IMU MPU9255 để ước lượng vị trí tuyệt đối $(x_1, y_1, \theta_1, v_1, \omega_1)$ trong hệ toàn cục.
  2. *EKF 1 trên Follower (Self-localization):* Hợp nhất Encoder + IMU MPU9255 + Landmark ArUco cố định trên tường để ước lượng pose của Follower $(x_2, y_2, \theta_2, v_2, \omega_2)$.
  3. *EKF 2 trên Follower (Leader-tracking):* Nhận pose tương đối từ Camera đo tháp ArUco trên Leader $(z_{\text{marker}}, x_{\text{marker}}, \theta_R')$ kết hợp góc xoay servo $\theta_c$ để dự đoán và lọc vị trí Leader $(x_1, y_1, \theta_1)$ (Figure 10b).
- **Mô hình trạng thái rời rạc EKF** (Trang 9–10, Eq. 20–21) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$X(k) = \begin{bmatrix} x_i(k-1) + v_i(k)\Delta t \cos\theta_i(k-1) \\ y_i(k-1) + v_i(k)\Delta t \sin\theta_i(k-1) \\ \theta_i(k-1) + \omega_i(k)\Delta t \\ v_i(k-1) \\ \omega_i(k-1) \end{bmatrix} \tag{21}$$
  Ma trận Jacobian tuyến tính hóa $F(k) = \left. \frac{\partial f}{\partial X} \right|_{\hat{X}^-}$:
  $$F(k) = \begin{bmatrix} 1 & 0 & -v_i(k)\Delta t \sin\theta_i(k) & \Delta t \cos\theta_i(k) & 0 \\ 0 & 1 & v_i(k)\Delta t \cos\theta_i(k) & \Delta t \sin\theta_i(k) & 0 \\ 0 & 0 & 1 & 0 & \Delta t \\ 0 & 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 0 & 1 \end{bmatrix} \tag{25}$$
- **Xử lý trung bình diện tích khi thấy 2 Marker đồng thời (Shoelace Formula):**
  Tháp cuboid trên Leader có 4 marker (kích thước $6 \times 6\text{ cm}$). Khi xe vào cua, camera có thể nhìn thấy đồng thời 2 marker ở 2 mặt vuông góc. Tác giả tính diện tích pixel $a_i$ của từng marker qua công thức Shoelace (Eq. 10, Trang 7) và lấy trung bình có trọng số diện tích (Eq. 18, Trang 8) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:
  $$\vec{t}_{\text{cam}}^{\text{tag}} = \frac{1}{A} \sum_{i=1}^{N_m} a_i \vec{t}_{\text{cam} i}^{\text{tag}}, \quad A = \sum a_i \tag{18}$$
  giúp triệt tiêu hiện tượng nhảy cóc vị trí khi chuyển vùng nhìn giữa các mặt marker.

---

## 5. Chứng minh ổn định
- Bài báo kế thừa trực tiếp chứng minh ổn định của thuật toán VFO từ tài liệu tham khảo [30] (de Wit et al., 1994).
- Hàm Lyapunov dựa trên sai số động học tư thế $e_{ix}, e_{iy}, e_{i\theta}$.
- **Kết luận:** Ổn định tiệm cận về 0 trong điều kiện vận tốc Leader không đổi dấu ($v_{i-1} > 0$).
- Tuy nhiên, bài báo **không chứng minh ổn định kép giữa vòng lọc EKF và bộ điều khiển VFO** (xem việc ước lượng trạng thái của EKF là độc lập theo nguyên lý tách rời Separation Principle).

---

## 6. Thông tin Leader
- **Cách thu nhận thông tin:** Follower sử dụng Camera Intel RealSense D435 nhận dạng tháp 4 marker ArUco gắn trên Leader để tính khoảng cách và hướng tương đối (Trang 6–9).
- **Xử lý trễ, mất đo, mất leader:**
  - Khi camera tạm thời mất dấu marker (Figure 12d, giá trị về 0 trong thời gian ngắn), bộ lọc EKF tự động duy trì bước dự đoán (Prediction Step, Eq. 26–27) dựa trên mô hình động học và vận tốc đo được từ bánh xe, giữ cho vị trí ước lượng không bị đứt đoạn.
  - Trục xoay servo camera độc lập (1-DOF) được điều khiển để luôn quay theo góc dự đoán của Leader, chủ động mở rộng trường nhìn và ngăn chặn việc Leader chạy ra khỏi khung hình camera.

---

## 7. Vật cản và An toàn
- **Ai tránh vật cản:** KHÔNG NÊU TRONG PAPER. Thí nghiệm thực hiện trong không gian hoàn toàn không có vật cản (Trang 14).
- **Follower có biết vật cản không:** KHÔNG NÊU TRONG PAPER.
- **Tránh va chạm giữa 2 xe:** Duy trì khoảng cách hình học cố định $d_{2x} = 0.5\text{ m}$. Không có cảm biến an toàn (LiDAR, sonar hay bumper) phát hiện vật cản đột xuất.

---

## 8. Thực nghiệm và Đánh giá định lượng
- **Mức triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` trên 2 robot vi sai thật chạy ROS Noetic / Ubuntu 20.04 (Trang 14).
- **Tần số điều khiển:** ROS nodes giao tiếp qua Wi-Fi; chu kỳ lấy mẫu encoder và IMU tương đương thời gian thực (Trang 11, 14).
- **Kịch bản thực nghiệm:**
  - *Thí nghiệm 1 (75 giây, Trang 14–15):* Leader bám quỹ đạo hình sin ảo; Follower bám theo Leader dùng Camera ArUco + EKF (trục xoay camera luôn khóa mục tiêu Leader). Không dùng Landmark trên tường.
  - *Thí nghiệm 2 (40 giây, Trang 16–17):* Tích hợp Behavior Tree điều khiển camera đảo qua lại giữa việc nhìn Landmark trên tường (3 giây) và nhìn Leader (5 giây) để hiệu chỉnh sai số dạt toàn cục.
- **Ground truth:** Dàn camera chuyển động OptiTrack (12 camera Flex 13, độ chính xác dưới milimet) (Trang 3).
- **Kết quả số liệu định lượng (Trang 14, 18) `[ĐÃ ĐỐI CHIẾU LẠI VỚI TRANG PDF]`:**
  - Sai số bám của Leader so với quỹ đạo sin ảo: Sai số trục $x$ và $y$ **dưới 4 cm** (không vượt quá 7 cm ở các khúc cua gắt).
  - Sai số bám của Follower so với Leader: Sai số trục $x$ và $y$ **dưới 4 cm** trong toàn bộ 75 giây chạy liên tục.
  - Sai số góc hướng dao động nhỏ quanh 0 (Figure 11b, 11f).
- **Bằng chứng về hiện tượng trôi dạt Odometry (Figure 13b, Trang 17):**
  Tác giả vẽ đồ thị đối chứng trực tiếp giữa **vị trí thuần từ Odometry bánh xe** và **vị trí sau khi Hợp nhất EKF với Marker/Landmark**: Odometry bị trôi dần theo thời gian (drift tích lũy), trong khi EKF hợp nhất Marker kéo sai số vị trí về đúng quỹ đạo thực tế.

---

## 9. Bảng phân tích phần cứng và Bằng chứng cải thiện

| Thiết bị | Xe nào | Dùng để làm gì | Có ablation không | Kết quả cải thiện (số liệu, trang) | Chi phí / Độ phức tạp | Kết luận |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Wheel Encoders** | Cả 2 xe | Đo vận tốc bánh xe và tích phân odometry | Có (so sánh thuần odometry vs EKF) | Thuần odometry bị trôi tích lũy theo thời gian (Figure 13b, Trang 16) | Rất rẻ, tích hợp sẵn trên động cơ | **CẦN** (Bắt buộc $H_0$) |
| **IMU MPU9255 (9 trục)** | Cả 2 xe | Bù vận tốc góc $\omega$ và chống trượt cho EKF | Có (kết hợp trong EKF) | Giúp EKF dự đoán mượt mà góc hướng $\theta$ (Figure 11b, Trang 15) | Rất rẻ (~5–10 USD), giao tiếp I2C/SPI | **CẦN** (Thuộc $H_0$) |
| **Camera RealSense D435 + Marker ArUco** | Follower (camera) + Leader (tháp 4 marker) | Đo vị trí và góc tương đối trực tiếp giữa 2 xe | **CÓ ABLATION RÕ RÀNG** (So sánh Odometry đơn lẻ vs EKF Marker) | Triệt tiêu hoàn toàn drift của odometry; giữ sai số bám $\le 4\text{ cm}$ (Trang 14, 18, Figure 13b) | RealSense đắt (~400 USD), nhưng marker giấy rất rẻ (< 1 USD); có thể thay bằng USB Camera thường | **CẦN (MỨC BẰNG CHỨNG MẠNH)** |
| **Cơ cấu xoay Camera 1-DOF (Dynamixel AX-12A)** | Follower | Xoay camera theo dõi Leader độc lập với thân xe | Có kiểm chứng tính hiệu quả | Giữ marker luôn trong tầm nhìn (tỷ lệ thấy marker gần như 100%, Figure 12d, Trang 15) | Tăng độ phức tạp cơ khí và giá thành (~50 USD) | **NÊN CÓ NẾU ĐO ĐƯỢC LỢI ÍCH** (hoặc dùng Camera góc rộng Fisheye để thay thế) |
| **Máy tính trên xe (Intel NUC SBC)** | Cả 2 xe | Chạy ROS Noetic, EKF, OpenCV ArUco, Behavior Tree | Không | Chạy mượt mà toàn bộ thuật toán xử lý ảnh và EKF ở thời gian thực | Khá đắt (~300–500 USD), tiêu thụ điện 15–30W | **CẦN** (hoặc thay bằng SBC tương đương như Jetson/Pi 4/5) |
| **LiDAR** | Không có | Không dùng | Không | Không có trong paper | Không dùng | **KHÔNG CẦN** (trong môi trường không vật cản) |
| **Xe thứ 2 thật** | Xe Follower | Kiểm chứng tương tác bám đuổi 2 xe thực tế | Có (chạy thực nghiệm 2 xe thật) | Chứng minh sai số bám thực tế đạt $\le 4\text{ cm}$ | Nhân đôi chi phí chế tạo khung xe | **CẦN (CHO CLAIM THỰC NGHIỆM)** |

- **Nhận xét cốt lõi về phần cứng:**
  Đây là **bài báo đầu tiên cung cấp bằng chứng thực nghiệm mạnh mẽ và định lượng cụ thể** để giải quyết 3 câu hỏi phần cứng của nhóm:
  1. *Rủi ro giải quyết:* Cấu hình tối thiểu $H_0$ (chỉ gồm Encoder + IMU) chắc chắn bị trôi dạt tích lũy theo thời gian do hiện tượng trượt bánh (wheel slip), không thể duy trì khoảng cách bám chính xác lâu dài.
  2. *Bằng chứng & Số liệu:* Hình 13b (Trang 16) và Mục 7 (Trang 14, 18) chứng minh: Khi có Camera nhận dạng ArUco hợp nhất qua EKF, sai số vị trí không bị tích lũy và được giới hạn ổn định trong phạm vi **$\le 4\text{ cm}$**.
  3. *Phương án tối ưu chi phí:* Nhóm không nhất thiết phải mua RealSense D435 đắt tiền ($400 USD) hay làm cơ cấu xoay servo phức tạp, mà có thể dùng một **USB Camera góc rộng / Fisheye giá rẻ (~15–25 USD)** kết hợp tháp dán AprilTag trên Leader để đạt hiệu quả tương đương.

---

## 10. Soi 8 Rủi ro Triển khai

| STT | Rủi ro | Trạng thái | Phân tích chi tiết và cách xử lý trong bài | Mức triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **a** | Vẩy đuôi/cắt góc khi leader xoay/rẽ gấp | **Không xử lý** | Follower bám điểm cố định phía sau Leader ($d_{2x} = 0.5\text{ m}$ trong hệ tọa độ tuyệt đối, Eq. 49). Khi Leader lượn sóng hình sin, quỹ đạo Follower bị kéo lệch và vận tốc góc Follower thường xuyên chạm ngưỡng bão hòa $0.2\text{ rad/s}$ (Figure 12c, Trang 15). | `[THỰC NGHIỆM PHÒNG LAB]` |
| **b** | Nhiễu unmatched (hệ thiếu cơ cấu chấp hành) | **Có xử lý (bằng bộ điều khiển VFO Samson)** | Thuật toán VFO (Eq. 53, Trang 13) sử dụng số hạng điều khiển định hướng góc $\omega_i = \omega_{i-1} + k_2\operatorname{sgn}(v_{i-1})e_{iy} + k_3 e_{i\theta}$ để chủ động xoay thân xe kéo sai số ngang $e_{iy}$ về 0, giải quyết bản chất thiếu cơ cấu chấp hành ngang của robot vi sai. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **c** | Bounded derivative & lọc vi phân vận tốc | **Có xử lý (qua EKF)** | Vận tốc $v, \omega$ được ước lượng trực tiếp như một biến trạng thái trong EKF (Eq. 21, Trang 9) từ encoder và IMU, không cần lấy đạo hàm sai phân bậc một từ vị trí. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **d** | Tương tác giữa EKF và Disturbance Observer | **Không nêu** | Bài báo chỉ dùng EKF ở tầng ước lượng trạng thái nhận thức, không có bộ quan sát nhiễu động lực học (NDO). | `[CHỈ LÝ THUYẾT]` |
| **e** | Bão hòa cơ cấu chấp hành, windup | **Có xử lý một phần** | Vận tốc được giới hạn bão hòa cứng trong firmware/ROS: $v \le 0.8\text{ m/s}, \omega \le 0.2\text{ rad/s}$ (Trang 14). Đồ thị Figure 12c cho thấy Follower thường xuyên chạm ngưỡng bão hòa góc $0.2\text{ rad/s}$ khi Leader đổi hướng. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **f** | Nhiễu/mơ hồ pose từ marker/đo tương đối | **CÓ XỬ LÝ RẤT TỐT (Điểm sáng)** | Tác giả thiết kế tháp 4 marker cuboid trên Leader và dùng công thức Shoelace (Eq. 10, 18, Trang 7–8) tính trung bình có trọng số diện tích pixel khi nhìn thấy 2 marker vuông góc cùng lúc, triệt tiêu hiện tượng nhảy cóc vị trí. | `[THỰC NGHIỆM PHÒNG LAB]` |
| **g** | Giới hạn tầm nhìn (FOV) & mất leader | **CÓ XỬ LÝ RẤT TỐT (Điểm sáng)** | Gắn camera trên bàn xoay servo độc lập 1-DOF điều khiển PID quay theo Leader (Eq. 45–46), mở rộng FOV hiệu dụng lên $300^\circ$. Khi mất dấu trong tích tắc, EKF chạy bước dự đoán (Figure 12d). | `[THỰC NGHIỆM PHÒNG LAB]` |
| **h** | Trễ/mất gói truyền thông | **Không xử lý (dùng mạng Wi-Fi mạnh)** | Cả 2 robot và PC chủ kết nối cùng mạng Wi-Fi cục bộ trong phòng lab nhỏ. | `[THỰC NGHIỆM PHÒNG LAB]` |

---

## 11. Điểm đáng học (Tối đa 3 kỹ thuật)

1. **Giải pháp tháp 4 Marker ArUco/AprilTag và thuật toán trung bình diện tích (Shoelace Area Weighting):**
   - *Cách làm:* Chế tạo tháp hình hộp chữ nhật gắn 4 marker ở 4 mặt (Trang 6–8). Khi camera nhìn thấy 2 mặt marker cùng lúc ở các góc xiên, thay vì bị nhảy loạn giữa 2 ID, tác giả tính diện tích pixel của từng marker $a_i$ qua công thức Shoelace (Eq. 10) và tính trung bình vị trí có trọng số: $\vec{t}_{\text{cam}} = \frac{1}{A} \sum a_i \vec{t}_i$ (Eq. 18).
   - *Ứng dụng cho nhóm:* Nhóm có thể in 3D một tháp lập phương/lăng trụ tương tự gắn trên xe Leader của Thắng, giúp Follower luôn nhìn thấy marker ở mọi góc quan sát mà không sợ bị lật góc yaw hay mất dấu khi xe xoay.
   - *Phần cứng tối thiểu:* Tháp in 3D + 4 nhãn in giấy AprilTag/ArUco (chi phí gần như bằng 0).

2. **Cấu trúc EKF 5 trạng thái hợp nhất Encoder + IMU + Marker nhận thức:**
   - *Cách làm:* Thiết lập vector trạng thái rời rạc $X = [x, y, \theta, v, \omega]^T$ (Eq. 20–21, Trang 9–10). Bước dự đoán dùng vận tốc bánh xe và con quay hồi chuyển IMU; bước cập nhật dùng tọa độ tương đối từ Marker. Khi marker bị khuất, bước cập nhật tạm dừng, bước dự đoán EKF tự động lấp chỗ trống để tránh đứt gãy tín hiệu điều khiển.
   - *Ứng dụng cho nhóm:* Đây chính là node `Relative-state EKF` mà nhóm cần lập trình cho Follower trong ROS2 theo lộ trình Tháng 3 của `huongdi1.md`.
   - *Phần cứng tối thiểu:* Cấu hình $H_0$ + 01 USB Camera trên Follower.

3. **Cơ chế giữ mục tiêu trong khung hình (Active Target Tracking) bằng bàn xoay servo hoặc Camera góc rộng:**
   - *Cách làm:* Bàn xoay 1-DOF servo Dynamixel quay độc lập với chuyển động của xe giúp giữ góc kẹp marker luôn ở giữa ảnh (Eq. 45–46, Trang 12).
   - *Khuyến nghị cho nhóm:* Cơ cấu xoay cơ khí có thể phức tạp và dễ rung lắc. Nhóm có thể thay thế bằng **Camera góc rộng (Fisheye/Wide-angle lens $\ge 120^\circ$)** kết hợp thuật toán hiệu chỉnh méo ống kính trong OpenCV để đạt hiệu quả bao quát góc nhìn tương đương mà không cần thêm động cơ servo.

---

## 12. Sai lầm / Bẫy cần tránh (Điểm yếu của bài báo)

1. **Bỏ qua hoàn toàn tầng động lực học và biến thiên tải trọng (Kinematic Control Trap):**
   - Bài báo chỉ điều khiển ở mức vận tốc động học ($v_c, \omega_c$), xem như động cơ bám tức thời vận tốc đặt. Bài báo hoàn toàn không có mô hình quán tính, khối lượng hay ma sát. Khi mang tải nặng hoặc tải thay đổi đột ngột, bộ điều khiển này chắc chắn sẽ bị trượt và sai số bám vọt lên rất cao. Đây chính là khoảng trống khoa học (Research Gap) mà đề tài NDO-ASTC của nhóm hướng tới để giải quyết vượt trội hơn bài báo này.
2. **Dao động góc lái Follower khi chuyển đổi trạng thái Behavior Tree:**
   - Ở Thí nghiệm 2, khi Behavior Tree điều khiển camera quay qua nhìn Landmark trên tường (trong 3 giây) rồi quay lại nhìn Leader (trong 5 giây), việc mất dấu Leader ngắt quãng đã gây ra dao động giật cục trên vận tốc góc của Follower (Figure 13f, Trang 17: *"The fluctuation in the follower robot is seen in the results due to the landmark data"*).
   - *Bài học cho nhóm:* Không nên chia sẻ camera giữa việc định vị toàn cục và bám Leader nếu không có thuật toán chuyển tiếp trơn (smooth transition) hoặc bộ nhớ đệm trạng thái đáng tin cậy.
3. **Chưa có cơ chế xử lý vật cản:**
   - Follower bám cứng vị trí tịnh tiến $[d_{2x}, d_{2y}]$ sau Leader. Nếu Leader lách qua vật cản, Follower chắc chắn sẽ cắt góc và va chạm. Nhóm cần kết hợp bộ tạo tham chiếu trễ (breadcrumb / path-consistent reference generator) như trong roadmap để khắc phục nhược điểm này.

---

## 13. Ba vị trí cần tự kiểm chứng đối chiếu với PDF

1. **Trang 7–8, phương trình (10), (11), (18):** Đối chiếu công thức tính diện tích pixel Shoelace và công thức lấy trung bình trọng số translation vector khi phát hiện đồng thời 2 marker ArUco.
2. **Trang 9–10, phương trình (20), (21), (25):** Kiểm tra mô hình không gian trạng thái 5 biến của EKF và ma trận Jacobian $F(k)$ rời rạc hóa.
3. **Trang 16–17, Hình 13b (Figure 13b) và Mục 7.1/7.2:** Đối chiếu đồ thị trôi dạt của thuần Odometry so với vị trí sau khi hợp nhất EKF với Marker, và con số sai số bám $\le 4\text{ cm}$ trong thực nghiệm thực tế.

