# Tuning Circle tiếp — nominal V2 đã chạy pilot đầu tiên

Cập nhật sau khi được duyệt gain và người vận hành xác nhận tháo tải: [pilot N V2 đầu tiên](N_v2_run1/README.md) đã hoàn tất một vòng, STOP/RPM zero xác nhận. Camera RMSE vòng đầu 2.125 cm so trung bình V4 2.247 cm, mean e_y 90–340° giảm 1.137→0.860 cm; heading RMSE và biên lệnh quay tăng, nên chưa chốt làm mặc định. Một lần trước đó bị chặn trước arm do camera/DDS; đã khắc phục bằng ROS nội bộ máy và chạy lại cùng ca đã duyệt, không bỏ guard. Phần chuẩn bị bên dưới là hồ sơ trước chạy; các cờ physically_run=false trong artifact chuẩn bị ghi trạng thái tại thời điểm build, không phải trạng thái hiện tại. Xem `candidate_v2_execution.json` để biết lần thực thi.

Theo yêu cầu tiếp tục tuning ABSMC, đã phân tích ba lượt N và hai lượt tải khoảng 1.3 kg giữa/sau hoàn tất, sàng lọc gain offline, build một profile mới trong workspace ext4 riêng và chuẩn bị supervisor một vòng. Không phát lệnh xe, không flash, không sửa gain V4, calibration, giới hạn hoặc bảo vệ đang dùng.

## Chẩn đoán từ log hiện có

| Run | Đỉnh tracking error trước 30° | Mean e_y ở 90–340° |
|---|---:|---:|
| N1 | 8.933 cm | +1.190 cm |
| N2 | 8.867 cm | +1.207 cm |
| N3 | 8.890 cm | +1.016 cm |
| C1.3 | 9.477 cm | +1.834 cm |
| R1.3 | 9.204 cm | +1.688 cm |

RPM cache vượt ngưỡng 5 rpm lần đầu khoảng 1.28–1.36 s sau mẫu lệnh tiến >0.005 m/s. Đây là ngưỡng quan sát từ logger, không phải phép đo độ trễ nhân quả của actuator, và không chứng minh nguyên nhân deadzone/PID cụ thể. Cần tách đỉnh sai số khởi động khỏi lệch ngang khi đã chạy. Mô hình sàng lọc hiện có không xác thực giai đoạn khởi động, nên không hứa giảm đỉnh 9 cm chỉ bằng gain ứng viên.

Không dùng ca tải trước đang sai khác encoder/camera/gyro để tìm gain che lỗi. Mô hình reduced không chứa slip/caster/encoder/PI thực để giải thích ca hủy đó.

## Profile đề xuất

| Gain | V4 hiện tại | `circle_hoang_nominal_v2` |
|---|---:|---:|
| k1 | 0.35 | **0.32** |
| k2 | 6.0 | **10.0** |
| k3 | 2.0 | **2.8** |

Giữ nguyên mu, gamma1/2, rho1/2, phi1/2, K1/K2 caps và initial adaptive gains; giới hạn controller 0.18 m/s, 0.80 rad/s, bridge 0.22/0.80; nguyên ngưỡng 15 cm, Home, freshness, publisher count, STOP và chống lệnh đảo bánh.

Tăng k2 nhằm tăng sửa lệch ngang, tăng k3 nhằm tăng thành phần phản hồi hướng. Giảm k1 ít hơn ứng viên V1 cũ (0.30) để giữ gần phản hồi dọc V4 hơn trong khi thỏa kiểm tra miền nominal có điều kiện. Không kết luận giảm k1 cải thiện startup; nó có thể làm phản ứng dọc yếu hơn và cần kiểm chứng trên xe.

Ứng viên giữ k1=0.35, k2=10, k3=2.8 cho mô hình gần tương đương nhưng không được chọn làm ca sẵn sàng: với cùng disturbance bounds và phép chặn bảo thủ, không giữ được biên command v<0.18 trên miền yêu cầu. Ứng viên V2 có kiểm tra điều kiện cụ thể bên dưới. Không sửa runtime clipping để ép một gain qua kiểm tra.

## Kiểm chứng offline và giới hạn

Đã so baseline và bốn ứng viên trên 3 load proxy × 5 seed mới (11,22,33,44,55), tổng 75 mô phỏng. Cùng seed được dùng giữa các gain.

| Reduced model, RMSE state 360–700° | V4 | V2 |
|---|---:|---:|
| N | 0.713 cm | 0.601 cm |
| C1.3 proxy | 0.880 cm | 0.729 cm |
| R1.3 proxy | 1.014 cm | 0.794 cm |

Các con số trên **không phải RMSE camera dự đoán trên xe**. Payload inertia 1.3 kg được nội suy từ mô hình 1.0/1.5 kg, disturbances và base mass 1.899 kg là giả định; không nhận dạng từ ca vừa chạy. V2 không clipping hoặc command đảo bánh trong các mô phỏng này. Mô hình chỉ đánh giá steady, không chứng minh startup tốt hơn hoặc xử lý lỗi tải trước.

Phát lại tức thời 11,738 diagnostic stamp từ năm CSV, giữ lỗi và adaptive gain đã ghi: V2 raw v≈0.00547–0.16268 m/s, raw w≈0.00537–0.23358 rad/s, 0 yêu cầu clipping, 0 yêu cầu đảo bánh trước guard. Feedforward suy từ công thức V4/log để xét thay đổi tức thời. Đây không phải closed-loop rollout trên xe hoặc dự đoán adaptive gain tương lai. Xem [aggregate](replay_aggregate.json).

Kiểm tra miền nominal dùng vd=wd=0.108, Dv=0.014, Dw=0.054, theta_bar=45°, h=1.02 Delta/alpha. A2/A3/R5/R9 và kiểm tra bổ sung |w|<0.80 đều pass theo các giả định đó; chặn v≈0.01095–0.17934, |w|≤0.60503. Giả định disturbance chưa được xác minh toàn cục; biên h chỉ hơn Delta/alpha 2%; không chứng minh run-state luôn nằm trong miền, không bao gồm zero-speed startup và không chứng nhận ca có tải/an toàn hardware. [Chi tiết kiểm tra](candidate_v2_conditional_certificate.json).

Build `build/ros2_hoang_candidate_v2` thành công trên ext4. Profile import và đúng ba gain delta đã xác minh; các module khác byte-identical baseline, file install khớp staged source. **12 test offline** trên module candidate thực tế pass: MATLAB reference vectors, enable/reset và adapter. Không thay baseline source/install. [Build verification](build_verification.json).

## Ca cụ thể đã chuẩn bị để duyệt

**Tháo tải, N, một vòng** R=1 m, v_ref=0.108 m/s, profile V2 ở trên, camera/dashboard và CSV/bag; cửa sổ chạy đặt 62.2 s, giữ toàn bộ bảo vệ. So cùng cửa sổ vòng đầu 0–360° với ba baseline N; báo cả startup max, mean e_y 90–340°, RMSE camera và controller, dao động heading/command, saturation. Ca này sau đó đã được duyệt cụ thể và thực hiện; không dùng phê duyệt đó để tự chạy thêm hoặc đổi gain khác.

Supervisor/pilot sẵn tại `build/ros2_hoang/run_circle_candidate_v2_1lap.py` và `circle_pilot_candidate_v2_local.py`, snapshot ngay thư mục báo cáo này. Supervisor yêu cầu `--operator-confirmed` không rỗng trước khi tạo log/khởi động ROS; chỉ dùng sau khi có duyệt thật và xác nhận tháo tải. Script giữ Home (1,0,90°) ±5 cm/5°, bridge STOP và RPM zero trước arm; watchdog/15 cm abort, giới hạn/publisher count/finite duration như ca cũ; STOP độc lập sau cleanup. Thời gian Python không phải hard realtime bound.

Không chạy `--operator-confirmed` với xác nhận giả. Hiện đã có một pilot vật lý V2 không tải; chưa có V2 trên tải giữa/sau/trước; V1 cũ chưa từng chạy. Xe đã xác nhận STOP/RPM zero sau pilot N V2; mọi node/GUI của ca đã dọn. Raw cũ giữ nguyên, chưa mirror offline mới.

[Candidate](candidate_v2.json), [screen + log diagnostics](offline_followup.json), [hash các artifact chuẩn bị](SHA256SUMS_prepared.txt). Script tái lập `bench/tune_circle_phase2.py` chỉ đọc log và tính offline.
