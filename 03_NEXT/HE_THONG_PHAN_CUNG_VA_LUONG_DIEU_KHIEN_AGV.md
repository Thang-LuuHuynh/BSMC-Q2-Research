# Hệ thống phần cứng và luồng điều khiển AGV Q2

Ngày cập nhật: 28/11/2026.

Tài liệu này mô tả đúng hệ thống đang chạy trên xe Q2: phần cứng, đường đi
của lệnh điều khiển, đường phản hồi cảm biến, luật ABSMC ở ROS2, vòng điều
khiển tốc độ bánh trên STM32 và các số liệu thực nghiệm đã thu được.

## 1. Kết luận kiến trúc quan trọng

Hệ thống thật dùng **hai tầng điều khiển tách biệt**:

1. **Tầng bám quỹ đạo trên laptop** dùng ABSMC tại 25 Hz. Đầu vào là quỹ đạo
   đặt và pose ước lượng `(x, y, theta)`. Đầu ra là vận tốc thân xe `(v, w)`.
2. **Tầng servo bánh xe trên STM32** chạy tại 20 Hz. Đầu vào là `(v, w)`, sau
   đó đổi thành RPM đặt cho bánh trái/phải và dùng hai vòng PI/PID để tạo PWM.

Trong đường chạy phần cứng hiện tại, ABSMC là bộ điều khiển bám quỹ đạo theo
động học. Luật này **không nhận trực tiếp khối lượng `m`, mômen quán tính `J`,
moment động cơ hay mô hình động lực học**. STM32 cũng không sửa luật ABSMC; nó
chỉ cố gắng làm hai bánh đạt tốc độ mà ABSMC yêu cầu.

Khối lượng, tải lệch và đáp ứng servo vẫn ảnh hưởng chuyển động thật. Chúng được
dùng để phân loại thí nghiệm, mô phỏng, đánh giá độ bền vững và thiết kế/tune
profile sau khi có dữ liệu. Chúng không được chèn trực tiếp vào phương trình
runtime của ABSMC hiện tại.

```mermaid
flowchart LR
    REF[Quỹ đạo đặt<br/>xd yd theta_d vd wd]
    CAM[Camera IP + AprilTag]
    ENC[Encoder trái/phải]
    IMU[MPU9250 gyro Z]
    EKF[EKF<br/>x y theta]
    ABSMC[ABSMC 25 Hz<br/>v_ROS w_ROS]
    BRIDGE[robot_serial_bridge<br/>đổi dấu w và đóng gói]
    BASE[ESP32 Base<br/>USB ↔ ESP-NOW]
    ROVER[ESP32 Rover<br/>ESP-NOW ↔ UART2]
    STM[STM32 20 Hz<br/>động học bánh + PI/PID]
    MOTOR[Driver + 2 motor]

    REF --> ABSMC
    CAM --> EKF
    ENC --> STM
    IMU --> STM
    STM -->|DATA RPM + gyro| ROVER --> BASE --> BRIDGE --> EKF
    EKF --> ABSMC
    ABSMC -->|cmd_vel| BRIDGE -->|CMD v w| BASE --> ROVER --> STM --> MOTOR
```

## 2. Các phần cứng và nhiệm vụ của từng khối

| Khối | Kết nối chính | Nhiệm vụ |
|---|---|---|
| Laptop Ubuntu 22.04, ROS2 Humble | USB, Ethernet | Sinh quỹ đạo, chạy ABSMC, camera, EKF, logger, dashboard và giám sát STOP |
| Camera IP | Ethernet, RTSP `192.168.100.56:554` | Đọc AprilTag `tag36h11`, ID 0, kích thước 0.150 m; homography đổi pixel thành tọa độ sàn |
| ESP32 Base | USB 115200 baud với laptop, ESP-NOW với Rover | Cầu nối trong suốt giữa USB Serial và ESP-NOW |
| ESP32 Rover | ESP-NOW với Base, UART2 115200 baud với STM32 | Chuyển lệnh xuống STM32 và chuyển telemetry từ STM32 về Base |
| STM32 | UART2, I2C1, TIM2/TIM5, TIM1/TIM3, GPIO | Đọc lệnh thân xe, điều khiển tốc độ hai bánh, đọc encoder và gyro, phát telemetry |
| Encoder bánh trái/phải | TIM2 và TIM5 | Đo RPM có dấu, `PPR=937` |
| IMU | MPU9250 qua I2C1 | Đo vận tốc góc trục Z |
| Hai driver và hai motor | PWM TIM1 CH1 trái, TIM3 CH3 phải; GPIO chiều quay | Chấp hành setpoint bánh trái/phải |

Thông số hình học đang dùng:

| Thông số | Giá trị |
|---|---:|
| Đường kính bánh | `0.063 m` |
| Khoảng cách hai bánh | `0.17 m` |
| Chu kỳ STM32 | `0.05 s = 20 Hz` |
| Chu kỳ ABSMC | `0.04 s = 25 Hz` |
| Encoder | `937 pulse/vòng` |
| LPF RPM trên STM32 | `alpha = 0.30` |
| Hiệu chỉnh bánh trái | `1.22`, áp dụng trên STM32 |
| PWM tối thiểu vượt dead-zone | `120/999` |

`state_bridge` để `wheel_calib_l=1.0` trong runtime hiện tại vì giá trị RPM trái
từ STM32 đã nhân `1.22`. Nhân lại tại ROS2 sẽ hiệu chỉnh hai lần.

## 3. Luồng lệnh từ ABSMC tới động cơ

### 3.1 ROS2 sinh lệnh thân xe

`absmc_circle` nhận `/odometry/filtered` và sinh:

- `/desired_trajectory`: `(xd, yd, theta_d)`.
- `/tracking_error`: `(ex, ey, e_theta)`.
- `/absmc/diagnostics`: trạng thái thích nghi, lệnh thô và bão hòa.
- `/absmc/candidate_cmd`: lệnh `(v_ROS, w_ROS)` khi chạy shadow.

Khi chạy phần cứng có giám sát, candidate được remap có chủ ý sang `/cmd_vel`.
Không có kết nối tự động từ candidate sang `/cmd_vel`.

### 3.2 ROS2 đổi dấu và gửi Serial

`robot_serial_bridge`:

1. Nhận `geometry_msgs/Twist` trên `/cmd_vel`.
2. Giữ `v_serial = v_ROS`.
3. Dùng `w_serial = -w_ROS` vì quy ước cơ khí/STM32 ngược dấu ROS.
4. Đóng gói ASCII:

   ```text
   CMD,<v_serial>,<w_serial>\r\n
   ```

5. Gửi qua USB tới ESP32 Base.

Ví dụ kiểm tra dấu đã thực hiện:

```text
/cmd_vel w_ROS = +0.25 rad/s
→ /cmd_vel_robot w_serial = -0.25 rad/s
→ xe quay trái/CCW
→ camera và EKF tăng yaw +24.13° sau 1.5 s
```

### 3.3 ESP32 truyền lệnh

Gói ESP-NOW dùng cấu trúc packed:

```c
uint8_t type;
char payload[72];
```

- Base nhận dòng `CMD,...`, `STOP` hoặc `RESET_ODOM` từ USB.
- Base đặt `type='C'` rồi gửi toàn bộ gói tới MAC của Rover.
- Rover chỉ xử lý gói `type='C'` và in payload xuống `Serial2` kèm `\r\n`.
- Rover nối STM32 bằng GPIO16 `RX2`, GPIO17 `TX2`, 115200 8N1.

Hai callback gửi ESP-NOW hiện không ghi ACK, retry hay RSSI. Vì vậy dòng
`peer added OK` chỉ xác nhận peer đã được cấu hình; bằng chứng liên lạc thật là
Base nhận `DATA,...` hoặc callback MAC báo gửi thành công trong firmware test.

### 3.4 STM32 đổi `(v,w)` thành RPM bánh

STM32 giải mã `CMD,v,w` và tính:

```text
v_L = v - w*B/2
v_R = v + w*B/2
B   = 0.17 m
```

Sau đó:

```text
rpm_set_L = v_L * 60/(pi*D)
rpm_set_R = v_R * 60/(pi*D)
D = 0.063 m
```

Setpoint bị chặn theo `MAX_RPM=150`. GPIO đặt chiều quay và giá trị tuyệt đối
được đưa vào hai vòng PI/PID:

| Bánh | Kp | Ki | Kd |
|---|---:|---:|---:|
| Trái | 2.48 | 24.10 | 0.00 |
| Phải | 2.44 | 24.10 | 0.00 |

Đầu ra PID bị chặn `0..999` và bù dead-zone lên tối thiểu `120` khi có setpoint.
Đây là vòng servo tốc độ bánh, không phải luật ABSMC.

## 4. Luồng phản hồi từ xe về ABSMC

### 4.1 Telemetry do STM32 tạo

Cứ 50 ms, STM32:

1. Đọc encoder TIM2/TIM5.
2. Tính RPM và lọc với `alpha=0.30`.
3. Nhân RPM bánh trái với hệ số `1.22`.
4. Đọc gyro Z của MPU9250 và trừ offset khởi động.
5. Gửi UART2:

   ```text
   DATA,<rpmL_signed*10>,<rpmR_signed*10>,<gyro_z_rad_s*1000>\r\n
   ```

Ba số truyền về đều là số nguyên đã scale. Ví dụ `DATA,125,118,-32` nghĩa là
RPM trái `12.5`, RPM phải `11.8`, gyro Z `-0.032 rad/s` theo dấu dây/STM32.

### 4.2 ESP32 đưa telemetry về laptop

- Rover chỉ chuyển dòng bắt đầu bằng `DATA,` thành gói ESP-NOW `type='D'`.
- Base chỉ nhận `type='D'` và in payload lên USB Serial.
- `robot_serial_bridge` đọc USB, giải scale và publish `/robot_state`:

  ```text
  [rpm_l_x10, rpm_r_x10, gyro_z_x1000]
  ```

- Tần số đo thực tế hiện khoảng 20 Hz.

### 4.3 `state_bridge` tạo odometry và IMU ROS2

`state_bridge` đổi RPM sang vận tốc bánh:

```text
v_L = rpm_L*pi*D/60
v_R = rpm_R*pi*D/60
v   = (v_R + v_L)/2
w_e = (v_R - v_L)/B
```

Sau đó áp LPF ROS2 `alpha=0.60`, tích phân động học midpoint và publish:

- `/odom_raw`: pose động học bánh và twist.
- `/imu/data`: gyro Z.

Dấu hiện được chuẩn hóa bằng:

- `encoder_w_sign = -1.0`.
- `gyro_z_sign = -1.0`.
- `wheel_calib_l = 1.0` vì STM32 đã áp `1.22`.

### 4.4 Camera và EKF

Camera không đi qua ESP32/STM32. Luồng riêng là:

```text
Camera RTSP → AprilTag → floor_homography.yaml → /odom_camera
```

`custom_ekf_node` nhận:

- `/odom_raw` từ encoder.
- `/imu/data` từ MPU9250.
- `/odom_camera` từ AprilTag/homography.

và xuất `/odometry/filtered`. ABSMC chỉ dùng pose ước lượng này; không dùng pose
ground-truth hoặc raw camera trực tiếp trong phương trình điều khiển.

## 5. Luật điều khiển ABSMC đang chạy

### 5.1 Sai số trong hệ trục thân xe

Với pose ước lượng `(x,y,theta)` và quỹ đạo đặt
`(xd,yd,theta_d,vd,wd)`:

```text
dx = xd - x
dy = yd - y

ex =  dx*cos(theta) + dy*sin(theta)
ey = -dx*sin(theta) + dy*cos(theta)
e_theta = wrap(theta_d - theta)
```

Mặt trượt góc đã sửa:

```text
eta_theta = sin(e_theta) + mu*k2*ey*cos(e_theta)
sat1 = sat(ex/phi1)
sat2 = sat(eta_theta/phi2)
```

### 5.2 Lệnh điều khiển

```text
v_c = vd*cos(e_theta) + k1*ex + Kh1*sat1

w_c = wd
    + vd*(k2*ey + k3*sin(e_theta))
    + Kh2*sat2
```

`Kh1` và `Kh2` là biên độ switching thích nghi, được cập nhật bằng projected
Euler và luôn bị chiếu vào `[0,K1_bar]`, `[0,K2_bar]`:

```text
tau1 = gamma1*(ex*sat1 - rho1*Kh1)
tau2 = gamma2*(eta_theta*sat2 - rho2*Kh2)
Kh_next = projection(Kh + dt*tau, 0, K_bar)
```

Cuối cùng `v_c`, `w_c` bị bão hòa theo profile. Node dừng và giữ trạng thái thích
nghi khi disable, pause hoặc odometry quá cũ.

### 5.3 Quan hệ với động lực học xe

Trong các phương trình trên không có `m`, `J`, lực kéo, moment motor hoặc hằng số
thời gian servo. Vì vậy:

- ABSMC tạo vận tốc thân xe dựa trên sai số hình học và pose EKF.
- STM32 xử lý động cơ và tốc độ bánh bằng PI/PID.
- Tải trọng làm thay đổi đáp ứng thật của tầng servo, từ đó tạo sai số bám để
  ABSMC phản hồi ở chu kỳ tiếp theo.
- Số liệu `Tv`, `Tw`, khối lượng và quán tính phục vụ mô phỏng, đánh giá envelope,
  phân tích nguyên nhân và thiết kế profile; chúng không tự động thay đổi luật
  điều khiển runtime.

## 6. STOP và ranh giới an toàn

Đường STOP hiện tại:

```text
robot_serial_bridge
→ "STOP\r\n"
→ ESP32 Base type C
→ ESP32 Rover UART2
→ STM32
→ PWM=0, GPIO motor reset, setpoint=0,
  integral=0, last_error=0, output=0
```

Host gửi STOP khi kết nối lại, watchdog `/cmd_vel` quá hạn và khi bridge tắt.
Sau mỗi lượt, logger phải thấy nhiều mẫu telemetry mới với RPM hai bánh bằng 0.

STOP phần mềm không thay thế ngắt nguồn vật lý. Khi USB, ESP-NOW, Rover hoặc STM32
mất nguồn/mất liên lạc, laptop không thể chứng minh STOP đã tới STM32. Người vận
hành phải đứng cạnh công tắc/ngắt nguồn trong mọi lượt chạy.

## 7. Các số liệu đã thu từ đầu dự án phần cứng mới

### 7.1 Thông số cơ khí và kết nối

| Mục | Kết quả |
|---|---:|
| Khối lượng xe không tải mới `m0` | `1.899 kg` |
| E1.5: xe + tải 1.5 kg lệch trước 5 cm | `3.399 kg` |
| Quán tính yaw tải 1.5 kg quanh COM tải | `0.002634375 kg·m²` |
| Telemetry STM32–ESP-NOW–USB | khoảng `20 Hz` |
| Camera AprilTag | khoảng `20–21.4 Hz` |
| EKF `/odometry/filtered` | khoảng `20 Hz` |
| ABSMC | `25 Hz` |
| Serial USB và UART2 | `115200 8N1` |

ESP-NOW hai chiều đã được xác nhận bằng lệnh gửi thành công và telemetry thực.
Lỗi MAC Base cũ trên Rover từng làm chiều về không đúng; đã cập nhật đúng MAC và
kiểm tra lại. Lỗi dây encoder phải từng xuất hiện trong pilot Circle; sau khi cắm
lại connector và reset STM32, kiểm tra bánh nâng cho 16/16 mẫu dương cả hai bánh.

### 7.2 Đáp ứng servo xe không tải N

Các lượt chạy dùng lệnh serial trực tiếp và đo đáp ứng vòng kín hiện hữu:

| Chuyển tiếp | Số lượt hợp lệ | `t63` | `t90` | Ghi chú |
|---|---:|---:|---:|---|
| Tv tăng `0.08→0.14 m/s` | 4 | `0.182±0.011 s` | `0.222±0.011 s` | 1 lượt step-up loại vì warmup chưa đạt |
| Tv giảm `0.14→0.08 m/s` | 5 | `0.173±0.015 s` | `0.224±0.021 s` | Có undershoot |
| Tw+ moving `0→+0.40 rad/s` | 3 | `0.734±0.289 s` | `1.599±0.355 s` | Chiều dương chậm hơn |
| Tw- moving `0→-0.40 rad/s` | 3 | `0.346±0.037 s` | `0.455±0.023 s` | Bất đối xứng hướng |

Nguồn: `/home/thang/exp_logs/20261127_133540_N_running_steps_collection/`.

### 7.3 Đáp ứng servo E1.5

11/11 lượt hợp lệ gồm 5 Tv, 3 Tw+, 3 Tw-:

| Chuyển tiếp | `t63` | `t90` | Gain | Overshoot/undershoot |
|---|---:|---:|---:|---:|
| Tv tăng | `0.176±0.019 s` | `0.219±0.020 s` | `1.024±0.038` | `42.3±7.6%` |
| Tv giảm | `0.214±0.020 s` | `0.250±0.018 s` | `1.020±0.052` | `50.6±5.9%` |
| Tw+ tăng | `1.896±0.381 s` | `4.190±1.135 s` | `1.194±0.065` | `34.5±12.4%` |
| Tw- tăng | `0.833±0.348 s` | `1.527±0.593 s` | `0.931±0.157` | `59.0±16.2%` |

Nguồn: `/home/thang/exp_logs/20261127_143109_E1p5_running_steps_collection/`.

Kết luận: đây là đáp ứng vòng kín của servo bánh dưới firmware hiện tại. Không
được gọi các `t63` trên là một hằng số thời gian động lực học duy nhất của xe.

### 7.4 Kiểm tra camera, EKF và Circle ABSMC

Preflight đứng yên 10 giây:

- Camera và EKF có độ lệch yaw đầu-cuối dưới `0.0005 rad`.
- RPM hai bánh bằng 0.
- `/cmd_vel` có 0 publisher trong shadow.
- ABSMC candidate đạt khoảng 25 Hz.

Kết quả Circle tiêu biểu, vòng 2:

| Profile và tải | RMSE vị trí | RMSE góc | Biên đỉnh-đỉnh `w` | Kết luận |
|---|---:|---:|---:|---|
| Baseline commissioning, N | `1.22 cm` | `5.44°` | `0.369 rad/s` | Bám vị trí tốt nhưng yaw ripple lớn |
| V3, N | `1.65 cm` | `3.10°` | `0.259 rad/s` | Giảm ripple một phần |
| V4 servo-matched, N | `2.18 cm` | `1.68°` | `0.066 rad/s` | Giảm ripple mạnh trên N |
| V4 servo-matched, E1.5 | `4.68 cm` | `5.18°` | `0.280 rad/s` | Chạy rộng, understeer hướng kính khoảng `4.33 cm` |

V4 chưa được khóa làm profile cuối cho paper. Kết quả E1.5 cho thấy cần benchmark
BSMC-Fixed cùng điều kiện để phân biệt ảnh hưởng caster/tải cơ khí với ảnh hưởng
của profile ABSMC.

## 8. Tệp nguồn tương ứng

| Thành phần | Tệp |
|---|---|
| ESP32 Base | `esp32_base/esp32_base.ino` |
| ESP32 Rover | `esp32_rover/esp32_rover.ino` |
| STM32 | `BSMC-Q2-Research-main/info/main.c` |
| Serial bridge | `Code_moi_nhat/src/amr_control/amr_control/robot_serial_bridge.py` |
| Odometry/IMU bridge | `Code_moi_nhat/src/amr_control/amr_control/state_bridge.py` |
| Camera | `Code_moi_nhat/src/amr_control/amr_control/camera.py` |
| EKF | `Code_moi_nhat/src/amr_control/amr_control/custom_ekf_node.py` |
| Luật ABSMC | `Code_moi_nhat/src/amr_control/amr_control/absmc_controller.py` |
| Wrapper Circle | `Code_moi_nhat/src/amr_control/amr_control/absmc_circle.py` |
| Adapter và sinh quỹ đạo | `Code_moi_nhat/src/amr_control/amr_control/ros2_legacy_adapter.py` |
| Logger | `Code_moi_nhat/src/amr_control/amr_control/paper_data_logger.py` |
| Supervisor Circle | `bench/run_circle_n_pilot.py` |

## 9. Những điều tài liệu này không khẳng định

- Không khẳng định V4 là profile cuối.
- Không khẳng định chứng minh Lyapunov trong mô phỏng là chứng nhận an toàn phần
  cứng.
- Không đồng nhất telemetry ESP-NOW với độ trễ một chiều; timestamp hiện chủ yếu
  là thời gian nhận phía host.
- Không dùng một cặp `Tv,Tw` duy nhất để đại diện mọi tải và mọi chiều quay.
- Không cho phép firmware, gain, giới hạn hoặc phần cứng tự thay đổi nếu chưa có
  phê duyệt và kiểm chứng theo `AGENTS.md`.

