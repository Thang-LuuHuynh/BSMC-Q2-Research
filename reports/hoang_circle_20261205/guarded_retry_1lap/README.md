# Lượt chạy lại một vòng ABSMC V4 — hoàn tất

Run `20261205_114825_circle_v4_guarded_retry_gui_1lap` chạy theo yêu cầu “chạy lại đi”, sau thông báo giữ đầy đủ bảo vệ. Không tắt ngưỡng 15 cm, Home, watchdog, STOP, kiểm tra publisher hoặc chống lệnh đảo bánh. Giữ gain V4, R=1 m, v_ref=0.108 m/s, giới hạn controller 0.18 m/s và 0.80 rad/s; bridge 0.22/0.80. Không đổi firmware hoặc hệ số bánh. Chỉ rút thời lượng ca xuống khoảng một vòng.

**Hoàn tất:** reference đạt 360.239°, camera quay khoảng 362.006°, EKF khoảng 361.755° trên các mẫu lệnh tiến được ghi. Thời lượng armed trong manifest 62.584 s gồm độ trễ disarm/cleanup sau cửa sổ chạy đặt 62.2 s; không coi 62.2 s là giới hạn thời gian thực cứng. Camera và dashboard được xác nhận hiển thị trước khi arm. Home (0.96582, 0.03681) m, yaw 90.3567°.

| Chỉ số cửa sổ vòng đầu 0–360°, gồm startup | Giá trị |
|---|---:|
| RMSE camera | 2.331 cm |
| RMSE EKF | 2.007 cm |
| Max camera / EKF | 9.930 / 8.906 cm |
| RMSE hướng | 1.515° |
| Saturation | 0% |
| Kh1 / Kh2 tại trần | 91.61% / 3.52% |
| Tuổi camera / robot_state lớn nhất | 0.063 / 0.096 s |

Không có cửa sổ steady 360–700° ở ca một vòng; không so trực tiếp RMSE trên với RMSE steady của các ca N hai vòng. Camera cấp dữ liệu cho EKF, không phải ground truth độc lập. Startup vẫn có sai số gần 9–10 cm; không kết luận toàn bộ vòng chỉ lệch 1 cm từ các thông báo tại vài thời điểm.

STOP đã quan sát qua ROS; kiểm tra serial STOP độc lập sau cleanup nhận 84 mẫu, RPM cuối (0,0), đủ chuỗi zero. Tiến trình ca và các node/GUI do ca tạo đã kết thúc. Raw CSV/bag/manifest giữ tại `/home/hoang/exp_logs/20261205_114825_circle_v4_guarded_retry_gui_1lap/`, checksum toàn bộ khớp, file đặt chỉ đọc; chưa có mirror offline.

## Kiểm tra lại chênh lệch quay

Trong cùng cách lấy 6 giây đầu như chẩn đoán trước: góc lệnh 35.448°, encoder proxy 32.692°, gyro đã publish 32.573°, camera 32.153°. Chênh lệch lớn của hai ca lỗi trước không xuất hiện trong cửa sổ này. Đây không phải bằng chứng đã sửa được lỗi có tải: tải và vị trí tải của ca này chưa được xác nhận độc lập, nên manifest ghi `payload_unverified_guarded_retry`, các giá trị khối lượng/độ lệch để null; không tự gán N hoặc E1.5. Chưa có chỉnh sửa phần mềm điều khiển hoặc sửa cơ khí được xác nhận.

Có 9 dòng logger với RPM trái -0.7 rpm lúc startup (t≈3.16–4.28 s), RPM phải 0; có thể gồm mẫu cache lặp lại. Không gọi đây là lệnh đảo bánh: lệnh hai bánh theo geometry vẫn tiến. Chưa xác định đó là chuyển động nhỏ thực hay nhiễu encoder. Giữ lại [các dòng này](negative_rpm_samples.json), không loại khỏi metrics.

Kiểm tra trước chạy: test STOP và test tham số chuyển động/chống đảo bánh 6 passed; bridge gửi STOP khi kết nối và nhận RPM zero trước arm. Home, camera/EKF/telemetry fresh, không có publisher lệnh khác; hai GUI hiển thị. Mọi guard giữ nguyên và không kích hoạt hủy ca này.

[Metrics](metrics.json), [đối chiếu cảm biến](turning_diagnostic.json), [đồ thị](circle.png), [PDF](circle.pdf). Snapshot supervisor/pilot có trong `../source_snapshot/` và hash riêng. Giữ V4; không có dữ liệu mới biện minh đổi gain chỉ từ ca một vòng này.
