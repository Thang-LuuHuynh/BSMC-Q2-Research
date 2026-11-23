# ĐÁNH GIÁ THỰC TẾ: Adaptive Image-Based Leader–Follower Formation Control of Mobile Robots With Visibility Constraints

**Nguồn:** Jie Lin, Zhiqiang Miao, Hang Zhong, Weixing Peng, Yaonan Wang, Rafael Fierro (2021), *IEEE Transactions on Industrial Electronics*, 68(7): 6010–6019.  
**File PDF:** `paper/05_7thang11/Lin2021_Adaptive-IBVS_Formation_Control.pdf`

---

### 1. BÀI LÀM GÌ & MỨC ĐỘ TRIỂN KHAI
- **Mục tiêu:** Điều khiển đội hình Leader–Follower cho robot vi sai chỉ dùng 1 camera monocular trên Follower bám điểm đặc trưng trên Leader, không cần đo khoảng cách/vận tốc Leader, không cần truyền thông (communication-free), đảm bảo không mất mục tiêu khỏi trường nhìn (FOV constraints) và tự thích nghi độ cao/chiều sâu chưa biết.
- **Mức độ triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (tr. 6, 8 – Thử nghiệm trên 2 robot thật trong phòng lab ĐH Hồ Nam, có OptiTrack làm ground truth).

---

### 2. KIẾN TRÚC HỆ THỐNG
- **Sơ đồ khối chức năng:**  
  `[Quả cầu cam trên Leader]` $\to$ `[Camera RGB RealSense D435]` $\to$ `[Hough Circle Detection (OpenCV)]` $\to$ `[Trích xuất tọa độ ảnh (m, n)]` $\to$ `[Biến đổi sai số PPC & Thích nghi 1/h]` $\to$ `[Bộ điều khiển IBVS (vf, ωf)]` $\to$ `[RS232 Serial]` $\to$ `[Control Board]` $\to$ `[Động cơ 2 bánh vi sai]`.  
  *(Hệ thống ngoài: OptiTrack ghi hình ground truth $\to$ Wi-Fi $\to$ Ground PC hiển thị quỹ đạo)* (tr. 6, 8).
- **Robot:** 2 robot di động 2 bánh vi sai tự phát triển bởi Robotics Laboratory, Hunan University (tr. 6, 8).
- **Máy tính:** Intel NUC mini PC gắn trên Follower; Ground station PC nhận dữ liệu OptiTrack qua Wi-Fi (tr. 6, 8).
- **Truyền thông giữa các xe:** **HOÀN TOÀN KHÔNG CÓ** (Implicit communication / Communication-free; tr. 1, 6).

---

### 3. BẢNG PHẦN CỨNG CHI TIẾT
| Thiết bị | Model cụ thể | Xe nào | Dùng để làm gì | Tần số / Thông số kỹ thuật | Trang |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile Robot** | Robot vi sai tự chế lab | Cả 2 xe | Nền tảng di chuyển 2 bánh vi sai | KHÔNG NÊU TRONG PAPER | tr. 6, 8 |
| **Visual Marker** | Quả cầu màu cam (orange ball) | Leader | Điểm đặc trưng duy nhất để Follower nhận dạng | KHÔNG NÊU kích thước | tr. 6, 8 |
| **Camera** | Intel RealSense D435 | Follower | Chỉ lấy ảnh RGB (dùng như monocular camera) | $640 \times 480$ px, $m_0=320, n_0=240, \alpha_m=\alpha_n=616$ px | tr. 6, 8 |
| **Onboard PC** | Intel NUC mini PC | Follower | Chạy thuật toán Hough circle, adaptive law & IBVS | Vòng lặp điều khiển phản hồi **50 Hz** | tr. 6, 8 |
| **Control Board** | Bo vi điều khiển nhúng | Follower | Nhận lệnh $(v_f, \omega_f)$ qua RS232 điều khiển motor | Giao tiếp RS232; tần số motor KHÔNG NÊU | tr. 6, 8 |
| **Ground Truth** | OptiTrack motion capture | Phòng lab | Đo đạc tọa độ 2D thực tế toàn cục làm chuẩn so sánh | Gửi dữ liệu qua Wi-Fi về Ground PC | tr. 6, 8 |

---

### 4. CÁCH FOLLOWER CÓ THÔNG TIN LEADER
- **Đo trực tiếp:** Camera monocular bắt quả cầu cam qua giải thuật Hough circle, thu được $(m, n)$, chuẩn hóa về mặt phẳng ảnh $(p, q) = \left[\frac{m - m_0}{\alpha_m}, \frac{n - n_0}{\alpha_n}\right]^T$ (Eq. 8, tr. 4).
- **Thông tin Leader:** **Không đo góc, không đo khoảng cách, không nhận vận tốc Leader qua sóng** (Assumption 1, tr. 4). Follower chỉ so sánh tọa độ ảnh hiện tại $(p, q)$ với tọa độ mong muốn $(p^*, q^*)$ và ước lượng trực tiếp nghịch đảo độ cao $\hat{\theta} = 1/h$ qua luật thích nghi (Eq. 27, tr. 5).
- **Xử lý khi mất Leader:** Paper đặt giả thiết Leader luôn nằm trong tầm nhìn lúc đầu (Assumption 2, tr. 4) và dùng kỹ thuật Prescribed Performance Control (PPC) chặn biên sai số chặt chẽ trong FOV $[m_{\min}, m_{\max}] \times [n_{\min}, n_{\max}]$ (Eq. 16–19, tr. 4). Về mặt lý thuyết, robot không bao giờ làm mất đối tượng. **Không có cơ chế tìm lại (recovery) nếu bị mất do che khuất vật lý** (tr. 4, 6).

---

### 5. CÔNG CỤ PHẦN MỀM
- **Hệ điều hành & Middleware:** Ubuntu 16.04, ROS Kinetic (tr. 6).
- **Thư viện thị giác:** OpenCV - Classical Hough Circle Detection algorithm (tr. 6).
- **Ngôn ngữ:** C++/Python trên ROS (KHÔNG NÊU RÕ mã nguồn cụ thể, tr. 6).
- **Tần số:** Feedback control loop chạy ở **50 Hz** (tr. 6).

---

### 6. THUẬT TOÁN ĐIỀU KHIỂN
- **Điểm bám & Sai số:** Điểm mong muốn trên mặt phẳng ảnh $(p^*, q^*)$ tương ứng với vị trí đội hình mong muốn $r_{lf}^d = [x_{lf}^d, y_{lf}^d]^T$ (tr. 3, 6). Sai số ảnh: $e = [p - p^*, q - q^*]^T$ (Eq. 15, tr. 4).
- **Biến đổi sai số Prescribed Performance (PPC)** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 22, tr. 5):
  $$\varepsilon_k = \ln\left(\frac{\xi_k + \underline{C}_k}{\overline{C}_k - \xi_k}\right), \quad \xi_k = \frac{e_k}{\rho_k(t)}, \quad k \in \{1, 2\}$$
  với hàm bao $\rho_k(t) = \left(1 - \frac{\varepsilon_\infty}{\max\{\underline{C}_k, \overline{C}_k\}}\right)e^{-lt} + \frac{\varepsilon_\infty}{\max\{\underline{C}_k, \overline{C}_k\}}$, $\underline{C}_1 = p^* - p_{\min}$, $\overline{C}_1 = p_{\max} - p^*$.
- **Luật điều khiển thích nghi IBVS** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 25, 26, tr. 5):
  $$\begin{bmatrix} v_f \\ \omega_f \end{bmatrix} = \begin{bmatrix} \bar{v}_f / \hat{\theta} \\ \bar{\omega}_f \end{bmatrix}, \quad \begin{bmatrix} \bar{v}_f \\ \bar{\omega}_f \end{bmatrix} = -G^{-1} \left[ (J^{-1} K_1 + K_2 J^T)\varepsilon \right]$$
  với $G = \begin{bmatrix} pq & 1+p^2 \\ q^2 & pq \end{bmatrix}$, $J = \text{diag}(J_1, J_2)$, $J_k = \frac{\overline{C}_k + \underline{C}_k}{(\xi_k + \underline{C}_k)(\overline{C}_k - \xi_k)\rho_k(t)}$.
- **Luật thích nghi tham số $\hat{\theta} = 1/h$** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 27, tr. 5):
  $$\dot{\hat{\theta}} = \gamma \varepsilon^T J g v_f \quad \text{(kèm phép chiếu projection giữ } \underline{1/h} \le \hat{\theta} \le \overline{1/h}\text{)}, \quad g = [pq, q^2]^T$$
- **Gain thực nghiệm (tr. 6):** $K_1 = \text{diag}(0.008, 0.003)$, $K_2 = \text{diag}(0.023, 0.010)$, $\gamma = 0.5$.

---

### 7. VẤN ĐỀ THỰC TẾ & CÁCH XỬ LÝ
- **Mất dấu mục tiêu do góc nhìn hẹp (FOV):** Khi Leader rẽ cua, mục tiêu dễ văng khỏi biên ảnh. Xử lý: PPC tạo rào cản thế năng vô hạn khi chạm biên $\overline{C}_k, \underline{C}_k$, ép bộ điều khiển phải bẻ lái Follower để giữ quả cầu trong ảnh (tr. 4–5).
- **Không biết chiều sâu đặc trưng $h$:** Dùng luật thích nghi chiếu (projection adaptation) ước lượng online $\hat{\theta} = 1/h$, không cần cảm biến chiều sâu (tr. 5).
- **Độ chính xác thực tế:** Sai số tọa độ ảnh hội tụ về dải ổn định khoảng 8 pixels ($0.0129$) khi Leader đứng yên và 14 pixels ($0.023$) khi Leader chạy vòng tròn ($v_l = 0.2\text{ m/s}, \omega_l = 0.1\text{ rad/s}$) (tr. 6–8).

---

### 8. NHỮNG THỨ BÀI KHÔNG LÀM HOẶC GIẢ ĐỊNH CHO QUA
- **Không có vật cản:** Phòng lab hoàn toàn bằng phẳng và trống trải (tr. 6, 8).
- **Không tránh va chạm:** Không có cơ chế an toàn chống đâm nhau giữa 2 xe (tr. 6).
- **Bỏ qua động lực học và tải trọng:** Chỉ dùng mô hình động học thuần túy (Eq. 1, tr. 3); coi như động cơ bám hoàn hảo vận tốc $v_f, \omega_f$.
- **Giả định không mất dấu:** Coi như thuật toán Hough circle không bao giờ bị miss frame hay che khuất (Assumption 2, tr. 4).

---

### 9. ĐÁNG HỌC CHO TÔI (Tối đa 3 ý + phần cứng tối thiểu)
1. **Kiểm soát ràng buộc tầm nhìn bằng PPC trên mặt phẳng ảnh:** Ép sai số ảnh nằm trong giới hạn pixel của camera, giải quyết triệt để rủi ro mất dấu mục tiêu khi leader rẽ cua.  
   *Phần cứng tối thiểu:* 1 camera monocular thông thường (webcam USB) + STM32/PC nhận diện marker.
2. **Loại bỏ nhu cầu cảm biến chiều sâu (depth/LiDAR):** Bằng cách đưa nghịch đảo chiều cao $\theta = 1/h$ thành tham số thích nghi, Follower chỉ cần camera RGB 2D rẻ tiền là đủ bám đội hình ổn định.  
   *Phần cứng tối thiểu:* Camera 2D rẻ tiền, không cần cảm biến RealSense/LiDAR trên Follower.
3. **Vận hành không cần mạng truyền thông (Communication-free):** Giảm thiểu hoàn toàn rủi ro trễ gói tin, rớt mạng Wi-Fi/telemetry giữa 2 xe trong môi trường công nghiệp.  
   *Phần cứng tối thiểu:* Không cần thêm bất kỳ module sóng vô tuyến nào giữa 2 xe.

