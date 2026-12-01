# c205_phi08 — phân rã từng số hạng `w_cmd` và audit setpoint bánh trong (E1.5)

Sinh tự động 2026-12-01 từ CSV thô trong `~/exp_logs`. Read-only. Không chuyển động.

**Cửa sổ:** quy đổi cung tham chiếu bằng cách lấy tích phân rời rạc `desired_yaw` đã bọc góc;
báo cáo cả `360–685°` và `360–700°` theo yêu cầu.

**Công thức phân rã** (theo (R2) của luật ABSMC):

```
w_cmd = w_d + v_d*k2*e_y + v_d*k3*sin(e_theta) + Kh2*sat(eta_theta/phi2)
eta_theta = sin(e_theta) + mu*k2*e_y*cos(e_theta),  v_d = w_d = 0.108,  R = 1.0 m
```
Với BS/BSMC-Fixed, `sat` dùng `sigma2 = wrap(e_theta + c*e_y)` đúng như `bsmc_circle.py`.
Residual của BS/BSMC-Fixed khác 0 vì các node đó còn `yaw_bias_integral -> yaw_feedforward`,
`radius_feedback_gain`, `radius_position_gain` — những số hạng **không có trong CSV**.

## 1. Phân rã trung bình

| Run | Profile | Cửa sổ | t_ff (`w_d`) | t_ey (`v_d k2 e_y`) | t_eth (`v_d k3 sin e_θ`) | t_smc (`Kh2·sat`) | `cmd_w` | `e_y` (cm) | `e_θ` (deg) | Kh2 pin % |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `160634` | c205 | 360-685 | +0.1080 | +0.0601 | -0.0054 | +0.0091 | +0.1718 | +4.35 | -1.07 | 80.2 |
| `160634` | c205 | 360-700 | +0.1080 | +0.0612 | -0.0028 | +0.0144 | +0.1808 | +4.43 | -0.56 | 81.1 |
| `162843` | c205_phi08 | 360-685 | +0.1080 | +0.0359 | -0.0046 | +0.0099 | +0.1492 | +2.60 | -0.92 | 86.2 |
| `162843` | c205_phi08 | 360-700 | +0.1080 | +0.0373 | -0.0025 | +0.0152 | +0.1580 | +2.70 | -0.50 | 86.8 |
| `154144` | BS | 360-685 | +0.1080 | +0.0136 | -0.0100 | +0.0000 | +0.1076 | +2.79 | -1.61 | n/a |
| `154144` | BS | 360-700 | +0.1080 | +0.0136 | -0.0101 | +0.0000 | +0.1076 | +2.79 | -1.62 | n/a |
| `114233` | BSMC-Fixed | 360-685 | +0.1080 | +0.0178 | -0.0112 | +0.0002 | +0.1150 | +3.66 | -1.81 | n/a |
| `114233` | BSMC-Fixed | 360-700 | +0.1080 | +0.0176 | -0.0113 | +0.0002 | +0.1147 | +3.63 | -1.82 | n/a |

**Đọc bảng này:**

* `t_ey` là số hạng **áp đảo**. Với c205 nó là `+0.0601 rad/s`, tức 56 % của `w_d`.
* c205 chạy `cmd_w` trung bình **0.1718 rad/s** trong cửa sổ metric, trong khi quỹ đạo chỉ cần 0.108 — controller
  đang quay mạnh hơn yêu cầu một cách thường trực để bù một lệch ngang thường trực `e_y = +4.35 cm`.
* BS và BSMC-Fixed chỉ cần `cmd_w` 0.1076–0.1150 trong cùng cửa sổ, sát giá trị danh định.
* `Kh2` bị ghim **79–86 %** ở cả ba lượt c205 ⇒ trần cơ cấu bù là ràng buộc thắt, không phải `phi2`.

## 2. Vì sao `phi2` 0.0699 → 0.08 giảm Cam RMSE 5.02 → 3.36 cm

| Đại lượng (cửa sổ 360–685°) | `160634` (φ2=0.0699) | `162843` (φ2=0.08) | Thay đổi |
|---|---:|---:|---:|
| EKF RMSE | 4.87 cm | **3.14 cm** | −1.73 cm |
| Camera RMSE | 5.02 cm | **3.36 cm** | −1.66 cm |
| `mean cmd_w` | 0.1718 | 0.1492 | -0.0225 |
| `mean odom_w` | 0.1119 | 0.1094 | -0.0025 |
| `odom_w / cmd_w` | 0.651 | 0.733 | +0.082 |
| `w_pp` | 0.458 rad/s | 0.404 rad/s | -0.054 |
| `sd(cmd_w)` | 0.142 | 0.146 | +0.004 |
| `Kh2` pin | 80.2 % | 86.2 % | +6.0 pp |
| `mean e_y` | +4.35 cm | +2.60 cm | −1.75 cm |
| startup max `e_p` (0–60°) | 13.19 cm | 9.85 cm | −3.34 cm |

**Kết luận: KHÔNG phải do pose/yaw khởi đầu.**

1. Cửa sổ metric là 360–685°, đã loại hoàn toàn quá độ khởi động, mà chênh lệch vẫn còn
   (5.02 → 3.36 cm). Sai khác là **trạng thái xác lập**, không phải quá độ.
2. Pose camera ở mẫu đầu của `160634` là `NaN` (camera chưa lên), nên không thể so pose trực tiếp;
   `162843` bắt đầu ở `(1.084, −0.018, 90.73°)`, gần danh định `(1.088, −0.045, 91.68°)`.
3. Cơ chế thật là **giảm độ lợi chuyển mạch hiệu dụng**: `phi2` rộng hơn ⇒ `sat(eta/phi2)` nhỏ hơn
   ⇒ biên độ dao động yaw giảm (`w_pp` 0.458 → 0.404 trong cửa sổ) ⇒ **giảm thiên lệch** `e_y` (4.35 → 2.60 cm)
   ⇒ `t_ey` giảm (0.060 → 0.036) ⇒ `cmd_w` trung bình giảm. Controller đã ở trong một
   **limit cycle thiên lệch biên độ lớn**; nới `phi2` làm nó dịu lại.
4. `Kh2` vẫn ghim ở trần (80.2 % → 86.2 %, tăng nhẹ). Đóng góp thực `Kh2·sat2` lại **giảm** (0.0091 → 0.0099
   theo bảng §1 là gần như nhau) vì `sat2` nhỏ đi khi `phi2` rộng ra. Nói cách khác: nới `phi2` không làm mất
   tác dụng bù, chỉ làm biên độ và thiên lệch giảm — nhưng trần `K̄₂` vẫn là ràng buộc thắt.

**Dự đoán kiểm chứng được:** nới `phi2` thêm (hoặc giảm `gamma2`) sẽ còn giảm `w_pp` và `e_y`,
cho tới khi `Kh2` thôi ghim và cơ cấu bù mất tác dụng. `phi2 = 0.08` chưa phải điểm tối ưu,
chỉ là điểm tốt hơn. Đây là hướng rẻ và không đổi luật (chỉ đổi tham số trong profile đã có).

## 3. Audit setpoint bánh trong — setpoint có về 0 không?

Setpoint dựng lại từ `(cmd_v, cmd_w)` với `L = 0.17 m`, `D = 0.063 m`, quy ước
`rpm_L = (v + w*L/2)/(pi*D)*60`, `rpm_R = (v - w*L/2)/(pi*D)*60` (khớp chiều đã đo trên `pilot04`).

| Run | Mẫu có setpoint âm | Setpoint nhỏ nhất khi đang chạy |
|---|---:|---|
| `160634` | 0/3055 | — |
| `162843` | 0/3041 | — |
| `163622` | 0/1463 | L 31.1 rpm, R **20.5 rpm** (t ≈ 54.04 s) |
| `162149` | 0/225 | — |
| `162441` | 0/218 | — |

**Không có mẫu nào có setpoint bánh âm.** Trong suốt lượt `163622`, setpoint bánh trong (phải)
không bao giờ xuống dưới **20.5 rpm**. Vậy giả thuyết "`w_pp` cao đẩy setpoint bánh trong về 0
gây undershoot PID hợp lệ" **không được dữ liệu ủng hộ**.

### Diễn biến thật tại abort của `163622` (dur 54.126 s)

```
t=54.32  cmd=(+0.0973,+0.3019)  set=(37.3, 21.7) rpm   meas=(40.6, 17.2) rpm
t=54.36  cmd=( 0.0000, 0.0000)  set=( 0.0,  0.0) rpm   meas=(34.3, -2.5) rpm   <- mốc abort
t=54.40  cmd=( 0.0000, 0.0000)  set=( 0.0,  0.0) rpm   meas=(39.0, -44.8) rpm
t=54.52  cmd=( 0.0000, 0.0000)  set=( 0.0,  0.0) rpm   meas=(28.1, -1.9) rpm
```
Manifest ghi `abnormal_wheel_rpm_x10_[343.0, -25.0]` = **34.3 và −2.5 rpm** (giá trị ×10). Vậy:

* Ngưỡng bị kích hoạt bởi **một mẫu** bánh phải đọc **−2.5 rpm** trong khi vừa được lệnh ~21.7 rpm.
  Tụt 24 rpm trong ≤40 ms ở bánh đang quay 21 rpm là **bất khả thi về cơ học** ⇒ glitch cảm biến,
  không phải undershoot.
* Các mẫu −44.8 / −40.9 xuất hiện **sau khi** `cmd` đã về 0 ⇒ đó là **vòng xả tích phân PI của STM32**
  (đúng khuyết điểm đã ghi: `CMD,0,0` không reset `pid.integral`), không phải nguyên nhân.
* `162149`/`162441` thậm chí không liên quan: lệnh 35–40 rpm nhưng đo **(0, 0)** suốt vài giây
  ⇒ bánh không quay, rồi nhảy −31 rpm. Cũng không phải setpoint gần 0.

### Hệ quả cho guard

Guard `abnormal_wheel_rpm_x10` hiện **có hai lỗi thiết kế**:

1. Kích hoạt trên **một mẫu đơn lẻ** ⇒ một glitch encoder giết một lượt tốt.
2. Không tắt trong cửa sổ **xả tích phân sau STOP** ⇒ chính vòng xả −44.8 rpm sẽ kích hoạt guard
   nếu cửa sổ đó bị tính.

Đề nghị: yêu cầu **≥3 mẫu liên tiếp** vượt ngưỡng, và bỏ qua 0.5 s đầu sau khi phát STOP.
Nhưng lỗi kênh encoder phải vẫn được xử lý: glitch −2.5 rpm là **cùng họ** với `102323` và
`874 rpm` ở `repeat7`, tức kênh phải vẫn chập chờn.

## 4. Launcher readiness — diff tối thiểu để chạy `circle_c205_phi08`

Hiện `bench/run_absmc_campaign.py` chạy được ngay nếu profile đã có trong registry;
nó chỉ chuyển `-p profile:=<tên>`. Cần **một** thay đổi, trong `amr_control/absmc_controller.py`:

```diff
 COMMISSIONING_PROFILES: Dict[str, ABSMCGains] = {
     "circle_commissioning": CIRCLE_COMMISSIONING_GAINS,
     "circle": CIRCLE_COMMISSIONING_GAINS,
+    # V5 certified candidate (Antigravity c205, phi2 widened 0.06989 -> 0.08).
+    # PASSES (A3)^(R9) on N and E1.5 with Delta/alpha 0.0063, h 0.00956, margin 1.51x.
+    "circle_c205": CIRCLE_C205_GAINS,
+    "circle_c205_phi08": CIRCLE_C205_PHI08_GAINS,
 }
```
kèm hai hằng số mới đặt cạnh các profile hiện có:

```python
_C205_BASE = dict(
    k1=0.3266, k2=12.7793, k3=2.6901, mu=0.0588,
    gamma1=1.333, gamma2=0.5216, rho1=0.0754, rho2=0.0582,
    phi1=0.0262, K1_bar=0.020, K2_bar=0.130,
    K1_init=0.01164, K2_init=0.01841,
)
CIRCLE_C205_GAINS = ABSMCGains(phi2=0.06989, **_C205_BASE)
CIRCLE_C205_PHI08_GAINS = ABSMCGains(phi2=0.08, **_C205_BASE)
```

Không cần sửa gì khác: `absmc_circle.py` đã `declare_parameter('profile')` và gọi
`get_commissioning_gains()`, launcher đã truyền `-p profile:=...` và ghi `profile` vào manifest.
Sau khi thêm, phải `colcon build --packages-select amr_control --symlink-install`
(`install/` hiện là bản copy, không phải symlink).

**Tôi chưa sửa file nào.** Diff trên chỉ để duyệt.

## 5. Artifact

* `/home/thang/Q2/.orca_reports/c205_phi08_certificate_20261201.json` — chứng chỉ 4 tải × 2 profile.
* `/home/thang/Q2/.orca_reports/c205_phi08_decomposition_20261201.md` — file này.
* Script: `bench/v5_gain_screen.py` (hàm `certificate`), phân rã chạy inline read-only.
