# Kinh Nghiệm Triển Khai: Vision-Based Flexible Leader-Follower Formation Tracking of Multiple Nonholonomic Mobile Robots in Unknown Obstacle Environments

---

## 1. Bài làm gì & Mức triển khai
- **Bài làm gì:** Thiết lập điều khiển bám đội hình linh hoạt (flexible formation) cho nhiều robot vi sai phi holonomic trong môi trường có vật cản chưa biết, không dùng định vị toàn cầu; Follower dùng camera stereo ước lượng pose tương đối qua Particle Filter và bám theo vết quỹ đạo lịch sử của Leader (breadcrumb).
- **Mức triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (trên 2 robot Pioneer 3-AT thật tại NTU Singapore) (Trang 7).

---

## 2. Kiến trúc hệ thống
- **Sơ đồ khối luồng dữ liệu:**
  - *Xe Leader:* Bộ lập tuyến tự hành (Autonomous Planner) $\to$ Quét vật cản (Hokuyo Laser) $\to$ Máy tính Dell Precision $\to$ Động cơ Pioneer 3-AT.
  - *Xe Follower:* Camera ZED (chụp Leader) + Hokuyo Laser (quét vật cản) $\to$ Particle Filter (ước lượng pose tương đối trong hệ tọa độ cục bộ) $\to$ Tái dựng quỹ đạo lịch sử Leader (Reconstruct Historical Trajectory) $\to$ Bộ tạo điểm tham chiếu cong (Curvilinear Reference Generator) $\to$ Bộ điều khiển đa mục tiêu (Multi-Objective PD Controller) $\to$ Động cơ Pioneer 3-AT.
- **Robot:** 02 robot bánh vi sai Pioneer 3-AT (Trang 7).
- **Máy tính:** Leader dùng máy trạm di động Dell Precision M2800; Follower dùng mini PC di động ZOTAC ZBOX-VR7N70 (Trang 7).
- **Truyền thông giữa các xe:** Mạng không dây Wi-Fi chạy ROS Kinetic topics; chu kỳ điều khiển toàn hệ thống là **33.3 ms (30 Hz)** (Trang 7).

---

## 3. Phần cứng

| Thiết bị | Model cụ thể | Xe nào | Dùng để làm gì | Tần số / Thông số kỹ thuật | Trang |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile Robot Platform** | Pioneer 3-AT (Adept MobileRobots) | Cả 2 xe | Khung xe vi sai 4 bánh dẫn động | Vận tốc giới hạn, tải trọng phòng lab | Trang 7 |
| **Stereo Camera** | Stereolabs ZED Stereo Camera | Follower | Nhận diện Leader, ước lượng cự ly, góc phương vị và góc hướng | Tầm đo $1 - 5\text{ m}$, FOV ngang $100^\circ$ | Trang 6, 7 |
| **Laser Rangefinder (LiDAR)** | Hokuyo UTM-30LX | Cả 2 xe | Quét 2D chỉ phục vụ tránh vật cản (Obstacle avoidance only) | Tầm quét $30\text{ m}$, góc quét $270^\circ$ | Trang 7 |
| **Onboard PC Leader** | Dell Precision M2800 Mobile Workstation | Leader | Xử lý thuật toán tự hành cho Leader | CPU Intel Core i7, GPU rời | Trang 7 |
| **Onboard PC Follower** | ZOTAC ZBOX-VR7N70 Mobile PC | Follower | Xử lý ảnh ZED stereo, chạy Particle Filter và điều khiển bám | Mini PC hiệu năng cao mang trên lưng xe | Trang 7 |

---

## 4. Cách Follower có thông tin Leader
- **Cảm biến thu nhận:** Đo trực tiếp bằng Stereo Camera ZED gắn trên đầu Follower, không dùng hệ thống định vị ngoài hay GPS (Trang 1, 7).
- **Cách tính vị trí/vận tốc tương đối:**
  - Sử dụng thuật toán lọc hạt **Particle Filter (PF)** với $L = 5000$ hạt (trong thực nghiệm) và $N_{thr} = 2500$ để ước lượng trạng thái tương đối gồm cự ly $\rho$, góc kẹp $\alpha$ và góc hướng $\phi$ của Leader trong hệ tọa độ cục bộ của Follower từ các đo đạc quang học bị nhiễu và ngắt quãng (Trang 1, 7).
  - Vận tốc tương đối được ước lượng giải tích gián tiếp qua đạo hàm sai phân vị trí tham chiếu: ${}^{fj}\hat{\dot{p}}_{r,k} = ({}^{fj}p_{r,k} - {}^{fj}p_{r,k-1}) / T_s$ với $T_s = 33.3\text{ ms}$ (Trang 6).
- **Xử lý khi mất dấu Leader (Visual Loss):**
  - Khi Leader bị che khuất (ví dụ đi qua cửa hẹp), bộ lọc hạt PF dựa vào mô hình động học để duy trì trạng thái dự đoán. Trong thực nghiệm, Follower **mất dấu camera trong khoảng 10 giây (tại thời điểm $t = 90\text{ s}$)**; sai số bám tăng lên nhưng vẫn bị chặn dưới $0.25\text{ m}$ [ƯỚC LƯỢNG TỪ ĐỒ THỊ Hình 5b] và tự động hội tụ lại khi Leader xuất hiện trở lại (Trang 7).

---

## 5. Công cụ phần mềm
- **Hệ điều hành:** Ubuntu Linux (Trang 7).
- **Middleware:** ROS (Robot Operating System), bản phân phối **ROS Kinetic** (Trang 7).
- **Ngôn ngữ:** C++ (Trang 7).
- **Thư viện/Packages:** ROS wrappers cho camera ZED, driver Hokuyo UTM-30LX (Trang 7).
- **Tần số vòng lặp:** Chu kỳ điều khiển toàn bộ pipeline (nhận ảnh, lọc PF, tái dựng quỹ đạo, sinh điều khiển) chạy trong **$33.3\text{ ms}$ ($30\text{ Hz}$)** (Trang 7).

---

## 6. Thuật toán điều khiển
- **Chọn điểm bám:** Điểm bám linh hoạt (Flexible Formation) định nghĩa trong **hệ tọa độ cong (Curvilinear coordinates)** dọc theo vết quỹ đạo lịch sử đã tái dựng của Leader (Breadcrumb), gồm cự ly dọc cung tham chiếu $d_s$ (longitudinal separation) và độ lệch ngang $d_l$ (lateral deviation) (Trang 1, 2). Cấu hình đặt trong thực nghiệm: $l_{pf1} = [-1.5, -0.5]^T$ (sau $1.5\text{ m}$, lệch trái $0.5\text{ m}$) (Trang 7).
- **Sai số định nghĩa:** Sai số bám vị trí trong hệ tọa độ cục bộ của Follower: ${}^{fj}p_r = {}^{fj}p_d - {}^{fj}p$ (Trang 6).
- **Luật điều khiển rời rạc đa mục tiêu** (Trang 6, Eq. 17) `[ĐÃ ĐỐI CHIẾU VỚI TRANG PDF]`:
  $$u_{fj,k} = u_{fj,k}^t + u_{fj,k}^a \tag{17}$$
  - *Thành phần bám (Tracking Part):* $u_{fj,k}^t = {}^{fj}\hat{\dot{p}}_{r,k} + \rho_{fj} {}^{fj}p_{r,k}$ (bản chất là bộ điều khiển PD bám điểm tham chiếu).
  - *Thành phần tránh va chạm (Avoidance Part):* $u_{fj,k}^a = -(1 - W(p_{fj,k}))u_{fj,k}^t - k_{fj}\nabla \phi_{fj,k}$.
- **Cơ chế chuyển 3 vùng an toàn:**
  1. *Vùng an toàn ($\Phi_{fj}$):* Không có vật cản gần, chỉ bật thành phần bám ($u_{fj} = u_{fj}^t$).
  2. *Vùng chuyển tiếp ($\Lambda_{fj}$):* Có vật cản trong dải cảnh báo, kết hợp vừa bám vừa tránh thông qua trọng số mượt $W(p) \in [0, 1]$.
  3. *Vùng nguy hiểm ($\Omega_{fj}$):* Vật cản quá gần, triệt tiêu hoàn toàn thành phần bám ($W(p) = 0$), ưu tiên tuyệt đối đẩy robot né vật cản: $u_{fj} = -k_{fj}\nabla \phi$ (Trang 5–6).
- **Gains thực nghiệm:** $\zeta = 0.9, b = 3, r_o = 0.4\text{ m}, r_n = 0.5\text{ m}, \delta_o = \delta_n = 0.3\text{ m}, \mu_o = \mu_n = 0.2\text{ m}, \gamma = \alpha = 1, \rho = 1, k_a = 0.8$ (Trang 7).

---

## 7. Vấn đề thực tế gặp và cách xử lý
- **Mất dấu Leader khi qua khe cửa hẹp (Visual Occlusion):** Khi Leader lách qua cửa hẹp từ phòng này sang phòng khác, Follower bị mất dấu quang học trong 10 giây. Tác giả dựa vào bước dự đoán của Particle Filter và quỹ đạo lịch sử đã ghi trước đó để dẫn đường tạm thời, không làm robot bị khựng hay dừng đột ngột (Trang 7).
- **Nhiễu đo lường camera stereo:** Nhiễu khoảng cách và góc của camera không phải phân phối chuẩn Gaussian đơn thuần; tác giả mô hình hóa bằng phân phối Student's t-distribution $St(0, -4444, 1)\text{ m}$ và $St(0, 3283, 3)^\circ$ để lọc hạt chính xác (Trang 7).
- **Độ trễ tính toán phần mềm:** Pipeline xử lý ảnh stereo và 5000 hạt của Particle Filter rất nặng; tác giả tối ưu code C++ để toàn bộ chu kỳ thực thi gói gọn dưới $33.3\text{ ms}$ (Trang 7).
- **Khoảng cách vật cản an toàn:** Trong suốt quá trình thực nghiệm, khoảng cách tới vật cản gần nhất đo bởi Hokuyo LiDAR luôn duy trì $> 0.6\text{ m}$ (Trang 7).

---

## 8. Những thứ bài KHÔNG làm (hoặc giả định cho qua)
- **Không mô hình hóa động lực học và biến thiên tải trọng:** Hoàn toàn giả định mô hình động học bánh vi sai lý tưởng; bỏ qua quán tính, ma sát trượt và biến thiên khối lượng của xe (Trang 2).
- **Không có bộ quan sát nhiễu (NDO):** Bỏ qua hoàn toàn việc ước lượng nhiễu trượt bánh hay lực cản mặt sàn.
- **LiDAR chỉ dùng để tránh vật cản:** LiDAR trên Follower không hề tham gia vào việc tìm kiếm hay định vị Leader (chỉ dùng duy nhất Camera ZED cho nhận thức Leader) (Trang 7).

---

## 9. Điểm đáng học cho nhóm
1. **Kiến trúc bám điểm trễ quỹ đạo lịch sử Leader (Breadcrumb / Path-Consistent):** Giúp Follower đi lọt qua hành lang an toàn mà Leader đã dọn đường (nhất là qua cửa hẹp), giải quyết dứt điểm rủi ro cắt góc và vẩy đuôi của đội hình cứng. (*Phần cứng tối thiểu: $H_0$ + cảm biến nhận diện Leader*).
2. **Cơ chế chia 3 vùng an toàn (Safe - Transition - Dangerous):** Giúp bộ điều khiển hạ mức ưu tiên của đội hình bám khi có nguy cơ va chạm cục bộ, tránh việc vì cố giữ đội hình mà đâm vào tường. (*Phần cứng tối thiểu: 01 cảm biến đo khoảng cách như LiDAR 2D hoặc Cảm biến khoảng cách an toàn*).
3. **Bộ lọc dự đoán khi mất dấu Camera:** Cần thuật toán lọc (EKF hoặc PF) duy trì trạng thái khi mất marker/mất Leader tạm thời từ 3–10 giây. (*Phần cứng tối thiểu: Camera thường + Encoder bánh xe*).

