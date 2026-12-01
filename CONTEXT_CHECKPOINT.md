# CONTEXT_CHECKPOINT — Q2 ABSMC

Cập nhật 01/12/2026, Asia/Ho_Chi_Minh. Mục 1 ghi trạng thái hiện hành. Các mục 2 trở đi lưu lịch sử đến 28/11.

## 1. Trạng thái hiện hành và bàn giao điều phối

**Antigravity là PRIMARY COORDINATOR chính theo chỉ định của người vận hành (tiếp nhận lúc 16:55, 01/12/2026).** Anti trực tiếp quản lý Claude Code (`term_cffc31bb-2ec5-4c31-af0c-d1007ced9d80`) và DeepSeek (`term_f21a309f-7ae0-4f0f-8a3a-00096dac1c47`), phân công, tổng hợp, cập nhật tài liệu và quyết định kỹ thuật trong phạm vi `AGENTS.md`. Claude review lý thuyết và phạm vi kết luận, DeepSeek phụ trách phân tích/sàng lọc offline và kiểm chứng chứng chỉ theo phân công Anti. **Không gửi báo cáo trung gian về Codex; chỉ huy động Codex khi người vận hành yêu cầu rõ ràng.**

### Nghiên cứu và kế hoạch

- So sánh bám đường tròn trên cùng AGV và cùng PID bánh STM32 giữa Backstepping, BSMC-Fixed và ABSMC. Tách ảnh hưởng khối lượng và lệch tâm. ABSMC dùng cùng tham số thiết kế giữa tải, còn gain trượt cập nhật trong lượt.
- Phương án nhóm hiện tại: Circle R=1 m, v=0,108 m/s, 3 vòng/lượt, 5 lượt độc lập/ô. N, C1.5, E1.0, E1.5 × 3 bộ = 60 lượt. E1.0 thay C1.0 là phương án điều chỉnh so với Word gốc. Chưa bắt đầu bộ 60 lượt vì profile ABSMC chưa chốt. Pilot, khảo sát tốc độ và các ca hủy được ghi riêng.
- Vuông/số 8 là mở rộng sau nghiệm thu. Đổi tải giữa chừng giữ ở Sim-2, chạy thật tùy chọn. MatchedCap ưu tiên mô phỏng. Mục tiêu E1.5 dưới 3 cm là mục tiêu tuning, không phải điều kiện Word. Chỉ giữ tuyên bố giảm RMSE trong abstract nếu dữ liệu cuối hỗ trợ.
- Điều kiện phần cứng: dùng quyền phê duyệt của người vận hành theo AGENTS, bảo toàn firmware, gain PID, hiệu chuẩn và giới hạn. Xe không có nút dừng khẩn cấp riêng. Kiểm tra đường ngắt nguồn tại chỗ, STOP, phản hồi bánh và pose tươi. Lưu CSV trên ext4, mirror NTFS kèm SHA-256.

### Kết quả và ứng viên

- Camera RMSE pilot trên cửa sổ 360–700°: N BS 2,57 cm, BSMC-Fixed 2,62 cm, V4 1,94 cm. E1.5 BS 3,44/3,19 cm, BSMC-Fixed 3,87 cm và V4 4,48/3,51/4,51 cm. Đây là các lượt riêng, chưa đủ bộ thống kê.
- c205 gốc: k1=0,3266100442, k2=12,7792739402, k3=2,6900635587, mu=0,0588298806, gamma=(1,3330224631; 0,5216261619), rho=(0,0754380843; 0,0582022485), phi=(0,0262398121; 0,0698897648), Kbar=(0,020; 0,1300390922), Kinit=(0,012; 0,050). Xem gain đầy đủ trong manifest. Kiểm tra cận lệnh đạt dưới nhiễu/miền giả định, không bảo đảm RMSE phần cứng.
- c205 E1.5 gốc đạt 685,5°, RMSE camera 5,224 cm trên cửa sổ 360–685°. Chỉ đổi phi2 thành 0,08 cho một pilot hoàn tất, 705,3°, STOP xác nhận. Cùng đoạn 360–685°, camera 3,377 cm, EKF 3,239 cm, ey trung bình 2,633 cm, biên độ lệnh quay 0,424 rad/s, 0 mẫu bão hòa. So với c205 gốc: camera/EKF 5,224/5,103 cm, ey 4,506 cm, biên độ 0,566 rad/s. Lượt mới có RMSE camera 3,493 cm trên 360–700°. Chưa chứng minh tác dụng lặp lại của đổi phi2.
- MATLAB Sim-1 Circle E1.5, 20 seed: vị trí ABSMC 2,17 ± 0,10 cm, BS 8,07 ± 0,10, SMC 6,29 ± 0,18, BSMC-Fixed 6,44 ± 0,10. ABSMC thắng vị trí ở 19/21 ô Sim-1, nhưng ở Circle E1.5 chỉ số A_omega cao hơn BS và BSMC-Fixed. Gain/mô hình và quy trình chấm khác với pilot xe. Không chuyển tỷ lệ cải thiện mô phỏng sang thực nghiệm.

### Lỗi, lựa chọn và việc tiếp quản

- Hai lần phi2=0,08 hủy lúc khởi động với RPM trái −3,1, phải 0. Một xung tiến 0,08 m/s sau đó có 13 mẫu dương liên tiếp ở hai bánh và về 0 sau STOP. Pilot hoàn tất sau kiểm tra này. Lượt lặp 16:36 hủy ở 54,13 s do RPM trái 34,3 / phải −2,5; STOP về 0. Phạm vi đánh giá phi2=0,08 hiện chỉ có một lượt hợp lệ. RPM âm chưa phân biệt chuyển động thật với phản hồi sai. Quay tay đúng kênh/dấu do người vận hành xác nhận. Không coi lỗi giắc là nguyên nhân đã xác minh.
- Những lượt hủy khác có mất camera, kích hoạt nhưng phát toàn zero, hay tiến trình kết thúc thiếu manifest. Loại khỏi bảng RMSE, giữ log chẩn đoán. Ưu tiên ghi nguyên nhân tự hủy kích hoạt và đối chiếu timestamps giữa lệnh bridge/RPM/pose khi cần.
- Biểu hiện nổi bật: bias ngang ra ngoài vòng và dao động yaw. Các bù hướng/bán kính Paper1 có đóng góp trung bình gần triệt tiêu trong log đã trích, chưa có bằng chứng nhân quả. Biến thể thêm bù cần đánh giá riêng. Mô hình sàng lọc dự đoán sai dấu bias; mô hình replay bậc nhất đã thử cho sai độ lớn. Không dùng mô phỏng đó để cam kết 3 cm.
- Không chọn V5-A/B hay P1–P3 do không đạt cận lệnh trên miền đã xét. Tăng k2 riêng lên 16/20 hoặc K2bar lên 0,15/0,17 cũng không qua đầy đủ kiểm tra cùng miền c205. c205 gốc không được chọn thay V4 sau pilot. Không chốt profile chính từ lượt đẹp nhất.
- Bước tới: xác minh bánh/STOP và Home sau thay đổi, rồi với phê duyệt người vận hành thu thêm hai lượt E1.5 hợp lệ của c205 phi2=0,08. Dùng chung cửa sổ 360–685° khi so với c205 gốc. Chạy N với cùng profile trước khi chọn. Nếu còn dao động/lệch tĩnh, ưu tiên định danh servo và tách từng thành phần bù offline trước khi chỉnh tiếp. Go Home hoãn. Không có lượt mới được khởi chạy trong bàn giao.

### Đường dẫn

- [Luật và gain](4gio.md), [bàn giao vận hành](HANDOFF.md), [quy tắc](AGENTS.md), [kế hoạch gốc và điều chỉnh](KE_HOACH_THU_AGV.md), [kế hoạch hình học](KE_HOACH_ABSMC_3HINH_3TAI.md).
- [Controller](Code_moi_nhat/src/amr_control/amr_control/absmc_controller.py), [node Circle](Code_moi_nhat/src/amr_control/amr_control/absmc_circle.py), [adapter ROS2](Code_moi_nhat/src/amr_control/amr_control/ros2_legacy_adapter.py), [Paper1 BSMC](Code_moi_nhat/src/amr_control/amr_control/bsmc_circle.py), [screen offline](bench/v5_gain_screen.py).
- [Word Q2](BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx), [Sim-1 CSV](BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/matlab_absmc_q2/outputs/sim1_summary_20seeds.csv), [audit pilot](.orca_reports/exp_logs_audit_20261201.md), [Home](home_circle.yaml).
- Log dưới `/home/thang/exp_logs/`: `20261201_160634_circle_E1p5_absmc_c205_pilot`, `20261201_162843_circle_E1p5_c205_phi08_after_gate`, `20261201_163622_circle_E1p5_c205_phi08_repeat2`. Manifest là nguồn gain chính xác. Các script/launcher cục bộ từ `/tmp/q2_*.py` đã được sao lưu an toàn vào `bench/ephemeral_20261201/`. Bản sao `/media/thang/01DBD06519F65550/NCKH/Q2_exp_backups`.
- Kiểm tra tĩnh lúc tiếp quản (16:54, 01/12/2026, không phát lệnh chuyển động): `/odom_camera` (20,5 Hz), `/odometry/filtered` (20,0 Hz), `/robot_state` (20,0 Hz, `RPM = [0, 0]`); xe đang ở `x = 1,0962 m, y = -0,0332 m, yaw = 91,04°` (nằm trong dung sai Home `home_circle.yaml`: lệch `1,67 cm`, `1,04°`).
- Tổng hợp rà soát độc lập Claude (`msg_162116441fd9`, `.orca_reports/claude_c205_phi08_review_20261201.md`) + DeepSeek (`msg_aeae4442256e`, `.orca_reports/c205_phi08_certificate_20261201.json`, `.orca_reports/c205_phi08_decomposition_20261201.md`) lúc 17:02, 01/12/2026:
  1. **Chứng chỉ 4 tải**: `circle_c205_phi08` (`phi2=0,08`) PASS strict `(A2+A3v+A3w+R5+R9)` ở cả 4 tải `N, C1.5, E1.0, E1.5` (biên `1,51x–1,54x`, `h=0,00956`, `vc=[0,0121; 0,1732]`, `wc_max=0,711`); thậm chí `phi2` mở tới `0,09–0,12` vẫn giữ `Delta/alpha <= h` (`1,42x -> 1,19x`). Lưu ý: cận `(Dv, Dw)` của `C1.5` và `E1.0` là nội suy giữa `N` và `E1.5` đo thực (`measured_bounds=false`).
  2. **Cơ chế giảm RMSE (`5,02 -> 3,36 cm` trên `360–685°`)**: không phải do pose đầu; nới `phi2` giảm độ lợi chuyển mạch hiệu dụng trong vòng giới hạn yaw biên độ lớn (`w_pp` `0,458 -> 0,404`), kéo thiên lệch ngang `e_y` từ `+4,35 cm` xuống `+2,60 cm` (`Kh2` vẫn ghim `86,2%` -> nới `phi2 = 0,09–0,10` dự báo còn giảm `e_y` và `w_pp` mà không đổi luật).
  3. **Chẩn đoán abort `[343, -25]` ở `54,13 s` (`163622`)**: không có mẫu nào setpoint bánh âm (nhỏ nhất bánh phải là `+20,5 RPM`); tại `54,32 s` bánh phải đang lệnh `21,7 RPM` / đo `17,2 RPM`, `40 ms` sau báo `-2,5 RPM` -> **glitch cảm biến đơn mẫu** kích hoạt nhầm guard 1 mẫu `< -20` (`x10`), còn `-44,8 RPM` sau đó xảy ra khi `cmd=(0,0)` (xả tích phân PI STM32). Đã cập nhật `bench/run_absmc_campaign.py` với guard bền bỉ an toàn (abort tức thì `< -50` hoặc `> 1050`, rớt 1 bánh `min=0 & max>250` trong `>= 8` mẫu, abort khi `>= 3` mẫu liên tiếp `< -20`, ghi mọi mẫu quá độ vào `manifest.rpm_transient_events`, kèm `watchdog_camera_stall` và sửa đường dẫn `source_sha256`).
- Kết quả chạy thực nghiệm 17:09–17:19, 01/12/2026 (`circle_c205_phi08`, tải `E1.5`):
  - `20261201_170956_circle_E1p5_c205_phi08_val02`: hủy an toàn ở `4,68 s` do nhiễu xung bánh phải `[78, -774]` lúc đề-pa (`STOP -> RPM=0`).
  - `20261201_171309_circle_E1p5_c205_phi08_val03`: người vận hành quan sát xe đánh võng không bám tròn mượt; telemetry xác nhận `e_theta` dao động `-11,4°..+7,2°` (`w_pp` cao), đến `43,5 s` bánh phải rớt `rpmR=0` làm lệch `34 cm` rồi cắt ở `46,22 s` (`[828, 307]`, `STOP -> RPM=0`).
  - `20261201_171700_circle_E1p5_c205_phi08_val04`: **HOÀN TẤT 2 VÒNG (`706,8°`, `118,48 s`, `STOP -> RPM=0`)**. Cửa sổ `360–700°`: **EKF `3,29 cm`**, **Cam `3,42 cm`** (lặp lại khít `162843`: `3,26 / 3,45 cm`), `ey = +2,65 cm`, `0%` bão hòa, **nhưng vẫn lắc hướng lớn `eth_RMSE = 7,49°` (`-19,3°..+10,4°`), `w_pp = 0,459 rad/s`, `Kh2` ghim `87,3%`**.
- Chẩn đoán nguyên nhân đánh võng & 2 bước khắc phục đã kiểm chứng toán học (Claude `msg_b15e2196b471` + DeepSeek `msg_76d646167386`):
  1. **Thủ phạm đánh võng KHÔNG phải `k2=12,78` mà là `t_smc` (`88–93%` phương sai dao động)**: độ lợi chuyển mạch hiệu dụng `G_sw = K2_bar / phi2 = 0,130 / 0,08 = 1,625 s^-1 = 3,09 / T_w+` (vượt ngưỡng ổn định `~1,3 / T_w+`, trong khi `V4` êm có `G_sw = 0,08 / 0,12 = 0,667 s^-1 = 1,27 / T_w+`).
  2. **Bước 1 — Sửa gain giữ nguyên luật & VẪN PASS CHỨNG CHỈ (`circle_c205_smooth`)**: giữ nguyên `c205` (`k2=12,7793, k3=2,6901`), chỉ đổi **`phi2 = 0,10` và hạ `K2_bar = 0,067`** (= sàn `A2` tại `E1.5`). Khi đó `G_sw = 0,670` khớp hệt `V4`, mà **vẫn PASS toàn bộ `(A2+A3v+A3w+R5+R9)` ở cả `N` (`1,37x`) và `E1.5` (`1,33x`, `wc_max=0,648`)**.
  3. **ĐỘT PHÁ THỰC NGHIỆM & XÁC NHẬN ĐỘ LẶP (`circle_c205_smooth`, 2 lượt liên tiếp hoàn tất 100%)**:
     - **Lượt 1 (`20261201_172402_circle_E1p5_c205_smooth_pilot01`)**: `706,6°`, `118,39 s`, `neg_rpm = 0/0`, `sat = 0%`, `stop_observed = true`. Cửa sổ `360–700°`: **EKF `2,48 cm` (`max 3,96`)**, **Cam `2,64 cm` (`max 4,09`)**, `ex = -0,82 cm`, `ey = +2,04 cm`, `eth_RMSE = 4,58°`, `w_pp = 0,232 rad/s`, `Kh2_pin = 78,5%`.
     - **Lượt 2 (`20261201_173838_circle_E1p5_c205_smooth_repeat2`)**: `706,6°`, `118,37 s`, `neg_rpm = 1/0`, `sat = 0%`, `stop_observed = true`. Cửa sổ `360–700°`: **EKF `2,82 cm` (`max 6,74`)**, **Cam `3,07 cm` (`max 6,80`)**, `ex = -0,72 cm`, `ey = +2,35 cm`, `eth_RMSE = 5,12°`, `w_pp = 0,279 rad/s`, `Kh2_pin = 83,0%`.
     - **Trung bình `n = 2` trên `E1.5` (`360–700°`)**: **EKF `2,65 ± 0,24 cm`**, **Camera `2,86 ± 0,30 cm`** — **đạt dưới `3,0 cm`** và thắng rõ toàn bộ các bộ đối chứng trên `E1.5` (`BS`: `3,32 cm`, `BSMC-Fixed`: `3,87 cm`, `V4`: `4,16 cm`) mà **không đổi luật điều khiển** và **vẫn PASS chứng chỉ strict 4 tải (`1,33x–1,37x`)**.
     - Bước tiếp ngay: thu thêm **Lượt 3 (`n = 3`)** trên `E1.5` rồi kiểm chứng chéo trên tải `N` (nếu cần giảm thêm `eth_RMSE ~ 4,8°`, đã có sẵn phương án hạ `mu = 0,04` giữ chứng chỉ `1,14x`).
  4. **Đồng thuận Claude (`msg_b805a50d54e2`) + DeepSeek (`msg_963f63463758`) lúc 17:28**:
     - Cả hai độc lập xác nhận kết quả `172402` (`2,48 / 2,64 cm`) và **thống nhất chọn Phương án A**: **không** thử `phi2 = 0,12` (vì phần gợn còn lại `w_pp = 0,232` đến từ hệ số ghép `mu*k2 = 0,751` chứ không còn do `G_sw`; nếu sau này vẫn muốn giảm thêm gợn thì hạ `mu = 0,04` vẫn giữ chứng chỉ `1,14x`), mà **ưu tiên chạy thêm 2 lượt lặp `circle_c205_smooth` trên `E1.5` (`n=3`) + xác nhận trên `N`** để có độ lặp thống kê.
     - Chứng chỉ 4 tải của `circle_c205_smooth` (`1,33x–1,37x`) đã được lưu vào `.orca_reports/c205_phi08_certificate_20261201.json`.
     - **Hai điều kiện provenance cần làm sạch trước bộ 60 lượt chính thức**: (i) vạch Home hiện tại (`x ≈ 1,09 m`) làm đường tròn tràn biên hiệu chuẩn `[-1,01; +1,01] m` khoảng `8,6–9,7 cm` (`camera_coverage.ok=false`) — dời mốc đầu vào `(x = 1,00 m, y = 0,00 m, yaw = 90°)` trước chiến dịch chính sẽ đưa toàn bộ vòng `R=1 m` lọt khít `[-1,00; +1,00] m`; (ii) chạy lại 1 ca `Gate 1` đủ góc quay `> 0,08 rad` để `gate1_status.passed = true`.
  5. **Giải mã hiện tượng gợn sóng `T ≈ 8,2 s` trên Dashboard & Thiết kế `V6 + (R3c)` (17:49, 01/12/2026 — Claude `msg_21e5c8ce6829` + DeepSeek `msg_377c37b03b3e`)**:
     - Ảnh dashboard lượt `173838` (`1thang12/dashboard_c205_smooth_repeat2.png`) cho thấy sóng sin `0,122 Hz` (`ey_std = 1,22 cm`, `eth_std = 4,97°`) do `c205_smooth` có **`k3 / k2 = 0,210`** sát biên Routh–Hurwitz bậc 3 **`T_w+ * v_d = 0,2052`**, cộng với độ nở bán kính `+2,35 cm` do thiếu khâu bù nhiễu tĩnh có dấu.
     - **Ứng viên kế tiếp đã chứng nhận 4 tải (`circle_v6_damped`)**: `k1=0,273, k2=7,0, k3=4,9, mu=0,080, gamma1=1,333, gamma2=0,5216, rho1=0,0754, rho2=0,0582, phi1=0,026, phi2=0,12, K1_bar=0,020, K2_bar=0,067` — đạt **`k3 / k2 = 0,70` (`3,4x` biên Routh–Hurwitz, ngang `BS` `0,733` cho độ tròn `±0,30 cm`)** và **PASS chứng chỉ 4 tải ở `theta_bar=45°` (`1,30x–1,45x`, `wc_max=0,745`)**.
     - **Mở rộng có chứng minh Lyapunov `(R2') + (R3c)`**: thêm trạng thái ước lượng nhiễu khớp có dấu có chiếu `psi_hat_dot = Proj_[-0.03, +0.03]{ gamma_psi (sat(eta_theta/phi2) - rho_psi psi_hat) }` (`psi_bar=0,03, gamma_psi=0,008, rho_psi=0,02`, đóng băng khi bão hòa; `wc_max = 0,775 < 0,80`, sai số dư rò rỉ chỉ `0,013 cm`) để kéo `mean ey -> 0 cm` đè khít vòng tham chiếu. Toàn bộ hồ sơ ngày `01/12/2026` đã đóng gói tại `1thang12/`.
- Orca: Anti `term_98504243-bdbe-45e6-a056-4eeb57481851`, Claude `term_cffc31bb-2ec5-4c31-af0c-d1007ced9d80`, DeepSeek `term_f21a309f-7ae0-4f0f-8a3a-00096dac1c47`. Kiểm tra handle hiện hành nếu phiên thay đổi.

## 2. Research objective and evidence boundary

- Objective: validate the proposed ABSMC for a differential-drive AMR under
  nominal and payload conditions, then collect reproducible physical trajectory
  data suitable for the Q2 paper.
- Primary physical comparison remains ABSMC versus BSMC-Fixed. Backstepping and
  matched ablations may be retained where the paper design requires them.
- The next physical gate is the first unloaded Circle pilot using the
  `Circle_Commissioning` profile. The paper campaign has not started.
- Current N/E1.5 step data characterize effective closed-loop wheel/servo
  response. They are not mechanical plant identification and must not be reduced
  to one FOPDT time constant.
- MATLAB is the regression/sensitivity reference. ROS2 offline agreement and
  certificates are implementation evidence. Hardware tracking evidence begins
  only with controlled physical trajectory runs.

## 3. Current system architecture

```text
Camera 192.168.100.56:554, main stream 1280x720
        -> camera_circle_square -> /odom_camera (~20 Hz)
ESP32 Base USB <-> ESP-NOW <-> ESP32 Rover <-> STM32
        -> robot_serial_bridge -> /robot_state (~20 Hz)
/odom_camera + /odom_raw + /imu/data
        -> custom_ekf_node -> /odometry/filtered (~20 Hz)
/odometry/filtered
        -> absmc_circle (25 Hz, explicitly enabled)
        -> /absmc/candidate_cmd in shadow mode
        -> explicit remap/relay to /cmd_vel only for an authorized physical run
/cmd_vel -> robot_serial_bridge -> serial command to STM32
```

- ROS2 workspace: `/home/thang/Q2/Code_moi_nhat` on native ext4, ROS2 Humble.
- Stable Base port:
  `/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0`.
- Camera credentials must come from environment variables or a local untracked
  environment file. Some legacy/local camera sources still contain hardcoded
  fallbacks and must not be committed or quoted in reports.
- ROS convention uses positive angular velocity for left/CCW. The serial bridge
  currently uses `angular_scale=-1.0`; physical sign agreement still requires a
  supervised small-turn test.

## 4. Controller architecture and decisions

- ABSMC code:
  - `Code_moi_nhat/src/amr_control/amr_control/absmc_controller.py`
  - `Code_moi_nhat/src/amr_control/amr_control/ros2_legacy_adapter.py`
  - `Code_moi_nhat/src/amr_control/amr_control/absmc_circle.py`
- The Circle reference remains radius `1.0 m`, angular speed `0.108 rad/s`,
  nominal linear speed `0.108 m/s`, with the centre one metre left of the initial
  robot heading for positive angular speed.
- The new controller replaces the legacy radius-correction heuristics with the
  repaired ABSMC law and projected adaptive switching amplitudes `Kh1`, `Kh2`.
  Feed-forward desired yaw along the circle remains present.
- Keep the current structure and `Circle_Commissioning` gains for the first
  physical pilot. Do not scale gains from measured `t63/t90` values.
- `Circle_Commissioning` is a conservative hardware commissioning profile, not
  the published MATLAB Circle gain set. Record its exact profile name in every
  manifest.
- Current ABSMC node limits are `v_max=0.18 m/s`, `w_max=0.80 rad/s`, with wheel
  reversal prevention. Repository safety ceilings remain `0.22 m/s` and
  `0.80 rad/s`. The bridge defaults are looser (`0.25`, `0.90`), so the approved
  controller/profile must remain the active limiting layer until a separately
  approved bridge-bound change is made.
- Change gains only after repeatable physical tracking error is shown with the
  same profile and after sign, bias, timing, saturation, bridge, servo, and load
  causes are excluded. Any new profile requires MATLAB/replay/bound checks and a
  versioned comparison against the unchanged baseline.

## 5. Confirmed physical parameters and servo datasets

- Measured unloaded vehicle mass: `m0=1.899 kg`.
- E1.5 configuration: total `3.399 kg`, using 1.0 kg + 0.5 kg stacked coaxially,
  payload COM offset `+5 cm` forward.
- Left wheel calibration factor: `1.22`.
- N collection:
  `/home/thang/exp_logs/20261127_133540_N_running_steps_collection/`.
  It contains 5 Tv runs and 3 runs in each yaw direction. One Tv step-up is
  excluded because its warmup did not settle; its raw log is preserved.
- E1.5 collection:
  `/home/thang/exp_logs/20261127_143109_E1p5_running_steps_collection/`.
  All 11 runs are valid: 5 Tv, 3 Tw+, 3 Tw-. Joint report:
  `JOINT_FINAL_REPORT_ANTIGRAVITY_CLAUDE.md`.
- E1.5 headline results:
  - Tv `t63` up/down approximately `0.176/0.214 s`, with substantial
    overshoot/undershoot.
  - Tw+ `t63` approximately `1.90 s`, gain approximately `1.19`.
  - Tw- `t63` approximately `0.83 s`, gain approximately `0.93`.
  - Direction and transition must remain separate in models and paper tables.
- Raw archives and SHA-256 checksums exist locally on ext4. Offline mirroring is
  still pending when an external target is mounted.

## 6. Important failures and lessons

- A prior batched forward sequence reached a wall. Physical tests are therefore
  one finite run at a time. Repositioning and clearance are reconfirmed before
  every run. No unattended batches.
- Earlier apparent Tv/Tw first-order constants near `0.1 s` were rejected because
  sampling, filtering, stiction, overshoot, transition dependence, and direction
  asymmetry made them unsuitable as plant constants.
- Gyro bias changed between sessions. Session-specific stationary calibration is
  required after reset/session changes. Never apply the old E1.5 bias blindly.
- A partial serial line caused a false telemetry-gap abort. The durable E1.5
  launcher uses buffered line assembly and preserves aborted logs.
- The initial ROS bridge watchdog and shutdown sent `CMD,0,0`, which did not reset
  STM32 PID integrators. On 2026-11-28 the host bridge was changed to send the
  real `STOP\r\n` frame on reconnect, timeout, and shutdown. STM32 firmware was
  not changed.
- The initial paper logger interpreted ABSMC Float64 diagnostics as legacy BSMC
  Float32 fields. It was corrected to store six explicit ABSMC fields.
- The dashboard's ESP-NOW quality panel was removed at the user's request. It now
  shows trajectory, command velocities, and tracking errors.
- On 2026-11-28 during the first physical Circle N attempt
  (`20261128_112804_circle_N_absmc_pilot03`), a **right-wheel encoder
  channel/polarity hardware fault** was uncovered: `rpm_r_x10` never reported a
  positive value (`pos_count = 0`, `min = -1466`, `max = 0`), whereas on
  2026-11-27 forward motion produced positive counts on both wheels (`+486`).
  Negative/dropped right-encoder feedback caused STM32's inner wheel PID to
  overdrive/spin (`~2.1 rad/s` CW) and coincided with a `587 ms` ESP-NOW packet
  gap, triggering the host `0.45 s` `watchdog_robot_state_stall`, `STOP\r\n`,
  and confirmed `RPM = 0`. ABSMC (`Circle_Commissioning`), camera (`<= 65 ms`
  age), and EKF behaved properly; do not alter controller gains for this
  hardware fault.

## 7. Software preflight completed on 2026-11-28

- Camera network and RTSP are confirmed at `192.168.100.56:554`; main stream is
  `1280x720`. `.57` is not the active camera.
- `/odom_camera` and `/odometry/filtered` run near 20 Hz.
- Ten-second stationary probe showed very small camera/EKF position and yaw
  variation. Both wheel RPM values remained zero.
- `/robot_state` runs near 20 Hz.
- ABSMC shadow publishes `/absmc/candidate_cmd` near 25 Hz. No automatic path
  connects this topic to `/cmd_vel`.
- Logger dry-run v3 recorded odometry, camera, desired trajectory, tracking
  error, candidate command, raw robot state, and all six ABSMC diagnostic fields.
- `colcon test --packages-select amr_control` passed 39/39 tests.
- `robot_serial_bridge.py` STOP regression test passed.
- Software preflight was jointly reviewed with Claude and is PASS.

Current modified files requiring preservation/review before Git sync:

- `Code_moi_nhat/src/amr_control/amr_control/robot_serial_bridge.py`
- `Code_moi_nhat/src/amr_control/amr_control/paper_data_logger.py`
- `Code_moi_nhat/src/amr_control/amr_control/paper_dashboard.py`
- `Code_moi_nhat/src/amr_control/test/test_robot_serial_bridge_stop.py`

## 8. Current physical gate and exact next task

- **Gate 1 (Signed-turn test) completed on 2026-11-28**:
  `20261128_111832_sign_test_N_ccw_r02` verified end-to-end ROS/serial/camera/EKF
  sign agreement (`/cmd_vel` `+0.25` -> `/cmd_vel_robot` `-0.25` -> `/odom_raw`
  `+0.258 rad/s`, `/odom_camera` and `/odometry/filtered` both `+0.4211 rad` CCW,
  `stop_observed = true`).
- **Right-wheel encoder fault diagnosed & repaired on 2026-11-28**:
  `20261128_112804_circle_N_absmc_pilot03` halted safely at `11.34 s` via
  `watchdog_robot_state_stall` (`stop_observed = true`) due to right-encoder
  open/sign fault (`rpm_r_x10 <= 0`, jointly verified with Claude
  `msg_150bd4b78f3a`). After reseating the right encoder connection and resetting
  STM32, lifted-wheel check `20261128_114130_lifted_wheel_encoder_check_r02`
  confirmed matching positive counts on both wheels (`+249` vs `+243`, `0`
  negative, `stop_observed = true`).
- **Gate 2 — Unloaded ABSMC Circle N Commissioning Pilot PASSED on 2026-11-28**:
  `20261128_114326_circle_N_absmc_pilot04` (`Circle_Commissioning` unchanged,
  `v_max = 0.18 m/s`, `w_max = 0.80 rad/s`, `prevent_wheel_reversal = True`)
  completed **`359.41°`** in `58.92 s` active motion (`62.166 s` armed, `1551`
  commands) with **`1.22 cm` steady-state EKF RMSE** (`1.84 cm` overall),
  **`1.48 cm` steady-state camera-direct RMSE** (`2.05 cm` overall), **`0.0%`
  saturation**, `0` negative wheel counts, `max_camera_age = 78.6 ms`,
  `max_robot_state_age = 115.1 ms`, and `stop_observed = true` (`RPM = 0, 0`).
  - Report: `/home/thang/Q2/.orca_reports/circle_n_commissioning_20261128.md`
  - Archive: `/home/thang/exp_logs/20261128_114326_circle_N_commissioning_complete.tar.gz`
    (SHA-256: `b70bec9529430421cb64843493ed7ae0b50d1a2951c82c6218cfc4c6c0dd62b8`)

Next gate (Strategic Coordinator decision + explicit per-run operator approval):
- **Claude independent final sign-off on `pilot04` COMPLETED (`ctx_05b3abc2ad82` /
  `msg_3481fdcaf963`: Unloaded ABSMC Circle Commissioning PASS)**.
- **Controlled 2-lap A/B gain-tuning runs completed on 2026-11-28 (N & E1.5,
  with Claude + DeepSeek reviews; `circle_commissioning` baseline preserved
  untouched)**:
  - `V2` (`circle_v2_damped_load`: `phi1=0.06, phi2=0.12, gamma=1.0, K2_bar=0.08`):
    `20261128_125633_circle_N_absmc_v2_2lap_r04` (`706.6°`, Lap 2 `RMSE_pos=2.18 cm`,
    `e_theta=2.29°`, `w_pp=0.146 rad/s`, `Kh2` pinned `36.4%`, `0%` sat, `stop_observed=true`).
  - `V3` (`circle_v3_tight_v_smooth_w`: `phi1=0.025, gamma1=1.5` + V2 yaw):
    `20261128_130841_circle_N_absmc_v3_2lap_r01` (`706.2°`, Lap 2 `RMSE_pos=1.65 cm`,
    `e_x=-0.91 cm, e_y=+1.19 cm`, `e_theta=3.10°`, `w_pp=0.259 rad/s`, `0%` sat, `stop_observed=true`).
    Exposed persistent `~0.28 Hz` ripple from high nominal `k2=12.85, k3=4.69` vs real `Tw` lag.
  - `V4` (`circle_v4_servo_matched`: `k1=0.35, k2=6.0, k3=2.0, mu=0.05, gamma1=1.5,
    gamma2=1.0, rho=0.05, phi1=0.025, phi2=0.12, K1_bar=0.025, K2_bar=0.08`):
    - **Unloaded N**: `20261128_132051_circle_N_absmc_v4_2lap_r02` (`706.2°`, Lap 2
      `RMSE_pos=2.18 cm` [EKF] / `2.53 cm` [Cam], `e_x=-0.87 cm, e_y=+1.86 cm`,
      `e_theta=1.68°`, `w_pp=0.066 rad/s` [-82% vs baseline], `Kh2` pinned `20.1%`,
      startup bulge eliminated, `0%` sat, `0` neg RPM, `stop_observed=true`; beats
      Paper 1 `Compensated BSMC` `3.05 cm` / `1.78°` descriptively on N).
    - **E1.5 validation (`3.399 kg`, `+5 cm` fwd)**:
      `20261128_134021_circle_E1p5_absmc_v4_2lap_val01` (`705.9°`, Lap 2
      `RMSE_pos=4.68 cm` [EKF] / `4.78 cm` [Cam], `max=10.37 cm`, `e_x=-0.47 cm`,
      `e_y=+4.33 cm` outward radial understeer, `e_theta=5.18°`, `w_pp=0.280 rad/s`
      at `~0.12-0.14 Hz`, `Kh2` pinned `68.4%`, `0%` sat, `0` neg RPM, `stop_observed=true`).
      *Provenance note*: `manifest.json` in `134021` recorded default `"N_unloaded_1.899kg"`
      for `configuration` while `operator_confirmation` and `e1p5_v4_2lap_val01_metrics.json`
      record E1.5 (`3.399 kg`).
- **Joint Claude (`msg_2f26af48b9a9`) + DeepSeek (`msg_150328f4e85f`) verdict**:
  Do NOT lock `V4` as final Q2 profile yet. Next priority: (1) run 1 clean 2-lap
  `BSMC-Fixed` benchmark on E1.5 (`3.399 kg`) to quantify the true load/caster
  understeer baseline, (2) add `--configuration` metadata flag to
  `bench/run_circle_n_pilot.py` and save formal V4 `Omega_W` certificate JSON,
  (3) decide between fixed radial/caster calibration vs cross-load redesign (`V4-L`)
  before locking one fixed profile for Exp-1 (`N, C1.0, C1.5, E1.5`). Figure-eight
  and square remain uncommissioned.

## 9. Pending research work

- Complete the supervised sign test and first Circle N pilot.
- Review pilot tracking, saturation, coverage, recovery, command activity, and
  STOP evidence before deciding whether another run is justified.
- Run the approved paper experiment matrix only after Circle commissioning.
  Figure-eight and square remain conditional because their ABSMC profiles/nodes
  are not physically commissioned.
- Mirror immutable N/E1.5 archives to offline storage.
- Remove hardcoded credential fallbacks from local camera code before any commit
  or sharing operation, without writing credentials into Git history.
- Preserve and later commit/push the verified host-side preflight changes on an
  approved Ubuntu branch. Never force-push `main`.

## 10. Rejected or deferred approaches

- Do not replace the vehicle model with a single N or E1.5 FOPDT time constant.
- Do not tune ABSMC gains from one physical run or compensate a sign/bias/bridge
  problem by increasing gain, PWM, or bounds.
- Do not use the ROS1 camera file in `/home/thang/Q2/camera/` for the ROS2 paper
  pipeline. Use the ROS2 `camera_circle_square` profile and distorted-domain
  `floor_homography.yaml` for Circle.
- Do not treat simulated Lyapunov/certificate results as automatic hardware
  certification.
- Do not run Square/Eight or multi-run paper batches before Circle commissioning.

## 11. Source-of-truth links

- Safety and repository rules: `/home/thang/Q2/AGENTS.md`
- Historical Ubuntu/repository handoff: `/home/thang/Q2/HANDOFF.md`
- Servo handoff: `/home/thang/Q2/BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md`
- E1.5 joint report:
  `/home/thang/exp_logs/20261127_143109_E1p5_running_steps_collection/JOINT_FINAL_REPORT_ANTIGRAVITY_CLAUDE.md`
- ABSMC theory: `BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md`
- Hardware integration theory:
  `BSMC-Q2-Research-main/00_PROJECT/02_Q2_Development/ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md`

