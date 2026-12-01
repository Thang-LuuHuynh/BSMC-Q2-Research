# Luật điều khiển ABSMC-Repaired trên AGV Q2

ABSMC chạy ở vòng ngoài ROS2, nhận pose ước lượng từ EKF trên `/odometry/filtered` và điểm tham chiếu trên quỹ đạo. Mỗi chu kỳ 0,04 s (25 Hz), nó tính vận tốc tiến và vận tốc góc đặt cho xe. STM32 chạy vòng PID tốc độ từng bánh để thực hiện lệnh. Đối với hình tròn chuẩn, bán kính đặt là 1 m, vận tốc tiến đặt là 0,108 m/s và vận tốc góc đặt ở pha đều là +0,108 rad/s.

## 1. Sai số trong hệ tọa độ thân xe

Gọi pose xe là $(x,y,\theta)$ và trạng thái tham chiếu là $(x_d,y_d,\theta_d,v_d,\omega_d)$. Sai số dọc, ngang và góc hướng lần lượt là

$$
\begin{aligned}
e_x &= (x_d-x)\cos\theta+(y_d-y)\sin\theta,\\
e_y &= -(x_d-x)\sin\theta+(y_d-y)\cos\theta,\\
e_\theta &= \operatorname{wrap}(\theta_d-\theta).
\end{aligned}
$$

Góc được quy về khoảng quanh 0 trong một vòng. Biến trượt và hai hàm bão hòa lớp biên là

$$
\eta_\theta=\sin e_\theta+\mu k_2 e_y\cos e_\theta,\qquad
s_1=\operatorname{sat}(e_x/\phi_1),\qquad
s_2=\operatorname{sat}(\eta_\theta/\phi_2),
$$

với $\operatorname{sat}(z)=\operatorname{clip}(z,-1,1)$. $\phi_1,\phi_2$ là độ rộng lớp biên. Trong lớp biên, dùng $\phi$ nhỏ hơn làm phần bù nhạy hơn với sai số nếu giữ nguyên gain.

## 2. Luật điều khiển trước giới hạn

$$
\begin{aligned}
v_c &= v_d\cos e_\theta+k_1e_x+\hat K_1s_1,\\
\omega_c &= \omega_d+v_d(k_2e_y+k_3\sin e_\theta)+\hat K_2s_2.
\end{aligned}
$$

Ở kênh tiến, $k_1e_x$ sửa sai số dọc. Ở kênh quay, $k_2e_y$ và $k_3\sin e_\theta$ sửa sai số ngang và hướng. Hai số hạng $\hat K_1s_1$ và $\hat K_2s_2$ là phần bù trượt thích nghi. Chúng dùng gain tại **đầu chu kỳ hiện tại**.

## 3. Cập nhật gain thích nghi

$$
\begin{aligned}
\tau_1 &= \gamma_1(e_xs_1-\rho_1\hat K_1),\\
\tau_2 &= \gamma_2(\eta_\theta s_2-\rho_2\hat K_2).
\end{aligned}
$$

Nếu gain đang ở 0 hoặc ở trần $\bar K_i$ mà hướng cập nhật đi ra ngoài khoảng, code đặt $\tau_i=0$. Sau đó cập nhật Euler có chiếu:

$$
\hat K_i[k+1]=\operatorname{clip}(\hat K_i[k]+0{,}04\,\tau_i[k],0,\bar K_i).
$$

$\gamma_i$ điều chỉnh tốc độ cập nhật, $\rho_i$ là hệ số rò và $\bar K_i$ là trần gain. $\hat K_1,\hat K_2$ thay đổi trong lượt. Bộ tham số thiết kế, gồm $k_i,\mu,\phi_i,\gamma_i,\rho_i,\bar K_i$ và gain khởi tạo, được chọn theo profile trước lượt.

## 4. Từ lệnh ABSMC đến bánh xe

- Node hình tròn cắt lệnh theo $0\le v\le0{,}18$ m/s và $|\omega|\le0{,}80$ rad/s. Lớp ROS2 còn giới hạn lệnh quay theo vận tốc tiến để tránh lệnh bánh âm khi bật bảo vệ đảo chiều.
- Bridge chuyển quy ước dấu góc của ROS2 sang quy ước STM32 theo cấu hình, rồi gửi lệnh qua USB → ESP32 Base → ESP-NOW → Rover → STM32.
- STM32 quy đổi lệnh sang tốc độ đặt hai bánh và PID bám tốc độ đặt. Vận tốc xe thực có thể khác lệnh do động học servo, trễ và tải. Phân tích Lyapunov vòng ngoài và phép kiểm tra cận lệnh có phạm vi theo các giả thiết của chúng. Sai số bám trên xe lấy từ dữ liệu thực nghiệm.

## 5. Profile đã thử

| Tham số | V4 servo-matched | c205 (pilot) |
| --- | ---: | ---: |
| $k_1,k_2,k_3$ | 0,35 / 6 / 2 | 0,32661 / 12,77927 / 2,69006 |
| $\mu$ | 0,05 | 0,05883 |
| $\phi_1,\phi_2$ | 0,025 / 0,12 | 0,02624 / 0,06989 |
| $\gamma_1,\gamma_2$ | 1,5 / 1,0 | 1,33302 / 0,52163 |
| $\rho_1,\rho_2$ | 0,05 / 0,05 | 0,07544 / 0,05820 |
| $\bar K_1,\bar K_2$ | 0,025 / 0,08 | 0,020 / 0,13004 |
| $\hat K_1(0),\hat K_2(0)$ | 0,01164 / 0,01841 | 0,012 / 0,05 |

Hai profile dùng cùng luật; các giá trị c205 trong bảng đã làm tròn. Lượt c205 E1.5 cho RMSE vị trí camera 5,22 cm trên đoạn 360–685°, chưa đạt mục tiêu dưới 3 cm. Xem [manifest c205](../exp_logs/20261201_160634_circle_E1p5_absmc_c205_pilot/manifest.json) để lấy gain đầy đủ.

Nguồn code: [luật và cập nhật gain](Code_moi_nhat/src/amr_control/amr_control/absmc_controller.py#L385), [node hình tròn](Code_moi_nhat/src/amr_control/amr_control/absmc_circle.py), [giới hạn bánh](Code_moi_nhat/src/amr_control/amr_control/ros2_legacy_adapter.py#L442), [serial bridge](Code_moi_nhat/src/amr_control/amr_control/robot_serial_bridge.py).
