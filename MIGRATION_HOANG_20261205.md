# Chuyển môi trường ABSMC Circle từ máy thang sang hoang — 05/12/2026

Người vận hành xác nhận repo trước đây chạy trên máy thang, hiện clone về máy hoang. Chưa chạy xe, chưa mở serial, chưa flash hoặc thay gain, calibration, giới hạn hay STOP/watchdog.

## Phần đã xác minh

- ROS2 Humble và colcon có sẵn. Python có serial, OpenCV, NumPy, SciPy và pytest.
- Kiểm tra ROS graph ngoài sandbox: không thấy node xe, chỉ thấy `/parameter_events` và `/rosout`. Có USB CP2102; chưa xác nhận thiết bị này là đường kết nối STM32.
- `/home/hoang/ros2_ws` có BSMC, chưa tìm thấy ABSMC đã cài ở lần kiểm kê đầu phiên. Không chỉnh workspace này.
- `/home/thang/Q2/Code_moi_nhat` và `/home/hoang/exp_logs` không có trên máy hiện tại. Chưa có manifest/Gate 1/log mới để đối chiếu.
- Build riêng package được clone tại `info/Paper1-main/Paper1-main/src/amr_control`, giữ nguyên source. Workspace: `/home/hoang/Paper2/BSMC-Q2-Research/build/ros2_hoang`, trên ext4, build/install/log được Git bỏ qua. `colcon build`: 1 package thành công.
- 12 test hiện có thuộc `TestABSMCAgainstMATLAB` và `TestEnableResetAndLegacyAdapter` của bộ tham chiếu PASS. Test `test_robot_serial_bridge_stop.py` của package ROS2: 1 PASS, dùng serial giả. Đây là kiểm tra phần mềm, chưa nghiệm thu phần cứng.

## Những phần còn thiếu trước khi chạy

1. Controller ROS2 trong bản clone chỉ có profile đến V4; không có `circle_c205_smooth`. Bộ tham chiếu nghiên cứu có profile này nhưng chưa chuyển vào triển khai, chưa thay gain.
2. Đã khôi phục `amr_control/camera.py` từ `/home/hoang/Paper1/Paper1-main/src/amr_control/amr_control/camera.py` theo yêu cầu người vận hành. Đã loại tài khoản/mật khẩu mặc định; bắt buộc đọc `CAMERA_USERNAME`/`CAMERA_USER`, `CAMERA_PASSWORD`/`CAMERA_PASS` và `CAMERA_IP` từ môi trường; `CAMERA_PORT` mặc định 554. URL encode thông tin đăng nhập RTSP; log lỗi HTTP không in exception có thể chứa thông tin kết nối. Giữ nguyên các phương thức ước lượng pose và hằng calibration của nguồn, chưa xác nhận calibration đúng với camera hiện tại. Đã cho phép theo dõi file đã làm sạch bằng Git. Không mở stream. 3 test credentials và 6 test relocalization hiện có PASS offline.
3. Thiếu `amr_control/absmc_references.py` mà runner chiến dịch cần. Runner vẫn có đường dẫn cứng `/home/thang/...`; chưa sửa sang một triển khai chưa hoàn chỉnh.
4. Có `config/floor_homography.yaml` trong clone, nhưng chưa xác nhận đây là calibration đúng của camera/vùng chạy hiện tại. Cần đối chiếu cấu hình máy thang và Home.
5. Bridge ROS2 có mặc định giới hạn 0.25 m/s và 0.90 rad/s, cao hơn cận AGENTS 0.22 và 0.80. Chưa khởi động bridge; cần trình cấu hình giới hạn cụ thể và được duyệt trước khi dùng. Chưa xác minh hiệu chỉnh bánh 1.22 xuyên suốt triển khai.
6. Chưa xác minh STOP/RPM-zero thực tế, dấu bánh/đảo chiều, telemetry, pose mới, một nguồn lệnh và đường ngắt động lực. Ca có chuyển động cần duyệt riêng.
7. Chưa có thư mục raw log thực và đích mirror offline được xác nhận.

## Bước tiếp theo

Mới nhất: E1.5 lượt 2 `20261205_112601_circle_E1p5_v4_repeat2_gui_2lap` tiếp tục hủy sau 9.748 giây armed bởi guard 15 cm. STOP/RPM zero xác nhận, các tiến trình/node/GUI đã dọn. Không bỏ guard hoặc chạy tiếp khi người vận hành yêu cầu liên tục; ưu tiên kiểm tra tĩnh tải/bánh/caster và chênh lệch đo quay lặp lại. [Báo cáo](reports/hoang_circle_20261205/E1p5_v4_repeat2_aborted/README.md). Gain/firmware/calibration bánh giữ nguyên, raw có hash nhưng chưa mirror offline.

Mới nhất: ca E1.5 V4 `20261205_111914_circle_E1p5_v4_gui_2lap` hủy bởi guard sai số 15 cm sau 10.656 giây armed. STOP/RPM zero xác nhận, các node/GUI đã dọn. Có chênh lệch lớn camera/gyro so với tích phân RPM khi có tải; chưa kết luận nguồn. Giữ nguyên gain và cận, kiểm tra tĩnh tải/gá/bánh/caster và đo lường trước khi duyệt ca mới. Xem [báo cáo](reports/hoang_circle_20261205/E1p5_v4_aborted/README.md). Chưa có steady E1.5 hoặc backup offline.

Cập nhật mới nhất: đã hoàn tất lượt thứ ba N V4 `20261205_110409_circle_N_v4_repeat3_gui_2lap`, hai vòng, gain giữ nguyên, camera/dashboard hiển thị. STOP/RPM zero xác nhận, checksum raw khớp. Camera/EKF RMSE 360–700°=1.827/1.383 cm. Đã đủ ba pilot N; khuyến nghị chuẩn bị E1.5 cùng V4 sau xác nhận tải/Home và duyệt ca riêng, chưa chạy thêm hoặc đổi gain. [Tổng hợp ba lượt](reports/hoang_circle_20261205/README.md) có Home thực và hạn chế startup/backup/Gate cũ. Mọi node/GUI do ca tạo đã dọn.

Lượt mới nhất: `20261205_105844_circle_N_v4_repeat_gui_2lap` chạy lại đúng V4 hai vòng N theo yêu cầu, có camera và dashboard hiển thị. Finished, STOP/RPM zero xác nhận. Camera/EKF RMSE 360–700°=2.014/1.454 cm. Mọi node/GUI do ca tạo đã dọn. Không đổi gain hoặc chạy ứng viên; xem [bảng so sánh hai lượt](reports/hoang_circle_20261205/README.md). Chưa có mirror offline.

Cập nhật mới nhất: người vận hành xác nhận camera/vùng sàn giữ nguyên như Paper1 và tiếp tục yêu cầu chạy. Đã hoàn tất Circle N V4 hai vòng, run `20261205_104702_circle_N_absmc_v4_2lap`, STOP/RPM zero xác nhận; không đổi gain baseline. Báo cáo và ứng viên gain chưa chạy ở [báo cáo Circle](reports/hoang_circle_20261205/README.md). Bản ứng viên được build riêng, không thay baseline. Các mục chờ phía dưới là lịch sử trước xác nhận này; Gate cũ vẫn giữ FAIL và backup offline vẫn chưa có.

### Đối chiếu Home sau khi người vận hành báo đặt lại xe

- Kiểm tra tĩnh với homography của clone: 351 mẫu, pose cuối x=1.07830 m, y=-0.01330 m, yaw=92.1104°. Không phát lệnh chuyển động.
- Phát hiện file `/home/hoang/Paper1/Paper1-main/floor_homography.yaml` (SHA-256 `87e8d5b0f9781b9a690a70b57eb90f69e0e7c65a0ad3ec48e768dbe7225b6278`) khác file trong clone (SHA-256 `1ee71dd4e1dde45250c57fb2c674d0de6bfbcac72053e55b21a35b7ee6ae8aa9`). File root và config của Paper1 giống nhau. Không được tự coi calibration của clone là đúng cho camera Paper1 vừa khôi phục.
- Đối chiếu tĩnh bằng runtime override sang file Paper1, không sửa YAML: 350 mẫu, pose cuối x=1.01126 m, y=-0.01592 m, yaw=92.0072°. Chênh lệch tọa độ x khoảng 6.7 cm giữa hai calibration; chưa xác nhận file nào đúng với vị trí lắp camera/vùng sàn hiện tại. Không dùng kết quả này để xác nhận xe đã hoặc chưa được dịch chuyển.
- Đã hỏi người vận hành camera và vùng sàn hiện tại có giữ nguyên như lúc chạy Paper1 không. Đang chờ trả lời trước khi chọn calibration triển khai. Không chạy lại ca dấu, Circle hoặc thay gain trong bước này.

### Ca đã được duyệt và thực hiện lúc 10:25 ngày 05/12

- Người vận hành duyệt ca kiểm tra dấu N: v=0.08 m/s, omega ROS=+0.25 rad/s, 1.5 giây; bridge áp dụng giới hạn 0.22 m/s và 0.80 rad/s bằng runtime override. Không đổi gain/firmware/calibration. Ca này không phải chạy Circle.
- Raw log: `/home/hoang/exp_logs/20261205_102552_hoang_sign_gate_N_ccw/`; có manifest, hash source, samples.csv, log node và SHA256SUMS. File kết quả được chuyển mode chỉ đọc. Chưa mirror offline: không có đích backup ghi được được xác nhận. Không coi bản local là backup USB.
- Preflight đạt: camera, EKF, telemetry mới, RPM zero và không có nguồn `/cmd_vel` khác. Cửa sổ lệnh thực 1.50085 giây.
- Gate 1 chính thức **FAIL**: dấu bridge, camera và odom đúng; delta yaw EKF ngay cuối cửa sổ chỉ 0.06612 rad, dưới ngưỡng có sẵn 0.08 rad. Không hạ ngưỡng hoặc sửa verdict sau khi xem kết quả.
- STOP xác nhận trong manifest; kiểm tra độc lập sau dọn node nhận 159 mẫu telemetry, RPM cuối (0,0), chuỗi zero đạt. Các tiến trình thử đã kết thúc.
- Phân tích bổ sung: camera cuối cửa sổ +6.05°, EKF +3.79°; sau ổn định cả hai +23.72°. Camera vượt +1° ở khoảng 1.30 giây sau bắt đầu lệnh; pose tiếp tục thay đổi trong cửa sổ sau lệnh. Cần tách trễ camera/ước lượng với đáp ứng cơ khí trước khi tuning, không suy luận đây chỉ là lỗi gain. Dịch chuyển camera đầu-cuối khoảng 5.78 cm.
- Log cleanup có exception EKF shutdown hai lần và race serial reader khi đóng cổng; xuất hiện khi dọn tiến trình, không phải lý do Gate FAIL. Chưa sửa STOP/watchdog.
- Chưa chạy vòng tròn và chưa thay gain. Bước kế tiếp là kiểm tra timing chuỗi camera/encoder/EKF, rồi trình ca xác minh; không coi Gate FAIL này là điều kiện cho phép chạy Circle.

### Kiểm tra tĩnh trực tiếp sau khi khôi phục camera

- Đã giữ thông tin đăng nhập cũ từ node Paper1-main trong `build/ros2_hoang/.env` cục bộ, mode 0600, được Git bỏ qua. Không in giá trị, không đưa secrets vào code theo dõi.
- Camera chạy kiểm tra giới hạn 20 giây, đã kết thúc: 351 mẫu `/odom_camera`, homography nạp thành công. Pose cuối x=1.08505 m, y=-0.05125 m, yaw=90.9155°. Chưa nghiệm thu calibration; vị trí gần Home cũ có cảnh báo vượt vùng hiệu chuẩn.
- Kiểm tra CP2102 giới hạn 5 giây: chỉ ghi `STOP\r\n`, không ghi CMD nonzero. Nhận 174 mẫu DATA; RPM cuối (0,0), 5 mẫu cuối đều zero. Kết quả này xác nhận quan sát đứng yên sau khi gửi STOP, chưa chứng minh đáp ứng dừng từ trạng thái đang chuyển động hoặc xử lý đảo chiều. Cổng đã đóng sau kiểm tra.
- Chưa khởi động controller, chưa chạy thử quỹ đạo, chưa thay gain, firmware, calibration hoặc cận lệnh. Muốn chạy kiểm tra dấu/Gate 1 cần duyệt đúng ca trong lượt hiện tại theo AGENTS.

Đang chờ xác nhận còn truy cập máy thang hay chỉ còn Git clone. Nếu còn, lấy bộ source triển khai đầy đủ (đặc biệt references), cấu hình chạy, calibration và manifest/log gần nhất để đối chiếu hash. Nếu chỉ còn clone, cần khôi phục các module thiếu và kiểm tra offline trước khi lập ca kiểm tra phần cứng. Camera đã được kiểm tra tĩnh như trên; thông tin đăng nhập được giữ cục bộ trong `.env`, không gửi secrets vào chat. Không dùng build thành công làm điều kiện đủ để arm xe.
