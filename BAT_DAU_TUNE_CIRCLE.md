# Bắt đầu phiên Codex — tuning ABSMC Circle

File bàn giao tạo ngày 04/12/2026 theo yêu cầu người vận hành. Đọc file này khi mở phiên mới, sau đó đọc AGENTS.md và kế hoạch liên kết bên dưới. Nếu có code/log mới hơn, đối chiếu và cập nhật nhận định trước khi chọn ca.

## Câu nhắc để người vận hành gửi cho Codex

> Đọc BAT_DAU_TUNE_CIRCLE.md và AGENTS.md. Bắt đầu buổi tuning ABSMC hình tròn: kiểm tra workspace, code/profile, log mới nhất và trạng thái hệ thống bằng các kiểm tra chỉ đọc/offline. Chuẩn bị ca chạy cụ thể để tôi duyệt. Sau mỗi ca đã được duyệt, chạy tiến trình nền, theo dõi, thu log, phân tích sai số và đề xuất bước tiếp theo.

Câu nhắc này cho phép chuẩn bị và kiểm tra chỉ đọc/offline. Không phải phê duyệt chuyển động, thay gain hoặc flash. Người vận hành duyệt riêng từng ca và thay đổi theo AGENTS.md.

## Mục tiêu và ưu tiên

Người vận hành muốn tuning Circle để xe bám sát và mượt ở không tải, tải giữa và tải lệch. Hoàn thiện Circle trước, sau đó đến số 8 rồi vuông. Ưu tiên cùng một profile cho các tải của cùng quỹ đạo khi khả thi.

Giảm RMSE vị trí đồng thời giảm dao động hướng và lệch bán kính. Chạy lặp để xác nhận; không chọn cấu hình chỉ từ lượt đẹp nhất. Các lượt hiện có là pilot/tuning, chưa phải ma trận thực nghiệm chính thức.

## Trạng thái đã biết

Mới nhất sau khi người vận hành duyệt gain V2 và xác nhận tháo tải: N V2 `20261205_124059_circle_N_candidate_v2_gui_1lap_localhost` **finished** một vòng, k1=0.32/k2=10/k3=2.8; mọi guard giữ nguyên, camera/dashboard hiển thị. STOP độc lập 83 mẫu, RPM cuối (0,0), cleanup xong; hash raw khớp, chưa mirror offline. Camera/controller RMSE vòng đầu 2.125/1.828 cm; so ba V4 cùng cửa sổ trung bình 2.247/1.908 cm, mean e_y 90–340° 1.137→0.860 cm nhưng heading RMSE 1.504→1.687° và w peak-to-peak 0.179→0.236 rad/s. Kết quả hỗn hợp, chưa chốt V2 thành baseline, chưa tự chạy tiếp/đổi gain. Lần `20261205_123829...` trước đó chưa arm do camera stale/DDS multicast, mọi cmd=0; camera-only 351 pose với ROS_LOCALHOST_ONLY=1 rồi mới thực hiện lại cùng ca đã duyệt. Đã sửa phase analysis neo diagnostic tracking đầu tiên sau settling và tính lại cả V4/V2 để tránh bias reference lúc đứng chờ 4.185° ở V2. Không đủ steady V2. [Báo cáo pilot V2](reports/hoang_circle_20261205/tuning_phase2/N_v2_run1/README.md). V4 source/install giữ nguyên, V2 workspace riêng; V1 chưa chạy.

Sau yêu cầu tune tiếp: đã chuẩn bị profile mới `circle_hoang_nominal_v2` k1=0.32, k2=10, k3=2.8 (V4=0.35/6/2), các gain khác và guard giữ nguyên. Chỉ offline, **chưa chạy hoặc triển khai lên baseline**. Phân tích startup max khoảng 9 cm, mean e_y 90–340° khoảng 1–1.8 cm; reduced model và frozen-state replay 11,738 mẫu chỉ hỗ trợ chọn ca, không dự đoán hiệu năng xe/startup. Kiểm tra miền N có điều kiện pass, build ext4 riêng `build/ros2_hoang_candidate_v2`, 12 test offline trên module candidate pass. Supervisor N một vòng đã chuẩn bị ở `build/ros2_hoang/run_circle_candidate_v2_1lap.py`, yêu cầu xác nhận thật qua flag; ca đề xuất tháo tải N, R1m/v0.108, camera/dashboard, 15cm/Home/watchdog/STOP giữ nguyên. Chờ duyệt cụ thể gain/ca theo AGENTS trước physical test. [Báo cáo tuning phase2](reports/hoang_circle_20261205/tuning_phase2/README.md). V1 cũ vẫn chưa chạy; lỗi tải trước chưa được giải quyết.

Sau yêu cầu so sánh ABSMC/BSMC và chỉ dẫn log ở Paper1-main: đã tìm bảy ca BSMC payload ngày 10/10 tại `/home/hoang/Paper1/Paper1-main/paper_runs/payload_circle/set01/`, tính lại cùng cửa sổ với sáu ca ABSMC chọn trước. BSMC N camera RMSE vòng đầu 2.474 cm, steady 2.561 cm; ABSMC N ba lượt vòng đầu trung bình 2.247 cm, steady 1.843 cm. BSMC cũ 1.5 kg giữa/trước +5cm vòng đầu 2.619/2.927 cm và hoàn tất; ABSMC 1.3 kg giữa 2.659 cm, trước hủy; chưa đủ để xếp hạng thuật toán vì khác campaign/base mass/tải/giới hạn/calibration chưa xác minh. [So sánh có provenance và CSV](reports/hoang_circle_20261205/absmc_vs_bsmc/README.md). Không chạy BSMC mới hoặc đổi gain trong bước này.

Mới nhất: người vận hành yêu cầu cùng tải khoảng 1.3 kg về sau và chạy lại; đã thông báo/áp dụng độ lệch sau 5 cm. Run `20261205_120640_circle_R1p3_v4_gui_1lap` **finished**, reference 360.202°, camera/dashboard hiển thị, V4 và mọi guard giữ nguyên. RMSE vòng đầu gồm startup camera/EKF 2.531/2.269 cm, max 10.381/9.204 cm, saturation 0%, RPM âm L/R=0/0; không đủ steady. STOP độc lập 84 mẫu, RPM cuối (0,0), cleanup xong; hash raw khớp, chưa mirror offline. Cùng cửa sổ 4.5 s đầu encoder/gyro/camera +20.98/+23.37/+21.18°; vị trí sau không tái hiện lỗi ngược chiều của vị trí trước trong đoạn này. Tải giữa và sau đều hoàn tất một lượt, trước +5 cm hủy; chưa kết luận nguyên nhân cơ khí hoặc ưu thế vị trí từ một lượt. [Báo cáo tải sau](reports/hoang_circle_20261205/R1p3_rear5cm_1lap/README.md). Giữ gain và bảo vệ; không tự chạy tiếp.

Mới nhất: sau khi người vận hành dịch cùng tải khoảng 1.3 kg về đầu xe 5 cm và yêu cầu chạy lại, run `20261205_120346_circle_E1p3_v4_gui_1lap` **hủy** sau 8.884 s armed do guard 15 cm; mới reference 28.263°, chưa một vòng/không steady. Camera/dashboard hiển thị, gain V4 và mọi guard giữ nguyên. STOP độc lập 90 mẫu, RPM cuối (0,0), cleanup xong; raw hash khớp, chưa mirror offline. So sánh 4.5 s đầu: tải giữa trước encoder/gyro/camera +24.93/+23.96/+24.07°; lệch trước lần này +46.73/-10.06/-7.85°. Lỗi chênh lệch RPM/chuyển động tái hiện, chưa kết luận nguyên nhân; kiểm tra caster/tiếp xúc bánh/gá tải/moay-ơ/encoder, không tự bỏ guard/đổi gain/chạy tiếp. [Báo cáo E1.3 +5cm](reports/hoang_circle_20261205/E1p3_forward5cm_aborted/README.md). Tải/vị trí do người vận hành báo; đây không phải E1.5 protocol.

Mới nhất: người vận hành báo thêm khoảng 1.3 kg giữa xe và duyệt chạy lại. Run `20261205_115641_circle_C1p3_v4_gui_1lap` **finished**, reference 360.250°, camera/dashboard hiển thị, gain V4 và mọi guard giữ nguyên. RMSE vòng đầu gồm startup camera/EKF 2.659/2.344 cm, max 10.525/9.477 cm, saturation 0%, RPM âm L/R=0/0. Chỉ có một mẫu sát biên 360°, không đủ steady 360–700° (đã đánh dấu incomplete). 6 giây đầu encoder/gyro/camera gần 32°, không tái hiện sai lệch lớn cũ trong đoạn này. STOP độc lập 83 mẫu, RPM cuối (0,0), cleanup xong; raw hash khớp, chưa mirror offline. Payload 1.3 kg approximate/giữa xe do người vận hành báo, chưa đo offset; không coi là C1.5/E1.5 hoặc xác minh đã sửa lỗi cũ. [Báo cáo C1.3](reports/hoang_circle_20261205/C1p3_center_1lap/README.md). Giữ gain, không tự chạy thêm.

Mới nhất sau yêu cầu “chạy lại đi”: `20261205_114825_circle_v4_guarded_retry_gui_1lap` **finished** khoảng một vòng, reference 360.239°, giữ nguyên V4 và mọi guard (15 cm/Home/freshness/STOP/chống lệnh đảo bánh). Camera/dashboard hiển thị. STOP xác nhận, serial độc lập 84 mẫu RPM cuối (0,0), node/GUI đã dọn. RMSE toàn vòng đầu gồm startup: camera 2.331 cm, EKF 2.007 cm, max 9.930/8.906 cm, saturation 0%; không có steady 360–700°. Tải ca này chưa xác minh, manifest ghi unknown/null, không coi đây là N/E1.5 hoặc bằng chứng lỗi có tải đã sửa. Trong 6 giây đầu encoder/gyro/camera đều khoảng 32°, chênh lệch lớn cũ không tái hiện. Có 9 dòng cache RPM trái -0.7 rpm startup; giữ trong báo cáo. Raw checksum khớp, chưa mirror offline. [Báo cáo lượt một vòng](reports/hoang_circle_20261205/guarded_retry_1lap/README.md).

Sau yêu cầu xử lý lỗi: đã đối chiếu trực tiếp rosbag ở chế độ chỉ đọc, kiểm tra mã và đọc một ảnh camera, không chạy xe. Lượt lỗi cuối trong 6 giây: góc lệnh 76.82°, encoder proxy 77.07°, camera 4.75°, gyro -0.85°. Topic qua bridge khớp ánh xạ dấu, không tìm thấy lỗi phần mềm đã xác nhận để vá. Chưa sửa xong nguyên nhân vật lý/encoder; đang cần người vận hành xác nhận tải thực tế và kiểm tra caster, tiếp xúc bánh, moay-ơ/khớp trục, dây encoder. Không đổi gain/bảo vệ. Xem [chẩn đoán mới](reports/hoang_circle_20261205/fault_diagnosis/README.md); script tái lập `bench/diagnose_circle_turning.py` không mở ROS node hoặc serial.

Mới nhất 05/12 sau yêu cầu chạy lại E1.5: `20261205_112601_circle_E1p5_v4_repeat2_gui_2lap` hủy sau 9.748 giây armed, guard 15 cm; reference chỉ 32.42°, không steady. STOP/RPM zero xác nhận, các node/GUI đã dọn. Chênh lệch quay RPM/camera/gyro lặp lại trên hai ca E1.5, chưa giải thích. Giữ xe dừng, không bỏ guard hoặc tăng gain/giới hạn để chạy cưỡng bức; kiểm tra tải/gá, bánh/caster/tiếp xúc và đo RPM trước khi lập ca mới. [Báo cáo ca lặp hủy](reports/hoang_circle_20261205/E1p5_v4_repeat2_aborted/README.md). Raw có SHA-256, chưa backup offline; chưa có E1.5 hoàn tất hoặc ứng viên đã chạy.

Mới nhất sau ca có tải 05/12/2026: pilot E1.5 V4 `20261205_111914_circle_E1p5_v4_gui_2lap` hủy sau 10.656 giây armed vì guard sai số 15 cm; STOP/RPM zero xác nhận, các node/GUI đã dọn. Chỉ đạt 38.89° reference, không có steady 360–700°. Trong khoảng 7.16 giây tracking: camera quay 14.77°, gyro proxy 17.36°, encoder proxy 89.26°; ở N các nguồn đều gần 40°. Chưa kết luận nguyên nhân; kiểm tra tải/gá, bánh/caster/tiếp xúc và phép đo encoder trước khi tăng gain hay chạy lại. Không đổi gain/giới hạn/firmware/calibration bánh, không nâng ngưỡng hủy. [Báo cáo E1.5 hủy](reports/hoang_circle_20261205/E1p5_v4_aborted/README.md). Raw có SHA-256, chưa mirror offline. Ba lượt N trước đó vẫn giữ nguyên; chưa có E1.5 hoàn tất hoặc ứng viên đã thử trên xe.

Cập nhật mới nhất 05/12/2026 lúc kết thúc lượt 11:04: đã đủ ba pilot N V4, mỗi lượt hai vòng, cùng gain/calibration. Run mới `20261205_110409_circle_N_v4_repeat3_gui_2lap` finished, camera/dashboard hiển thị, STOP/RPM zero xác nhận; camera/EKF RMSE 360–700°=1.827/1.383 cm, saturation 0%, RPM âm L/R=0/0. Ba lượt EKF RMSE 1.420/1.454/1.383 cm; Home giữa các lượt có thay đổi, startup vẫn max EKF gần 9 cm. Xem [tổng hợp và quyết định](reports/hoang_circle_20261205/README.md). Khuyến nghị chuẩn bị baseline E1.5 giữ V4 sau xác nhận tải/Home và phê duyệt ca riêng; chưa tự chạy có tải hoặc ứng viên. Các node/GUI đã dọn, raw có SHA-256 nhưng chưa mirror offline. Gate dấu cũ vẫn FAIL, không đổi verdict.

Cập nhật cuối lượt lặp 05/12/2026: run `20261205_105844_circle_N_v4_repeat_gui_2lap` hoàn tất hai vòng N V4, camera/dashboard hiển thị trước khi arm và trong ca; STOP/RPM zero xác nhận. Cửa sổ 360–700°: camera RMSE 2.014 cm, EKF 1.454 cm, saturation 0%, RPM âm L/R=0/0. Gain giữ nguyên baseline, ứng viên chưa chạy. Đã dọn node/GUI sau ca. Xem bảng hai lượt trong [báo cáo](reports/hoang_circle_20261205/README.md). Raw log có SHA-256, chưa mirror offline; phê duyệt ca lặp này không dùng để chạy ca mới.

Cập nhật mới nhất 05/12/2026: đã chạy Circle N ABSMC V4 hai vòng trên máy hoang theo yêu cầu người vận hành, dùng calibration Paper1 sau khi người vận hành xác nhận camera/vùng sàn giữ nguyên. Run `20261205_104702_circle_N_absmc_v4_2lap` finished, STOP/RPM zero xác nhận. Cửa sổ 360–700°: camera RMSE 1.687 cm, EKF 1.420 cm; startup max EKF 8.933 cm, báo riêng. Đã chuẩn bị ứng viên nominal k1=0.30, k2=10, k3=2.8, kiểm tra offline có điều kiện; chưa áp dụng hoặc chạy ứng viên. Gate dấu cũ vẫn FAIL, không sửa verdict. Chưa có mirror offline. Xem [báo cáo đầy đủ](reports/hoang_circle_20261205/README.md); các đoạn bên dưới là lịch sử, không phải phê duyệt ca mới.

Cập nhật phiên 05/12/2026: repo được clone từ máy thang sang máy hoang; đã build riêng bản ROS2 trong clone và kiểm tra offline, chưa chạy xe. Đã khôi phục node camera từ Paper1-main trên máy hoang, tách credentials sang môi trường; chưa kết nối thử hoặc xác nhận calibration. Bản triển khai còn thiếu reference và chưa có profile c205_smooth. Xem [bàn giao chuyển máy](MIGRATION_HOANG_20261205.md) trước khi tiếp tục; đây không phải trạng thái sẵn sàng chạy hay phê duyệt chuyển động.

Cập nhật mới hơn cùng phiên: camera đã chạy kiểm tra tĩnh. Đã thực hiện đúng ca kiểm tra dấu 1.5 giây được người vận hành duyệt, log `20261205_102552_hoang_sign_gate_N_ccw`; STOP/RPM zero xác nhận, Gate 1 FAIL vì delta yaw EKF ngay cuối cửa sổ dưới ngưỡng. Có trễ quan sát/đáp ứng cần phân tích tiếp. Đã dọn các tiến trình, chưa chạy Circle hoặc đổi gain; xem chi tiết và tình trạng backup trong bàn giao chuyển máy. Ca đã duyệt không phải quyền chạy ca mới.

Nguồn gần nhất đã đối chiếu: tổng hợp pilot 01/12/2026. Chưa xác nhận có log sau ngày đó trên máy xe.

Circle R=1 m, v_d=0.108 m/s, omega_d=0.108 rad/s. So sánh pilot trên cửa sổ 360–700°:

| Tải/controller | Camera RMSE | EKF RMSE | Ghi chú |
|---|---:|---:|---|
| N / BSMC-Fixed | 2.62 cm | 2.23 cm | Một pilot |
| N / ABSMC V4 | 1.94 cm | 1.63 cm | Profile khác c205_smooth |
| E1.5 / BSMC-Fixed | 3.87 cm | 3.73 cm | Hướng mượt hơn ABSMC |
| E1.5 / ABSMC c205_smooth, lượt 172402 | 2.64 cm | 2.48 cm | Hoàn tất, STOP xác nhận |
| E1.5 / ABSMC c205_smooth, lượt 173838 | 3.07 cm | 2.82 cm | Hoàn tất, STOP xác nhận |

c205_smooth E1.5 còn mean e_y=+2.04 đến +2.35 cm, std sai số hướng 4.29–4.97°. BSMC-Fixed E1.5 có mean e_y=+3.63 cm, std hướng 0.81°. ABSMC giảm sai số vị trí nhưng còn đánh đổi độ mượt. Chưa xác nhận c205_smooth trên N bằng bộ lượt tương đương.

Không lấy camera làm ground truth độc lập với EKF; camera cũng là đầu vào bộ ước lượng. Không gán số liệu mô phỏng cho xe thực.

## Làm ngay ở đầu phiên

1. Đọc AGENTS.md, kiểm tra git status và bảo toàn thay đổi người dùng. Đọc [kế hoạch chi tiết](KE_HOACH_TUNE_SANG_MAI_20261205.md).
2. Tìm workspace ROS2 thực đang dùng, source và executable đã cài; xác nhận trên ext4. Repo nghiên cứu hiện ở `/home/hoang/Paper2/BSMC-Q2-Research`. Không giả định đây là workspace ROS2 đã build.
3. Kiểm kê log mới nhất ở thư mục exp_logs thực tế, đọc manifest và source hash. So với snapshot 01/12, ưu tiên cấu hình mới hơn đã xác minh nếu có.
4. Đối chiếu profile, toàn bộ gain/K_init, calibration, giới hạn và remap từ source tới executable. Kiểm tra ROS graph/topic đang có bằng thao tác chỉ đọc nếu ROS2 sẵn sàng.
5. Kiểm tra telemetry, camera coverage, Home, chỉ một nguồn lệnh và hồ sơ STOP/dấu bánh. Ca kiểm tra STOP/dấu có thể làm xe chuyển động nên cần duyệt riêng. Người vận hành có mặt và có đường ngắt động lực tại chỗ.
6. Trình bày đúng một ca đề xuất: tải, controller/profile, gain, R, tốc độ, số vòng/thời lượng, Home, giới hạn, mã run, đường dẫn log và điều kiện dừng. Chờ người vận hành duyệt ca này trước khi chạy.

Không khởi động node điều khiển chuyển động hoặc phát lệnh nonzero trong bước kiểm tra chỉ đọc. Đặc biệt, không dùng `--operator-confirmed` như sự thay thế cho phê duyệt thực tế.

## Các điểm vướng đã phát hiện

- `bench/run_absmc_campaign.py` có INSTALL_BIN và SRC_ROOT trỏ cứng tới `/home/thang/Q2/Code_moi_nhat`. `bench/v5_gain_screen.py` cũng có đường dẫn cũ. Chưa sửa vì chưa xác nhận workspace triển khai. Xác nhận đích rồi chuẩn bị cấu hình/sửa đường dẫn trong phạm vi được phép; không chạy mù lệnh cũ.
- Runner phụ thuộc `amr_control.absmc_references`; chưa tìm thấy file module này trong repo nghiên cứu đã kiểm tra. Phải tìm trong workspace thật và xác nhận tương thích.
- `circle_c205_smooth` có trong controller tham chiếu. `circle_v6_damped` và R3c chỉ thấy đề xuất trong báo cáo, chưa thấy trong controller đã kiểm tra. Không gọi tên profile chưa tồn tại hoặc coi R3c đã được chứng minh/triển khai.
- Cận phần cứng theo AGENTS: v không vượt 0.22 m/s, |omega| không vượt 0.80 rad/s, left_wheel_factor=1.22 giữ nguyên. Runner cũ đặt v_max=0.18, w_max=0.80. Module tham chiếu có mặc định w_max=0.85 nên phải kiểm tra override xuyên suốt. Không tăng giới hạn để cải thiện bám.
- Cận nhiễu C1.5/E1.0 trong certificate cũ là nội suy, chưa đo; kết quả PASS có điều kiện, không bảo đảm RMSE hoặc an toàn của mọi lượt.
- Home cũ x≈1.09 m làm vòng vượt vùng hiệu chuẩn. Mốc x=1.00 m, y=0, yaw=90° chỉ là đề xuất cần kiểm tra lại, kể cả biên lệch thực tế.
- `bench/ros2_sign_test.py` giữ hai bánh tiến; không dùng v=0 để quay tại chỗ bằng script này.

## Trình tự tuning sau khi được duyệt

1. N với profile hiện hành đã xác nhận; đề xuất pilot hai vòng.
2. E1.5 cùng profile nếu N đạt điều kiện kỹ thuật; lập baseline mới.
3. Phân tích XY, sai số e_x/e_y/e_theta, lệnh quay từng thành phần, Kh1/Kh2, clipping, RPM và tuổi pose. Phân biệt dao động điều khiển với bất thường telemetry/bánh.
4. Đề xuất một thay đổi hoặc một nhóm thay đổi có giả thuyết rõ; nêu giá trị cũ/mới và ảnh hưởng dự kiến. Kiểm tra offline, điều kiện lý thuyết/cận lệnh trước khi trình duyệt gain và ca thử.
5. Kiểm chứng ứng viên N rồi E1.5, lặp lại nếu triển vọng. Hướng tới ít nhất 3 lượt hợp lệ mỗi tải cho xác nhận tuning; chưa thay thế 5 lượt/ô của chiến dịch chính thức.
6. Khi ổn định, kiểm tra C1.5 và E1.0 bằng cùng profile rồi quyết định khóa Circle.

Phân tích steady dùng cửa sổ 360–700° khi dữ liệu đủ, startup báo riêng. Khi so với c205 gốc chỉ đạt 685°, dùng cửa sổ chung 360–685° và ghi rõ. Không đổi cửa sổ sau khi thấy kết quả để chọn lượt đẹp.

## Chạy nền và lưu dữ liệu

Chạy nền trong phiên đang hoạt động sau phê duyệt ca cụ thể, có theo dõi tiến trình và telemetry; không để robot chạy không người giám sát. Không tự hẹn giờ chạy vào buổi sau. Phiên Codex đóng không bảo đảm giám sát; kết thúc ca và xác nhận dừng trước khi rời phiên.

Mỗi run mới ghi trên ext4 tại `~/exp_logs/YYYYMMDD_HHMMSS_<run_id>/` của tài khoản thực đang chạy. Ghi CSV/bag, manifest provisional/final, source hash, gain, tải/offset, pin, calibration, Home, lệnh trước/sau giới hạn, timestamps, sự kiện và STOP/RPM-zero. Mirror raw log và SHA-256 sang nơi backup đã xác nhận; không ghi đè run cũ.

Sau mỗi lượt báo ngắn: trạng thái, RMSE camera/EKF, max error, mean/std e_y, RMSE/std hướng, omega peak-to-peak, saturation, Kh2 ghim trần, STOP và quyết định tiếp theo. Giữ mọi ca hủy cùng lý do.

## Kiểm tra offline đã có

Ngày 04/12 chạy 12 test hiện có trong hai lớp `TestABSMCAgainstMATLAB` và `TestEnableResetAndLegacyAdapter`: tất cả PASS. Đây là kiểm tra phần mềm tham chiếu, không nghiệm thu workspace ROS2 hay STOP thực tế trên xe.

## Nguồn cần mở khi cần chi tiết

- [Kế hoạch sáng 05/12](KE_HOACH_TUNE_SANG_MAI_20261205.md).
- [Tổng hợp ngày 01/12](1thang12/README.md), [bảng log](1thang12/summary_metrics_20261201.csv).
- [Controller tham chiếu](00_PROJECT/02_Q2_Development/absmc_hw_integration/absmc_controller.py).
- [Runner hiện có](bench/run_absmc_campaign.py).
- [Luật ABSMC và định lý](00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md).
- [Checkpoint](CONTEXT_CHECKPOINT.md): phần lịch sử có đường dẫn máy cũ và nội dung điều phối cũ, cần đối chiếu với chỉ dẫn hiện hành của người vận hành.

## Bàn giao cuối mỗi phiên

Cập nhật file này hoặc ghi một file kết quả có ngày, liên kết tại đây: workspace thực, profile/hash, run ID mới, metric, lượt hủy/lý do, thay đổi đã được duyệt và việc đầu tiên phiên sau. Không ghi secrets. Không lưu phê duyệt ca cũ như quyền chạy một ca mới.
