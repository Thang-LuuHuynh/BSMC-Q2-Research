# ĐÁNH GIÁ THỰC TẾ: Fiducial Markers for Pose Estimation: Overview, Applications and Experimental Comparison

**Nguồn:** Michail Kalaitzakis, Brennan Cain, Sabrina Carroll, Anand Ambrosi, Camden Whitehead, Nikolaos Vitzilaios (2021), *Journal of Intelligent & Robotic Systems*, 101: 71 (DOI: 10.1007/s10846-020-01307-9).  
**File PDF:** `paper/05_7thang11/Fiducial Markers for Pose Estimation_ Overview, Applications -- Michail Kalaitzakis; Brennan Cain; Sabrina Carroll; Anand -- Journal of Intelligent & -- doi 10_1007_s10846-020-01307-9 -- f49f1d55361563b511023f151e3.pdf` (26 trang)

---

### 1. BÀI LÀM GÌ & MỨC ĐỘ TRIỂN KHAI
- **Mục tiêu:** Thử nghiệm đối đầu thực nghiệm (benchmark thực tế) 4 hệ thống fiducial marker phổ biến nhất hiện nay (**ARTag, AprilTag, ArUco, STag**) trên nhiều cấu hình camera, nhiều nền tảng máy tính nhúng, dưới các điều kiện: khoảng cách, góc nghiêng, ánh sáng, mờ do chuyển động (motion blur) và tải tính toán CPU/RAM.
- **Mức độ triển khai:** `[THỰC NGHIỆM PHÒNG LAB]` (tr. 8–23 – Đo đạc thực nghiệm toàn diện với hệ thống MoCap OptiTrack làm ground truth, chạy thật trên Intel NUC, Nvidia Jetson TX2 và Raspberry Pi 3B+).

---

### 2. KIẾN TRÚC HỆ THỐNG THỬ NGHIỆM
- **Sơ đồ khối chức năng:**  
  `[Marker Base (Single / Planar Bundle / Non-Planar)]` $\to$ `[Camera (Logitech C920 / Raspberry Pi Camera v2)]` $\to$ `[Máy tính xử lý (Raspberry Pi 3B+ / Nvidia Jetson TX2 / Intel NUC)]` $\to$ `[Package ROS trích xuất Pose (x, y, z, roll, pitch, yaw)]` $\leftrightarrow$ `[Đối chiếu sai số với Ground Truth từ hệ thống OptiTrack MoCap]`.  
  *(Dữ liệu hình ảnh và pose MoCap được ghi đồng bộ vào file ROS bag để tái lập chính xác trên các máy tính khác nhau)* (tr. 8–9).
- **Phần cứng thử nghiệm:** 3 cấp máy tính nhúng (SBC giá rẻ, máy tính AI biên, mini PC công nghiệp) và 2 loại camera (Webcam USB vs CSI Ribbon Camera).

---

### 3. BẢNG PHẦN CỨNG CHI TIẾT
| Thiết bị | Model cụ thể | Vai trò | Thông số / Tần số | Trang |
| :--- | :--- | :--- | :--- | :--- |
| **High-Res Camera** | Logitech C920 HD Pro Webcam | Camera kiểm tra độ phân giải cao | $1280 \times 720$ px, 25 fps, kết nối USB | tr. 9 |
| **Low-Res Camera** | Raspberry Pi Camera Module v2 | Camera kiểm tra góc rộng & độ tương phản | $640 \times 480$ px, 20 fps, cáp CSI | tr. 9 |
| **Low-End SBC** | Raspberry Pi 3B+ | Đại diện cho máy tính nhúng giá rẻ trên xe | Quad-core Broadcom BCM2837B0, 1GB RAM | tr. 9, 21 |
| **Mid-End Edge AI** | Nvidia Jetson TX2 | Đại diện máy tính nhúng tầm trung | 6-core ARM CPU, 8GB LPDDR4, Pascal GPU | tr. 9, 21 |
| **High-End Mini PC**| Intel NUC (NUC7i7BNH) | Đại diện mini PC hiệu năng cao | Core i7-7567U @ 3.5 GHz, 16GB RAM | tr. 9, 21 |
| **Ground Truth** | OptiTrack Motion Capture (MoCap) | Hệ thống đo kiểm chuẩn phòng lab | Đo vị trí 3D và góc xoay với độ chính xác dưới mm | tr. 9 |
| **Fiducial Markers**| ARTag, AprilTag (v2/v3), ArUco (v3), STag | Thẻ mốc gắn trên đối tượng theo dõi | Thử nghiệm kích thước $0.14\text{ m}$ và bundle | tr. 8, 10 |

---

### 4. SO SÁNH CHI TIẾT 4 LOẠI MARKER (Trích bảng Table 13, tr. 23)
| Loại Marker | Ưu điểm thực tế | Nhược điểm thực tế | Tỷ lệ nhận diện khi bị mờ (Motion Blur) | Tải CPU trên Raspberry Pi |
| :--- | :--- | :--- | :--- | :--- |
| **ArUco** *(Khuyên dùng)* | • Vị trí và góc xoay rất tốt.<br>• Tỷ lệ bắt hình rất cao (~95%).<br>• Tốn rất ít CPU/RAM khi dùng 1 marker. | • Nhạy cảm khi kích thước marker quá nhỏ ở cự ly xa ($>2\text{ m}$).<br>• Chi phí CPU tăng khi dùng nhiều marker cùng lúc. | **Cực tốt (~95%)**, không bị ảnh hưởng đáng kể bởi vận tốc góc/dài (tr. 20). | **Rất thấp** (~30–40% một core Pi), bộ nhớ $<11\%$ (tr. 21). |
| **AprilTag** | • Đo góc xoay (orientation) chuẩn nhất.<br>• Đo vị trí chính xác cao. | • **Nặng nhất** về tính toán.<br>• **Rất nhạy cảm với motion blur**.<br>• Kém nhất trên cấu hình non-planar. | **Kém nhất**, tụt xuống 81% khi mờ tịnh tiến, **mất hoàn toàn mục tiêu** khi quay nhanh (tr. 20). | **Cực nặng** (150–200% core Pi, nghẽn CPU trên Pi 3B+) (tr. 21). |
| **STag** | • Đo vị trí (position) ổn định và chính xác nhất.<br>• Tỷ lệ nhận diện cao (~95%). | • Kém hơn ở cự ly xa với marker nhỏ.<br>• Thư viện mới, cộng đồng ROS ít hơn. | **Cực tốt (~95%)**, bền vững với rung lắc/mờ ảnh (tr. 20). | **Trung bình** (sau tối ưu của tác giả, gần bằng ArUco) (tr. 21). |
| **ARTag** | • Thuật toán nhẹ nhất, tốn ít CPU nhất. | • Tỷ lệ bắt hình đơn lẻ rất thấp (~47%).<br>• **Xuất hiện cực trị nhiễu lớn (outliers)**, rất nguy hiểm cho bộ điều khiển. | Bị ảnh hưởng nhiều (tr. 20). | Thấp nhất (tr. 21). |

---

### 5. CÔNG CỤ PHẦN MỀM & THƯ VIỆN ĐÃ KIỂM CHỨNG
- **Hệ điều hành & Middleware:** ROS Kinetic / Melodic trên Ubuntu Linux (tr. 8–9).
- **Các ROS Package đã kiểm chứng trên robot:**
  - `aruco_ros` (thư viện ArUco 3)
  - `apriltag_ros` (AprilTag 3)
  - `stag_ros` (STag pose estimation)
  - `artag` wrapper
- **Lưu trữ dữ liệu:** Dùng chuẩn `rosbag` lưu toàn bộ luồng `/camera/image_raw` và `/tf` từ MoCap để đảm bảo tính lặp lại (reproducibility) (tr. 9).

---

### 6. PHÁT HIỆN THỰC CHIẾN CỰC KỲ QUAN TRỌNG VỀ PHẦN CỨNG
1. **Độ tương phản quan trọng hơn độ phân giải camera (tr. 22):**  
   Camera Pi v2 ($640 \times 480$) cho kết quả định vị **tốt hơn và ổn định hơn** Webcam Logitech C920 ($1280 \times 720$). Nguyên nhân: C920 nội suy làm mịn biên ảnh (smoothed edges), trong khi Pi Camera giữ độ tương phản cạnh cực sắc nét và cân bằng trắng tốt hơn, giúp thuật toán bắt góc marker chuẩn xác hơn.
2. **Kích thước Marker đơn lẻ vượt trội hơn bó Marker (Bundle) ở cự ly xa (tr. 22):**  
   Một marker đơn kích thước lớn (ví dụ $14\text{ cm}$) cho độ chính xác và tầm bắt xa ($>1.5\text{ m}$) vượt trội hơn nhiều so với việc ghép 2 hay 3 marker nhỏ lại thành cụm.
3. **Cấu hình Marker 3D (Non-Planar Bundle):**  
   Nếu bắt buộc phải đo góc xoay chính xác khi xe rẽ cua, dán 2 marker nghiêng góc với nhau (non-planar) giúp loại bỏ triệt để hiện tượng lập lờ góc (pose ambiguity) so với dán trên một mặt phẳng phẳng (tr. 18, 22).

---

### 7. VẤN ĐỀ THỰC TẾ & RỦI RO CHO BỘ ĐIỀU KHIỂN ROBOT
- **Rủi ro gián đoạn do Motion Blur khi xe rẽ:** Khi xe Follower hoặc Leader quay đầu nhanh (angular velocity cao), camera bị mờ vệt (motion blur). Nếu chọn AprilTag, tỷ lệ bắt hình tụt từ 95% xuống 0% (mất mục tiêu hoàn toàn). **Chỉ có ArUco và STag giữ được tỷ lệ nhận diện $\approx 95\%$ khi chuyển động nhanh** (tr. 20).
- **Hiện tượng nhảy vọt số liệu (Outliers):** ARTag tạo ra các giá trị góc lệch đột ngột rất lớn (extreme outliers). Nếu cấp trực tiếp pose này vào bộ điều khiển vi phân/trượt (SMC), robot sẽ bị giật nảy hoặc bão hòa bánh xe ngay lập tức (tr. 22).

---

### 8. NHỮNG THỨ BÀI KHÔNG LÀM
- Bài báo tập trung chuyên sâu vào **cảm biến & thuật toán định vị (Perception Benchmark)**, không tích hợp bộ điều khiển chuyển động đóng vòng (closed-loop vehicle controller) (tr. 8, 22).

---

### 9. ĐÁNG HỌC CHO TÔI (Tối đa 3 ý + phần cứng tối thiểu cho Đồ án)
1. **Chốt thuật toán thị giác: Hãy dùng ArUco (hoặc STag) thay vì AprilTag!**  
   AprilTag quá nặng đối với máy tính nhúng giá rẻ và bị "mù" khi xe quay cua nhanh do motion blur. ArUco nhẹ, chạy êm trên Raspberry Pi / máy tính nhúng nhỏ, chống mờ chuyển động cực tốt.  
   *Phần cứng tối thiểu:* Webcam USB hoặc camera Pi v2 + Raspberry Pi 3B+/4 hoặc Intel NUC.
2. **Chọn Camera: Ưu tiên ống kính nét biên (sharp edges/contrast) và Global Shutter hơn là mua camera độ phân giải 2K/4K:**  
   Độ phân giải $640 \times 480$ ở 30–60 fps là hoàn toàn tối ưu cho AGV cự ly $0.5 - 2\text{ m}$. Độ phân giải quá cao chỉ làm chậm CPU và tăng trễ xử lý.  
   *Phần cứng tối thiểu:* 1 camera USB hỗ trợ $640 \times 480$ @ 30–60 fps có cân bằng trắng tốt.
3. **Kích thước vật lý của Marker trên xe Leader:**  
   Để Follower bám được ở khoảng cách $0.8 - 1.5\text{ m}$, kích thước marker ArUco in dán sau xe Leader nên đạt tối thiểu **$12 - 15\text{ cm}$** dạng đơn lẻ (single tag), không nên in quá nhỏ.  
   *Phần cứng tối thiểu:* 1 tờ decal ArUco in kích thước $14 \times 14\text{ cm}$ dán sau xe Leader (chi phí gần như 0 đồng).

