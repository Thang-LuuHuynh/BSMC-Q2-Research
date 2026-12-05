# Tải giữa khoảng 1.3 kg — một vòng ABSMC V4 hoàn tất

Run `20261205_115641_circle_C1p3_v4_gui_1lap` chạy theo yêu cầu người vận hành sau khi báo thêm khoảng 1.3 kg giữa xe. Khối lượng và vị trí do người vận hành báo, chưa cân/đo độc lập; không coi đây là cấu hình C1.5/E1.5 của protocol. Manifest ghi `C1p3_center_user_reported`, payload_mass_kg_nominal=1.3 và cờ approximate=true; offset và tổng khối lượng để null vì chưa đo.

Giữ nguyên ABSMC V4, R=1 m, v_ref=0.108 m/s, controller 0.18/0.80, bridge 0.22/0.80. Không đổi gain, firmware, hệ số bánh hoặc ngưỡng dừng 15 cm, Home, watchdog, chống lệnh đảo bánh. Camera/dashboard hiển thị trước arm và chạy cùng ca. Home (0.97493,-0.01621) m, yaw 90.5137°.

**Finished:** reference 360.250°, camera quay khoảng 362.800°, EKF 363.052° trên các mẫu lệnh tiến ghi được. Cửa sổ chạy đặt 62.2 s; manifest armed 62.685 s gồm độ trễ disarm. Không coi bộ hẹn giờ Python là giới hạn thời gian thực cứng.

| Chỉ số vòng đầu 0–360°, gồm startup | Giá trị |
|---|---:|
| RMSE camera / EKF | **2.659 / 2.344 cm** |
| Max camera / EKF | 10.525 / 9.477 cm |
| Mean e_y / std e_y | +1.525 / 0.817 cm |
| RMSE hướng | 1.836° |
| Saturation | 0% |
| Kh1 / Kh2 ở trần | 83.21% / 14.56% |
| Dòng RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state max | 0.055 / 0.105 s |

Một mẫu đúng sát biên 360.00016° lọt vào bộ lọc 360–700°; **không có đủ cửa sổ steady để so sánh**. `steady_360_700_complete=false`; các thống kê của mẫu biên không phải kết quả steady. Không so RMSE vòng đầu này với các số 360–700° của N hai vòng. Camera cấp dữ liệu cho EKF, không độc lập ground truth.

Trong 6 giây đầu, command yaw tích phân 35.714°, encoder proxy 32.867°, gyro publish 32.322°, camera 32.002°. Chênh lệch lớn của các lượt lỗi trước không tái hiện trong đoạn này. Không kết luận đã xác định/sửa nguyên nhân hai lượt nhãn E1.5 trước đó: tải và vị trí khác, điều kiện trước đó chưa được xác minh.

Lượt trước tải chưa xác minh có RMSE vòng đầu camera/EKF 2.331/2.007 cm; lượt này tăng khoảng 0.328/0.337 cm. Home và tải khác, mỗi cấu hình mới một lượt; đây là mô tả, không chứng minh tác động riêng của khối lượng. Startup vẫn là đỉnh sai số và mean e_y dương còn tồn tại. Giữ V4 ở bước này; chưa đủ dữ liệu để sửa gain chỉ từ một lượt. Lượt lặp dài hơn phải được duyệt riêng.

STOP quan sát qua ROS, serial STOP độc lập sau cleanup nhận 83 mẫu, RPM cuối (0,0), đủ chuỗi zero. Các node/GUI do ca tạo đã kết thúc. Kiểm tra trước ca: test STOP và tham số/chống đảo bánh 6 passed, gửi STOP khi bridge kết nối, RPM zero/fresh trước arm, Home đạt, một publisher khi chạy.

Raw: `/home/hoang/exp_logs/20261205_115641_circle_C1p3_v4_gui_1lap/`, CSV/bag/manifest, toàn bộ checksum khớp, file đặt read-only. Chưa mirror offline. Snapshot supervisor/pilot và SHA riêng ở `../source_snapshot/`.

[Metrics](metrics.json), [đồ thị](circle.png), [PDF](circle.pdf), [chẩn đoán quay](turning_diagnostic.json), [độ phủ góc](coverage.json).
