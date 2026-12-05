# Nominal V2 pilot đầu tiên — hoàn tất, kết quả hỗn hợp

Người vận hành xác nhận đã tháo tải và duyệt một vòng với k1=0.32, k2=10, k3=2.8. Run thực sự chuyển động: `20261205_124059_circle_N_candidate_v2_gui_1lap_localhost`, profile `circle_hoang_nominal_v2`, N do người vận hành xác nhận. R=1 m, v_ref=0.108 m/s, gain khác/giới hạn/calibration/firmware và toàn bộ bảo vệ giữ nguyên. Camera/dashboard xác nhận hiển thị. Không ghi đè V4 hoặc tự chạy thêm.

**Finished**, phase reference sau settling đạt 360.332°. Armed manifest 62.576 s gồm độ trễ disarm, cửa sổ đặt 62.2 s. STOP quan sát qua ROS, kiểm tra serial STOP độc lập sau cleanup nhận 83 mẫu DATA, RPM cuối (0,0), đủ chuỗi zero; các node/GUI do ca tạo đã kết thúc.

## Kết quả và so cùng cửa sổ với V4

Đã tính lại cả ba baseline N và V2 trên cùng phase origin tại diagnostic tracking đầu tiên sau settling, cùng cửa sổ 0–360°, giữ startup. Các giá trị EKF trong bảng dùng tracking error controller đã publish, cùng định nghĩa báo cáo từng ca. Chưa có đủ cửa sổ steady 360–700° của V2.

| Chỉ số vòng đầu, gồm startup | V4 N, trung bình ba lượt | V2, một lượt |
|---|---:|---:|
| Camera position RMSE | 2.247 cm | **2.125 cm** |
| Controller/EKF position RMSE | 1.908 cm | **1.828 cm** |
| Controller heading RMSE | 1.504° | **1.687°** |
| Heading std | 1.284° | **1.473°** |
| Command w peak-to-peak | 0.1791 rad/s | **0.2364 rad/s** |

V2 camera RMSE giảm mô tả 5.42%, controller/EKF position RMSE giảm 4.20%; heading RMSE tăng 12.17%, heading std tăng 14.65%, peak-to-peak lệnh quay tăng 32.03%. Một lượt V2 so ba V4 ở thời điểm/Home khác nhau chưa đủ kết luận cải thiện có tính lặp lại hoặc gain mới tốt hơn toàn diện. Peak-to-peak là biên độ trên cả vòng gồm startup, không đồng nghĩa tần số chattering.

Đoạn **90–340°**, cửa sổ thăm dò có cùng góc ở cả bốn run: mean e_y V4 +1.137 cm → V2 +0.860 cm; camera RMSE 1.930 → 1.722 cm; controller/EKF RMSE 1.536 → 1.359 cm. Heading RMSE 1.331 → 1.387°. Không gọi đoạn này là steady 360–700°.

V2 max camera/controller error 10.040/9.075 cm, vẫn nằm ở startup. Saturation 0%, dòng RPM âm L/R=0/0, Kh1/Kh2 ở trần 94.79%/5.21%; tuổi publication camera/robot_state max 0.097/0.080 s. Chưa chứng minh giảm đỉnh khởi động.

Kết luận: tăng phản hồi ngang có tín hiệu giảm bias e_y, nhưng không chốt V2 thành mặc định do heading/command excursion tăng và điều kiện đầu chưa được ghép như nhau. Giữ profile V2 riêng để kiểm chứng thêm khi có duyệt; không tự đổi gain kế tiếp hoặc thử có tải từ kết quả này.

## Lần thử bị chặn trước arm và cách khắc phục kết nối

Lần đầu `20261205_123829_circle_N_candidate_v2_gui_1lap` bị `pre_arm_camera_stale`, duration_armed=0, mọi lệnh ghi được đều (0,0). Có lỗi UDP multicast CycloneDDS; STOP độc lập 125 mẫu, zero đạt, raw checksum khớp. Đây không phải một ca tracking V2 và không có RMSE để xếp hạng. [Biên bản lần không arm](../prearm_camera_stale/result.json).

Sau đó camera-only với ROS_LOCALHOST_ONLY=1 nhận 351 pose trong ca kiểm tra hữu hạn, calibration loaded. Thực hiện lại đúng ca đã duyệt với ROS chỉ giao tiếp nội bộ máy, không đổi camera network credentials, control law hoặc guard. Run chuyển động ghi rõ `ros_network_scope` trong manifest; lần này tất cả watchdog và guard hoạt động, không hủy. Cấu hình mạng khác baseline có thể ảnh hưởng timing, nên cần tính vào giới hạn so sánh.

Trong 6 giây đầu chuyển động: encoder proxy +35.17°, gyro đã publish +36.62°, camera +30.22°. Dấu quay cùng chiều, không tái hiện sai lệch ngược chiều như tải trước. Tuổi publication mới không chứng minh camera acquisition latency.

## Sửa mốc pha trong công cụ phân tích

Adapter publish pose EKF hiện tại làm desired trong giai đoạn settling. Vì vậy desired_yaw hữu hạn đầu tiên không nhất thiết là hướng neo của Circle. Ở V2, mốc cũ lệch 4.185°: nó tạo 18 dòng giả rơi vào 360–700° trong khi run chỉ khoảng một vòng. Đã sửa `bench/analyze_hoang_circle.py` để neo ở diagnostic tracking hữu hạn đầu tiên sau settling, và tính lại cả ba V4 trong thư mục `baseline_recomputed/`. Raw không thay đổi. Kiểm tra offline với drift settling 4° + tracking đúng một vòng và trường hợp không có tracking đều pass.

Metrics mới V2 có một mẫu rất sát 360°; `steady_360_700_complete=false`, không diễn giải thành kết quả steady. Các báo cáo cũ ngoài thư mục so sánh này vẫn là snapshot theo phiên bản phân tích lúc tạo; không trộn các định nghĩa phase hoặc EKF cache với controller error.

## Dữ liệu và kiểm chứng

Raw: `/home/hoang/exp_logs/20261205_124059_circle_N_candidate_v2_gui_1lap_localhost/`, CSV/bag/manifest và checksum toàn bộ khớp, file read-only; chưa mirror offline. Trước chạy đã đối chiếu SHA controller installed với bản qua 12 test offline, đúng gain delta; 6 test STOP/tham số/chống đảo bánh pass. Bridge STOP và RPM zero/fresh, Home, GUI, publisher count được kiểm tra trước arm.

[Metrics](metrics.json), [so sánh chi tiết](comparison.json), [đồ thị so sánh](comparison.png), [PDF](comparison.pdf), [đồ thị riêng](circle.png), [diagnostic quay](turning_diagnostic.json). Script tái lập so sánh `bench/compare_circle_candidate.py`. Baseline source/install V4 vẫn giữ nguyên; V2 chạy từ workspace riêng `build/ros2_hoang_candidate_v2`.
