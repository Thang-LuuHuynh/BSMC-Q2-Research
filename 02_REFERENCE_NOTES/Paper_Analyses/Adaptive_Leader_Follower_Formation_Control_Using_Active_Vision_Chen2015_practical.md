# ĐÁNH GIÁ THỰC TẾ: Adaptive Leader–Follower Formation Control of Non-Holonomic Mobile Robots Using Active Vision

**Nguồn:** Xiaohan Chen, Yingmin Jia (2015), *IET Control Theory & Applications*, 9(8): 1302–1311 (DOI: 10.1049/iet-cta.2014.0019).  
**File PDF:** `paper/05_7thang11/IET Control Theory   Appl - 2015 - Chen - Adaptive leader‐follower formation control of non‐holonomic mobile robots using.pdf` (10 trang)

---

### 1. BÀI LÀM GÌ & MỨC ĐỘ TRIỂN KHAI
- **Mục tiêu:** Điều khiển đội hình Leader–Follower không cần truyền thông (communication-free), sử dụng camera chủ động (Active Vision - PTZ pan-controlled camera) để tự xoay hướng nhìn giữ mục tiêu luôn ở giữa ảnh, đề xuất hệ tọa độ đội hình mới loại bỏ hoàn toàn biến khoảng cách (range-free formation), không cần ước lượng depth/khoảng cách giữa 2 xe.
- **Mức độ triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (tr. 8–9 – Thử nghiệm trên 2 robot Pioneer 3-DX thật, camera PTZ Sony xoay chủ động, camera trần làm ground truth).

---

### 2. KIẾN TRÚC HỆ THỐNG
- **Sơ đồ khối chức năng:**  
  `[Bảng 3 đèn hồng ngoại IR LEDs trên Leader]` $\to$ `[Kính lọc quang IR Filter + Camera PTZ Sony trên Follower]` $\to$ `[Thuật toán phân ngưỡng Thresholding trích xuất 3 điểm sáng]` $\to$ `[Bộ điều khiển kép trên Follower: (1) Formation Controller (vf, wf) điều khiển bánh xe, (2) Camera Controller (wc) điều khiển motor xoay Pan camera]` $\to$ `[Cơ cấu chấp hành: Động cơ 2 bánh vi sai Pioneer 3-DX & Động cơ xoay trục pan PTZ]`.  
  *(Mặt đất độc lập: Camera gắn trên trần ghi lại quỹ đạo ground truth)* (tr. 8, Fig. 6a).
- **Robot:** 2 robot di động 2 bánh vi sai thương mại Pioneer 3-DX (tr. 8).
- **Máy tính:** Máy tính trên xe Follower (KHÔNG NÊU model chi tiết trong bài; tr. 8).
- **Truyền thông giữa các xe:** **HOÀN TOÀN KHÔNG CÓ** (Communication-free; tr. 1, 8).

---

### 3. BẢNG PHẦN CỨNG CHI TIẾT
| Thiết bị | Model cụ thể | Xe nào | Dùng để làm gì | Tần số / Thông số kỹ thuật | Trang |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile Robots** | Pioneer 3-DX (Adept MobileRobots) | Cả 2 xe | Leader và Follower vi sai | Bánh dẫn động vi sai | tr. 8 |
| **Active Target** | Bảng gắn 3 đèn LED hồng ngoại (IR LEDs) | Leader | Điểm mốc phát quang chủ động | Bố trí 3 điểm: 1 điểm tâm $Q_1$, 2 điểm đối xứng $Q_2, Q_3$ | tr. 3, 8 |
| **PTZ Camera** | Sony EVI-D70P PTZ-camera | Follower | Camera có motor xoay ngang (Pan) chủ động bám mục tiêu | $f_x=1059.2, f_y=1054.4$, tâm ảnh $(376.5, 290.3)$ px | tr. 7, 8 (Table 2) |
| **Optical Filter** | Infrared Filter (kính lọc hồng ngoại) | Follower | Lắp trước ống kính camera để chỉ ánh sáng hồng ngoại đi qua | Loại bỏ hoàn toàn ánh sáng nhìn thấy và nhiễu nền phòng | tr. 8 |
| **Ground Truth** | Overhead camera (camera trên trần) | Phòng lab | Ghi nhận đường chạy thực tế của 2 xe | KHÔNG NÊU model cụ thể | tr. 8, 9 (Fig. 6a) |

---

### 4. CÁCH FOLLOWER CÓ THÔNG TIN LEADER
- **Đo trực tiếp:** Camera Sony PTZ thu hình qua kính lọc IR; thuật toán phân ngưỡng (thresholding) tách 3 đốm sáng trắng trên nền đen để lấy tọa độ ảnh của 3 LED (tr. 8).
- **Triệt tiêu biến khoảng cách (Range-free formulation):** Nhóm tác giả chia tọa độ thực cho độ cao $Z_1$ của LED trong hệ camera ($x_d = X_d/Z_1, y_d = Y_d/Z_1$), biến đổi phương trình trạng thái thành hệ không chứa biến khoảng cách (Eq. 4, tr. 2). Nhờ đó, Follower **hoàn toàn không cần cảm biến đo xa hay ước lượng độ sâu**.
- **Cách giữ mục tiêu trong tầm nhìn (Active Vision vs PPC):** Thay vì dùng hàm rào cản toán học ép robot đổi hướng di chuyển như các bài khác, bài này **lắp camera lên motor xoay (pan-controlled PTZ)**. Bộ điều khiển camera riêng $\omega_c$ liên tục xoay ống kính hướng thẳng vào tâm chùm LED, giúp thân xe tự do di chuyển mà camera không bao giờ bị mất dấu (tr. 5, 8).
- **Thông tin vận tốc Leader:** Vận tốc $v_l, \omega_l$ của Leader hoàn toàn không biết; bộ điều khiển dùng luật thích nghi tham số chiếu (parameter projection) để ước lượng online $\hat{v}_l, \hat{\omega}_z$ (Eq. 26, 30–32, tr. 4).

---

### 5. CÔNG CỤ PHẦN MỀM
- **Hệ điều hành / Framework:** KHÔNG NÊU TRONG PAPER (thường là ARIA/C++ trên Pioneer 3-DX).
- **Thuật toán xử lý ảnh:** Binary Thresholding algorithm (tr. 8). Cực kỳ đơn giản, siêu nhẹ vì hình ảnh qua kính lọc IR chỉ có 3 đốm sáng trắng trên nền đen kịt!
- **Chu kỳ điều khiển:** Chu kỳ điều khiển toàn hệ thống là **$150\text{ ms}$** (tương đương tần số $\approx \mathbf{6.67\text{ Hz}}$) (tr. 8).

---

### 6. THUẬT TOÁN ĐIỀU KHIỂN KÉP
- **Hệ sai số đội hình không biến khoảng cách** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 4, tr. 2):
  $$Z_1 \dot{x}_e = -v_f + Z_1 y_e \omega_f + v_l \cos\beta - \omega_z (x_d \sin\beta + y_d \cos\beta)$$
  $$Z_1 \dot{y}_e = -d \omega_f - Z_1 x_e \omega_f + v_l \sin\beta + \omega_z (x_d \cos\beta - y_d \sin\beta)$$
  với $\omega_z = \omega_l Z_1$, $\beta = \theta_l - \theta_f$.
- **Bộ điều khiển chuyển động Follower (Formation Controller)** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 26, tr. 4):
  $$v_f = \hat{v}_l \cos\beta - \hat{\omega}_z (x_d \sin\beta + y_d \cos\beta) + k_x x_e$$
  $$\omega_f = \left[ \hat{v}_l \sin\beta + \hat{\omega}_z (x_d \cos\beta - y_d \sin\beta) + k_y y_e \right] / \hat{d}$$
  với $k_x = 0.1, k_y = 0.01$, $\hat{d}, \hat{v}_l, \hat{\omega}_z$ là các giá trị ước lượng thích nghi có chặn biên.
- **Bộ điều khiển xoay camera (Camera Controller)** [ĐÃ ĐỐI CHIẾU VỚI TRANG PDF] (Eq. 49, tr. 5):
  $$\omega_c = -\omega_f + \frac{1}{f_y + e_y^2 / f_y} \left( \hat{d}_z \Phi_d + \hat{\alpha} \Phi_\alpha + \hat{v}_z \Phi_v + k_c e_y \right)$$
  với gain $k_c = 0.5$ (tr. 8), điều khiển motor pan xoay với vận tốc góc $\omega_c$ để triệt tiêu sai số ảnh $e_y \to 0$.

---

### 7. VẤN ĐỀ THỰC TẾ HỌ GẶP & CÁCH XỬ LÝ
- **Cơ cấu chấp hành xoay Camera rời rạc (PTZ speed discretization):** Camera Sony EVI-D70P chỉ có **24 cấp tốc độ xoay cố định** (tối đa $\pi/1.8\text{ rad/s} \approx 100^\circ/\text{s}$), làm cho vận tốc góc thực tế của camera bị giật từng nấc (non-smooth) (tr. 9). Tuy nhiên, nhờ quán tính ống kính và bộ điều khiển thích nghi, đốm sáng LED vẫn nằm gọn trong khung hình.
- **Trễ đáp ứng vận tốc do an toàn vật lý:** Nhóm tác giả giới hạn vận tốc tối đa của Pioneer 3-DX là $0.4\text{ m/s}$ vì an toàn phòng lab. Khi có lệnh gia tốc, xe mất **khoảng 3 giây trễ** mới đạt được tốc độ lệnh (tr. 8, Fig. 7c).
- **Nhiễu thị giác môi trường:** Được giải quyết triệt để ở tầng vật lý quang học bằng cách dùng **IR Filter + IR LEDs**, biến bài toán thị giác máy tính phức tạp thành bài toán phân ngưỡng nhị phân siêu nhanh và không tốn CPU (tr. 8).

---

### 8. NHỮNG THỨ BÀI KHÔNG LÀM HOẶC GIẢ ĐỊNH CHO QUA
- **Không có vật cản:** Thử nghiệm trong không gian trống trải trong nhà (tr. 8).
- **Không tránh va chạm:** Chỉ dựa vào điểm đặt hình học ban đầu và dải tốc độ giới hạn (tr. 8).
- **Bỏ qua động lực học và tải trọng biến thiên:** Chỉ dùng mô hình động học unicycle bậc 1 (Eq. 1, tr. 2); các trễ đáp ứng của động cơ xe và motor PTZ chỉ được quan sát chứ không được bù bằng bộ điều khiển động lực học (tr. 8–9).

---

### 9. ĐÁNG HỌC CHO TÔI (Tối đa 3 ý + phần cứng tối thiểu)
1. **Giải pháp quang học thực dụng siêu thông minh: Kính lọc IR + Đèn IR LED:** Thay vì dùng camera màu nhận diện ArUco hay quả cầu màu dễ bị đổi màu theo ánh sáng phòng, dùng 3 bóng LED hồng ngoại gắn sau Leader + 1 kính lọc hồng ngoại trước camera Follower. Hình ảnh thu về chỉ toàn màu đen với 3 chấm trắng, xử lý ngưỡng cực nhẹ, không bao giờ nhầm lẫn, chạy mượt mà ngay cả trên vi điều khiển yếu!  
   *Phần cứng tối thiểu:* 3 đèn LED phát hồng ngoại (vài nghìn đồng) + 1 tấm kính lọc IR đặt trước webcam thường.
2. **Khái niệm "Active Vision" xoay camera chủ động:** Nếu camera gắn cứng vào thân Follower, khi Follower rẽ tránh vật cản thì Leader sẽ văng ngay ra ngoài tầm nhìn. Việc gắn camera trên 1 servo/trục xoay pan độc lập giúp Follower vừa rẽ tránh vật cản vừa liếc nhìn theo Leader.  
   *Phần cứng tối thiểu:* 1 động cơ RC Servo (SG90 hoặc MG996R) gắn dưới đế camera, điều khiển trực tiếp bằng STM32.
3. **Mô hình đội hình Range-Free:** Không cần cố gắng đo khoảng cách mét bằng LiDAR hay stereo camera phức tạp; chia tỉ lệ tọa độ ảnh cho phép điều khiển bám đội hình ổn định chỉ bằng góc nhìn 2D.  
   *Phần cứng tối thiểu:* Camera 2D monocular rẻ tiền.

