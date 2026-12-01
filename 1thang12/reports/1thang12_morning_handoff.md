# Bàn giao Q2 ngày 01/12/2026

Workspace `/home/thang/Q2`, Ubuntu 22.04, ROS2 Humble. Mục tiêu là so sánh bám quỹ đạo vòng tròn giữa ABSMC và BSMC-Fixed trên xe vi sai, ở tải N và E1.5.

## Phần cứng và dữ liệu đã xác nhận

- N = 1,899 kg không tải. E1.5 = 3,399 kg tổng, tải 1,5 kg lệch về trước 5 cm.
- Luồng lệnh: ROS2 `/cmd_vel` → serial bridge → USB 115200 → ESP32 Base → ESP-NOW → ESP32 Rover → UART → STM32 → servo PI bánh. Luồng phản hồi qua Base về `/robot_state`, rồi state bridge cho odometry bánh. Camera AprilTag cấp `/odom_camera`, EKF kết hợp camera và trạng thái xe để cấp `/odometry/filtered`. Hai trường đầu của `/robot_state` là RPM trái/phải nhân 10.
- Base mới từng không hiện trên USB. Sau khi đổi kết nối, Ubuntu nhận CP210x `10c4:ea60` trên `/dev/ttyUSB0`, tài khoản có `dialout`. Đọc trực tiếp được 78 dòng `DATA,` trong 4 giây. Các lần trước đã xử lý MAC Base mới trên Rover và lỗi cú pháp địa chỉ MAC thiếu tiền tố `0x`.
- Camera `192.168.100.56:554` qua Ethernet, RTSP/TCP. Đã xem video 1280 × 720 và xác nhận nhận AprilTag với ROS2 `camera_circle_square`, profile homography miền ảnh distorted. Pose đầu khoảng (1,088 m, −0,045 m, 91,7°). Đã khởi động `ipc_core.launch.py` với camera tích hợp tắt để dùng node camera chạy riêng.
- Ngày 27/11 đã đo đáp ứng bước. N có 5 lượt Tv và 3 lượt mỗi chiều Tw, loại một bước tăng Tv vì warmup chưa ổn định. E1.5 có 11 lượt hợp lệ. Tv t63 tăng/giảm khoảng 0,176/0,214 s. Tw dương khoảng 1,90 s, gain 1,19. Tw âm khoảng 0,83 s, gain 0,93. Xem [checkpoint](CONTEXT_CHECKPOINT.md) và [bàn giao E1.5](BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md).

## Vòng tròn ngày 28/11

Dữ liệu theo mã lượt bên dưới nằm trong `/home/thang/exp_logs/`. Cấu hình so sánh V4: bán kính 1,0 m, v đặt 0,108 m/s, ω đặt +0,108 rad/s, giới hạn 0,18 m/s và 0,80 rad/s, có bảo vệ đảo chiều bánh.

| Lượt | Kết quả |
| --- | --- |
| `20261128_114326_circle_N_absmc_pilot04` | Pilot không tải hoàn tất 359,41°. RMSE ổn định 1,22 cm EKF và 1,48 cm camera. Bão hòa 0%, hai bánh về 0 RPM. Claude kiểm tra độc lập. |
| `20261128_125633_circle_N_absmc_v2_2lap_r04` | V2 không tải 706,6°, RMSE vị trí vòng 2: 2,18 cm. Dao động đỉnh-đỉnh ω: 0,146 rad/s. |
| `20261128_130841_circle_N_absmc_v3_2lap_r01` | V3 không tải 706,2°, RMSE vòng 2: 1,65 cm. Dao động ω: 0,259 rad/s. |
| `20261128_132051_circle_N_absmc_v4_2lap_r02` | V4 không tải 706,2°, RMSE vòng 2: 2,18 cm EKF, 2,53 cm camera. Dao động ω: 0,066 rad/s. Dừng xác nhận. |
| `20261128_134021_circle_E1p5_absmc_v4_2lap_val01` | V4 E1.5 hoàn tất 705,9°. RMSE vòng 2: 4,68 cm EKF, 4,78 cm camera. Max 10,37 cm, e_y trung bình +4,33 cm ra ngoài vòng, dao động ω 0,280 rad/s, Kh2 chạm trần 68,4%. Nhóm chưa chốt V4 làm cấu hình cuối. |

Manifest E1.5 ngày 28/11 gán nhầm `configuration=N_unloaded_1.899kg` do giá trị ghi cứng trong launcher. `operator_confirmation` và JSON metrics xác nhận E1.5. Manifest ghi 118,181 s armed và xác nhận dừng. Xem [báo cáo pilot N](.orca_reports/circle_n_commissioning_20261128.md) để tra cả lượt lỗi trước khi sửa giắc và test kê bánh đã đạt ngày 28/11. Báo cáo tổng hợp ghi 0 RPM âm cho E1.5, còn kiểm đếm CSV được Anti báo có 3 mẫu phải âm rất nhỏ. Dùng CSV nếu cần công bố con số chính xác.

## Các việc và lượt thử ngày 01/12

- Xác minh camera, telemetry, EKF và serial bridge. Kiểm thử phần mềm STOP của bridge đạt 1/1. Serial bridge dùng `angular_scale=-1.0`, state bridge dùng `encoder_w_sign=-1.0`. Lần kiểm tra ROS2 cuối chỉ có bridge subscribe `/cmd_vel` và 0 publisher.
- BSMC-Fixed: `bsmc_paper_runner.circle_main` nạp Ks1=0,024 và Ks2=0,050. Gọi thẳng lớp `BSMCCircle` với tham số mặc định sẽ dùng Ks1=Ks2=0. Đã thử runner khoảng 7 giây trên topic tách khỏi xe với 2 vòng, R=1,0 m, v_ref=0,108 m/s và max_w=0,80. Node nhận EKF và tính được lệnh. **Chưa có lượt BSMC-Fixed E1.5 chạy thật.**
- Sửa cục bộ `Code_moi_nhat/src/amr_control/amr_control/bsmc_circle.py` để thêm tham số `prevent_wheel_reversal` mặc định false. Khi bật, giới hạn ω theo vận tốc bánh như V4. Đã kiểm tra cú pháp và 30 trường hợp giới hạn lệnh. E1.5 ABSMC dùng executable khác.
- Đã chạy thật ABSMC E1.5 bằng `bench/run_circle_n_pilot.py`, profile `circle_v4_servo_matched`, thời lượng đặt 118 s. Lượt `20261201_102323_circle_E1p5_absmc_v4_repeat` có 2.087 dòng CSV, khoảng 83,44 s dữ liệu và thiếu manifest. Nguyên nhân kết thúc chưa được xác minh. Xe đi sai quỹ đạo, yaw camera cộng dồn khoảng −138,2°. Bánh trái báo từ −9,3 tới +114 RPM. Bánh phải không có mẫu dương, thấp nhất −206,1 RPM. Sau lượt chạy kiểm tra thấy hai bánh 0 RPM. Dữ liệu đã sao lưu NTFS, SHA-256 kiểm tra OK.
- Anti phiên cũ `worker-task_df7bff83e02f`, phản hồi Orca `msg_dc8bd0e7d419`, báo cả hai lượt dùng cùng profile, gain và dấu cấu hình. Cách gọi camera và định danh serial khác nhau. Bản cài hiện tại đã so khớp source ở bốn module ABSMC, adapter và hai bridge. Manifest cũ thiếu commit/checksum code, nên chưa chứng minh được bản build lịch sử giống từng byte.
- Lỗi từng xảy ra khi giắc encoder phải chập chờn ngày 28/11 có dấu hiệu gần giống. Ngày 01/12 người vận hành quay tay và báo **cả hai encoder đếm bình thường**. Do đó lỗi giắc chỉ là giả thuyết, nguyên nhân khi cấp lực chưa được xác định.

### Test kê bánh ngày 01/12

Cả ba lượt đều dùng xung tiến thẳng 0,08 m/s trong 1,5 s. CSV và bản sao NTFS đã có SHA-256.

| Mã lượt | Khi cấp lệnh | Sau dừng |
| --- | --- | --- |
| `20261201_103128_lifted_encoder_recheck` | 30 mẫu hai bánh đều 0 RPM. Người vận hành thấy cả hai đứng yên. | 0 RPM hai bên |
| `20261201_103219_lifted_encoder_retry` | Bridge báo 28 mẫu lệnh tiến. Trong 29 mẫu RPM, trái luôn 0, phải thấp nhất −27,5 RPM và có vài mẫu dương nhỏ. Người vận hành thấy quay ít. | 0 RPM hai bên |
| `20261201_103332_lifted_encoder_retest` | 30 mẫu hai bánh đều 0 RPM. | 0 RPM hai bên |

Đã mở tab Orca **Q2 | Encoder quay tay** để đọc `/robot_state`. Xung 20 s ở 0,1 m/s chưa được thực hiện. Người vận hành sau đó báo đã nhờ AI khác kiểm tra và kết quả ổn. Chưa tìm thấy log đó trong `~/exp_logs` hoặc `.orca_reports`.

## Điểm tiếp quản

1. Lấy kết quả AI kia nếu có. Đối chiếu chiều quay vật lý của từng bánh, lệnh tại `/cmd_vel_robot`, dấu RPM khi cấp lực và RPM sau STOP. Kiểm tra nguồn motor, driver và đường encoder khi có tải điện nếu lỗi tái hiện.
2. Đo lại ABSMC V4 E1.5 sau khi xác minh đường điều khiển. Ghi đúng tải trong manifest mới và giữ nguyên dữ liệu thô. Lượt ABSMC 01/12 là lượt lỗi, tách khỏi bộ so sánh định lượng.
3. Chạy BSMC-Fixed E1.5 hai vòng cùng hình học và tốc độ tham chiếu như V4. Xác minh áp bảo vệ bánh, giới hạn lệnh, điều kiện kết thúc và logger đối với đúng runner, rồi lưu CSV/bag và metadata.
4. Bản sao đã tạo ngày 01/12 nằm tại `/media/thang/01DBD06519F65550/NCKH/Q2_exp_backups` khi NTFS được mount. Các lượt cũ hơn cần đối chiếu tình trạng offline backup theo [AGENTS.md](AGENTS.md).
5. GitHub private `Thang-LuuHuynh/BSMC-Q2-Research`: các thay đổi đã chọn trước ngày 01/12 được đưa qua commit `ff17dc2bb47e4a2c6185898314e0dc05c933658a` và đã xác nhận trên main ở `b005e30abd610aa07a3bf0f68b0635c70b6d6ae4`. File bàn giao này, thay đổi BSMC và log ngày 01/12 đang được bàn giao tại máy. Dùng [checkpoint](CONTEXT_CHECKPOINT.md) và [tài liệu phần cứng](03_NEXT/HE_THONG_PHAN_CUNG_VA_LUONG_DIEU_KHIEN_AGV.md) để tra chi tiết firmware và các quyết định trước đó.
