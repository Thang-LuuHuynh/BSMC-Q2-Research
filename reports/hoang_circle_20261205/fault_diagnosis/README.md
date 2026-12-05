# Chẩn đoán lỗi quay — chưa sửa xong nguyên nhân vật lý

Yêu cầu xử lý lỗi được thực hiện bằng đọc mã, giải mã rosbag SQLite ở chế độ read-only và đọc một ảnh camera hiện tại. Không khởi động controller, không mở serial, không phát lệnh chuyển động; không đổi gain, hiệu chuẩn, firmware hoặc bảo vệ.

## Kết quả từ dữ liệu gốc

[Script tái lập](../../../bench/diagnose_circle_turning.py) dùng cùng cửa sổ 6 giây từ lệnh tiến đầu tiên >0.005 m/s, trước STOP, tích phân giữ mẫu theo timestamp nhận trong bag. Đây là chẩn đoán quá độ, không phải đánh giá steady. Kết quả đầy đủ: [rosbag_diagnostic.json](rosbag_diagnostic.json).

| Run | Góc lệnh ROS | Góc proxy encoder | Gyro đã publish | Camera |
|---|---:|---:|---:|---:|
| N lượt 3 | 35.56° | 33.65° | 34.36° | 31.55° |
| Nhãn E1.5 lượt 1 | 70.89° | 66.44° | 14.33° | 14.98° |
| Nhãn E1.5 lượt 2 | 76.82° | 77.07° | -0.85° | 4.75° |

- 150 mẫu `/cmd_vel_robot` mỗi run khớp chính xác `/cmd_vel` sau ánh xạ angular_scale=-1, khi cho phép thứ tự nhận topic khác nhau. Khoảng cách timestamp của cặp khớp tối đa 3.32 ms. Đây là kiểm tra topic bridge, không xác nhận byte thực nhận tại STM32.
- `/imu/data` khớp phép giải mã gyro raw với dấu và thang hiện hành, sai khác chỉ ở độ chính xác dấu phẩy động khi ghép mẫu trong 75 ms. Timestamp topic độc lập có thể làm phép ghép nhân quả lệch một mẫu; không coi đó là lỗi firmware.
- Bias gyro trung vị lúc RPM hai bánh bằng 0 trước chuyển động khoảng -0.001 đến -0.002 rad/s. Bias tĩnh này không giải thích được chênh lệch 60–80° trong 6 giây; không suy ra gyro đã được hiệu chuẩn động hoàn toàn.
- Chuyển vị camera vẫn khoảng 0.52–0.55 m trong cả ba đoạn, so với quãng đường proxy encoder khoảng 0.52–0.58 m. Chuyển vị thẳng và chiều dài đường không phải cùng đại lượng; số này chỉ giúp nhận ra xe vẫn tiến, trong khi chuyển động quay thay đổi rất lớn.
- Mã `state_bridge.py`, `robot_serial_bridge.py`, `custom_ekf_node.py`, `absmc_controller.py` hiện tại có SHA-256 trùng manifest của cả ba run. Không thấy thay mã giữa N và hai run lỗi. Checksum toàn bộ raw của ba run khớp.
- Đối chiếu `info/main.c`: firmware nguồn đã nhân RPM trái 1.22, state bridge giữ wheel_calib_l=1.0; không phát hiện nhân đôi hệ số trong đường hiện hành. Mã nguồn này chưa phải bản đọc lại firmware trên thiết bị.

## Kết luận và xử lý còn cần tại xe

Sai lệch giữa chuyển động thân và RPM tồn tại ngay ở các topic cảm biến gốc, trước EKF/controller. Chưa có bằng chứng để sửa gain, dấu, scale hoặc vô hiệu bảo vệ. Chưa xác định được nguyên nhân vật lý cụ thể; cũng chưa loại trừ lỗi encoder/đường truyền trên phần cứng hoặc firmware thực tế.

Ảnh camera hiện tại đọc thành công, tag còn nhìn thấy, nhưng ảnh từ trên không đủ xác định tiếp xúc mặt sàn, trạng thái caster hoặc tải bên dưới tag. Ảnh được giữ cục bộ trong thư mục build bỏ qua bởi git; không ghi thông tin đăng nhập vào báo cáo.

Người vận hành cần kiểm tra khi đã ngắt nguồn động cơ:

1. Xác nhận có thực sự thêm 1.5 kg trong hai lượt lỗi không; nhãn E1.5 trước đây dựa trên thông tin vận hành, chưa cân/đo độc lập.
2. Kiểm tra tải, dây gá hoặc gầm có chạm bánh/caster/sàn; caster phải xoay tự do khi đặt tải thực tế.
3. Kiểm tra hai bánh chủ động cùng tì sàn, bề mặt lốp và sàn sạch; kiểm tra lốp, moay-ơ và khớp trục có tuột/quay tương đối.
4. Kiểm tra giắc encoder và nguồn, đặc biệt dây bị tải đè/kéo. Nếu cơ khí bình thường, cần đối chiếu chuyển động bánh thực với RPM ở một phép thử riêng có giới hạn và được duyệt trước; không mặc định trượt bánh đã được chứng minh.

Sau khi có kết quả kiểm tra, mới chọn sửa tương ứng và phép kiểm chứng phù hợp. Chưa chạy lại Circle; ngưỡng 15 cm và STOP giữ nguyên. Tuning gain đang chờ giải quyết sai lệch này, ứng viên nominal chưa được triển khai. Không có mirror offline mới; raw cũ vẫn giữ nguyên cùng checksum tại máy.
