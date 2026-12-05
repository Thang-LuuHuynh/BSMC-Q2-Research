# Circle không tải trên máy hoang — 05/12/2026

Mới nhất sau duyệt gain: [N V2 pilot một vòng](tuning_phase2/N_v2_run1/README.md) đã hoàn tất và xác nhận STOP. Camera RMSE vòng đầu 2.125 cm so trung bình V4 2.247 cm, bias ngang giảm, nhưng heading/biên lệnh quay tăng; chưa chốt V2 mặc định. Có một lần camera/DDS chặn trước arm, không chuyển động; retry cùng ca dùng ROS nội bộ máy. Baseline/candidate đã tính cùng mốc tracking sau settling; raw giữ nguyên, chưa mirror offline.

Tuning tiếp đã chuẩn bị [ứng viên nominal V2](tuning_phase2/README.md): k1=0.32, k2=10, k3=2.8; build riêng, 12 test offline pass, chưa chạy xe hoặc thay V4. Ca đề xuất một vòng N sau tháo tải, giữ toàn bộ bảo vệ; cần duyệt gain/ca cụ thể. Mô hình/replay chỉ là screening, không chứng minh startup hoặc lỗi tải trước đã cải thiện.

Mới nhất lúc 12:08: [tải khoảng 1.3 kg lệch sau 5 cm](R1p3_rear5cm_1lap/README.md) hoàn tất một vòng ABSMC V4, camera/dashboard hiển thị, STOP/RPM zero xác nhận. RMSE cả vòng đầu camera/EKF 2.531/2.269 cm, saturation 0%; giữ nguyên gain và mọi guard. Tải giữa trước đó cũng hoàn tất, tải trước +5 cm hủy; mỗi vị trí mới một lượt, không kết luận vị trí sau tối ưu hay lỗi trước đã được sửa.

Mới nhất lúc 12:04: [tải khoảng 1.3 kg lệch trước 5 cm](E1p3_forward5cm_aborted/README.md) hủy sau 8.884 s armed bởi guard 15 cm, chưa đủ vòng; STOP/RPM zero xác nhận. Gain và mọi bảo vệ giữ nguyên. Lượt này camera/gyro ghi nhận quay ngược trong khi encoder báo quay theo lệnh; cần kiểm tra tiếp xúc/caster/gá tải và encoder trước khi ép tiếp hoặc đổi gain. Ca tải giữa ngay trước vẫn giữ kết quả hoàn tất.

Mới nhất lúc 11:58: [một vòng với tải giữa khoảng 1.3 kg](C1p3_center_1lap/README.md) theo người vận hành báo đã hoàn tất, camera/dashboard hiển thị; STOP/RPM zero xác nhận. Giữ V4 và mọi bảo vệ. RMSE vòng đầu camera/EKF 2.659/2.344 cm, gồm startup; không đủ steady 360–700°. Đây là tải thực nghiệm bổ sung C1.3 do người vận hành báo, không tự coi là C1.5/E1.5 trong protocol.

Lượt mới nhất theo yêu cầu chạy lại: [một vòng V4 có bảo vệ, tải chưa xác minh](guarded_retry_1lap/README.md) hoàn tất lúc 11:49, STOP/RPM zero xác nhận. Không thay gain hoặc bỏ ngưỡng. RMSE vòng đầu camera/EKF 2.331/2.007 cm gồm startup, không phải cửa sổ steady của bảng N bên dưới. Không coi ca này là xác minh đã sửa lỗi E1.5.

Chẩn đoán sau yêu cầu xử lý lỗi: [đối chiếu rosbag và các kiểm tra còn cần tại xe](fault_diagnosis/README.md). Chưa xác nhận lỗi phần mềm có thể vá; sai lệch quay đã có ở topic cảm biến gốc. Chưa chạy xe hoặc thay gain/bảo vệ trong bước chẩn đoán này.

Đã chạy ba ca ABSMC V4 không tải, mỗi ca hữu hạn hai vòng theo yêu cầu người vận hành, ghi CSV/bag và xác nhận STOP. Lượt thứ hai và ba có camera và dashboard hiển thị trên desktop để người vận hành theo dõi. Chưa chạy ứng viên gain mới.

Mới nhất: E1.5 lượt lặp `20261205_112601_circle_E1p5_v4_repeat2_gui_2lap` cũng hủy, sau 9.748 giây armed bởi guard 15 cm. Đã xác nhận STOP/RPM zero và dọn tiến trình. Chênh lệch RPM so với camera/gyro lặp lại; giữ xe dừng, chưa bỏ guard hoặc phát lệnh tiếp. Cần làm rõ tiếp xúc bánh/tải/caster và đo RPM trước khi tiếp tục physical tuning. [Báo cáo E1.5 lượt 2](E1p5_v4_repeat2_aborted/README.md).

Cập nhật có tải: pilot E1.5 V4 `20261205_111914_circle_E1p5_v4_gui_2lap` đã hủy sau 10.656 giây armed do sai số gần/vượt ngưỡng 15 cm; STOP/RPM zero xác nhận. Camera/gyro ghi nhận quay ít hơn nhiều so với tích phân RPM ở đoạn đầu. Chưa đủ dữ liệu steady, chưa chạy lại hoặc đổi gain; cần kiểm tra tải/tiếp xúc bánh và đo lường trước. Xem [báo cáo ca hủy E1.5](E1p5_v4_aborted/README.md). Các khuyến nghị chuyển tải ở dưới là quyết định trước pilot này, không phải quyền chạy ca mới.

## Tổng hợp ba lượt không tải và quyết định tiếp theo

| Lượt | Run bắt đầu | Camera RMSE cm | EKF RMSE cm | Mean e_y cm | Std hướng ° | Sat % | STOP |
|---|---|---:|---:|---:|---:|---:|---|
| 1 | 10:47:02 | 1.687 | 1.420 | +0.994 | 0.496 | 0 | Có |
| 2, có GUI | 10:58:44 | 2.014 | 1.454 | +1.010 | 0.666 | 0 | Có |
| 3, có GUI | 11:04:09 | 1.827 | 1.383 | +0.890 | 0.455 | 0 | Có |

Cùng cửa sổ 360–700°: EKF RMSE trung bình 1.419 cm, độ lệch chuẩn giữa ba lượt 0.035 cm; camera 1.843 cm, độ lệch chuẩn 0.164 cm. Đây là mô tả ba pilot, không phải chứng minh thống kê hoặc campaign chính thức. Cả ba giữ nguyên V4, không có mẫu RPM âm trong cửa sổ steady; startup vẫn có max EKF gần 9 cm. Camera cấp dữ liệu cho EKF nên không độc lập.

Home thực lúc bắt đầu có dịch chuyển giữa các lượt: khoảng (1.0114,-0.0159,92.17°), (0.9955,+0.0261,90.91°), (0.9900,+0.0537,91.53°). Reference tự neo theo Home, không coi đây là ba lượt có điều kiện đầu hoàn toàn giống nhau. Nên đưa về cùng Home và ghi pin/tải/sàn trước khi so với tải E1.5. Camera coverage ngoài bao điểm calibration và Gate dấu cũ FAIL vẫn là các hạn chế đã ghi; không biến ba lượt này thành nghiệm thu các hạng mục đó.

Lượt thứ ba `20261205_110409_circle_N_v4_repeat3_gui_2lap` finished, reference 720.66°, manifest armed 120.877 giây. STOP quan sát được; kiểm tra độc lập 83 mẫu, RPM cuối (0,0), chuỗi zero đạt. Toàn bộ checksum raw khớp, raw ở `/home/hoang/exp_logs/20261205_110409_circle_N_v4_repeat3_gui_2lap/`, chưa mirror offline. Camera/dashboard được xác nhận hiển thị trước arm; các node/GUI do ca tạo đã dọn sau ca. Startup max camera 9.875 cm, EKF 8.890 cm.

Quyết định làm việc: đã có ba pilot N để làm mốc tuning. Khuyến nghị bước kế tiếp chuẩn bị E1.5 với cùng V4, chưa đổi gain, rồi lấy baseline có tải để đánh giá tính dùng chung. Cần xác nhận tải thực, Home và duyệt riêng ca có tải; không tự khởi động từ phê duyệt lượt N vừa kết thúc. Ứng viên nominal đã chuẩn bị vẫn chưa chạy hoặc áp dụng.

Chi tiết: [tổng hợp JSON](three_unloaded_runs_summary.json), [CSV](three_unloaded_runs_summary.csv), [metrics lượt 3](repeat3_gui/metrics.json), [đồ thị lượt 3](repeat3_gui/circle.png), [PDF](repeat3_gui/circle.pdf).

## Lượt lặp với camera và dashboard

Run `20261205_105844_circle_N_v4_repeat_gui_2lap`, raw log ở `/home/hoang/exp_logs/20261205_105844_circle_N_v4_repeat_gui_2lap/`. Giữ nguyên profile V4, gain, giới hạn và calibration của lượt trước. Hai cửa sổ `AprilTag Navigation Monitor` và `BSMC Paper Dashboard` được xác nhận ở trạng thái hiển thị trước khi arm, bố trí cạnh nhau trên desktop 1920×1080. Dashboard lấy `/odom_camera` tại base_link, không bù offset tag thêm lần nữa; đây là dashboard chung hiển thị dữ liệu ABSMC qua `/cmd_vel` và `/tracking_error`.

Ca finished; reference đạt 720.57°, manifest armed 120.887 giây. STOP xác nhận, kiểm tra độc lập sau cleanup nhận 82 mẫu, RPM cuối (0,0), chuỗi zero đạt. Các node và GUI của ca đã được dọn sau khi kết thúc. SHA-256 toàn bộ raw log khớp; chưa có mirror offline.

| Chỉ số 360–700° | Lượt 10:47 | Lượt 10:58 có GUI |
|---|---:|---:|
| Camera RMSE cm | 1.687 | 2.014 |
| EKF RMSE cm | 1.420 | 1.454 |
| Max camera / EKF cm | 2.942 / 2.020 | 2.769 / 2.195 |
| Mean e_x cm | -0.940 | -0.942 |
| Mean / std e_y cm | +0.994 / 0.277 | +1.010 / 0.401 |
| RMSE / std hướng ° | 1.188 / 0.496 | 1.239 / 0.666 |
| Omega peak-to-peak rad/s | 0.03134 | 0.04275 |
| Saturation % | 0 | 0 |
| Kh1 / Kh2 ghim trần % | 92.14 / 0 | 96.72 / 0 |
| Mẫu RPM âm L/R | 0 / 0 | 0 / 0 |
| Tuổi camera max s | 0.269 | 0.071 |

Startup lượt hai: max camera 9.737 cm, EKF 8.867 cm. Vẫn phải báo riêng, không chỉ chọn cửa sổ steady. Bias dọc/ngang gần 1 cm lặp lại trên hai lượt. EKF RMSE gần nhau, camera RMSE khác nhau; không suy ra GUI gây xấu hoặc cải thiện vì Home/điều kiện đo và timing không được kiểm soát thành thí nghiệm A/B. Camera không độc lập với EKF; hai pilot chưa đủ để xác nhận độ lặp chính thức.

Chi tiết lượt hai: [metrics](repeat_gui/metrics.json), [đồ thị](repeat_gui/circle.png), [PDF](repeat_gui/circle.pdf). Công cụ phân tích chỉ đọc `bench/analyze_hoang_circle.py` đã được đối chiếu khớp 11 chỉ số chung với phân tích lượt đầu. Không chạy ứng viên gain mới trong lượt lặp này.

## Cấu hình và trạng thái ca

- Run: `20261205_104702_circle_N_absmc_v4_2lap`.
- Raw log: `/home/hoang/exp_logs/20261205_104702_circle_N_absmc_v4_2lap/`.
- Controller: `absmc_circle`, profile có sẵn `circle_v4_servo_matched`, không sửa gain baseline.
- Không tải N; khối lượng 1.899 kg là nhãn danh định của protocol, chưa cân lại trong phiên. Pin và điều kiện sàn chưa ghi đầy đủ; đây là pilot tuning, không phải run chính thức cho bài báo.
- R=1 m, v_ref=0.108 m/s, omega_ref=0.108 rad/s; ramp reference 2 giây, delay/settling 1+2 giây. Cửa sổ armed dự kiến 120.5 giây, manifest ghi 120.89 giây gồm thời gian disarm. Reference đạt khoảng 720.75°.
- Controller chặn v ở 0.18 m/s, |omega| ở 0.80 rad/s và bật chống đảo chiều bánh. Bridge chặn 0.22/0.80; giữ nguyên scale/dấu, watchdog và firmware. Giám sát bổ sung hủy khi camera cũ >0.5 giây, telemetry/EKF cũ >0.45 giây, nhiều nguồn lệnh hoặc sai số >15 cm.
- Người vận hành xác nhận camera và vùng sàn giữ nguyên như Paper1. Dùng `/home/hoang/Paper1/Paper1-main/floor_homography.yaml`, SHA-256 `87e8d5b0f9781b9a690a70b57eb90f69e0e7c65a0ad3ec48e768dbe7225b6278`. Không sửa file calibration. Camera đầu ca khoảng (1.0113, -0.0159) m, yaw gần 92°; vòng tham chiếu có phần nằm ngoài bao điểm calibration. Xác nhận của người vận hành không phải nghiệm thu lại homography hoặc bảo đảm biên sai số tại phần ngoại suy.
- Gate dấu trước đó vẫn giữ nguyên FAIL do endpoint EKF cuối cửa sổ dưới ngưỡng. Không sửa verdict hoặc dùng cờ operator-confirmed để khai PASS. Người vận hành tiếp tục yêu cầu chạy Circle sau khi được báo kết quả Gate và xác nhận camera/vùng sàn; hồ sơ ghi rõ điều này. Gate chưa được nghiệm thu lại.
- Ca `finished`, không có lý do hủy. STOP quan sát được ở manifest; kiểm tra độc lập sau cleanup nhận 121 mẫu, RPM cuối hai bánh bằng 0, chuỗi zero đạt. Các tiến trình do ca này tạo đã kết thúc.
- SHA-256 toàn bộ file raw đã đối chiếu thành công; raw file đặt chỉ đọc. Chưa mirror offline vì chưa có USB/đích backup ghi được. Không coi file chỉ đọc trên cùng ổ là backup offline.

## Kết quả cùng cửa sổ cố định 360–700°

| Chỉ số | Kết quả |
|---|---:|
| Số mẫu | 1374 |
| RMSE camera | 1.687 cm |
| RMSE EKF, từ e_x/e_y của controller | 1.420 cm |
| Max camera / EKF | 2.942 / 2.020 cm |
| Mean e_x | -0.940 cm |
| Mean / std e_y | +0.994 / 0.277 cm |
| RMSE / std e_theta | 1.188 / 0.496° |
| Omega peak-to-peak | 0.03134 rad/s |
| Saturation | 0% |
| Kh1 / Kh2 ghim trần | 92.14% / 0% |
| Mẫu RPM âm L/R | 0 / 0 |
| Tuổi camera / robot_state lớn nhất | 0.269 / 0.097 s |

Startup báo riêng: max EKF 8.933 cm, xảy ra gần 7.40° reference; max camera vòng đầu 10.032 cm. Kh2 chạm trần ở startup. Không bỏ các mẫu này khỏi báo cáo toàn ca. Cần kiểm tra cả startup khi thử gain mới.

Camera là đầu vào EKF, không phải ground truth độc lập. RMSE camera dùng camera và desired được cache tại thời điểm logger; có ảnh hưởng lệch timestamp còn lại. Calibration khác snapshot máy thang nên không quy mọi khác biệt lịch sử cho bộ điều khiển. Một ca chưa xác nhận độ lặp.

Chi tiết: [metrics](baseline_metrics.json), [đồ thị PNG](baseline_circle.png), [PDF](baseline_circle.pdf). Hai file trong `source_snapshot/` lưu supervisor đã dùng để tái lập, không phải lệnh khởi động từ thư mục báo cáo.

## Ứng viên tuning đã chuẩn bị, chưa triển khai lên xe

Profile riêng: `circle_hoang_nominal_v1`. Chỉ đổi nhóm gain nominal, giữ nguyên toàn bộ gain thích nghi, switching, giới hạn và calibration.

| Gain | V4 baseline | Ứng viên |
|---|---:|---:|
| k1 | 0.35 | 0.30 |
| k2 | 6.0 | 10.0 |
| k3 | 2.0 | 2.8 |

Giả thuyết: tăng phản hồi ngang và giảm chấn hướng để giảm bias e_y; giảm nhẹ k1 để giữ cận lệnh trên miền kiểm tra. Độ cứng dọc hiệu dụng có thể giảm, nên e_x và startup có thể xấu đi. Không coi đây là cấu hình tốt hơn trên xe trước khi thử.

Đã sàng lọc baseline và 6 ứng viên, 5 seed mỗi tải N/E1.5 bằng mô hình servo giảm bậc hiện có (70 mô phỏng). RMSE mô hình trung bình của ứng viên từ 0.701 xuống 0.599 cm trên N, từ 1.084 xuống 0.842 cm trên E1.5. Đây là số mô phỏng của mô hình sàng lọc, không phải dự báo RMSE xe hoặc số đo camera.

Replay hở trên 2917 mẫu sai số đã đo: v_raw trong khoảng 0.00003–0.15948 m/s, omega_raw 0.00015–0.23358 rad/s, không yêu cầu clipping hoặc đảo chiều bánh. Replay không thay thế đánh giá vòng kín.

Kiểm tra interval cho N: A2/A3/R5/R9 đạt có điều kiện với v_d=0.108 m/s, |omega_d|≤0.108 rad/s, |theta|≤45°, Dv=0.014, Dw=0.054 và h=1.05 Delta/alpha. Đã kiểm lại cận omega 0.80, không dùng 0.85 làm cận phần cứng. Dv/Dw là giả định lịch sử, chưa được chứng minh toàn cục trên xe hiện tại; miền này loại trừ startup v_d≈0. Không dùng kết quả để cam kết an toàn hay RMSE. Chưa có chứng chỉ tải E1.5 cho ứng viên.

Các kết quả đầy đủ ở [ứng viên](candidate_nominal_v1.json), [sàng lọc mô hình](offline_gain_screen.json) và [kiểm tra interval](nominal_candidate_certificate.json). Đã build thành công package riêng trong `build/ros2_hoang_candidate`; import profile và đối chiếu chính xác ba giá trị đổi PASS, mọi module khác trùng baseline. Xem [xác minh build](candidate_build_verification.json). Không thay baseline source/install. Cần duyệt ba giá trị gain trên và ca N R=1 m, v_ref=0.108 m/s, hai vòng trước khi chạy ứng viên. Ca kế tiếp phải giữ cùng protocol/cửa sổ và báo cả startup; chưa áp dụng hoặc chạy gain mới trong phiên này.
