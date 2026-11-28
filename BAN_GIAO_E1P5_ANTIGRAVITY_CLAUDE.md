# Bàn giao E1.5 từ Codex cho Antigravity và Claude

Ngày 27/11/2026. Người dùng yêu cầu chuyển vai trò: Anti là đầu mối vận hành, được chạy ROS node/serial như Codex để đo; kết quả cuối do Anti và Claude rà và chốt. Duy trì quyền kiểm soát của người vận hành tại xe. Đọc AGENTS.md trước khi thực hiện. Không suy rộng nhiệm vụ đo servo thành quyền sửa gain, giới hạn, PID, watchdog hoặc nạp firmware.

## Trạng thái và đường dẫn

- Workspace /home/thang/Q2. Ubuntu 22.04 ROS2 Humble. Người vận hành tại hiện trường là bạn của chủ account.
- m0=1.899 kg do người vận hành cân. E1.5 dự kiến tổng 3.399 kg, gồm khối1kg +0.5kg xếp chồng tâm đồng trục, lệch trước 5cm theo mốc mô hình. CHƯA xác nhận người vận hành đã gá tải chắc và đặt xe sẵn sàng.
- Base mới USB PC, Rover UART STM32. Đã sửa địa chỉ đích của Rover ở máy người vận hành; chiều về DATA đã hoạt động, tầng MAC chiều đi đã test bật/tắt/bật. Không cần flash thêm để nhận dạng.
- Port ổn định /dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0. Đọc115200 8N1 không flow control. Kiểm tra ownership trước mở. Mở serial có thể reset Base; đợi khởi động và xả dữ liệu cũ.
- DATA,l,r,g = RPM trái×10 (đã LPF và hiệu chỉnh1.22 ở STM32), RPM phải×10, gyro rad/s×1000. Thực tế20Hz. Không có timestamp/sequence robot. Dùng host monotonic nhận gói, không gọi interarrival là one-way latency.
- Gửi trực tiếp serial CMD,v,w CRLF. Dấu trong các manifest là w_serial, không tự đồng nhất với ROS. Bridge legacy angular_scale=-1.0; nếu dùng ROS cần xác minh signs.
- STOP CRLF xóa setpoint/tích phân PID theo source main.c. Đã nhiều lần xác nhận RPM0 sau STOP; mất link từng làm lượt hủy không xác nhận dừng. Chưa chứng minh có failsafe độc lập trên STM32. Người vận hành cần trực ngắt động lực. Timeout PC không đảm bảo STOP đến xe khi radio đứt.
- Khi bàn giao không có tiến trình giữ cổng. Các script chạy bằng /tmp trong buổi đo hiện KHÔNG còn tồn tại. Viết launcher mới có thể kiểm tra bằng replay trước; không tự phát lệnh trong bước tạo/kiểm thử launcher.

## Sự cố cần nhớ

Đã có va tường tại 20261127_130339_Tv_N_running_step_r03 khi chạy nhiều lượt dài nối tiếp. Không chạy tự động hàng loạt. Mỗi lần một lượt, công bố quãng đường/vùng cung, xác nhận vị trí/vùng trống và chờ đặt lại sau mỗi lượt. Khoảng trống từng được operator xác nhận chỉ ~2m phía trước; không suy ra trống mọi hướng. Xác nhận lại khi đổi tải hoặc chiều cung.

Gyro sau đó có bias +.26 rồi -.323 rad/s khi xe đứng yên. Hiệu chuẩn ở PC 200mẫu/10s, kiểm tra60mẫu/3s. Nguồn /home/thang/exp_logs/20261127_131242_gyro_stationary_calibration/calibration.json.
bias_rad_s=-0.323035. gyro_cal=gyro_wire/1000-bias. Baseline/after_stop các log cuối gần0±.002. Hệ số này CHƯA áp vào ROS state_bridge/EKF. Sau reset MCU hoặc phiên mới, kiểm tra đứng yên và hiệu chuẩn lại nếu cần, không sử dụng bias cố định bất chấp sensor session. Không tự viết lại firmware.

## Bộ không tải đã thu và đã được Anti rà

Inventory /home/thang/exp_logs/20261127_133540_N_running_steps_collection/inventory.json.
Archive /home/thang/exp_logs/20261127_133540_N_running_steps_collection.tar.gz và .sha256. Hiện chỉ bản cục bộ, chưa thấy ổ ngoài để mirror.
Raw từng lượt nằm ở các directory inventory; giữ nguyên raw, ghi cột bù riêng/metadata.
- Tv short: warmup v=.08,w=0 3s → .14 3s → .08 3s → STOP, ghi5s.
  Có5lượt calibrated: 131333_r03 và 132608_repeat01,132705_repeat02,132754_repeat03,132847_repeat04.
  repeat03 quãng.678m vì warmup3s chưa đạt nền: bắt đầu chuyển động2.63s, cuối warmup chỉ.0181m/s. Đánh dấu step_up không hợp lệ, giữ step_down; không xóa log.
  n=4 step_up t63=.182±.011s,t90=.222±.011s; step_down n=5 t63=.173±.015,t90=.224±.021. Gain gần1, overshoot/undershoot35–45% bước.
- Tw moving: v=.10,w0 3s → v=.10,w_serial +/- .40 10s → v=.10,w0 3s → STOP, ghi5s.
  Dương3lượt: 131527,132939,133044. Âm3lượt:133152,133349,133450.
  Dương end1s mean=.4158±.0115rad/s; t63=.734±.289s,t90=1.599±.355s. Âm -.4134±.0083;t63=.346±.037,t90=.455±.023.
  Return-to-straight t63~.21–.22s. End window1s/2s có ảnh hưởng dương, nên báo sensitivity. Không gọi một t63 là tau máy.
- Công thức v=(l+r)/20*pi*.063/60; w_encoder=(r-l)/10*pi*.063/60/.17. Đối chiếu gyro_cal.
- Fits cũ Tv=.092s,Tw=.100s bị bác bỏ làm plant tau. Dữ liệu startup0 có stiction lớn, LPF20Hz và overshoot. Không thay cấu hình bằng cặp số đó.
- Báo đáp ứng servo vòng kín hiệu dụng theo chiều/chuyển tiếp: t10/t63/t90, overshoot tính trên bước nhảy, gain, coupling v-w, Mean SD và n; không gộp protocol3s/6s hoặc trước/sau bias/va chạm thiếu giải thích.
- Claude cần phản biện độ tin cậy mô hình, không ép first-order. Chứng chỉ ABSMC có điều kiện, không đồng nghĩa phần cứng nghiệm thu.

## Công việc Anti tiếp nhận cho E1.5

1. Đọc inventory/raw và tài liệu này. Trao đổi người vận hành xác nhận tải/chụp vị trí, caster, pin, nguồn, gyro, vùng trống và ngắt động lực sẵn. Kiểm tra đứng yên10s sau xả buffer, đúng20Hz, RPM0, gyro đã bù gần0 và ổn định.
2. Thiết kế launcher hữu hạn một lượt: không auto-start lúc import; không chạy batch; tên file độc nhất open x, manifest metadata tải/bias/sign/source; ghi baseline, event từng pha, timestamp sau ghi serial, raw RPM/gyro. Bắt lỗi ở finally gửi STOP, poststop dùng mẫu mới xác nhận RPM0, đánh dấu aborted nếu không xác nhận. Có watchdog mất mẫu>.25s; sai số gyro phải trừ bias hiện phiên; không reset port khi một reader khác hoạt động. Giữ bảo vệ quãng đường ước tính nhưng không coi encoder là phát hiện tường.
3. Bài thẳng: chọn protocol ngắn phù hợp2m. N đã dùng3s/pha, quãng~.81m; Anti đề nghị warmup4s cho tải, phải tính quãng và công bố lại. Nếu warmup chưa xác lập thì hủy/đánh dấu thay vì tính step_up từ nền giả; không kéo dài tự động vô hạn để vượt vùng trống.
4. Bài quay moving như N, v=.10,w_serial +/-.40; warmup3s (cần kiểm chứng đạt nền), quay10s, vềthẳng3s. Quãngđặt1.6m, estimate N1.51m; vùng cong khác đoạn thẳng. Giới hạn v/w trong AGENTS. Không tự tăng gain, PWM hay trần. Pilot một lượt từng bài/từng chiều, kiểm tra rồi mới thống nhất5thẳng +3dương +3âm với người vận hành.
5. Sau mỗi lượt dừng, báo kết quả và chờ đặt lại. Không khởi chạy các lượt còn lại theo lời “đường trống” cũ sau khi xe đã di chuyển. Khi mất link, sensor bất thường, không thấy bánh0 hoặc chạm vật thì dừng đợt; yêu cầu người trực ngắt động lực và kiểm tra.
6. Ghi dữ liệu tại ~/exp_logs trên ext4; immutable raw+SHA256; tar.gz riêng, mirror offline khi có đích. Đánh dấu các lượt lỗi, không bỏ qua chọn kết quả đẹp.
7. Chuyển Claude inventory+đồ thị+bảng kết quả bằng Orca. Claude đọc độc lập, phản biện model và việc chấp nhận từng lượt. Anti/Claude cùng đưa kết luận cho người dùng. Không cần đợi Codex để tiếp tục công việc đã được user cấp quyền; duy trì các xác nhận vật lý từng lượt.

Bộ paper sau nhận dạng vẫn là kế hoạch có điều kiện: Circle76; Eight+18, Square N+9 sau khi node/profile được nghiệm thu, tối đa103 không tính pilot/servo. Chưa thực hiện bộ này. Không dùng quyền nhận dạng E1.5 để chạy tự động bộ paper.
