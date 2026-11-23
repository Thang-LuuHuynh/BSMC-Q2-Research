# Kinh Nghiệm Triển Khai: A Practical Leader-Follower Tracking Control Scheme for Multiple Nonholonomic Mobile Robots in Unknown Obstacle Environments

---

## 1. Bài làm gì & Mức triển khai
- **Bài làm gì:** Đề xuất sơ đồ điều khiển bám Leader–Follower thực tế cho robot vi sai trong môi trường có vật cản chưa biết, giải quyết đồng thời các ràng buộc giới hạn tầm nhìn camera (FOV) bằng hàm rào cản bị chặn (Bounded Barrier Function), tránh vật cản đa vùng và chiến lược tự tìm lại mục tiêu khi mất dấu Leader (Leader-loss fault-tolerant strategy).
- **Mức triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (chạy trên 2 robot Pioneer 3-AT thật tại NTU Singapore) (Trang 7).

---

## 2. Kiến trúc hệ thống
- **Sơ đồ khối luồng dữ liệu:**
  - *Xe Leader:* Hệ thống tự hành SLAM $\to$ Quét vật cản (Hokuyo Laser) $\to$ Máy tính Dell Precision $\to$ Động cơ Pioneer 3-AT.
  - *Xe Follower:* Camera Stereo ZED (đo Leader) + Hokuyo Laser (quét vật cản) $\to$ Bộ giám sát ràng buộc FOV (Barrier Functions) $\to$ Bộ điều khiển tránh vật cản đa vùng (Multi-Region Avoidance) $\to$ Khâu xử lý mất dấu Leader (Fault-Tolerant Leader-Loss Reaction) $\to$ Máy tính ZOTAC $\to$ Động cơ Pioneer 3-AT.
- **Robot:** 02 robot bánh vi sai Pioneer 3-AT (Trang 7).
- **Máy tính:** Leader dùng máy trạm di động Dell Precision M2800; Follower dùng mini PC ZOTAC ZBOX-VR7N70 (Trang 7).
- **Truyền thông giữa các xe:** **HOÀN TOÀN KHÔNG DÙNG TRUYỀN THÔNG (COMMUNICATION-FREE)**! Tác giả nhấn mạnh Follower hoạt động hoàn toàn phi tập trung (decentralized) và độc lập, không nhận bất kỳ gói tin nào từ Leader, chỉ dựa vào Camera ZED và LiDAR trên thân xe (Trang 1, 8). Chu kỳ điều khiển: **0.03 s (33.3 Hz)** (Trang 7).

---

## 3. Phần cứng

| Thiết bị | Model cụ thể | Xe nào | Dùng để làm gì | Tần số / Thông số kỹ thuật | Trang |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile Robot Platform** | Pioneer 3-AT (Adept MobileRobots) | Cả 2 xe | Khung xe vi sai 4 bánh dẫn động | Bán kính quay vòng bằng 0 | Trang 6, 7 |
| **Stereo Camera** | Stereolabs ZED Stereo Camera | Follower | Đo khoảng cách $\rho$ và góc phương vị $\alpha$ của Leader | Ràng buộc FOV: $\rho \in [1, 3]\text{ m}$, $\alpha \in [-35^\circ, 35^\circ]$ | Trang 7 |
| **Laser Rangefinder (LiDAR)** | Hokuyo UTM-30LX | Cả 2 xe | Leader dùng tạo map SLAM; Follower dùng quét khoảng cách $\rho_o$ và góc $\alpha_o$ của vật cản | Cự ly phát hiện an toàn $\rho_{o,\text{sen}} = 0.9\text{ m}$, cự ly bảo vệ $\rho_{o,\text{safe}} = 0.5\text{ m}$ | Trang 7 |
| **Onboard PC Leader** | Dell Precision M2800 Mobile Workstation | Leader | Xử lý thuật toán điều khiển tự hành cho Leader | CPU Intel Core i7, GPU rời | Trang 7 |
| **Onboard PC Follower** | ZOTAC ZBOX-VR7N70 Mobile PC | Follower | Xử lý ảnh ZED, tính hàm rào cản và xuất lệnh vận tốc | Mini PC mang trên lưng xe | Trang 7 |

---

## 4. Cách Follower có thông tin Leader
- **Cảm biến thu nhận:** Đo trực tiếp bằng Stereo Camera ZED gắn trên Follower.
- **Cách tính vị trí/vận tốc tương đối:**
  - Follower tính trực tiếp khoảng cách $\rho$ và góc phương vị $\alpha$ từ dữ liệu ảnh stereo mà không cần biết tọa độ toàn cầu hay bản đồ môi trường (Trang 2–3).
  - Không truyền thông không dây (không nhận vận tốc Leader qua Wi-Fi). Follower chỉ cần biết trước cận trên vận tốc dài tối đa của Leader $\bar{v}_L = 0.3\text{ m/s}$ (Trang 4, 7).
- **Xử lý khi mất dấu Leader (Leader-loss Reaction - Algorithm 2, Trang 6):**
  - Khi mất dấu Leader (do góc quay gắt, ánh sáng thay đổi hoặc bị vật cản che khuất), Follower lưu lại vị trí cuối cùng nhìn thấy Leader $(T_{pL}(t_l), T_{\theta L}(t_l))$.
  - Thuật toán kích hoạt một mục tiêu ảo (Virtual Target) và tự động quy hoạch đoạn đường thẳng ngắn nhất dẫn Follower chạy tới vị trí mất dấu này để tìm lại Leader (Trang 6).
  - Trong thực nghiệm, Leader bị mất dấu liên tục từ giây 50 đến 70 khi rẽ qua cửa; Follower kích hoạt thuật toán tự dẫn đường và tìm lại được Leader thành công (Trang 7–8).

---

## 5. Công cụ phần mềm
- **Hệ điều hành:** Ubuntu Linux (Trang 7).
- **Middleware:** ROS (Robot Operating System), bản phân phối **ROS Kinetic** (Trang 7).
- **Ngôn ngữ:** C++ (Trang 7).
- **Thư viện/Packages:** Driver ROS cho Hokuyo laser, wrapper ROS cho ZED camera, thuật toán 2D SLAM trên Leader (Trang 7).
- **Tần số vòng lặp:** Chu kỳ điều khiển chạy ở **$0.03\text{ s}$ ($33.3\text{ Hz}$)** (Trang 7).

---

## 6. Thuật toán điều khiển
- **Chọn điểm bám:** Điểm bám cực trực tiếp sau đuôi Leader với cự ly mong muốn $\rho_d = 1.5\text{ m}$ và góc kẹp $\alpha_d = 0^\circ$ (Trang 7).
- **Ràng buộc trường nhìn FOV & va chạm:**
  - Khoảng cách bám buộc phải nằm trong giới hạn camera: $\rho_{\min} = 1.0\text{ m} \le \rho \le \rho_{\max} = 3.0\text{ m}$ (tránh đâm đuôi và tránh xa quá mất dấu) (Trang 7).
  - Góc kẹp buộc phải nằm trong FOV camera: $\alpha_{\min} = -35^\circ \le \alpha \le \alpha_{\max} = 35^\circ$ (Trang 7).
- **Luật điều khiển bám dùng Bounded Barrier Functions** (Trang 4, Eq. 9) `[ĐÃ ĐỐI CHIẾU VỚI TRANG PDF]`:
  $$v_F = \frac{1}{\cos\alpha} \left[ k_\rho \nabla B_\rho + \bar{v}_L \tanh\left(\frac{\bar{v}_L \nabla B_\rho}{\delta_\rho}\right) \right] \tag{9a}$$
  $$\omega_F = \frac{v_F}{\rho}\sin\alpha + \frac{\bar{v}_L}{\rho}\tanh\left(\frac{\bar{v}_L \nabla B_\alpha}{\rho \delta_\alpha}\right) + k_\alpha \nabla B_\alpha \tag{9b}$$
  với $B_\rho, B_\alpha$ là các hàm rào cản bị chặn (Eq. 7–8, Trang 4); $\nabla B_\rho = \frac{\partial B_\rho}{\partial \rho}, \nabla B_\alpha = \frac{\partial B_\alpha}{\partial \alpha}$.
- **Giới hạn bão hòa vận tốc:** $\bar{v}_F = 0.7\text{ m/s}, \bar{\omega}_F = 2.0\text{ rad/s}$ (Trang 7).
- **Gains thực nghiệm:** $k_\rho = 0.0068, \delta_\rho = 0.35, k_\alpha = 0.39, \delta_\alpha = 0.1, \beta_\rho = 10, \beta_\alpha = 1$ (Trang 7).

---

## 7. Vấn đề thực tế gặp và cách xử lý
- **Mất dấu Leader thường xuyên từ $50\text{ s}$ đến $70\text{ s}$:** Do Follower phải lách né vật cản khiến camera quay ra ngoài tầm nhìn Leader, cộng với hiện tượng motion blur và thay đổi ánh sáng. Nhờ thuật toán chạy tới vị trí mất dấu gần nhất (Algorithm 2), Follower khôi phục lại bám thành công khi tới khúc cua (Trang 7–8).
- **Quán tính xe vi phạm cự ly an toàn:** Tại giây 51, khoảng cách tới vật cản đo được $\rho_o$ hơi tụt dưới ngưỡng bảo vệ $0.5\text{ m}$ do quán tính trôi của xe cơ khí dù lệnh vận tốc động học đã bị cắt về 0 (Trang 7–8).
- **Độc lập hoàn toàn với Motion Capture trần (Remark 1, Trang 8):** Tác giả nhấn mạnh thực nghiệm này chạy hoàn toàn bằng cảm biến trên xe (onboard sensors), khác biệt với phần lớn các bài báo khác phụ thuộc vào hệ thống Mocap trần tập trung.

---

## 8. Những thứ bài KHÔNG làm (hoặc giả định cho qua)
- **Không xét tải trọng thay đổi:** Khối lượng và quán tính coi là cố định; bỏ qua mô hình động lực học bánh xe (Trang 2).
- **Không có bộ quan sát nhiễu (NDO):** Không ước lượng ma sát hay trượt bánh.
- **Bỏ qua trễ truyền thông bằng cách không dùng truyền thông:** Việc không dùng telemetry giúp loại bỏ vấn đề mất gói, nhưng bù lại Follower không thể biết trước ý định chuyển hướng hay gia tốc của Leader.

---

## 9. Điểm đáng học cho nhóm
1. **Hàm rào cản bị chặn (Bounded Barrier Functions):** Tích hợp trực tiếp giới hạn góc nhìn FOV của camera ($[-35^\circ, 35^\circ]$) và cự ly an toàn ($[1\text{ m}, 3\text{ m}]$) vào hàm Lyapunov và luật điều khiển, ngăn xe bị văng mất dấu camera khi Leader rẽ gắt. (*Phần cứng tối thiểu: Camera thường + Encoder*).
2. **Chiến lược chịu lỗi khi mất dấu Leader (Leader-loss Reaction):** Quy hoạch đường đi ngắn nhất tới vị trí mất dấu cuối cùng để tìm lại xe Leader thay vì đứng yên hoặc mất kiểm soát. (*Phần cứng tối thiểu: $H_0$ + Camera*).
3. **Mô hình hoạt động không phụ thuộc mạng không dây (Communication-free):** Giúp hệ thống không bị đứt gãy nếu mạng WiFi/telemetry bị rớt sóng trong môi trường công nghiệp có vật cản che chắn. (*Phần cứng tối thiểu: $H_0$ + Camera trên Follower*).

