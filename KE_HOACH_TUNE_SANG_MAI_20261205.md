# Kế hoạch tuning sáng 05/12/2026 — ABSMC Circle

Chuẩn bị ngày 04/12/2026. Mục tiêu buổi sáng: có baseline Circle tái lập được trên xe hiện tại, rồi đánh giá một thay đổi có căn cứ để giảm sai số và dao động. Chưa coi các lượt này là chiến dịch thực nghiệm chính thức.

## 1. Việc đầu tiên khi bắt đầu buổi

1. Xác nhận xe, workspace ROS2 đang dùng và các log phát sinh sau 01/12. Nếu có code/log mới, lấy chúng làm điểm xuất phát sau khi đối chiếu; không tự quay về snapshot cũ.
2. Đọc manifest của lượt hoàn tất gần nhất: profile, toàn bộ gain kể cả K_init, tải, hình học, tốc độ, giới hạn, calibration và source SHA-256. Đối chiếu với executable thực sự được chạy.
3. Kiểm tra STOP tới STM32 và phản hồi hai bánh về zero, xử lý đảo chiều, pose còn tươi, đường ngắt động lực tại chỗ và chỉ một nguồn lệnh. Mọi kiểm tra có chuyển động cần người vận hành duyệt đúng ca theo AGENTS.md.
4. Xác nhận Home và vùng camera bằng calibration hiện hành. Mốc (1.00 m, 0.00 m, 90°) là đề xuất trong bàn giao, cần kiểm tra lại với đường tròn và biên độ lệch thực tế. Vòng tham chiếu vừa khít vùng camera chưa bảo đảm quỹ đạo thực nằm trong vùng đó.
5. Kiểm tra Gate 1 có manifest PASS. Công cụ `bench/ros2_sign_test.py` yêu cầu hai bánh đi tiến; không dùng ca quay tại chỗ với v=0 cho công cụ này. Chọn ca cụ thể sau khi đọc tình trạng xe và được duyệt.
6. Xác nhận thư mục raw log mới trên ext4, nơi mirror USB/NTFS và việc ghi đủ topic trước khi arm. Ghi pin, tải gá, mặt sàn, pose đầu và người vận hành.

## 2. Điểm xuất phát đã có bằng chứng

Theo tổng hợp 01/12, `circle_c205_smooth` có hai lượt E1.5 hoàn tất, cửa sổ 360–700°:

| Lượt | Camera RMSE | EKF RMSE | e_y trung bình | e_theta std | w_peak-to-peak |
|---|---:|---:|---:|---:|---:|
| 172402 | 2.64 cm | 2.48 cm | +2.04 cm | 4.29° | 0.232 rad/s |
| 173838 | 3.07 cm | 2.82 cm | +2.35 cm | 4.97° | 0.279 rad/s |

Đây là mốc tham khảo lịch sử, không thay thế baseline trên xe ngày mai. Hai lượt đều còn lệch ngang và dao động hướng; camera không phải ground truth độc lập vì cũng cấp dữ liệu cho EKF.

Profile trong `00_PROJECT/02_Q2_Development/absmc_hw_integration/absmc_controller.py`:

| Nhóm | Giá trị đọc từ code |
|---|---|
| k1, k2, k3 | 0.3266100442; 12.7792739402; 2.6900635587 |
| mu | 0.0588298806 |
| gamma1, gamma2 | 1.3330224631; 0.5216261619 |
| rho1, rho2 | 0.0754380843; 0.0582022485 |
| phi1, phi2 | 0.0262398121; 0.10 |
| K1_bar, K2_bar | 0.020; 0.067 |
| K1_init, K2_init | 0.012; 0.030 |

Các số trên dùng để đối chiếu, không phải lệnh áp dụng gain. Manifest của lượt thực tế là nguồn xác nhận cấu hình triển khai.

## 3. Thứ tự chạy đề xuất

Mỗi hàng là một bước riêng cần duyệt trước khi thực hiện. Giữ R=1 m, v_d=0.108 m/s (omega_d=0.108 rad/s), hình học và điều kiện đầu nhất quán nếu không có yêu cầu điều chỉnh.

| Bước | Công việc | Quyết định sau đó |
|---|---|---|
| A | Kiểm tra tĩnh, code/profile, STOP, dấu bánh, Gate 1 và camera | Chỉ sang B khi chuỗi đo/lệnh/dừng đạt |
| B | Một lượt N với profile hiện hành đã xác nhận; đề xuất 2 vòng | Hoàn tất, dữ liệu đủ và STOP xác nhận mới sang tải |
| C | Một lượt E1.5 cùng profile, đề xuất 2 vòng | Có baseline mới để phân tích |
| D | Đọc đồ thị, tách bias, dao động và lỗi telemetry; chọn một thay đổi | Lập ứng viên có phiên bản, kiểm tra offline và duyệt gain |
| E | Kiểm tra ứng viên trên N trước, rồi E1.5 nếu đạt | So cùng cửa sổ với baseline mới |
| F | Lặp lại ứng viên có triển vọng; hướng tới ít nhất 3 lượt hợp lệ/tải N và E1.5 | Xem độ lặp, không chọn theo một lượt đẹp nhất |
| G | Kiểm tra tải giữa C1.5 rồi tải lệch E1.0 bằng cùng profile | Xác định có thể khóa profile Circle hay cần tuning thêm |

Nếu thời gian chỉ đủ A–C, kết quả vẫn hữu ích: đã khôi phục baseline đáng tin cậy. Không cần hoàn tất toàn bộ các bước trong một buổi. Khi lỗi cảm biến/bánh hoặc mất pose xuất hiện, ưu tiên xử lý nguyên nhân trước khi suy luận về gain.

## 4. Đọc gì ngay sau mỗi lượt?

Trước hết kiểm tra trạng thái finished/aborted, số vòng thực đạt, STOP, dữ liệu thiếu, camera coverage và clipping. Giữ nguyên log của cả lượt hủy, ghi rõ lý do.

Với pilot hai vòng, báo cửa sổ steady cố định 360–700° nếu đủ dữ liệu; báo startup riêng. Khi so với c205 gốc chỉ đạt 685°, dùng cửa sổ chung 360–685° và ghi nhãn rõ. Không đổi cửa sổ để chọn kết quả đẹp.

Ghi bảng sau cho mỗi lượt:

| Run ID | Profile/hash | Tải | Cam RMSE cm | EKF RMSE cm | max error cm | mean/std e_y cm | RMSE e_theta ° | w_pp rad/s | Kh2 ghim trần % | sat % | STOP/status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Điền sau lượt | | | | | | | | | | | |

Xem đồng thời đường XY, e_x/e_y/e_theta, từng thành phần omega, Kh1/Kh2, lệnh trước/sau clipping, RPM và tuổi pose. Camera và EKF cần đối chiếu timestamp, quy tắc lọc và tỷ lệ mẫu hợp lệ.

## 5. Cách chọn bước tuning

- **Dao động hướng rõ, e_y đổi tuần hoàn:** kiểm tra thời gian trễ thực và phân rã lệnh quay. Tỷ số k3/k2 và K2_bar/phi2 là các hướng phân tích; điều kiện Routh–Hurwitz từ mô hình servo bậc nhất chỉ là chỉ báo gần đúng, chưa chứng minh nguyên nhân trên xe phi tuyến.
- **Đường tròn mượt nhưng bị nở/co:** đối chiếu calibration camera, hình học reference, bias góc, vận tốc thực và hiệu chỉnh có sẵn. Chỉ xét bù nhiễu tĩnh khi đã tách được nguồn bias.
- **Gain thích nghi ghim trần lâu:** kiểm tra nhiễu vận tốc và yêu cầu bù thực tế; không tự tăng trần gain vì có thể tăng dao động hoặc phá điều kiện lệnh.
- **RPM âm, rớt bánh, camera mất hoặc pose cũ:** đối chiếu lệnh/telemetry theo thời gian; dừng nhánh tuning điều khiển cho đến khi rõ sự kiện phần cứng/đo lường.

Mỗi ứng viên chỉ thay một nhóm có ý nghĩa: ví dụ nhóm giảm chấn danh định, hoặc nhóm chuyển mạch; giữ phần còn lại để đọc được tác dụng. Ghi trước giả thuyết và chỉ số dự kiến cải thiện. Khi đổi gain phải được duyệt, kiểm tra A2/A3/R5/R9 trên miền sử dụng và tính lại cận lệnh với đúng giới hạn đang áp dụng.

Ưu tiên giảm dao động trước rồi đánh giá bias còn lại. Không thêm bộ ước lượng nhiễu R3c cùng lúc với đổi nhóm gain giảm chấn vì sẽ khó xác định đóng góp từng thay đổi.

## 6. Những điểm cần làm rõ trước khi dùng công cụ hiện có

1. `circle_v6_damped` được đề xuất trong báo cáo nhưng không có trong danh sách profile của controller đã kiểm tra. Chưa xem đây là profile có thể chạy ngay.
2. R3c chưa xuất hiện trong controller đã kiểm tra. Tuyên bố chứng minh và sai số dư 0.013 cm trong báo cáo chưa được xác minh ở lần chuẩn bị này. Trước khi triển khai phải dẫn xuất lại đạo hàm Lyapunov, nhất quán biến thích nghi, hệ số, dấu, projection và saturation; có test offline rồi mới xét chạy.
3. `bench/run_absmc_campaign.py` trỏ cứng tới `/home/thang/Q2/Code_moi_nhat`; `bench/v5_gain_screen.py` cũng có đường dẫn cũ. Workspace hiện tại là `/home/hoang/Paper2/BSMC-Q2-Research`. Phải xác nhận workspace ROS2 thực trước khi sửa/cấu hình runner. Chưa cung cấp lệnh chạy trực tiếp cho đường dẫn chưa được xác minh.
4. Runner gọi module `absmc_references` nhưng không tìm thấy module này trong danh sách file repo hiện tại; ABSMC Square/Eight trong runner mới là mục lựa chọn, chưa chứng minh executable tồn tại. Cần kiểm tra bản workspace đang triển khai.
5. `CommandLimits` mặc định của module tham chiếu là v_max=0.18, w_max=0.85; quy tắc phần cứng hiện hành chặn trên v=0.22, |w|=0.80. Cấu hình thử có thể chặt hơn, nhưng phải kiểm tra mọi tầng không vượt biên phần cứng và ghi giá trị thực vào manifest. Không sử dụng mặc định 0.85 cho chạy xe.
6. Cận nhiễu của C1.5/E1.0 trong chứng chỉ 01/12 là nội suy; cận N/E1.5 lấy từ cửa sổ đo steady. Chúng không chứng minh nhiễu bị chặn mọi lúc trên toàn miền, đặc biệt startup. Certificate PASS không bảo đảm RMSE thực tế hoặc tính bất biến của mọi lượt.
7. Vị trí Home x≈1.09 m trước đây làm vòng tròn vượt vùng hiệu chuẩn. Sửa vị trí xuất phát cần kiểm tra lại hình học; không nới tolerance camera để bỏ qua vấn đề.

## 7. Khi nào đủ để chuyển sang số 8 rồi vuông?

Tiêu chí làm việc đề xuất, cần chốt trước loạt xác nhận:

- Circle hoàn tất lặp lại trên N và E1.5, hướng tới tối thiểu 3 lượt hợp lệ mỗi tải; STOP xác nhận, dữ liệu đủ và không có sự kiện bánh chưa giải thích.
- Cùng profile qua pilot C1.5 và E1.0; không tuning riêng từng tải rồi gọi là thích nghi dùng chung.
- RMSE, sai số cực đại, bias ngang và dao động hướng cùng được xem xét. Mốc camera RMSE 3 cm ở E1.5 là mục tiêu tuning tham khảo, không phải chuẩn tự động đạt; ghi đầy đủ biến thiên giữa lượt và sự đánh đổi với độ mượt.
- Chốt profile/hash, protocol và cửa sổ đánh giá; phần xác nhận tuning này chưa thay thế 5 lượt/ô của chiến dịch chính thức.

Sau Circle, chuẩn bị số 8: xác nhận node/reference, hai dấu độ cong, các đoạn đổi dấu omega và kiểm tra đảo chiều bánh với lệnh thực. Tuning N trước, rồi tải giữa và tải lệch. Sau đó chuẩn bị vuông: kiểm tra góc nối, giảm tốc và startup/corner riêng; các đoạn v_d≈0 hoặc góc nhọn không mặc nhiên thuộc định lý đang có. Mỗi hình có thể cần một profile riêng; mục tiêu là dùng chung profile giữa các tải của cùng hình.

## 8. Kết quả cần chốt cuối buổi

- Danh sách lượt hoàn tất/hủy và lý do; raw CSV/bag/manifest, SHA-256 và bản mirror đã đối chiếu.
- Bảng so baseline với ứng viên trên cùng cửa sổ, kèm XY và đồ thị sai số/lệnh/RPM.
- Một quyết định: giữ profile, loại ứng viên, hay cần thêm dữ liệu; ghi cụ thể việc đầu tiên cho buổi kế tiếp.

## Kiểm tra offline đã làm lúc chuẩn bị

Ngày 04/12: chạy 12 test hiện có thuộc `TestABSMCAgainstMATLAB` và `TestEnableResetAndLegacyAdapter` trong `test_absmc_offline.py`: tất cả PASS. Bao gồm vector MATLAB, rollout 50 bước, projection, enable/reset, mô phỏng bridge/STOP/watchdog và kiểm tra commissioning. Phạm vi này không xác nhận node ROS2 triển khai, profile V6/R3c hoặc khả năng dừng thực tế trên xe.

## Nguồn đối chiếu

- [Quy tắc phần cứng](AGENTS.md).
- [Tổng hợp pilot 01/12](1thang12/README.md) và [bảng số liệu](1thang12/summary_metrics_20261201.csv).
- [Controller hiện có](00_PROJECT/02_Q2_Development/absmc_hw_integration/absmc_controller.py).
- [Luật và phạm vi định lý](00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md).
- [Chứng chỉ 01/12](1thang12/reports/c205_phi08_certificate_20261201.json).
- [Kế hoạch thí nghiệm](KE_HOACH_THU_AGV.md).

Chuẩn bị này chỉ bổ sung tài liệu và kiểm tra phần mềm offline; không thay gain, luật điều khiển, giới hạn hay firmware. Lượt chạy và thay đổi gain ngày mai cần phê duyệt cụ thể theo AGENTS.md.
