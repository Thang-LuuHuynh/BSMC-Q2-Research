# ĐÁNH GIÁ THỰC TẾ: Vision-Based Formation Control of Mobile Robots With FOV Constraints and Unknown Feature Depth

**Nguồn:** Zhiqiang Miao, Hang Zhong, Jie Lin, Yaonan Wang, Yanjie Chen, Rafael Fierro.  
**File PDF:** `paper/05_7thang11/Vision-BasedFormationControlofMobileRobotsWithFOVConstraintsandUnknownFeatureDepth.pdf` (8 trang)

---

### 1. BÀI LÀM GÌ & MỨC ĐỘ TRIỂN KHAI
- **Mục tiêu:** Điều khiển đội hình Leader–Follower bằng visual servoing dựa trên ảnh (IBVS) với ràng buộc trường nhìn (FOV constraints), giải quyết trường hợp chiều sâu đặc trưng $h$ hoàn toàn không biết trước (cả độ lớn lẫn dấu âm/dương) mà không cần truyền thông giữa các robot.
- **Mức độ triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (tr. 6–7 – Thử nghiệm so sánh đối đầu 2 bộ điều khiển trên 2 robot vi sai thật tại Robotics Laboratory, có hệ thống OptiTrack làm ground truth).

---

### 2. KIẾN TRÚC HỆ THỐNG
- **Sơ đồ khối chức năng:**  
  `[Feature point trên Leader]` $\to$ `[Monocular Camera (RealSense USB) trên Follower]` $\to$ `[Xử lý ảnh trích xuất (m, n)]` $\to$ `[Bộ biến đổi sai số PPC (FOV bounds)]` $\to$ `[Bộ điều khiển: Static Nonlinear Gain HOẶC Nussbaum Adaptive]` $\to$ `[RS232]` $\to$ `[Control Board]` $\to$ `[Động cơ 2 bánh vi sai]`.  
  *(Hệ thống ngoài: OptiTrack ghi hình ground truth $\to$ Wi-Fi $\to$ Ground Station)* (tr. 6, Fig. 3).
- **Robot:** 2 robot vi sai tự chế của phòng lab (tr. 6, Fig. 3).
- **Máy tính:** Onboard computer chạy Ubuntu và ROS trên Follower; Ground computer kết nối OptiTrack qua Wi-Fi (tr. 6, Fig. 3).
- **Truyền thông giữa các xe:** **HOÀN TOÀN KHÔNG CÓ** (Implicit communication qua visual sensing; tr. 1, 6).

---

### 3. BẢNG PHẦN CỨNG CHI TIẾT
| Thiết bị | Model cụ thể | Xe nào | Dùng để làm gì | Tần số / Thông số kỹ thuật | Trang |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile Robots** | Robot vi sai của lab | Cả 2 xe | Leader dẫn đường, Follower bám sau | KHÔNG NÊU model cụ thể | tr. 6, 7 |
| **Feature Point** | Điểm đặc trưng gắn trên xe | Leader | Mục tiêu cho camera Follower bám | Gắn ở độ cao $h$ so với camera | tr. 6, Fig. 3 |
| **Monocular Camera** | RealSense camera (kết nối USB) | Follower | Thu nhận chuỗi ảnh bám điểm đặc trưng | **50 fps**, độ phân giải $640 \times 480$ px | tr. 6, 7 |
| **Onboard Computer** | Onboard computer (PC nhúng) | Follower | Chạy ROS xử lý ảnh và thuật toán IBVS | KHÔNG NÊU CPU/model cụ thể | tr. 6, Fig. 3 |
| **Control Board** | Bo điều khiển nhúng | Follower | Nhận lệnh vận tốc từ PC qua RS232 | Giao tiếp RS232 với PC | tr. 6, Fig. 3 |
| **Ground Truth** | Hệ thống OptiTrack | Phòng lab | Đo đạc tọa độ 2D thực tế toàn cục làm chuẩn | Kết nối Wi-Fi về Ground PC | tr. 6, 7 |

---

### 4. CÁCH FOLLOWER CÓ THÔNG TIN LEADER
- **Đo trực tiếp:** Camera monocular đo trực tiếp tọa độ điểm đặc trưng trên mặt phẳng ảnh $s = [m, n]^T$ ở tốc độ 50 fps (tr. 6).
- **Thông tin Leader:** **Không đo góc, không đo khoảng cách, không nhận vận tốc Leader** (Assumption 1, tr. 3; tr. 6). Follower chỉ điều khiển sai số ảnh $e = [m - m^*, n - n^*]^T \to 0$.
- **Xử lý dấu/độ sâu $h$:** Thử nghiệm cả 2 trường hợp $h = 0.27\text{ m}$ (điểm đặc trưng nằm trên mặt phẳng camera) và $h = -0.27\text{ m}$ (điểm đặc trưng nằm dưới mặt phẳng camera). Thuật toán tự thích nghi mà không cần người dùng can thiệp cấu hình lại (tr. 7).
- **Xử lý mất Leader:** Nhờ Prescribed Performance Control (PPC), sai số ảnh luôn bị giới hạn trong bao $[-C_k \rho_k(t), C_k \rho_k(t)]$ với $C_k$ tính từ mép ảnh (Eq. 17–20, tr. 3), ngăn mục tiêu trôi ra ngoài FOV. **Không có cơ chế tìm lại nếu bị vật cản che khuất hoàn toàn** (tr. 3, 7).

---

### 5. CÔNG CỤ PHẦN MỀM
- **Hệ điều hành & Middleware:** Ubuntu và ROS (tr. 6, Fig. 3; KHÔNG NÊU phiên bản cụ thể).
- **Thư viện thị giác:** Thuật toán bắt điểm đặc trưng ảnh (KHÔNG NÊU TÊN THƯ VIỆN, dùng ảnh 50 fps qua RealSense USB).
- **Ngôn ngữ:** C++/Python trên ROS (KHÔNG NÊU TRONG PAPER).
- **Tần số:** Tốc độ lấy mẫu camera là **50 frames/s** (tr. 7).

---

### 6. THUẬT TOÁN ĐIỀU KHIỂN & SO SÁNH THỰC NGHIỆM
- **Biến đổi sai số Prescribed Performance (PPC)** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 21, tr. 3):
  $$\varepsilon_k = \ln\left(\frac{e_k + \underline{C}_k \rho_k(t)}{\overline{C}_k \rho_k(t) - e_k}\right), \quad k \in \{1, 2\}$$
- **Bộ điều khiển 1: Nussbaum Gain Adaptive Control** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 23–25, tr. 4):
  $$\begin{bmatrix} v_f \\ \omega_f \end{bmatrix} = \begin{bmatrix} N(\chi)\bar{v}_f \\ \bar{\omega}_f \end{bmatrix}, \quad \begin{bmatrix} \bar{v}_f \\ \bar{\omega}_f \end{bmatrix} = -G^{-1}(J^{-1} K_1 + K_2 J^T)\varepsilon, \quad \dot{\chi} = -\varepsilon^T J g \bar{v}_f$$
  với $N(\chi)$ là hàm Nussbaum chẵn.
- **Bộ điều khiển 2: Static Nonlinear Gain Control (KHÔNG CẦN THÍCH NGHI)** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 35, tr. 4):
  $$\begin{bmatrix} v_f \\ \omega_f \end{bmatrix} = \begin{bmatrix} k_2 M(\varepsilon_2) \\ -k_1 \varepsilon_1 \end{bmatrix}, \quad M(\varepsilon_2) = \varepsilon_2 \cos(\varepsilon_2)$$
  với $k_1 > 0$, $k_2 \neq 0$.
- **Kết quả so sánh ABLATION trên phần cứng thật (tr. 7):**
  - **Static Nonlinear Gain:** Vượt trội hoàn toàn về mặt triển khai thực tế — không có độ vọt lố ban đầu, hội tụ nhanh hơn, tín hiệu điều khiển êm hơn nhiều so với Nussbaum. Sai số ảnh thực nghiệm hội tụ trong khoảng 14–18 pixels (ngang) và 7 pixels (dọc) (tr. 7).
  - **Nussbaum Adaptive:** Do quá trình dò tìm thích nghi hướng điều khiển ban đầu, xe Follower **bị giật lùi về phía sau trong vài giây đầu**, sai số đội hình tăng vọt trước khi giảm, và tín hiệu điều khiển dao động lớn (tr. 7).

---

### 7. VẤN ĐỀ THỰC TẾ & CÁCH XỬ LÝ
- **Hiện tượng giật lùi và rung lắc của thuật toán thích nghi (Nussbaum chattering):** Trên thực tế, các bộ thích nghi dạng Nussbaum rất nhạy cảm với nhiễu ảnh và độ trễ, gây dao động cơ học mạnh. Nhóm tác giả giải quyết bằng cách phát minh ra **bộ điều khiển tĩnh phi tuyến (Static Nonlinear Gain Eq. 35)** hoàn toàn không cần vòng lặp tích phân thích nghi, chạy cực kỳ êm trên xe thật (tr. 4, 7).
- **Ràng buộc FOV khi quay cua:** Leader di chuyển với $v_0 = 0.2\text{ m/s}, \omega_0 = 0.1\text{ rad/s}$, góc quay liên tục làm điểm ảnh dịch chuyển lớn nhưng luôn được giữ an toàn bên trong màn hình nhờ biến đổi logarit của PPC (tr. 7).

---

### 8. NHỮNG THỨ BÀI KHÔNG LÀM HOẶC GIẢ ĐỊNH CHO QUA
- **Không có vật cản:** Môi trường phòng lab hoàn toàn trống (tr. 7, 8).
- **Không có tránh va chạm:** Tác giả thừa nhận ở phần Kết luận (tr. 8): *"Vì chỉ dùng perspective camera nên rất khó tránh va chạm nếu không có cảm biến phụ trợ (LiDAR/sonar)"*.
- **Chỉ dùng 1 điểm đặc trưng duy nhất:** Khi bị rung lắc hoặc ánh sáng đổi đột ngột làm mất điểm này, hệ thống sẽ sập (tác giả đề xuất dùng nhiều điểm làm future work, tr. 8).
- **Bỏ qua động lực học và biến thiên khối lượng:** Chỉ dùng mô hình động học bậc 1 (tr. 2).

---

### 9. ĐÁNG HỌC CHO TÔI (Tối đa 3 ý + phần cứng tối thiểu)
1. **Bài học xương máu về luật thích nghi trên robot thật:** Bộ thích nghi phức tạp (như Nussbaum) trên lý thuyết rất đẹp nhưng khi lên phần cứng thật sẽ gây rung giật (chattering) và xe bị lùi vô cớ ở giây đầu tiên. Bộ điều khiển tĩnh phi tuyến (Static Nonlinear Gain) đơn giản hơn, không tốn tính toán và triệt tiêu hoàn toàn rung giật.  
   *Phần cứng tối thiểu:* Vi điều khiển thông thường STM32 hoặc PC nhúng giá rẻ.
2. **Khả năng tự bám bất kể vị trí đặt camera cao hay thấp hơn Leader ($h > 0$ hoặc $h < 0$):** Thuật toán Static Nonlinear Gain tự động ổn định mà không cần biết chính xác chiều sâu hay độ cao tương đối giữa 2 xe.  
   *Phần cứng tối thiểu:* Camera monocular 2D thông thường.
3. **Giá trị của việc đo đạc ở tần số cao (50 fps):** Tốc độ lấy mẫu hình ảnh 50 Hz giúp giảm thiểu trễ ước lượng sai số ảnh, đảm bảo các biến đổi PPC không bị trễ pha khi xe rẽ cua.  
   *Phần cứng tối thiểu:* Camera USB hỗ trợ 50–60 fps ở độ phân giải $640 \times 480$.

