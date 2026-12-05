# Khoảng 1.3 kg lệch sau 5 cm — một vòng hoàn tất

Run `20261205_120640_circle_R1p3_v4_gui_1lap` thực hiện theo yêu cầu đặt cùng tải khoảng 1.3 kg về phía sau và chạy lại. Dùng độ lệch 5 cm như phép thử phía trước ngay trước đó, đã thông báo trước chạy. Nhãn `R1p3_rear5cm_user_reported` là nhãn thí nghiệm bổ sung, không phải cấu hình chính thức của protocol. Khối lượng/vị trí do người vận hành báo, chưa cân/đo độc lập; offset x danh định -0.05 m, y/tổng khối lượng để null, không diễn giải offset tải là COM toàn xe.

Giữ nguyên ABSMC V4, R=1 m, v_ref=0.108 m/s; controller 0.18/0.80, bridge 0.22/0.80. Không sửa gain, firmware, hệ số bánh hoặc ngưỡng 15 cm/Home/freshness/publisher count/STOP/chống lệnh đảo bánh. Camera/dashboard xác nhận hiển thị và chạy cùng ca. Home (0.98006,0.02941) m, yaw 90.6989°.

**Finished:** reference đạt 360.202°, camera quay khoảng 361.716°, EKF 361.454° trên các mẫu lệnh tiến được ghi. Cửa sổ chạy đặt 62.2 s, manifest armed 62.674 s gồm độ trễ disarm; không xem bộ hẹn giờ Python là giới hạn thời gian thực cứng.

| Chỉ số vòng đầu 0–360°, gồm startup | Giá trị |
|---|---:|
| RMSE camera / EKF | **2.531 / 2.269 cm** |
| Max camera / EKF | 10.381 / 9.204 cm |
| Mean e_y / std e_y | +1.277 / 1.022 cm |
| RMSE hướng | 1.537° |
| Saturation | 0% |
| Kh1 / Kh2 tại trần | 87.54% / 4.94% |
| Dòng RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state max | 0.083 / 0.086 s |

Không có đủ steady 360–700°; camera là đầu vào EKF, không phải ground truth độc lập. Startup vẫn là đỉnh sai số khoảng 9–10 cm.

## Ba vị trí tải khoảng 1.3 kg, giữ V4

| Vị trí theo người vận hành | Kết quả | RMSE camera / EKF cả vòng đầu |
|---|---|---:|
| Giữa xe | Hoàn tất một vòng | 2.659 / 2.344 cm |
| Trước 5 cm | Hủy sau 8.884 s armed, guard 15 cm | Không đủ vòng để so sánh |
| Sau 5 cm | Hoàn tất một vòng | 2.531 / 2.269 cm |

Lệch sau nhỏ hơn tải giữa 0.128 cm camera và 0.074 cm EKF trong hai lượt này, chưa đủ lượt để kết luận vị trí sau tốt hơn. Home, cách gá/tiếp xúc và điều kiện đầu có khác nhau. Không khẳng định đã sửa lỗi ở vị trí trước chỉ vì vị trí sau chạy được.

Trong cửa sổ chung 4.5 giây đầu, encoder/gyro/camera lần lượt: giữa +24.93/+23.96/+24.07°, trước +46.73/-10.06/-7.85°, sau +20.98/+23.37/+21.18°. Dấu quay của ba nguồn ở vị trí sau đồng thuận, chênh lệch lớn ngược chiều của vị trí trước không tái hiện ở đoạn này. Timestamp nhận topic không đo độ trễ chụp camera; proxy encoder giữ nguyên geometry/dấu hiện hành. Vẫn cần kiểm tra caster, gá tải, tiếp xúc bánh và encoder khi đặt tải trước; không bỏ guard hay đổi hệ số bánh để ép hoàn tất.

STOP quan sát qua ROS, serial STOP độc lập sau cleanup nhận 84 mẫu DATA, RPM cuối (0,0), đủ chuỗi zero. Các node/GUI do ca tạo đã kết thúc. Trước chạy: 6 test STOP/tham số/chống đảo bánh passed; bridge gửi STOP, nhận RPM zero/fresh, Home đạt, publisher duy nhất khi chạy.

Raw: `/home/hoang/exp_logs/20261205_120640_circle_R1p3_v4_gui_1lap/`, CSV/bag/manifest, toàn bộ checksum khớp, file read-only; chưa mirror offline. Snapshot supervisor/pilot và SHA riêng ở `../source_snapshot/`. Giữ V4; chưa tự chạy thêm hoặc đổi gain.

[Metrics](metrics.json), [đồ thị](circle.png), [PDF](circle.pdf), [chẩn đoán ba vị trí](three_positions_diagnostic.json), [độ phủ góc](coverage.json).
