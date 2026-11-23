# Báo cáo Kiểm toán Đọc-chỉ Hệ thống Servo & Độ tin cậy Giả thiết `(A2)`/`(A3)` trong `D:/AA1-phanmeM/orca/test1/info`

**Phạm vi & Nguyên tắc thực hiện:** Kiểm toán đệ quy, chỉ đọc toàn bộ cây thư mục `D:/AA1-phanmeM/orca/test1/info` (không chỉnh sửa mã nguồn gốc, không biên dịch hay chạy firmware), đối chiếu trực tiếp với ngữ cảnh lý thuyết tại [ABSMC_Q2_Lyapunov.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/ABSMC_Q2_Lyapunov.md) và [MATLAB_Q2_report.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/MATLAB_Q2_report.md). Mọi số liệu dưới đây phân tách rạch ròi giữa **(A) Robot thật**, **(B) Mô phỏng**, và **(C) Thiếu chứng cứ / Không thể kiểm chứng**.

---

## Tóm tắt điều hành (Executive Summary)

1. **Không tồn tại file CSV step-test vận tốc thân xe `(v, w)` cho `T_v = 0.296 s` (`1/3.38`) và `T_w = 0.642 s` (`1/1.56`):** Quét toàn bộ **1.320 file CSV** trên đĩa và mọi tệp nén `.zip`/`.rar` cho thấy **0 file** step-test ở cấp độ `(v, w)` thân xe. Script [step_test.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/step_test.py) đọc `/odom_raw` (vốn đã qua 2 tầng lọc EMA nối tiếp) và **không ghi CSV ra đĩa**. Các log step-test có thật duy nhất đều ở cấp độ **động cơ/bánh xe qua phần mềm Qt** (PWM vòng hở `tau = 0.1083 s` và vòng kín RPM bánh xe `tau63 = 0.040–0.100 s`).
2. **Tín hiệu `(odom_v, odom_w)` trong các bộ log tải (`load/set01`, `bsmc_load_set01`) KHÔNG phải encoder thô hay gyro:** Chúng là **trạng thái hậu nghiệm của bộ lọc EKF 5 trạng thái** (`[x, y, theta, v, w]`) tại `20 Hz` trong [custom_ekf_node.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/custom_ekf_node.py) với `use_imu_w=false`, tức chỉ hợp nhất vận tốc encoder đã qua 2 tầng lọc thông thấp (STM32 `alpha=0.30` + ROS `alpha=0.60`) và camera AprilTag, **bỏ qua hoàn toàn gyro** và các log `load/set01`, `bsmc_load_set01` (52 cột) đã lược bỏ `rpm_l_x10, rpm_r_x10, gyro_z_x1000`.
3. **Kiểm chứng giả thiết `(A2)`/`(A3)` và Định lý 1:**
   - **Được hỗ trợ có điều kiện trên giấy:** Chứng minh ISS/UUB trong [ABSMC_Q2_Lyapunov.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/ABSMC_Q2_Lyapunov.md) đúng về mặt đại số *nếu* `(A2)` (`|\tilde v| \le D_v \le \bar K_{s1}`, `|\tilde\omega| \le D_\omega \le \bar K_{s2}`) và `(A3)` (không bão hòa `[0, 0.18]`, `[-0.85, 0.85]`) giữ đúng trên `\Omega_W`, và khớp gần lý tưởng trong mô phỏng thuần ([circle_bsmc_sim.csv](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/paper_results/sim/circle_bsmc_sim.csv) steady `MAE ≈ 0.0011`, dù xung khởi đầu `max |\tilde v| = 0.0354`).
   - **Bị dữ liệu robot thật bác bỏ ở các hằng số minh họa và thậm chí nới lỏng:** Ngay cả ở tải danh định **`N` (`nominal`)** xác lập (`steady >= 5s`), BSMC thật đã có **18.4%** mẫu vượt `D_\omega = 0.02 rad/s` (`P95 = 0.0326`, `MAX = 0.0542 rad/s`). Khi mang tải lệch tâm 1.5 kg **`E1.5` (`m1p5_offset_5cm`)**, sai số vận tốc góc tăng gấp đôi ở BSMC (`steady`: `P95 = 0.0666`, `MAX = 0.2012 rad/s`, **46.0%** mẫu > `0.02 rad/s`), **vượt qua cả ngưỡng chuyển mạch `\bar K_{s2} = 0.10` (Section 5) lẫn `0.12` ([MATLAB_Q2_report.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/MATLAB_Q2_report.md))**, và sai số `|\tilde v|` đạt `MAX = 0.0307 m/s` (> `D_v = 0.01` và > `\bar K_{s1} = 0.02`). Bộ điều khiển đối chứng Backstepping trên `E1.5` đạt đỉnh `MAX |\tilde\omega| = 0.9976 rad/s` lúc khởi động (`0.3765 rad/s` lúc xác lập) và bão hòa lệnh `v` tới `1.03%` ngay cả ở pha xác lập (vi phạm `(A3)`).

---

## 1. Kiểm kê đệ quy nguồn gốc, biến thể, bản trùng lặp & tệp nén

Quét toàn bộ thư mục không chứa gói phụ thuộc ngoài trong `D:/AA1-phanmeM/orca/test1/info` ghi nhận: **34** file `.m`, **2** file `.slx`, **1** cache Simulink `.slxc` (`builder.slxc`), **4** file `.mat`, **24** file `.yaml`, **181** file `.py`, **56** file `.md`, **25** file `.txt`, **22** file `.docx`, **1.114** file `.pdf`, **6** tệp `.zip`, **2** tệp `.rar`, và **1.320** file `.csv` nằm trong **194** thư mục chứa CSV.

### 1.1 Bảng đối chiếu mã nguồn nhúng, cầu nối, điều khiển & bản trùng lặp (SHA-256)

| Thành phần | Đường dẫn chính | SHA-256 (12 ký tự) & Kích thước | Quan hệ trùng lặp / Biến thể khác biệt |
| :--- | :--- | :--- | :--- |
| **STM32 ROS2 (chính thức hiện hành)** | [main.c](file:///D:/AA1-phanmeM/orca/test1/info/main.c) | `8de6ddb94c5c` (23.687 B, 814 dòng) | **Trùng khớp 100% byte** với `15thang6/DO_AN1-main/Core/Src/main.c`. Có `LPF_RPM_ALPHA=0.30f`, `MOTOR_PWM_MIN=120.0f`, `1.22f` bánh trái, `pidL={2.48,24.10,0}`, `pidR={2.44,24.10,0}`, gói `CMD,v,w`. |
| **STM32 ROS2 (biến thể cũ)** | [BSMC--WMR-main/Core/Src/main.c](file:///D:/AA1-phanmeM/orca/test1/info/BSMC--WMR-main/Core/Src/main.c) | `79e37be94526` (22.725 B, 795 dòng) | Biến thể cũ hơn: `pidL.Kd=0.03f`, **không có** `LPF_RPM_ALPHA`, **không có** `MOTOR_PWM_MIN=120.0f`. |
| **STM32 Qt Testbench (PID/Autotune)** | [huhu/huhu/Core/Src/main.c](file:///D:/AA1-phanmeM/orca/test1/info/huhu/huhu/Core/Src/main.c) | `3eb80a731edb` (36.547 B, 1.133 dòng) | Firmware testbench cho giao diện Qt (`START`/`AUTOTUNE`/`RAMP_STEP=8.0f`/`LEFT_RPM_SCALE=1.1925f`). **Không phải** firmware chạy quỹ đạo ROS2. |
| **STM32 Backup (tên gây nhầm lẫn)** | [huhu/huhu/main_backup_ros2.txt](file:///D:/AA1-phanmeM/orca/test1/info/huhu/huhu/main_backup_ros2.txt) | `1f2cb1c410f3` (23.209 B, 785 dòng) | Tuy mang tên `main_backup_ros2.txt`, mã thực tế nhận lệnh Qt `START,RPM_R,RPM_L`, `run`, `STOP`, `L/R`, lọc EMA bất đối xứng (`0.85/0.15` trái, `0.75/0.25` phải) và `RAMP_STEP=8.0f` — **không dùng** giao thức `CMD,v,w`. |
| **ESP32 Base Bridge** | [15thang6/.../esp32_base.ino](file:///D:/AA1-phanmeM/orca/test1/info/15thang6/DO_AN1-main/esp32_base.ino) | `b87456dff80e` (105 dòng) | **Trùng khớp 100% byte** với `BSMC--WMR-main/.../esp32_base.ino`. Lưu ý: bản `esp32_base.ino` nằm trong `Paper1-main/Paper1-main/src/esp32/` và `Paper1-cu/` đều **0 byte (rỗng)**. |
| **ROS2 Bridges & EKF** | [robot_serial_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/robot_serial_bridge.py)<br>[state_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/state_bridge.py)<br>[custom_ekf_node.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/custom_ekf_node.py) | `3ef44d62ffb2` (214 dòng)<br>`86fd0d969790` (277 dòng)<br>`af29e1007ea5` (877 dòng) | Chuỗi ROS2 thực tế chạy thí nghiệm trong `Paper1-main/Paper1-main`. Có cả [ekf.yaml](file:///D:/AA1-phanmeM/orca/test1/info/BSMC--WMR-main/ros2_ws/src/amr_control/config/ekf.yaml) cũ hơn của gói `robot_localization` trong `BSMC--WMR-main` và `15thang6`. |
| **Logs Step PWM vòng hở** | [code/PID_Tuning/test_pwm_*.csv](file:///D:/AA1-phanmeM/orca/test1/info/code/PID_Tuning) | 15 file (SHA-256 khớp từng cặp) | **Trùng khớp 100% byte** với 15 file `test_pwm_*.csv` trong `PWM/PWM/build/Desktop_Qt_6_11_0_MinGW_64_bit-Debug/logs/`. |
| **Simulink & Cache** | [builder.slx](file:///D:/AA1-phanmeM/orca/test1/info/builder.slx) + `builder.slxc`<br>[bsmc_builder.slx](file:///D:/AA1-phanmeM/orca/test1/info/simulink_bsmc/bsmc_builder.slx) | `48.105 B` (`builder.slx`)<br>`72.853 B` (`bsmc_builder.slx`) | `builder.slx` là mô phỏng **thuần động học** (`x_dot = v cos(th)`, giới hạn `MAX_V=0.3, MAX_W=1.5`); `bsmc_builder.slx` ghép động cơ bậc 1 (`wR_dot = (Km*tau_R - wR)/Tm + noise_R` với `Tm=0.05` trong [initial_parameters.m](file:///D:/AA1-phanmeM/orca/test1/info/simulink_bsmc/initial_parameters.m)), cộng nhiễu sin nhân tạo 10% và chứa lỗi cú pháp thiếu ngoặc ở biểu thức `wc` (`... / 1 + c*e1`, `chart_89.xml` dòng 30). |

### 1.2 Kiểm kê các tệp nén (`.zip` / `.rar`)

| Tệp nén | Kích thước (bytes) | SHA-256 (12 ký tự) | Tổng mục / Số CSV | Kết luận kiểm tra |
| :--- | :---: | :---: | :---: | :--- |
| [30thang10/revision_20261024.rar](file:///D:/AA1-phanmeM/orca/test1/info/30thang10/revision_20261024.rar) | 69.500.686 | `e2afcba5d1f4` | 153 mục | Chứa bản thảo bài báo sửa ngày 24/10 (`paper/sections/model.tex`, `audit/data_audit.json`, `audit/supervisor_alignment.json`). Không chứa CSV step-test thân xe. |
| [Paper1-main (1).zip](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main%20(1).zip) | 648.869.772 | `47bc279788f3` | 3.673 / 943 | Bản nén của `Paper1-main` + `Paper1-cu`. Chứa log quỹ đạo và `paper_results/sim`, **0 CSV step-test thân xe**. |
| [load/set01-20261024T042229Z-1-001.zip](file:///D:/AA1-phanmeM/orca/test1/info/load/set01-20261024T042229Z-1-001.zip) | 73.825.712 | `c08255c728cf` | 347 / 35 | Chứa 21 CSV chạy thật `load/set01` và các bảng metrics/ảnh tổng hợp; **0 CSV step-test**. |
| [BSMC_ver2.zip](file:///D:/AA1-phanmeM/orca/test1/info/BSMC_ver2.zip) | 98.038.919 | `f351ccd1f95d` | 359 / 18 | Bản thảo LaTeX & hình ảnh (`BSMC_ver2_extracted`); **0 CSV step-test**. |
| [paper_experimental_20260726_overleaf.zip](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/paper_experimental_20260726_overleaf.zip) | 15.503.491 | `621915953a43` | 108 / 5 | Tài nguyên Overleaf; **0 CSV step-test**. |
| [paper_experimental_20260726.zip](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/paper_experimental_20260726.zip) | 15.248.633 | `365a07dbcf8e` | 111 / 5 | Tài nguyên bài báo tháng 07/2026; **0 CSV step-test**. |
| [huhu.rar](file:///D:/AA1-phanmeM/orca/test1/info/huhu.rar) | 4.577.396 | `374a080d68b5` | — | Dự án STM32CubeIDE `huhu/` đã giải nén cùng vị trí. |
| [BSMC--WMR-main.zip](file:///D:/AA1-phanmeM/orca/test1/info/BSMC--WMR-main.zip) | 63.241 | `8d05f9963383` | 44 / 0 | Dự án STM32+ROS2 đời cũ; **0 CSV**. |

### 1.3 Phân loại rạch ròi nguồn gốc bằng chứng

- **(A) Robot thật:** `main.c` (`8de6ddb94c5c`), `esp32_base.ino` (`b87456dff80e`), các node ROS2 trong `Paper1-main/Paper1-main/src/amr_control/amr_control/` (`robot_serial_bridge.py`, `state_bridge.py`, `custom_ekf_node.py`, `bsmc_circle.py`, `bsmc_eight.py`, `bsmc_square.py`, `paper_data_logger.py`), bộ Qt logs `test_pwm_*`, `test_ref_*`, `test_R_*` (từ [PWM/mainwindow.cpp](file:///D:/AA1-phanmeM/orca/test1/info/PWM/PWM/mainwindow.cpp)), bộ dữ liệu 36 cột tháng 07/2026 (`Paper1-main/.../paper_runs/`, `Paper1-cu/paper_logs/`, `Final_hinh_so_8/`), và hai bộ thí nghiệm tải 52 cột tháng 10/2026 (`load/set01/`, `bsmc_load_set01/`).
- **(B) Mô phỏng:** [paper_bsmc_sim.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/paper_bsmc_sim.py) và các kết quả trong `Paper1-main/Paper1-main/paper_results/sim/` (`circle_bsmc_sim.csv`, `circle_backstepping_sim.csv` tại `dt = 0.0200 s`); [builder.slx](file:///D:/AA1-phanmeM/orca/test1/info/builder.slx); [simulink_bsmc/bsmc_builder.slx](file:///D:/AA1-phanmeM/orca/test1/info/simulink_bsmc/bsmc_builder.slx) + [initial_parameters.m](file:///D:/AA1-phanmeM/orca/test1/info/simulink_bsmc/initial_parameters.m); chuỗi mô phỏng trong [BSMC_integrated_paper/sections/model.tex](file:///D:/AA1-phanmeM/orca/test1/info/BSMC_integrated_paper/sections/model.tex) & [simulation.tex](file:///D:/AA1-phanmeM/orca/test1/info/BSMC_integrated_paper/sections/simulation.tex) (dùng hằng số không tải đặt trước `kv0 = 3.38`, `kw0 = 1.56`, `gv = 0.98`, `gw = 0.96`).
- **(C) Không rõ nguồn gốc / Thiếu chứng cứ gốc:** Hai hằng số `Tv = 0.296 s` (`1/3.38`) và `Tw = 0.642 s` (`1/1.56`) xuất hiện trong [BSMC_ver2_extracted/main.tex](file:///D:/AA1-phanmeM/orca/test1/info/BSMC_ver2_extracted/main.tex), [paper3thang10.md](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/paper3thang10.md), và [paper_parameter_identification_notes.md](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/paper_parameter_identification_notes.md), nhưng **không có bất kỳ file CSV step-test thân xe thô nào** chứng minh phép đo gốc. Toàn bộ mã nguồn chi tiết của hai bộ điều khiển bổ sung `SMC_H` / `SMC_P` được nhắc trong ghi chú cũng không có mặt dưới dạng node vận hành đầy đủ trong `info/`.

---

## 2. Chuỗi điều khiển thực tế: STM32 → ESP32 → ROS2 → Logger

```
[bsmc_circle.py / ROS2 @ 25 Hz] --(/cmd_vel: cmd_v in [0, 0.18], cmd_w in [-0.85, 0.85])-->
  [robot_serial_bridge.py @ 20 Hz watchdog, timeout=0.25s, linear*1.0, angular*-1.0] --("CMD,v,w\r\n" @ 115200)-->
    [esp32_base.ino -> ESP-NOW -> STM32 main.c @ 20 Hz TIM10 ISR]
       |-- Inverse kinematics: max_v=0.4948 m/s (MAX_RPM=150), D=0.063 m, b=0.17 m, PPR=937
       |-- PI bánh xe: L=(2.48, 24.10, 0), R=(2.44, 24.10, 0); PWM 16kHz [0..999], deadzone MOTOR_PWM_MIN=120
       |-- Bù lệch trái *1.22f + LPF EMA 1 (alpha=0.30 @ 20 Hz)
    <--("DATA,rpmL*10,rpmR*10,gyroZ*1000\r\n")--
  [state_bridge.py @ 20 Hz: WHEEL_CALIB_L=1.0, LPF EMA 2 (alpha=0.60 @ 20 Hz), sign w/gyro=-1] --> (/odom_raw, /imu/data)
[custom_ekf_node.py @ 20 Hz: state=[x,y,th,v,w], use_imu_w=false, R_v=0.02, R_w=0.08, cam AprilTag] --> (/odometry/filtered)
```

### Chi tiết tham số & sai khác thực tế so với mô hình lý thuyết

- **STM32 ([main.c](file:///D:/AA1-phanmeM/orca/test1/info/main.c)):**
  - Hình học & tốc độ lấy mẫu: `WHEEL_DIAMETER = 0.063f` m (D38), `WHEEL_BASE = 0.17f` m (D39), `PPR = 937.0f` (D40), `MAX_RPM = 150.0f` (D41 → `max_v = 150*pi*0.063/60 = 0.4948 m/s` ở D750), `TS = 0.05f` s (`20 Hz`, D42).
  - Vòng điều khiển động cơ: PI `pidL = {2.48f, 24.10f, 0.00f}` (D81), `pidR = {2.44f, 24.10f, 0.00f}` (D82); bù lệch cơ khí bánh trái `* 1.22f` (D665–669); lọc vận tốc quay `LPF_RPM_ALPHA = 0.30f` (D92, EMA ở D660–661); vùng chết/bão hòa PWM `MOTOR_PWM_MIN = 120.0f` trên thang `0..999` (16 kHz TIM1/TIM3, D95, D695–696, D713–714).
  - Hạn chế firmware đã được ghi nhận nội bộ trong [TAI_SAO_CAN_SUA_STM32_DE_CAI_THIEN_HINH_VUONG.md](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/TAI_SAO_CAN_SUA_STM32_DE_CAI_THIEN_HINH_VUONG.md): hiện tượng tụt/triệt tiêu tích phân (`integral wind-down`) và khựng khi đảo chiều/chuyển trạng thái.
- **Cầu nối ESP32 & Serial ([robot_serial_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/robot_serial_bridge.py), [state_bridge.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/state_bridge.py)):**
  - `robot_serial_bridge.py`: `linear_scale = 1.0`, `angular_scale = -1.0`, giới hạn truyền `max_linear_cmd = 0.25 m/s`, `max_angular_cmd = 0.90 rad/s`, `cmd_timeout = 0.25 s`, watchdog gửi ở `20 Hz` (`0.05 s`, D68) định dạng `CMD,{v_cmd:.4f},{w_cmd:.4f}\r\n` (D173).
  - `state_bridge.py`: đặt `WHEEL_CALIB_L = 1.0` để tránh nhân đôi hệ số `1.22f` của STM32; `encoder_w_sign = -1.0`, `gyro_z_sign = -1.0`; **áp thêm tầng lọc EMA thứ 2 với `lpf_alpha = 0.6` ở 20 Hz** (D57, D189–190) trước khi xuất `/odom_raw`; kiểm tra mất gói `packet_loss_threshold = 0.12 s`, `max_integration_dt = 0.25 s`.
- **EKF 5 trạng thái ([custom_ekf_node.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/custom_ekf_node.py), [custom_ekf.yaml](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/config/custom_ekf.yaml)):**
  - Tần số `20.0 Hz`, vector trạng thái `[x, y, theta, v, w]`.
  - Cấu hình đo: `use_odom_pose = false`, `use_odom_yaw = false`, `use_odom_w = true`, `use_camera_pose = true`, `use_camera_yaw = true`, **`use_imu_w = false`**.
  - Hiệp phương sai nhiễu: `process_noise_v = 0.08`, `process_noise_w = 0.12`, `odom_v_variance = 0.02`, `odom_w_variance = 0.08`, `camera_{x,y,yaw}_variance = (0.0036, 0.0036, 0.0030)`, ngưỡng cắt nhảy `max_jump_xy = 0.30 m`, `max_jump_yaw = 0.70 rad`.
  - **Hệ quả quan trọng:** `odom_v, odom_w` trong các CSV log (cả `load/set01`, `bsmc_load_set01` và các log tháng 07/2026) là **ước lượng hậu nghiệm EKF từ encoder đã lọc 2 tầng EMA + camera pose/yaw**, hoàn toàn **không phải vận tốc thô của bánh xe hay IMU**.
- **Bộ điều khiển quỹ đạo ngoài ([bsmc_circle.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/bsmc_circle.py)):**
  - Chạy ở **`25.0 Hz`** (`control_frequency = 25.0`, `dt ≈ 0.04 s`), trong khi truyền nối tiếp xuống STM32 và EKF chạy ở `20.0 Hz` (`0.05 s`).
  - Giới hạn đầu ra: `max_v = 0.18 m/s`, `max_w = 0.85 rad/s` (`circle`/`eight` có `min_v = 0.0`; `square` có `min_v = 0.02`).
  - **Các thành phần bổ sung có mặt trên robot thật nhưng KHÔNG có trong chứng minh Lyapunov `(A2)`/`(A3)` & Định lý 1:** `yaw_bias_gain = 0.02` (tích phân giới hạn trong `[-0.5, 0.5]`, D132–133, D465–467), `radius_position_gain = 0.40` (D484–491), `radius_feedback_gain = 0.60` (D494–508), cùng logic chờ EKF ổn định `2.0 s`, trễ khởi động `1.0 s`, và ramp quỹ đạo `2.0 s`.

---

## 3. Truy xuất nguồn gốc Step Tests (`T_v = 0.296 s`, `T_w = 0.642 s`), Động cơ vs Thân xe & EKF vs Encoder/Gyro

### 3.1 Chứng cứ Step Tests thực tế hiện có trên đĩa

1. **Step-test thân xe `(v, w)` cho `T_v = 0.296 s` (`k_v = 3.38 s^-1`) và `T_w = 0.642 s` (`k_w = 1.56 s^-1`):**
   - **Không có CSV gốc nào trong `D:/AA1-phanmeM/orca/test1/info`.** Các con số `T_v = 0.296 s`, `T_w = 0.642 s` chỉ tồn tại dưới dạng số trích dẫn trong văn bản (`BSMC_ver2_extracted/main.tex`, `paper3thang10.md`, `paper_parameter_identification_notes.md`), rồi sau đó được chuyển thành tham số mô phỏng không tải đặt trước (`kv0 = 3.38`, `kw0 = 1.56`, `gv = 0.98`, `gw = 0.96`) trong [BSMC_integrated_paper/sections/model.tex](file:///D:/AA1-phanmeM/orca/test1/info/BSMC_integrated_paper/sections/model.tex) và [revision_20261024.rar](file:///D:/AA1-phanmeM/orca/test1/info/30thang10/revision_20261024.rar).
   - Code đo step-test [step_test.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/step_test.py) (129 dòng) lắng nghe topic `/odom_raw` (đã qua **2 tầng EMA**: `0.30` trên STM32 + `0.60` trên ROS2 + ZOH `20 Hz`) và **không lưu CSV**. Ngoài ra, bộ lọc EMA nối tiếp ở `20 Hz` tự thân gây trễ pha/hằng số thời gian biểu kiến đáng kể ngay cả khi motor đáp ứng nhanh hơn nhiều.
2. **Step-test động cơ / bánh xe có đầy đủ CSV thô trên đĩa:**
   - **Vòng hở PWM (`2026-03-29`):** 15 file `test_pwm_{300..999}_20260329_*.csv` (tại `code/PID_Tuning/` và `PWM/.../Desktop_Qt_6_11_0_MinGW_64_bit-Debug/logs/`), **1.001 dòng**, `dt = 0.0100 s`, cột: `t_sec,pwm,count,rpm`. Dải xác lập `y_ss = 57.88..139.80 rpm`, `tau_63 = 0.070..0.200 s`. Mô hình nhận dạng trong `identified_motor_model.mat` ([SMC.m](file:///D:/AA1-phanmeM/orca/test1/info/code/PID_Tuning/SMC.m)): `Ud = 0`, `Ku = 0.160459 rpm/PWM`, **`tau = 0.108316 s`**; nghiệm gợi ý PI từ [PID_Tuning.m](file:///D:/AA1-phanmeM/orca/test1/info/code/PID_Tuning/PID_Tuning.m) (`PID_suggested_gain.csv` trên PWM `600–900`): `Kp_PI = 6.7186, Ki_PI = 270.35`.
   - **Vòng kín 1 bánh (`2026-04-03`):** 43 file `test_ref_*_done.csv` tại `Desktop_Qt_6_11_0.../logs/`, **1.001 dòng**, `dt = 0.0100 s`, cột: `t_sec,ref_rpm,pwm,count,rpm`, ngưỡng `ref = 50..130 rpm`, thời gian đáp ứng `t_63 = 0.080..0.100 s` trên các run hợp lệ.
   - **Vòng kín 2 bánh (`2026-04-04` & `2026-04-18/19`):** 52 file `test_R_*_done.csv` (`Desktop_Qt_6_11_0.../logs/`, **1.001 dòng**, `dt = 0.0100 s`, cột: `t_sec,ref_right,ref_left,rpm_right,rpm_left`, `tau_63 = 0.040..0.070 s` trên các run hợp lệ) cùng 164 file `test_R_*` chưa gắn cờ `_done` trong `Desktop_Qt_6_10_2.../logs/`.
   - **Nhận xét động học:** Hằng số thời gian motor vòng hở là `~0.108 s` và vòng kín bánh xe là `0.04–0.10 s`; sự chậm hơn nhiều của `T_v = 0.296 s` và đặc biệt `T_w = 0.642 s` (nếu từng đo từ `/odom_raw`) phản ánh cộng gộp của động lực học ma sát/quán tính ngang khi quay tại chỗ, deadzone `MOTOR_PWM_MIN=120`, và **trễ lọc thông thấp EMA 2 tầng** hơn là bản thân đáp ứng phần cứng motor.

### 3.2 Đối chiếu `odom_v, odom_w` (EKF) vs Encoder & Gyro trên log có dữ liệu thô (`36` cột)

Các log tháng 07/2026 gồm 36 cột (`...,odom_v,odom_w,...,cmd_v,cmd_w,robot_state_stamp,rpm_l_x10,rpm_r_x10,gyro_z_x1000,...`) cho phép kiểm chứng trực tiếp sai lệch giữa EKF (`odom_v, odom_w`), vận tốc suy từ encoder STM32 (đã qua EMA STM32 `0.30`) và gyro (`gyro_z_x1000 / 1000`):

| File log (`steady >= 5s`) | Số mẫu (`rows` / `steady_n`) | `\|cmd_v - odom_v\|` MAE / MAX | `\|cmd_v - v_enc\|` MAE / MAX | `\|cmd_w - odom_w\|` MAE / MAX | `\|cmd_w - w_enc\|` MAE / MAX | `\|cmd_w - gyro\|` MAE / MAX | Sai lệch EKF vs cảm biến (`\|odom_v-v_enc\|`, `\|odom_w-w_enc\|`, `\|odom_w-gyro\|` MAE) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [BSMC_best_r07.csv](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/paper_runs/three_controller/eight/best_pilot_selected_20260725/BSMC_best_r07.csv) (Hình số 8) | 2717 / 2257 | `0.0035` / `0.0223` | `0.0063` / `0.0338` | `0.0473` / `0.3327` | `0.0591` / `0.3306` | `0.0405` / `0.3493` | `0.0057` m/s (RMSE `0.0073`), `0.0565` rad/s, `0.0388` rad/s |
| [20260718_173032_eight_BSMC_fusion...csv](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-cu/paper_logs/gain_tuning/20260718_173032_eight_BSMC_fusion_eight_bsmc_fusion_20260718_173032.csv) (Hình số 8) | 2716 / 2475 | `0.0039` / `0.0631` | `0.0064` / `0.0634` | `0.0472` / `0.3401` | `0.0599` / `0.3417` | `0.0407` / `0.3232` | `0.0050` m/s (RMSE `0.0065`), `0.0552` rad/s, `0.0374` rad/s |
| [20260717_170321_square_BSMC_fusion...csv](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-cu/paper_logs/square_2m/20260717_170321_square_BSMC_fusion_square_2m_final.csv) (Hình vuông) | 2621 / 2394 | `0.0046` / `0.1016` | `0.0067` / `0.1021` | `0.0658` / `0.5591` | `0.0457` / `0.6296` | `0.0383` / `0.5630` | `0.0054` m/s (RMSE `0.0075`), `0.0683` rad/s, `0.0626` rad/s |

*(Ghi chú: file `Paper1-cu/paper_logs/20260711_180238_circle_BSMC_raw_run7.csv` chứa byte `\x00` và thiếu `steady_n` hợp lệ đồng thời cho encoder nên bị loại khỏi bảng 36 cột trên; tất cả các giá trị `rpm_l_x10, rpm_r_x10` đã hiệu chỉnh dấu `w_enc_sgn = -1, g_sgn = -1` theo quy ước khung tham chiếu ROS2).*

---

## 4. Phân tích định lượng Logs Thí nghiệm Tải (`load/set01`, `bsmc_load_set01`): `N` vs `E1.5`

### 4.1 Lược đồ cột & xuất xứ dữ liệu tải

- **`load/set01` (21 CSVs hợp lệ: 7 cấu hình tải × 3 bộ điều khiển `Backstepping`, `BSMC`, `SMC`):** mỗi file gồm **4.465 dòng**, **52 cột**, `dt = 0.0400 s` (`25 Hz`), thời lượng **178.56 s** (~3 vòng tròn). Danh sách 52 cột:
  `t,ros_time,controller,trajectory,run_id,experiment_case_id,load_placement,payload_offset_direction,base_mass_kg,payload_mass_kg,total_mass_kg,payload_offset_m,payload_offset_x_m,payload_offset_y_m,base_jz_kg_m2,payload_jz_com_kg_m2,payload_jz_model,payload_delta_jz_kg_m2,total_jz_kg_m2,odom_stamp,odom_x,odom_y,odom_yaw,odom_v,odom_w,camera_stamp,camera_x,camera_y,camera_yaw,camera_age_s,disturbance_event,control_paused,desired_stamp,desired_x,desired_y,desired_yaw,error_stamp,error_ex,error_ey,error_etheta,camera_error_ex,camera_error_ey,camera_error_etheta,cmd_stamp,cmd_v,cmd_w,espnow_link_stamp,espnow_rx_time,espnow_robot_time_ms,espnow_seq,espnow_interarrival_ms,espnow_seq_gap`.
  - **Khác biệt siêu dữ liệu mô men quán tính:** [load/set01/experiment_plan.csv](file:///D:/AA1-phanmeM/orca/test1/info/load/set01/experiment_plan.csv) ghi `payload_jz_com_kg_m2 = 0.0` (`point_mass_approximation`) và bỏ trống `total_jz_kg_m2`.
- **`bsmc_load_set01` (7 CSVs chỉ gồm BSMC, KHÔNG có trường hợp `N`):** gồm 6 file hợp lệ **4.465 dòng** (`dt = 0.0400 s`, `dur = 178.56 s`, dùng mô hình vật rắn kích thước hữu hạn `payload_jz_model = provided`, ví dụ `payload_jz_com_kg_m2 = 0.002634375 kg·m²` cho `m1p5_offset_5cm`), và **1 file lỗi bị hủy sớm** ở `m0p5_center` (`20261006_124511`, chỉ **270 dòng / 10.8 s**, `sat_v = 79.27%`).
- **Cảnh báo:** Cả hai bộ `52` cột trên đều **không ghi** `rpm_l_x10, rpm_r_x10, gyro_z_x1000`, do đó mọi đánh giá `(cmd - odom)` dưới đây dựa trên **EKF posterior `(odom_v, odom_w)`**.

### 4.2 Bảng sai số bám vận tốc `|\tilde v| = |cmd_v - odom_v|` và `|\tilde\omega| = |cmd_w - odom_w|` (`N` vs `E1.5`)

Phân tách mẫu chuyển động (`|cmd_v| > 0.005 m/s`) thành pha **Khởi động (`startup < 5s`)**, pha **Xác lập (`steady >= 5s`)**, và **Toàn phần (`all_moving`)**:

| Bộ dữ liệu / Tải / Bộ điều khiển | Phân đoạn (`n` mẫu) | `\|\tilde v\|` MAE / P95 / MAX (`m/s`) | `% \|\tilde v\| > 0.01` / `> 0.02` | `\|\tilde\omega\|` MAE / P95 / MAX (`rad/s`) | `% \|\tilde\omega\| > 0.02` / `> 0.10` / `> 0.12` | Bão hòa `sat_v` (`>=0.179`) / `sat_w` (`>=0.849`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`load/set01` / `N` (`nominal`) / `BSMC`** | `startup < 5s` (`126`) | `0.0353` / `0.1254` / `0.1442` | `68.3%` / `55.6%` | `0.0623` / `0.1355` / `0.1597` | `83.3%` / `11.9%` / `7.9%` | `7.94%` / `0.00%` |
| *(file `20261010_091705_...bsmc_r01.csv`)* | **`steady >= 5s` (`4261`)** | **`0.0031` / `0.0077` / `0.0138`** | **`1.4%` / `0.0%`** | **`0.0123` / `0.0326` / `0.0542`** | **`18.4%` / `0.0%` / `0.0%`** | **`0.00%` / `0.00%`** |
| | `all_moving` (`4387`) | `0.0040` / `0.0085` / `0.1442` | `3.3%` / `1.6%` | `0.0138` / `0.0354` / `0.1597` | `20.3%` / `0.3%` / `0.2%` | `0.23%` / `0.00%` |
| **`load/set01` / `N` (`nominal`) / `Backstepping`** | `startup < 5s` (`126`) | `0.0334` / `0.1195` / `0.1327` | `68.3%` / `54.0%` | `0.0578` / `0.1062` / `0.1132` | `86.5%` / `11.9%` / `0.0%` | `5.56%` / `0.00%` |
| *(file `20261010_092050_...backstepping_r01.csv`)* | **`steady >= 5s` (`4262`)** | `0.0031` / `0.0077` / `0.0167` | `1.1%` / `0.0%` | `0.0106` / `0.0259` / `0.0457` | `12.6%` / `0.0%` / `0.0%` | `0.00%` / `0.00%` |
| | `all_moving` (`4388`) | `0.0040` / `0.0086` / `0.1327` | `3.1%` / `1.5%` | `0.0119` / `0.0298` / `0.1132` | `14.7%` / `0.3%` / `0.0%` | `0.16%` / `0.00%` |
| **`load/set01` / `N` (`nominal`) / `SMC`** | `startup < 5s` (`125`) | `0.0184` / `0.0655` / `0.0709` | `39.2%` / `32.0%` | `0.0303` / `0.0807` / `0.0892` | `52.0%` / `0.0%` / `0.0%` | `0.00%` / `0.00%` |
| *(file `20261010_092438_...smc_r01.csv`)* | **`steady >= 5s` (`4262`)** | `0.0023` / `0.0057` / `0.0397` | `0.7%` / `0.2%` | `0.0052` / `0.0126` / `0.0283` | `0.7%` / `0.0%` / `0.0%` | `0.00%` / `0.00%` |
| | `all_moving` (`4387`) | `0.0028` / `0.0062` / `0.0709` | `1.8%` / `1.1%` | `0.0059` / `0.0137` / `0.0892` | `2.2%` / `0.0%` / `0.0%` | `0.00%` / `0.00%` |
| **`load/set01` / `E1.5` (`m1p5_offset_5cm`) / `BSMC`** | `startup < 5s` (`126`) | `0.0144` / `0.0480` / `0.0630` | `52.4%` / `19.8%` | `0.0586` / `0.1380` / `0.1428` | `87.3%` / `13.5%` / `9.5%` | `0.00%` / `0.00%` |
| *(file `20261010_114825_...bsmc_r01.csv`)* | **`steady >= 5s` (`4262`)** | **`0.0043` / `0.0107` / `0.0307`** | **`6.7%` / `0.4%`** | **`0.0242` / `0.0666` / `0.2012`** | **`46.0%` / `2.5%` / `1.1%`** | **`0.00%` / `0.00%`** |
| | `all_moving` (`4388`) | `0.0046` / `0.0114` / `0.0630` | `8.0%` / `0.9%` | `0.0252` / `0.0712` / `0.2012` | `47.2%` / `2.8%` / `1.4%` | `0.00%` / `0.00%` |
| **`load/set01` / `E1.5` (`m1p5_offset_5cm`) / `Backstepping`** | `startup < 5s` (`121`) | `0.0542` / `0.0992` / `0.1045` | `90.1%` / `76.9%` | `0.3696` / `0.9856` / **`0.9976`** | `91.7%` / `64.5%` / `62.0%` | `6.61%` / `0.00%` |
| *(file `20261010_114410_...backstepping_r01.csv`)* | **`steady >= 5s` (`4262`)** | `0.0045` / `0.0114` / `0.0506` | `8.0%` / `0.8%` | `0.0261` / `0.0690` / **`0.3765`** | `41.1%` / `3.6%` / `3.1%` | **`1.03%`** / `0.00%` |
| | `all_moving` (`4383`) | `0.0059` / `0.0132` / `0.1045` | `10.3%` / `2.9%` | `0.0356` / `0.1037` / `0.9976` | `42.5%` / `5.3%` / `4.7%` | `1.19%` / `0.00%` |
| **`load/set01` / `E1.5` (`m1p5_offset_5cm`) / `SMC`** | `startup < 5s` (`126`) | `0.0106` / `0.0355` / `0.0444` | `34.1%` / `17.5%` | `0.0260` / `0.0600` / `0.0623` | `43.7%` / `0.0%` / `0.0%` | `0.00%` / `0.00%` |
| *(file `20261010_115208_...smc_r01.csv`)* | **`steady >= 5s` (`4261`)** | `0.0032` / `0.0082` / `0.0455` | `2.5%` / `0.3%` | `0.0077` / `0.0187` / `0.1119` | `4.2%` / `0.5%` / `0.0%` | `0.00%` / `0.00%` |
| | `all_moving` (`4387`) | `0.0034` / `0.0088` / `0.0455` | `3.4%` / `0.8%` | `0.0083` / `0.0204` / `0.1119` | `5.3%` / `0.5%` / `0.0%` | `0.00%` / `0.00%` |
| **`bsmc_load_set01` / `E1.5` (`m1p5_offset_5cm`) / `BSMC`** | `startup < 5s` (`126`) | `0.0148` / `0.0524` / `0.0633` | `48.4%` / `27.0%` | `0.0597` / `0.1210` / `0.1594` | `87.3%` / `7.9%` / `5.6%` | `0.00%` / `0.00%` |
| *(file `20261006_130906_...bsmc_r01.csv`)* | **`steady >= 5s` (`4262`)** | **`0.0046` / `0.0117` / `0.0238`** | **`8.5%` / `0.2%`** | **`0.0173` / `0.0417` / `0.1925`** | **`28.6%` / `2.1%` / `1.5%`** | **`0.00%` / `0.00%`** |
| | `all_moving` (`4388`) | `0.0049` / `0.0123` / `0.0633` | `9.6%` / `1.0%` | `0.0185` / `0.0509` / `0.1925` | `30.3%` / `2.3%` / `1.6%` | `0.00%` / `0.00%` |

*(Ghi nhận thêm các xung đột biến cực lớn ở các mức tải khác trong `load/set01`: `E0.5` Backstepping đạt `all_moving MAX |\tilde\omega| = 1.0528 rad/s` tại `t = 5.88 s`; `C1.0` BSMC đạt `all_moving MAX |\tilde\omega| = 0.9801 rad/s` tại `t = 6.00 s`.)*

---

## 5. Kiểm chứng Giả thiết Servo có Điều kiện `(A2)`/`(A3)` & Định lý 1

Trong [ABSMC_Q2_Lyapunov.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/ABSMC_Q2_Lyapunov.md) (D103–179):
- **Giả thiết `(A2)`:** Sai số bám vận tốc nội vòng bị chặn trên tập `\Omega_W`: `|\tilde v| \le D_v \le \bar K_{s1}` và `|\tilde\omega| \le D_\omega \le \bar K_{s2}`. Các hằng số minh họa tại Section 5 là `D_v = 0.01 m/s`, `D_\omega = 0.02 rad/s`, `\bar K_{s1} = 0.02 m/s`, `\bar K_{s2} = 0.10 rad/s`; còn trong cấu hình sửa đổi [MATLAB_Q2_report.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/MATLAB_Q2_report.md) là `\bar K_{s1} = 0.05 m/s`, `\bar K_{s2} = 0.12 rad/s`.
- **Giả thiết `(A3)`:** Không xảy ra bão hòa cơ cấu chấp hành trên `\Omega_W`: `0 < v_c < 0.18 m/s` và `|\omega_c| < 0.85 rad/s`.

### Đối chiếu từng điểm: Phần chứng minh được vs Hằng số minh họa vs Thực nghiệm

1. **Những gì khớp / được hỗ trợ trong mô phỏng:**
   - Logic Lyapunov suy ra ISS/UUB dưới giả thiết `(A2)`/`(A3)` là nhất quán nội tại.
   - Trên mô phỏng ROS2 thuần túy không tải ([circle_bsmc_sim.csv](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/paper_results/sim/circle_bsmc_sim.csv), `4.001` dòng, `dt = 0.0200 s`, `dur = 80.00 s`), `MAE |\tilde v| = 0.0011 m/s` và `MAE |\tilde\omega| = 0.0011 rad/s`, `MAX |\tilde\omega| = 0.0102 rad/s < 0.02`, nhưng xung khởi đầu vẫn có `MAX |\tilde v| = 0.0354 m/s > 0.01`.
2. **Những điểm bị dữ liệu robot thật bác bỏ hoặc mâu thuẫn:**
   - **Vi phạm `D_\omega = 0.02 rad/s` ngay ở tải danh định `N`:** Trong `load/set01/nominal` pha `steady >= 5s`, BSMC có **18.4%** mẫu vượt `0.02 rad/s` (`P95 = 0.0326`, `MAX = 0.0542 rad/s`), Backstepping có `12.6%` mẫu vượt `0.02 rad/s` (`P95 = 0.0259`, `MAX = 0.0457`). Chỉ riêng SMC ở `N` giữ được `P95 = 0.0126 < 0.02` (vẫn `MAX = 0.0283`). Do đó, `D_\omega = 0.02 rad/s` là con số **không thực tế** cho cả trạng thái xác lập không tải của BSMC.
   - **Tải lệch tâm `E1.5` làm vỡ cả ngưỡng chuyển mạch `\bar K_{s1}, \bar K_{s2}`:** Trên `load/set01/m1p5_offset_5cm` pha `steady >= 5s`, BSMC đạt `|\tilde\omega|` `P95 = 0.0666 rad/s` và `MAX = 0.2012 rad/s` (tại `t = 149.44 s`), với **46.0%** mẫu > `0.02`, **2.5%** > `0.10`, và **1.1%** > `0.12`; `bsmc_load_set01/m1p5_offset_5cm` cũng cho kết quả tương đồng (`P95 = 0.0417`, `MAX = 0.1925 rad/s`, **28.6%** > `0.02`, **2.1%** > `0.10`, **1.5%** > `0.12`). Với vận tốc dài, BSMC trên `E1.5` đạt `steady MAX |\tilde v| = 0.0307 m/s` (`6.7% > 0.01`, vượt `\bar K_{s1} = 0.02`) trong `load/set01` và `0.0238 m/s` (`8.5% > 0.01`) trong `bsmc_load_set01`. Khi `|\tilde\omega| > \bar K_{s2}` và `|\tilde v| > \bar K_{s1}`, điều kiện đủ `D_v \le \bar K_{s1}, D_\omega \le \bar K_{s2}` để hạng chuyển mạch át sai số nội vòng **không còn giữ tại các đỉnh xung**.
   - **Vi phạm `(A3)` ở khởi động và khi Backstepping gặp tải lệch tâm:** Trên `N`, cả BSMC (`7.94%`) và Backstepping (`5.56%`) đều bão hòa `v_c >= 0.18 m/s` trong 5 giây đầu. Trên `E1.5`, BSMC có `sat_v = 0.00%, sat_w = 0.00%`, nhưng Backstepping bão hòa `v_c` tới `6.61%` ở `startup < 5s` và **`1.03%` ngay trong pha `steady >= 5s`** (trong `4.262` mẫu xác lập).
   - **Khoảng cách mô hình chứng minh vs code chạy thật:** Chứng minh Định lý 1 không mô tả khâu tích phân lệch góc `yaw_bias_gain = 0.02`, khâu kéo bán kính `radius_position_gain = 0.40`, `radius_feedback_gain = 0.60` trong [bsmc_circle.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/src/amr_control/amr_control/bsmc_circle.py), cũng không tính đến deadzone PWM `120/999`, lệch tần số `25 Hz` (outer loop) vs `20 Hz` (ESP32/STM32/EKF), và bộ lọc EMA 2 tầng trước EKF.

---

## 6. Danh sách các khoảng trống bằng chứng (Gaps)

1. **Thiếu 100% CSV step-test thân xe `(v, w)` cho `T_v = 0.296 s` và `T_w = 0.642 s`:** Không có dữ liệu thô để kiểm chứng trực tiếp quy trình fit hàm truyền bậc 1 thân xe; [step_test.py](file:///D:/AA1-phanmeM/orca/test1/info/Paper1-main/Paper1-main/step_test.py) đọc `/odom_raw` đã qua EMA 2 tầng và không ghi file.
2. **Thiếu dữ liệu encoder & gyro thô trong `load/set01` và `bsmc_load_set01`:** Hai bộ thí nghiệm tải trọng tâm lại dùng format `52` cột bỏ mất `rpm_l_x10, rpm_r_x10, gyro_z_x1000`, nên không thể tách sai số thực sự của bánh xe/gyro khỏi độ trễ và độ mượt nhân tạo của bộ lọc EKF 5 trạng thái (`odom_v, odom_w`).
3. **Thiếu thí nghiệm danh định `N` trong `bsmc_load_set01`:** `bsmc_load_set01` (mô hình quán tính vật rắn `provided`) thiếu hẳn folder `nominal`, trong khi `load/set01` (có `nominal`) lại gán `payload_jz_com_kg_m2 = 0.0` (`point_mass_approximation`) và chỉ có `1` lần chạy (`r01`) cho mỗi cặp tải–bộ điều khiển.
4. **Thiếu độ lặp thống kê trên mỗi cấu hình tải trong `load/set01`:** Mỗi cặp `(case, controller)` chỉ có duy nhất 1 file `r01` (`21` file / `7` case × `3` controller), không đủ cơ sở tính phương sai lặp lại cho giả thiết biên xác suất `(A2)`.
5. **Bất nhất hằng số giữa các tài liệu & tệp thiết kế:** Section 5 của [ABSMC_Q2_Lyapunov.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/ABSMC_Q2_Lyapunov.md) dùng `K_bar = (0.02, 0.10)`, [MATLAB_Q2_report.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/MATLAB_Q2_report.md) dùng `(0.05, 0.12)`, `builder.slx` dùng `MAX_V=0.3, MAX_W=1.5`, còn `bsmc_builder.slx` có `Tm=0.05` và lỗi cú pháp ngoặc đơn ở `wc`.
6. **Không có mã nguồn đầy đủ cho `SMC_H` / `SMC_P`:** Chỉ xuất hiện tên trong các tài liệu ghi chú, không có file triển khai độc lập kiểm chứng được trong `info/`.
