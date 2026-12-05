# Pilot E1.5 V4 — đã hủy và xác nhận dừng

Run `20261205_111914_circle_E1p5_v4_gui_2lap` đã arm theo yêu cầu người vận hành sau hướng dẫn đặt E1.5: thêm 1.5 kg, tâm tải tiến 5 cm so với trung điểm trục hai bánh chủ động, lệch ngang bằng 0. Nhãn tổng khối lượng 3.399 kg là danh định; khối lượng và vị trí tải chưa được đo độc lập trong phiên.

Giữ nguyên ABSMC `circle_v4_servo_matched`, R=1 m, v_ref=0.108 m/s, hai vòng dự kiến, calibration Paper1 đã xác nhận, giới hạn và chặn đảo chiều như ba lượt N. Camera/dashboard được xác nhận hiển thị trước arm. Không đổi gain, firmware hoặc hiệu chỉnh bánh.

## Trạng thái và dữ liệu

- Ca hủy sau 10.656 giây armed bởi `tracking_error_over_15cm_or_nonfinite`. Các mẫu lưu được hữu hạn; sai số tăng tới gần ngưỡng 15 cm. Guard và logger nhận topic theo callback khác nhau nên mẫu kích hoạt không nhất thiết trùng mẫu CSV cuối.
- Chỉ đạt khoảng 38.89° reference và 7.16 giây dữ liệu tracking dương; chưa hoàn thành vòng đầu và không có mẫu 360–700°. Không báo RMSE steady hoặc so trực tiếp RMSE đoạn hủy với RMSE steady N.
- STOP xác nhận trong manifest. Kiểm tra độc lập sau cleanup nhận 113 mẫu telemetry, RPM cuối (0,0), chuỗi zero đạt. Các node/GUI do ca tạo đã dọn. Không chạy lại tự động.
- Raw log `/home/hoang/exp_logs/20261205_111914_circle_E1p5_v4_gui_2lap/`: CSV, bag, manifest nhãn E1.5, source/calibration hash. Checksum toàn bộ raw khớp, file raw chỉ đọc. Chưa mirror offline.

## Quan sát đoạn tracking ngắn

Các số sau chỉ mô tả đoạn hủy 0–38.89°, không phải kết quả Circle ổn định:

| Chỉ số | Giá trị |
|---|---:|
| Max camera / EKF lưu được | 15.081 / 14.997 cm |
| RMSE camera / EKF trên đoạn ngắn | 7.908 / 7.913 cm |
| e_y cuối đoạn | +14.953 cm |
| e_theta cuối đoạn | +23.87° |
| Omega command cuối đoạn | 0.37232 rad/s |
| Saturation lệnh | 0% |
| Kh2 ghim trần | 69.44% mẫu đoạn ngắn |
| Mẫu RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state max | 0.047 / 0.081 s |

Không thấy stall theo timestamp công bố trong đoạn này. Điều đó không chứng minh tuổi ảnh lúc thu hoặc loại trừ buffering camera.

## Đối chiếu quay thân xe với RPM

Dùng cùng khoảng khoảng 7.16 giây đầu tracking; proxy encoder tích phân từ RPM đã ghi và hình học đang cấu hình (đường kính 0.063 m, trục 0.17 m), gyro dùng dấu ROS -1 như state_bridge. Đây là phân tích dữ liệu cache, không phải phép hiệu chuẩn hoặc khẳng định trượt bánh.

| Nguồn góc quay | Lượt N thứ ba | Lượt E1.5 bị hủy |
|---|---:|---:|
| Camera | 40.85° | 14.77° |
| EKF | 40.85° | 15.07° |
| Tích phân gyro proxy | 41.19° | 17.36° |
| Tích phân RPM proxy | 40.01° | 89.26° |

Camera và gyro cùng cho thấy quay thân xe nhỏ hơn nhiều so với proxy RPM ở E1.5, trong khi lượt N các nguồn gần nhau. Đây là dấu hiệu cần kiểm tra tiếp xúc bánh/trượt, caster hoặc cơ cấu tải gây cạ/đè lệch, cùng phép đo encoder khi có tải. Chưa đủ để chọn một nguyên nhân duy nhất hoặc quy lỗi cho riêng gain. Không thay hệ số bánh 1.22, không nâng trần lệnh hoặc ngưỡng hủy để che chênh lệch này.

## Quyết định

Giữ xe dừng và giữ nguyên gain V4. Người vận hành kiểm tra tĩnh tải/gá có chạm bánh hoặc caster, che tag hay làm giảm tiếp xúc một bánh chủ động với sàn không. Làm rõ chênh lệch quay trước khi chạy lại hoặc đánh giá gain mới; ứng viên nominal đã chuẩn bị chỉ có kiểm tra có điều kiện cho N, chưa có nghiệm thu E1.5. Không coi ca hủy là baseline E1.5 hoàn tất.

[Metrics](metrics.json), [đối chiếu ngắn](short_window_diagnostic.json), [đồ thị](circle.png), [PDF](circle.pdf).
