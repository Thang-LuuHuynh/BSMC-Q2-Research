# E1.5 V4 lượt lặp thứ hai — hủy, đã xác nhận dừng

Run `20261205_112601_circle_E1p5_v4_repeat2_gui_2lap` thực hiện theo yêu cầu chạy lại, không đổi gain V4, geometry, speed, giới hạn hoặc ngưỡng hủy 15 cm. Tải vẫn là nhãn E1.5 do người vận hành báo: thêm 1.5 kg, tâm tải tiến 5 cm, giữa ngang; chưa đo độc lập. Trước arm, camera Paper1 đọc Home (0.97135,0.03191) m, yaw 90.4285°. Camera và dashboard được xác nhận hiển thị.

Ca hủy sau **9.748 giây armed**, lý do `tracking_error_over_15cm_or_nonfinite`. Các mẫu lưu hữu hạn, max EKF đã ghi 14.929 cm; callback kích hoạt guard có thể không trùng nhịp logger. Reference chỉ đạt **32.42°**, không có dữ liệu steady 360–700°, không hoàn thành vòng đầu. Không diễn giải RMSE đoạn ngắn như một lượt Circle hợp lệ.

STOP quan sát được trong manifest. Kiểm tra độc lập sau cleanup nhận 83 mẫu DATA, RPM cuối (0,0), chuỗi zero đạt. Các tiến trình/node/GUI do ca tạo đã kết thúc. Ngưỡng hủy vẫn giữ nguyên; không phát thêm lệnh khi nhận yêu cầu tiếp tục chạy.

## Đoạn hủy

| Chỉ số trên đoạn ngắn | Giá trị |
|---|---:|
| RMSE camera / EKF | 7.980 / 7.877 cm |
| Max camera / EKF ghi được | 14.566 / 14.929 cm |
| Saturation | 0% |
| Kh2 ghim trần | 64.29% |
| Mẫu RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state max | 0.070 / 0.079 s |

## Chênh lệch quay lặp lại khi có tải

Đối chiếu chẩn đoán trên cửa sổ ngắn chung khoảng 6.12 giây đầu tracking, chọn theo độ dài ca hủy ngắn nhất. Cửa sổ này không thay cửa sổ đánh giá hiệu năng 360–700°. Tích phân proxy dùng RPM/gyro cache, hình học và dấu đang cấu hình; không phải hiệu chuẩn mới.

| Nguồn góc quay | N lượt 3 | E1.5 lượt 1 | E1.5 lượt 2 |
|---|---:|---:|---:|
| Camera | 33.51° | 14.50° | 3.99° |
| EKF | 32.62° | 15.14° | 5.85° |
| Gyro proxy | 34.93° | 15.12° | -1.77° |
| RPM proxy | 34.30° | 71.29° | 78.70° |

Hai lượt E1.5 đều cho proxy RPM lớn hơn nhiều so với chuyển động quay thân xe ghi bởi camera/gyro; ở N các nguồn gần nhau. Chưa xác định nguyên nhân cụ thể: tiếp xúc/trượt bánh, tải/caster hoặc encoder cần được kiểm tra. Không suy ra rằng tăng gain, tăng hệ số bánh hoặc nâng ngưỡng hủy sẽ giải quyết được vấn đề.

Giữ xe dừng để kiểm tra cơ cấu gá tải, tiếp xúc hai bánh chủ động, caster và tính đúng của phép đo RPM khi có tải. Không bỏ guard, không tự chạy tiếp hoặc đổi gain/firmware/hiệu chỉnh bánh. Ứng viên nominal chưa chạy và chưa được xác minh cho tình trạng tải hiện tại.

Raw log tại `/home/hoang/exp_logs/20261205_112601_circle_E1p5_v4_repeat2_gui_2lap/`, đúng nhãn E1.5, có CSV/bag/manifest/hash nguồn; checksum toàn bộ raw khớp và file raw đặt chỉ đọc. Chưa mirror offline. [Metrics](metrics.json), [chẩn đoán hai ca hủy](two_aborts_diagnostic.json), [đồ thị](circle.png), [PDF](circle.pdf).
