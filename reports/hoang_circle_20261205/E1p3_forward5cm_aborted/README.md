# Khoảng 1.3 kg, lệch trước 5 cm — hủy bởi guard, đã dừng

Run `20261205_120346_circle_E1p3_v4_gui_1lap` thực hiện theo yêu cầu dịch cùng tải khoảng 1.3 kg về phía đầu xe 5 cm rồi chạy lại một vòng ABSMC V4. Nhãn `E1p3_forward5cm_user_reported`; khối lượng/vị trí do người vận hành báo, chưa đo độc lập. Đây không phải E1.5 của protocol. Offset x danh định +0.05 m, y và tổng khối lượng chưa đo để null; không coi khoảng dịch đặt tải là dịch COM toàn xe.

Giữ nguyên gain V4, R=1 m, v_ref=0.108 m/s; controller 0.18/0.80, bridge 0.22/0.80. Mọi guard 15 cm/Home/freshness/publisher count/STOP/chống lệnh đảo bánh giữ nguyên. Camera và dashboard xác nhận hiển thị. Home (0.99443,0.03812) m, yaw 90.1146°.

**Không hoàn thành vòng:** hủy sau 8.884 s armed, lý do `tracking_error_over_15cm_or_nonfinite`. Reference mới 28.263°, đoạn lệnh tiến ghi được 5.399 s. Mọi tracking error lưu ở đoạn hoạt động đều hữu hạn; max EKF ghi được 14.821 cm, camera 14.799 cm. Callback guard và logger khác nhịp, nên mẫu kích hoạt ngưỡng 15 cm có thể không nằm trong CSV. Không đổi ngưỡng hoặc giả tạo giá trị vượt 15 cm trong dữ liệu lưu.

| Chỉ số đoạn ngắn trước hủy, không phải cả vòng | Giá trị |
|---|---:|
| RMSE camera / EKF | 7.676 / 7.562 cm |
| Heading error mẫu hoạt động cuối | 38.122° |
| Max command v / w | 0.1652 m/s / 0.4172 rad/s |
| Saturation | 0% |
| Kh2 ở trần | 57.35% |
| Dòng RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state max | 0.055 / 0.083 s |

Không có steady 360–700°, không so RMSE đoạn ngắn này với RMSE cả vòng của ca tải giữa.

## So sánh chuyển động quay trên 4.5 giây đầu

Đối chiếu trực tiếp rosbag dùng cùng cửa sổ từ lệnh tiến đầu tiên, timestamp nhận và tích phân giữ mẫu; proxy encoder giữ geometry và dấu cấu hình hiện hành.

| Nguồn góc quay | Tải giữa C1.3 vừa chạy | Lệch trước E1.3 lượt này |
|---|---:|---:|
| Lệnh ROS | +27.17° | +47.75° |
| Encoder proxy | +24.93° | +46.73° |
| Gyro đã publish | +23.96° | -10.06° |
| Camera | +24.07° | -7.85° |

Khi tải giữa, các nguồn góc quay gần nhau. Lượt lệch trước, encoder báo quay theo chiều lệnh trong khi camera và gyro ghi nhận quay ngược trên cửa sổ này. Đường topic `/cmd_vel` → `/cmd_vel_robot` vẫn khớp ánh xạ angular_scale=-1; gyro publish khớp phép giải mã raw. Chênh lệch lớn không được giải thích bằng saturation, stale publication hoặc đổi mã/gain giữa hai ca. Timestamp publication không chứng minh độ trễ chụp camera, và camera là đầu vào EKF chứ không độc lập ground truth.

Điều kiện tải/vị trí đi kèm sự tái xuất hiện của lỗi, nhưng chưa chứng minh nguyên nhân: cần kiểm tra khi ngắt nguồn động cơ xem tải/gá/gầm có cản caster, hai bánh có tì đều, lốp/moay-ơ/khớp trục và encoder có vấn đề khi dịch tải không. Home hai ca có khác nhau; một cặp thử không loại trừ các yếu tố khác. Không tự tăng gain, đổi hệ số bánh hoặc bỏ guard để ép hoàn tất. Chưa tự chạy lại.

STOP quan sát qua ROS; kiểm tra serial STOP độc lập sau cleanup 90 mẫu DATA, RPM cuối (0,0), chuỗi zero đạt. Các node/GUI do ca tạo đã kết thúc. Trước chạy: 6 test STOP/tham số/chống đảo bánh passed, bridge gửi STOP và có RPM zero/fresh, Home đạt, publisher duy nhất khi chạy.

Raw giữ tại `/home/hoang/exp_logs/20261205_120346_circle_E1p3_v4_gui_1lap/` gồm CSV/bag/manifest; toàn bộ checksum khớp, file đặt read-only. Chưa mirror offline. Supervisor/pilot và SHA riêng ở `../source_snapshot/`.

[Metrics](metrics.json), [đồ thị](circle.png), [PDF](circle.pdf), [đối chiếu tải giữa/lệch trước](center_vs_forward_diagnostic.json), [độ phủ góc](coverage.json).
