# Kiểm Toán Lý Thuyết ABSMC (Draft SCIE Q2) và Dẫn Xuất Định Lý Ổn Định UUB Chặt Chẽ (`ABSMC_Q2_Lyapunov.md`)

- **Tài liệu kiểm toán:**
  - `D:/AA1-phanmeM/orca/test1/BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx` (Mục II, Mục III và Phần B1: Bước 1.1–1.3) — gọi tắt là **Draft Q2**.
  - Đối chiếu kiểm toán bản `v6`: [anti_v6_review.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/anti_v6_review.md) và chứng minh cục bộ bản gốc [bsmc_word_synthesis.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/bsmc_word_synthesis.md).
- **Phạm vi:** Chỉ thực hiện phân tích và chứng minh toán học thuần túy (theory only); không sửa bản thảo gốc, không chạy thí nghiệm mới, không chứng nhận phần cứng. Phân biệt rạch ròi giữa **luật BSMC gốc** (`v6`), **luật ABSMC trong Draft Q2** (có lỗ hổng), và **luật ABSMC đã sửa (`ABSMC-Repaired`)** có chứng minh ổn định UUB theo miền có điều kiện (regional conditional UUB).

---

## 1. Kiểm Toán Các Lỗ Hổng Toán Học Trong Draft Q2 (Mục II–III & Phần B1)

Bản Draft Q2 đề xuất luật điều khiển thích nghi PT (9)–(11) với hàm ứng viên Lyapunov PT (12):
$$V = \frac{1}{2}e_x^2 + \frac{1}{2}e_y^2 + \frac{1 - \cos e_\theta}{k_2} + \frac{1}{2\gamma_1}\tilde K_{s1}^2 + \frac{1}{2\gamma_2 k_2}\tilde K_{s2}^2, \qquad \tilde K_{s1} = D_v - \hat K_{s1},\;\tilde K_{s2} = D_\omega - \hat K_{s2}.$$
Kiểm tra chi tiết PT (8)–(16) và Phần B1 phát hiện **6 lỗ hổng toán học nghiêm trọng** làm vô hiệu hóa chứng minh của Theorem 1 trong Draft Q2:

### 1.1. Sai dấu của số hạng $\hat K_{s2}$ trong PT (14)–(15) (`Ks2 sign mismatch`) và bất khả thi của Bước 1.3 (Phần B1)
- **Vị trí:** Draft Q2, PT (10), (11b), (14), (15) (P048–P063) và Phần B1, Bước 1.3 (TBL079).
- **Phân tích:** PT (10) dùng biến phụ $\sigma_2 = \operatorname{wrap}(e_\theta + c e_y)$ với $c > 0$. Khi thay vào đạo hàm $\dot V$, PT (14) sinh ra cụm:
  $$T_{\theta} = -\frac{\hat K_{s2}}{k_2}\sin e_\theta \operatorname{sat}\!\left(\frac{\sigma_2}{\phi_2}\right) + \frac{\sin e_\theta}{k_2}\tilde\omega - \frac{1}{\gamma_2 k_2}\tilde K_{s2}\dot{\hat K}_{s2}.$$
  Đoạn P062 giả định rằng *"ngoài cả hai lớp biên ($|e_x| \ge \phi_1$ và $|\sigma_2| \ge \phi_2$ với $\operatorname{sign}(\sigma_2) = \operatorname{sign}(e_\theta)$ cho $c$ đủ nhỏ), ta có $\operatorname{sat}(\sigma_2/\phi_2) = \operatorname{sign}(\sin e_\theta)$"*.
- **Xây dựng tổng quát không bọc góc (no-wrap construction) bác bỏ giả định dấu với mọi $c > 0$:**
  Với **bất kỳ** $c > 0$ cố định nào và bất kỳ $\phi_2 \in (0, \pi)$ nào, chọn $e_\theta \in \left(0, \min\!\left(\frac{\pi}{2}, \frac{\pi - \phi_2}{2}\right)\right)$ và chọn $e_y < 0$ thỏa mãn:
  $$e_\theta + \phi_2 \le c|e_y| < \pi + e_\theta.$$
  (Lưu ý: cần giới hạn $c|e_y| < \pi + e_\theta$ vì với $|e_y|$ quá lớn, phép bọc $\operatorname{wrap}(e_\theta + c e_y)$ có thể nhảy qua $-\pi$ và đổi dấu ngược lại). Trên dải không bọc góc tường minh này, ta có $\sigma_2 = e_\theta + c e_y \in (-\pi, -\phi_2]$ — tức là **không chạm nhát cắt nhánh**, nằm **ngoài lớp biên** ($|\sigma_2| \ge \phi_2$), nhưng $\operatorname{sign}(\sigma_2) = -1 = -\operatorname{sign}(\sin e_\theta)$!
  Khi đó, $-\frac{\hat K_{s2}}{k_2}\sin e_\theta \operatorname{sat}(\sigma_2/\phi_2) = +\frac{\hat K_{s2}}{k_2}|\sin e_\theta| > 0$ (**ngược dấu**). Kết hợp với luật cập nhật (11b) $\dot{\hat K}_{s2} = \gamma_2(|\sin e_\theta|\operatorname{sat}(|\sigma_2|/\phi_2) - \rho_2 \hat K_{s2})$, số hạng $\hat K_{s2}|\sin e_\theta|$ không triệt tiêu mà **cộng dồn dương**:
  $$+\frac{\hat K_{s2}}{k_2}|\sin e_\theta| + \frac{\sin e_\theta}{k_2}\tilde\omega - \frac{D_\omega - \hat K_{s2}}{k_2}|\sin e_\theta| + \frac{\rho_2}{k_2}\tilde K_{s2}\hat K_{s2} \le +\frac{2\hat K_{s2}}{k_2}|\sin e_\theta| + \frac{\rho_2}{k_2}\tilde K_{s2}\hat K_{s2}.$$
  Do đó, **Bước 1.3 của Phần B1** (*"tìm điều kiện chặt của $c > 0$ để $\sin e_\theta \operatorname{sat}(\sigma_2/\phi_2) > 0$ ngoài lớp biên"*) là **bất khả thi về mặt toán học** trên mọi miền chứa dải không bọc góc nêu trên.

### 1.2. Thiếu hoàn toàn số hạng phạt âm theo sai số ngang $e_y$ (`missing lateral error bound`)
- **Vị trí:** Draft Q2, PT (15)–(16) (P063–P066).
- **Phân tích:** Hàm $V$ ở (12) chứa $+\frac{1}{2}e_y^2$, nhưng vế phải của PT (15) chỉ có $-k_1 e_x^2 - \frac{v_d k_3}{k_2}\sin^2 e_\theta$ và các số hạng leakage $-\frac{\rho_i}{2}\tilde K_{si}^2$; **hoàn toàn không có số hạng âm theo $e_y^2$**.
- Vì vậy PT (16) viết $\dot V \le -\alpha V_{\text{sub}} + \Delta_{\text{bound}}$ với $V_{\text{sub}} = V - \frac{1}{2}e_y^2 \neq V$. Từ $\dot V \le -\alpha V_{\text{sub}} + \Delta_{\text{bound}}$ **không thể áp dụng định lý Lyapunov UUB**, vì khi $e_x = 0, e_\theta = 0, \tilde K_{s1} = \tilde K_{s2} = 0$ và $|e_y| \to \infty$, ta có $V \to \infty$ nhưng $V_{\text{sub}} = 0$ và vế phải vẫn bằng $+\Delta_{\text{bound}} > 0$.

### 1.3. Giả thiết nhiễu (Assumption 1) và Bổ đề 1 trong Phần B1 (`disturbance assumptions`)
- **Vị trí:** Draft Q2, Mục II-C PT (5)–(6), Mục III-A Assumption 1 (P044), và Phần B1 Bước 1.1.
- **Phân tích:**
  - Phép triệt tiêu $+\omega e_x e_y - \omega e_x e_y = 0$ trong PT (13) là **đúng** cho mọi vận tốc thực $\omega = \omega_c - \tilde\omega$.
  - Theo PT (5)–(6), dù $M^{-1}$ phi tuyến theo $(\Delta m, d)$, trên một **tập tải compact** ($\Delta m \in [0, \Delta m_{\max}]$, $d \in [0, d_{\max}]$), tính phi tuyến của $M^{-1}$ **không ngăn cản** việc xây dựng một cận trên dạng affine (*affine majorant*) theo $(\Delta m, a)$ **nếu** các đại lượng $(v, \omega, \dot\nu)$ đã bị chặn đều trước đó.
  - Tuy nhiên, lỗ hổng thực sự của Draft Q2 (Assumption 1 và Bước 1.1) là $(v, \omega, \dot\nu)$ phụ thuộc trực tiếp vào trạng thái $(e, \hat K_s)$ và đạo hàm lệnh $\dot\nu_c$, nên **chưa bị chặn a priori** trước khi chứng minh được tính bất biến dương của một miền compact. Do đó, Assumption 1 trong khung lý thuyết động học phải được phát biểu rõ là một **giả thiết ngoại sinh (external hypothesis)** trên miền làm việc compact $\Omega_W$, không phải một bổ đề toàn cục tự chứng minh từ PT (5)–(6).

### 1.4. Cơ chế rò rỉ (`leakage` / $\sigma$-modification), lớp biên `$O(\phi_1, \phi_2)$` và thiếu phép chiếu (`projection`)
- **Vị trí:** Draft Q2, PT (11a)–(11b), PT (15)–(16) (P050–P066).
- **Phân tích:**
  1. Luật (11a)–(11b) không có phép chiếu lên $[0, \bar K_{si}]$, nên trong quá độ $\hat K_{si}(t)$ có thể tăng lớn làm bão hòa cơ cấu chấp hành và phá vỡ chặn $|\omega(t)| \le \bar\omega$.
  2. Biểu thức `+ O(\phi_1, \phi_2)` trong $\Delta_{\text{bound}}$ (P066) không phải cận tường minh. Với hàm bão hòa khớp dấu, sai số lớp biên được chặn chính xác bởi $\max_{u\ge 0} u(1 - \operatorname{sat}(u/\phi_i)) = \frac{\phi_i}{4}$, cho hằng số tường minh $\frac{D_v\phi_1}{4} + \frac{D_\omega\phi_2}{4k_2}$.
  3. Tuyên bố *"converges to an arbitrarily small residual set"* (Theorem 1) là **quá mức** khi $D_v, D_\omega$ chưa biết và $\rho_1, \rho_2, \phi_1, \phi_2 > 0$ cố định.

### 1.5. Phép bọc góc (`wrap`) và tính bất biến của miền góc $|e_\theta(t)| < \pi/2$ (`invariance`)
- **Vị trí:** Draft Q2, PT (7), (10), Theorem 1 (TBL054).
- **Phân tích:** Theorem 1 yêu cầu $|e_\theta(0)| < \pi/2$ nhưng không chứng minh $|e_\theta(t)| < \pi/2$ (hay $|e_\theta(t)| < \pi$) với mọi $t \ge 0$. Nếu không có lập luận thời điểm thoát đầu tiên (*first-exit argument*) bảo vệ cả biên Lyapunov lẫn biên góc $|e_\theta| = \bar\theta$, quỹ đạo có thể chạm nhát cắt nhánh $\pm\pi$ của `wrap`.

### 1.6. Thiếu giả thiết $v_d(t) \ge v_{\min} > 0$ (loại trừ ramp khởi động và dừng)
- Theorem 1 không đặt điều kiện $v_d(t) \ge v_{\min} > 0$ và $\omega_d(t)$ bị chặn. Các chế độ **tăng tốc khởi động từ 0 (ramp)** hoặc **dừng ($v_d = 0$)** làm triệt tiêu số hạng $-\frac{v_d k_3}{k_2}\sin^2 e_\theta$ và làm $e_y$ mất khả năng điều khiển, do đó bị loại trừ khỏi phạm vi Định lý.

---

## 2. Phản Ví Dụ Số Học Tường Minh Bác Bỏ PT (14)–(16) của Draft Q2

### Phản ví dụ 1 (Thỏa mãn CẢ HAI điều kiện ngoài lớp biên của PT (15))
Vì đoạn P062 yêu cầu **cả hai lớp biên đều ở bên ngoài** ($|e_x| \ge \phi_1$ **và** $|\sigma_2| \ge \phi_2$), ta chọn trạng thái nằm ngoài cả hai lớp biên trên đúng bộ gain đường tròn của bài báo (`v6` Bảng III: $k_1 = 0.3500,\; k_2 = 12.8544,\; k_3 = 4.6899,\; v_d = \omega_d = 0.108,\; \phi_1 = 0.12893,\; \phi_2 = 0.21354$, $c = 2.0$):
- **Kênh dọc (ngoài lớp biên 1 và triệt tiêu chính xác phần bù/nhiễu):** Chọn $e_x = \phi_1 = 0.12893\text{ m}$ ($\operatorname{sat}(e_x/\phi_1) = +1$), $\tilde v = D_v = \hat K_{s1} = 0.01\text{ m/s}$ (suy ra $\tilde K_{s1} = 0$, số hạng leakage dọc bằng $0$, và $-\hat K_{s1}e_x\operatorname{sat}(e_x/\phi_1) + e_x\tilde v = -0.01\phi_1 + 0.01\phi_1 = 0$).
- **Kênh góc (ngoài lớp biên 2, không bọc góc, ngược dấu):** Chọn $e_\theta = +0.02\text{ rad}$, $e_y = -0.15\text{ m}$, $\tilde\omega = 0$, $\hat K_{s2} = D_\omega = 0.02\text{ rad/s}$ ($\tilde K_{s2} = 0$, số hạng leakage góc bằng $0$). Khi đó $\sigma_2 = e_\theta + c e_y = 0.02 + 2.0(-0.15) = -0.28\text{ rad} \in (-\pi, -\phi_2]$ ($|\sigma_2| = 0.28 \ge \phi_2 = 0.21354$, $\operatorname{sat}(\sigma_2/\phi_2) = -1$).
- **So sánh hai đạo hàm âm giữa PT (14) và PT (15):**
  - Đạo hàm chính xác từ PT (14):
    $$\dot V_{\text{thực}} = -k_1\phi_1^2 - \frac{v_d k_3}{k_2}\sin^2(0.02) + \frac{\hat K_{s2}}{k_2}\sin(0.02) = -5.818031\times 10^{-3} - 1.575933\times 10^{-5} + 3.111568\times 10^{-5} = -5.802674\times 10^{-3}.$$
  - Chặn trên ở vế phải PT (15):
    $$\text{VP(15)} = -k_1\phi_1^2 - \frac{v_d k_3}{k_2}\sin^2(0.02) = -5.833790\times 10^{-3}.$$
  - Sai lệch vi phạm trực tiếp bất đẳng thức PT (15):
    $$\dot V_{\text{thực}} - \text{VP(15)} = +\frac{\hat K_{s2}}{k_2}\sin(0.02) = +3.111568\times 10^{-5} > 0 \implies \dot V_{\text{thực}} \not\le \text{VP(15)}.$$
  Như vậy, ngay cả khi cả hai điều kiện ngoài lớp biên đều thỏa mãn và cả hai giá trị đạo hàm đều âm, **bất đẳng thức PT (15) vẫn bị vi phạm trực tiếp** bởi đúng số hạng góc dương $+\frac{\hat K_{s2}}{k_2}\sin e_\theta$.

### Phản ví dụ 2 (Bác bỏ bước suy diễn UUB ở PT (16) do thiếu tiêu tán $e_y$)
Tại $e_x = 0,\; e_\theta = 0,\; \tilde K_{s1} = \tilde K_{s2} = 0$ và $e_y = 100\text{ m}$: $V = \frac{1}{2}e_y^2 = 5000$, nhưng $V_{\text{sub}} = 0$, nên vế phải PT (16) bằng $+\Delta_{\text{bound}} > 0$ và không hề chặn được $|e_y|$.

---

## 3. Phân Biệt Rạch Ròi Giữa Các Luật Điều Khiển

| Phiên bản luật | Biến bù kênh góc | Hệ số bù | Hàm Lyapunov & Phạm vi chứng minh |
|---|---|---|---|
| **BSMC gốc (`v6`)** | $\bar\sigma_2 = \operatorname{wrap}(e_\theta + c e_y)$, $c > 0$ cố định | $K_{s1}, K_{s2} \ge 0$ cố định | Không có $V_0$ toàn cục; chỉ chứng minh **ổn định mũ cục bộ** quanh $e=0$ bằng $V_L = e^\top P e$ (`v6` Mục III-C, $v_d, \omega_d$ hằng số, không nhiễu). |
| **ABSMC Draft Q2** | $\sigma_2 = \operatorname{wrap}(e_\theta + c e_y)$, $c > 0$ cố định | $\hat K_{s1}(t), \hat K_{s2}(t)$ theo (11a)–(11b) (không projection) | **Chứng minh bị lỗi** (vi phạm PT (15) ngoài lớp biên, thiếu tiêu tán $e_y^2$, thiếu bất biến $|e_\theta| < \pi/2$). |
| **ABSMC-Repaired (Đề xuất mới)** | $\eta_\theta := \sin e_\theta + \mu k_2 e_y \cos e_\theta$ (thay đổi luật, chọn $\mu > 0$ tường minh) | $\hat K_{s1}(t), \hat K_{s2}(t)$ dùng $\eta_\theta$ + $\sigma$-modification + **projection** trên $[0, \bar K_{si}]$ | **Chứng minh ổn định UUB theo miền có điều kiện (regional conditional UUB)** chặt chẽ trên miền bất biến compact $\Omega_W$ bằng hàm Lyapunov chặt $W$. |

> **Ghi chú minh bạch:** **ABSMC-Repaired** là một **luật điều khiển thay đổi** so với cả BSMC gốc (`v6`) lẫn Draft Q2 ở hai điểm cốt lõi: (i) thay $\operatorname{wrap}(e_\theta + c e_y)$ bằng biến ghép khớp gradient Lyapunov $\eta_\theta = \sin e_\theta + \mu k_2 e_y \cos e_\theta$ (với $\mu > 0$ thỏa mãn điều kiện chặn tường minh); và (ii) thay luật cập nhật (11a)–(11b) bằng luật chiếu lồi $\operatorname{Proj}_{[0, \bar K_{si}]}$ dùng đúng $e_x\operatorname{sat}(e_x/\phi_1)$ và $\eta_\theta\operatorname{sat}(\eta_\theta/\phi_2)$.

---

## 4. Dẫn Xuất Luật ABSMC-Repaired và Chứng Minh Định Lý Regional Conditional UUB

### 4.1. Luật điều khiển vận tốc thích nghi đã sửa (`ABSMC-Repaired`)
Với các hệ số danh định $k_1, k_2, k_3 > 0$, độ dày lớp biên $\phi_1, \phi_2 > 0$, hằng số ghép Lyapunov $\mu > 0$ (chọn theo Định lý 1 bên dưới), định nghĩa biến ghép ngang–hướng khớp gradient:
$$\eta_\theta(e_y, e_\theta) := \sin e_\theta + \mu k_2 e_y \cos e_\theta. \tag{R0}$$
Luật điều khiển vận tốc:
$$v_c = v_d \cos e_\theta + k_1 e_x + \hat K_{s1}(t)\operatorname{sat}\!\left(\frac{e_x}{\phi_1}\right), \tag{R1}$$
$$\omega_c = \omega_d + v_d(k_2 e_y + k_3 \sin e_\theta) + \hat K_{s2}(t)\operatorname{sat}\!\left(\frac{\eta_\theta}{\phi_2}\right). \tag{R2}$$
Luật cập nhật thích nghi có rò rỉ ($\sigma$-modification) và phép chiếu trên đoạn lồi $[0, \bar K_{si}]$ (với $\gamma_i > 0, \rho_i > 0, \hat K_{si}(0) \in [0, \bar K_{si}]$):
$$\dot{\hat K}_{s1} = \operatorname{Proj}_{[0, \bar K_{s1}]}\!\left\{\gamma_1\!\left(e_x \operatorname{sat}\!\left(\frac{e_x}{\phi_1}\right) - \rho_1 \hat K_{s1}\right);\,\hat K_{s1}\right\}, \tag{R3a}$$
$$\dot{\hat K}_{s2} = \operatorname{Proj}_{[0, \bar K_{s2}]}\!\left\{\gamma_2\!\left(\eta_\theta \operatorname{sat}\!\left(\frac{\eta_\theta}{\phi_2}\right) - \rho_2 \hat K_{s2}\right);\,\hat K_{s2}\right\}, \tag{R3b}$$
trong đó $\operatorname{Proj}_{[0, \bar K]}(\tau; \hat K) = 0$ nếu $(\hat K = 0, \tau < 0)$ hoặc $(\hat K = \bar K, \tau > 0)$, và bằng $\tau$ trong các trường hợp còn lại. Nghiệm của hệ có phép chiếu (R3a)–(R3b) được hiểu theo nghĩa nghiệm liên tục tuyệt đối (Carathéodory/projected differential equation) thỏa mãn các bất đẳng thức vi phân **hầu khắp nơi (a.e.)** theo thời gian $t$.

### 4.2. Các giả thiết (Assumptions)
- **(A1) Quỹ đạo tham chiếu bị chặn và tiến thực sự (loại trừ ramp và dừng):** $0 < v_{\min} \le v_d(t) \le v_{\max}$ và $|\omega_d(t)| \le \omega_{\max,d}$ với mọi $t \ge 0$. (Giai đoạn khởi động tăng tốc ramp từ $v_d(0) = 0$ và trạng thái dừng $v_d = 0$ bị loại trừ khỏi Định lý 1).
- **(A2) / (A2+) Giả thiết ngoại sinh về nhiễu vận tốc bị chặn trên $\Omega_W$ và vành biên $\Omega_W^{\varepsilon_0}$ (External hypothesis):** Tồn tại các hằng số $0 \le D_v \le \bar K_{s1}$ và $0 \le D_\omega \le \bar K_{s2}$ sao cho chừng nào trạng thái còn nằm trong $\Omega_W$ với $\hat K_{si} \in [0, \bar K_{si}]$, ta có $|\tilde v(t)| \le D_v$ và $|\tilde\omega(t)| \le D_\omega$ hầu khắp nơi. Để xử lý chặt nhánh biên $W(0) = h$ trong lập luận thời điểm thoát đầu tiên mà không cần giả thiết vòng tròn, ta nêu tường minh giả thiết đủ tăng cường **(A2+)**: tồn tại $\varepsilon_0 > 0$ sao cho chặn $(D_v, D_\omega)$ giữ hầu khắp nơi trên **lân cận compact tương đối** $\Omega_W^{\varepsilon_0} := \{(e, \tilde K) : W(e, \tilde K) \le h + \varepsilon_0,\; |e_\theta| \le \bar\theta,\; \hat K_{si} \in [0, \bar K_{si}]\}$ (hoặc tương đương giới hạn khởi tạo trong miền trong chặt $W(0) < h$, khi đó chỉ cần (A2) trên $\Omega_W$). *(Lưu ý: đây là giả thiết đầu vào ngoại sinh chứ không được suy ra từ PT (5)–(6); việc chọn trần chiếu $\bar K_{si} \ge D_i$ đòi hỏi căn cứ thiết kế kỹ thuật trước khi áp dụng định lý).*
- **(A3) Không kích hoạt cắt ngưỡng lệnh đầu ra trên $\Omega_W$:** Trên toàn bộ $\Omega_W$, lệnh $(v_c, \omega_c)$ từ (R1)–(R2) nằm chặt bên trong giới hạn cơ cấu chấp hành ($v_{\min,\text{cmd}} < v_c < v_{\max,\text{cmd}}$ và $|\omega_c| < \omega_{\max,\text{cmd}}$).

### 4.3. Phát biểu Định lý 1 (Regional Conditional UUB & Forward Invariance trên $\Omega_W$)
**Định lý 1 (Regional Conditional UUB Stability of ABSMC-Repaired):**
Xét hệ động học sai số bị nhiễu (8a)–(8c) khép kín bởi (R1)–(R3b) dưới các giả thiết (A1)–(A3). Chọn góc giới hạn $\bar\theta \in (0, \pi/2)$ ($c_\theta := \cos\bar\theta > 0$), mức năng lượng **chặt**:
$$0 < h < \frac{\sin^2\bar\theta}{4k_2}, \tag{R4a}$$
và chặn trên tốc độ góc trên $\Omega_W$:
$$\bar\omega := \omega_{\max,d} + v_{\max}\!\left(2k_2\sqrt{h} + k_3\sin\bar\theta\right) + \bar K_{s2} + D_\omega. \tag{R4b}$$
Chọn hằng số ghép Lyapunov $\mu > 0$ thỏa mãn đồng thời hai bất đẳng thức tường minh:
$$\mu \le \frac{1}{2\sqrt{k_2}}, \qquad \mu\!\left(1 + \frac{k_3^2}{2k_2}\right) + \frac{\mu^2 \bar\omega^2}{2 k_1 v_{\min}} \le \frac{k_3}{2k_2}. \tag{R5}$$
Xét hàm Lyapunov tổng hợp chặt:
$$W(e, \tilde K) := \underbrace{\frac{1}{2}e_x^2 + \frac{1}{2}e_y^2 + \frac{1 - \cos e_\theta}{k_2} + \mu e_y \sin e_\theta}_{W_0(e)} + \frac{1}{2\gamma_1}\tilde K_{s1}^2 + \frac{1}{2\gamma_2 k_2}\tilde K_{s2}^2, \tag{R6}$$
và định nghĩa các hằng số tường minh:
$$\alpha := \min\!\left\{k_1,\; \frac{2\mu v_{\min} k_2 c_\theta}{3},\; \frac{2 v_{\min} k_3}{5},\; \gamma_1\rho_1,\; \gamma_2\rho_2\right\} > 0, \tag{R7}$$
$$\Delta := \frac{D_v \phi_1}{4} + \frac{D_\omega \phi_2}{4 k_2} + \frac{\rho_1}{2}D_v^2 + \frac{\rho_2}{2 k_2}D_\omega^2 \ge 0. \tag{R8}$$
Nếu điều kiện bất biến được thỏa mãn:
$$\frac{\Delta}{\alpha} < h < \frac{\sin^2\bar\theta}{4k_2}, \tag{R9}$$
thì:
1. Tập compact $\Omega_W := \{(e, \tilde K) : |e_\theta| \le \bar\theta,\; W(e, \tilde K) \le h,\; \hat K_{si} \in [0, \bar K_{si}]\}$ là **bất biến dương** (mọi nghiệm xuất phát trong $\Omega_W$ ở mãi trong $\Omega_W$, duy trì $|e_\theta(t)| < \bar\theta < \pi/2$ với mọi $t \ge 0$ và không bao giờ chạm nhát cắt nhánh $\pm\pi$).
2. Dọc theo mọi nghiệm xuất phát trong $\Omega_W$, ta có $\dot W(t) \le -\alpha W(t) + \Delta$ hầu khắp nơi (a.e.), suy ra:
   $$W(t) \le W(0)e^{-\alpha t} + \frac{\Delta}{\alpha}\!\left(1 - e^{-\alpha t}\right) \qquad \forall t \ge 0. \tag{R10}$$
3. Các sai số bám và ước lượng bị chặn cuối cùng đều (regional conditional UUB) trong tập dư tường minh:
   $$\limsup_{t\to\infty}|e_x(t)| \le \sqrt{\frac{2\Delta}{\alpha}},\quad \limsup_{t\to\infty}|e_y(t)| \le 2\sqrt{\frac{\Delta}{\alpha}},\quad \limsup_{t\to\infty}|\sin e_\theta(t)| \le 2\sqrt{\frac{k_2\Delta}{\alpha}}. \tag{R11}$$

### 4.4. Chứng minh đầy đủ (gồm lập luận thời điểm thoát đầu tiên `first-exit argument`)
1. **Chặn kẹp hai phía của $W_0(e)$ trên $|e_\theta| \le \bar\theta < \pi/2$:**
   Trên $|e_\theta| \le \pi/2$, ta có $\frac{1}{2}\sin^2 e_\theta \le 1 - \cos e_\theta \le \sin^2 e_\theta$. Với $\mu \le \frac{1}{2\sqrt{k_2}}$ từ (R5), $|\mu e_y\sin e_\theta| \le \frac{1}{4}e_y^2 + \frac{1}{4k_2}\sin^2 e_\theta$, suy ra:
   $$\frac{1}{2}e_x^2 + \frac{1}{4}e_y^2 + \frac{1}{4k_2}\sin^2 e_\theta \le W_0(e) \le \frac{1}{2}e_x^2 + \frac{3}{4}e_y^2 + \frac{5}{4k_2}\sin^2 e_\theta. \tag{R12}$$
   Nhờ bất đẳng thức chặt (R4a) ($h < \frac{\sin^2\bar\theta}{4k_2}$), với mọi điểm thuộc $\Omega_W$ (nơi $W \le h$ và $|e_\theta| \le \bar\theta$), ta có:
   $$\sin^2 e_\theta \le 4k_2 W \le 4k_2 h < \sin^2\bar\theta \implies |e_\theta| \le \arcsin(2\sqrt{k_2 h}) < \bar\theta < \frac{\pi}{2}.$$
   Đồng thời trên $\Omega_W$, $|e_x| \le \sqrt{2h}$, $|e_y| \le 2\sqrt{h}$, $\hat K_{si} \in [0, \bar K_{si}]$, nên từ (R2) và (A2) suy ra $|\omega(t)| \le \bar\omega$ với $\bar\omega$ ở (R4b).

2. **Đạo hàm $\dot W$ hầu khắp nơi (a.e.) khi trạng thái nằm trong $\Omega_W$:**
   Với phép chiếu lồi (R3a)–(R3b), vì $0 \le D_i \le \bar K_{si}$, ta luôn có $-\tilde K_{si}\operatorname{Proj}_{[0,\bar K_{si}]}(\tau_i;\hat K_{si}) \le -\tilde K_{si}\tau_i$. Lấy đạo hàm của $W$ (hàm liên tục tuyệt đối theo $t$) dọc theo (8a)–(8c) và thay (R1)–(R3b):
   $$\dot W \le \dot W_{\text{nom}} + \dot W_{\text{comp}} \quad (\text{a.e.}),$$
   trong đó:
   - **Phần danh định có hạng chéo:**
     $$\dot W_{\text{nom}} = -k_1 e_x^2 - \mu v_d k_2 (\cos e_\theta) e_y^2 - v_d\!\left(\frac{k_3}{k_2} - \mu\right)\sin^2 e_\theta - \mu v_d k_3 (\cos e_\theta) e_y \sin e_\theta - \mu\omega e_x \sin e_\theta.$$
     Dùng bất đẳng thức Young với $\cos e_\theta \ge c_\theta > 0$, $|\omega| \le \bar\omega$, và điều kiện (R5) cho $\mu$:
     $$\dot W_{\text{nom}} \le -\frac{k_1}{2}e_x^2 - \frac{\mu v_{\min} k_2 c_\theta}{2}e_y^2 - \frac{v_{\min} k_3}{2k_2}\sin^2 e_\theta. \tag{R13}$$
   - **Phần bù thích nghi & leakage (đúng dấu trên toàn miền):**
     Do $z\operatorname{sat}(z/\phi) = |z|\operatorname{sat}(|z|/\phi) \ge 0$, $|z|(1 - \operatorname{sat}(|z|/\phi)) \le \frac{\phi}{4}$, và $\tilde K_{si}\hat K_{si} \le -\frac{1}{2}\tilde K_{si}^2 + \frac{1}{2}D_i^2$:
     $$\dot W_{\text{comp}} \le -\frac{\rho_1}{2}\tilde K_{s1}^2 - \frac{\rho_2}{2k_2}\tilde K_{s2}^2 + \Delta, \tag{R14}$$
     với $\Delta \ge 0$ ở (R8).
   Cộng (R13) và (R14) rồi dùng cận trên của (R12) và định nghĩa $\alpha$ ở (R7), ta thu được $\dot W(t) \le -\alpha W(t) + \Delta$ (a.e.) chừng nào nghiệm còn ở trong $\Omega_W$.

3. **Chứng minh tính bất biến dương bằng lập luận thời điểm thoát đầu tiên (`first-exit argument`):**
   Giả sử $(e(0), \tilde K(0)) \in \Omega_W$ (suy ra $W(0) \le h$ và $|e_\theta(0)| \le \arcsin(2\sqrt{k_2 h}) < \bar\theta$, $\hat K_{si}(0) \in [0, \bar K_{si}]$).
   Giả sử phản chứng rằng nghiệm rời khỏi $\Omega_W$ trong thời gian hữu hạn. Đặt thời điểm thoát đầu tiên:
   $$t_1 := \inf\{t \ge 0 : (e(t), \tilde K(t)) \notin \Omega_W\} < \infty.$$
   Vì $\hat K_{si}(t) \in [0, \bar K_{si}]$ được phép chiếu (R3a)–(R3b) bảo toàn với mọi $t \ge 0$, sự thoát khỏi $\Omega_W$ chỉ có thể xảy ra qua biên góc $|e_\theta| = \bar\theta$ hoặc biên năng lượng $W = h$.
   - Trên $[0, t_1]$, nghiệm nằm trong $\Omega_W$, nên $\dot W(t) \le -\alpha W(t) + \Delta$ (a.e.) trên $[0, t_1]$. Tích phân trên $[0, t]$ cho mọi $t \in [0, t_1]$:
     $$W(t) \le W(0)e^{-\alpha t} + \frac{\Delta}{\alpha}(1 - e^{-\alpha t}) \le h e^{-\alpha t} + \frac{\Delta}{\alpha}(1 - e^{-\alpha t}).$$
   - Vì $\frac{\Delta}{\alpha} < h$ theo (R9):
     - Nếu $t_1 > 0$, ta có $W(t_1) < h$ chặt, kéo theo $|e_\theta(t_1)| \le \arcsin(2\sqrt{k_2 W(t_1)}) < \arcsin(2\sqrt{k_2 h}) < \bar\theta$ chặt. Do tính liên tục của $(e(t), W(t))$, tồn tại $\delta > 0$ sao cho $W(t) < h$ và $|e_\theta(t)| < \bar\theta$ trên $[t_1, t_1 + \delta]$, mâu thuẫn với định nghĩa $t_1$.
     - Nếu $t_1 = 0$ (ứng với $W(0) = h$ và $|e_\theta(0)| \le \arcsin(2\sqrt{k_2 h}) < \bar\theta$ chặt): ta chọn không vòng tròn cặp tham số vành biên $(\varepsilon_1, \varepsilon)$ chỉ từ các hằng số đã biết của Định lý 1. Đặt biên dự trữ chặt $M := \alpha h - \Delta > 0$ (từ (R9)) và $\varepsilon_1 := \frac{M}{4\alpha} > 0$. Trên lân cận compact tương đối $\Omega_W^\varepsilon := \{W \le h + \varepsilon,\; |e_\theta| \le \bar\theta,\; \hat K_{si} \in [0, \bar K_{si}]\}$ ($0 < \varepsilon \le \varepsilon_0$), ta có $|e_y| \le 2\sqrt{h+\varepsilon}$, nên $|\omega(t)| \le \bar\omega_\varepsilon := \bar\omega(h) + 2 k_2 v_{\max}(\sqrt{h+\varepsilon} - \sqrt{h}) \le \bar\omega(h) + \frac{k_2 v_{\max}}{\sqrt{h}}\varepsilon$. Khi (R5) chỉ thỏa dấu $\le$ tại $\bar\omega(h)$, phần dôi tốc độ góc sinh thêm hạng $+\frac{\mu^2(\bar\omega_\varepsilon^2 - \bar\omega^2)}{2k_1}\sin^2 e_\theta$; hấp thụ vào $W$ nhờ $\sin^2 e_\theta \le 4k_2 W$ cho bất đẳng thức tiêu tán nhiễu loạn chính xác:
      $$\dot W(t) \le -\bigl(\alpha - \delta_\alpha(\varepsilon)\bigr) W(t) + \Delta \quad (\text{a.e. trên }\Omega_W^\varepsilon), \qquad \delta_\alpha(\varepsilon) := \frac{2 k_2 \mu^2 (\bar\omega_\varepsilon^2 - \bar\omega^2)}{k_1} \xrightarrow{\varepsilon \to 0^+} 0.$$
      Chọn trước $\varepsilon \in (0, \min(\varepsilon_0, h)]$ đủ nhỏ (tường minh không vòng tròn) sao cho đồng thời: (i) $h + \varepsilon < \frac{\sin^2\bar\theta}{4k_2}$, (ii) giả thiết chặt (A3) trên tập compact $\Omega_W$ mở rộng sang $\Omega_W^\varepsilon$ nhờ tính liên tục của $(v_c, \omega_c)$, và (iii) $\delta_\alpha(\varepsilon)(h + \varepsilon) \le \frac{M}{4}$. Khi đó trên toàn vành hai phía $\{h - \varepsilon_1 \le W \le h + \varepsilon,\; |e_\theta| \le \bar\theta,\; \hat K_{si} \in [0, \bar K_{si}]\}$, ta có:
      $$\dot W(t) \le -\alpha(h - \varepsilon_1) + \delta_\alpha(\varepsilon)(h + \varepsilon) + \Delta \le -\frac{\alpha h - \Delta}{2} < 0 \quad (\text{a.e.}).$$
      Do tính liên tục của $(e(t), W(t))$ từ $W(0) = h$ và $|e_\theta(0)| < \bar\theta$, tồn tại $\delta_0 > 0$ sao cho nghiệm nằm gọn trong vành hai phía này trên $[0, \delta_0]$; tích phân trên $[0, t]$ cho $W(t) \le h - \frac{M}{2}t < h$ và $|e_\theta(t)| < \bar\theta$ với mọi $t \in (0, \delta_0]$, mâu thuẫn với $t_1 = 0$. (Nếu giới hạn khởi tạo trong miền trong chặt $W(0) < h$ thì $t_1 > 0$ tự động, không cần nhánh $t_1 = 0$ hay $\Omega_W^{\varepsilon_0}$.)
   Do đó $t_1 = +\infty$: $\Omega_W$ là bất biến dương, (R10) đúng với mọi $t \ge 0$, và (R11) suy ra trực tiếp từ vế trái của (R12). $\blacksquare$

> **Ranh giới kiểm chứng máy Lean 4 (Stage 1 vs Stage 2):** Toàn bộ phần đại số tại chỗ của Bước 1, Bước 2 và bất đẳng thức vành biên $(\varepsilon_1, \varepsilon)$ của Bước 3 (`R0`–`R14`, `δ_α(ε)`, chọn $\varepsilon$ không vòng tròn, phản ví dụ Draft Q2 và kiểm chứng nhân chứng `(A3v)`) đã được kiểm chứng máy bằng Lean 4.15.0 + Mathlib4 (`0` `sorry`, `0` `axiom` tự định nghĩa) tại `00_PROJECT/02_Q2_Development/formal_verification/`. Các bước giải tích thời gian liên tục Stage 2 (tồn tại nghiệm Carathéodory/Moreau cho ODE chiếu gián đoạn, quy tắc dây chuyền hầu khắp nơi theo $t$, tích phân Grönwall (R10), lập luận infimum $t_1$) hiện là chứng minh giải tích bằng tay và chưa hình thức hóa trong Lean.

---

## 5. Kiểm Chứng Số Học Minh Họa Cho Định Lý 1 (`ABSMC-Repaired`)

> **Lưu ý phạm vi:** Các hằng số nhiễu $D_v = 0.01\text{ m/s}$, $D_\omega = 0.02\text{ rad/s}$ dưới đây là **hằng số so sánh minh họa (illustrative comparison constants)**, không phải ước lượng đo đạc từ phần cứng. Các giới hạn lệnh $v_{\text{cmd}} \in [0, 0.18]\text{ m/s}$ và $|\omega_{\text{cmd}}| \le 0.85\text{ rad/s}$ được trích từ `v6` Bảng III (tr. 5) chỉ nhằm kiểm tra điều kiện (A3) trên mô hình lý thuyết — **không phải chứng nhận phần cứng**.

Với bộ gain đường tròn (`v6` Bảng III: $k_1 = 0.3500,\; k_2 = 12.8544,\; k_3 = 4.6899,\; v_{\min} = v_{\max} = 0.108\text{ m/s},\; \omega_{\max,d} = 0.108\text{ rad/s}$), chọn $\bar\theta = 45^\circ$ ($c_\theta = 0.707107$), $h = 0.009500 < \frac{\sin^2(45^\circ)}{4k_2} = 0.009724$, $\bar K_{s1} = 0.02\text{ m/s}$, $\bar K_{s2} = 0.10\text{ rad/s}$, $\phi_1 = \phi_2 = 0.02$, $\gamma_1 = \gamma_2 = 2.0$, $\rho_1 = \rho_2 = 0.05$:

| Đại lượng kiểm chứng | Công thức / Ngưỡng tham chiếu | Giá trị số học xác minh | Trạng thái |
|---|---|---|---|
| Mức năng lượng bất biến chặt $h$ | $0 < h < \frac{\sin^2(45^\circ)}{4k_2} = 0.009724$ | `h = 0.009500` ($|e_x|\le 0.1378\text{ m},\; |e_y|\le 0.1949\text{ m},\; |e_\theta|\le 44.34^\circ < 45^\circ$) | Thỏa mãn chặt |
| Cận dưới & cận trên lệnh $v_c$ trên $\Omega_W$ | $[v_{\min}\cos e_{\theta,\max} - k_1 e_{x,\max} - \bar K_{s1},\; v_{\max} + k_1 e_{x,\max} + \bar K_{s1}]$ vs `[0, 0.18] m/s` (`v6` Bảng III) | `[0.008999, 0.176244] m/s` $\subset (0, 0.18)\text{ m/s}$ | Không cắt ngưỡng (A3) |
| Cận trên $|\omega_c|$ và $\bar\omega$ trên $\Omega_W$ | $|\omega_c| \le \omega_{\max,d} + v_{\max}(k_2 e_{y,\max} + k_3\sin e_{\theta,\max}) + \bar K_{s2}$ vs `0.85 rad/s` (`v6` Bảng III) | $|\omega_c| \le 0.832626 < 0.85\text{ rad/s}$, $\bar\omega = 0.852626\text{ rad/s}$ | Không cắt ngưỡng (A3) |
| Ngưỡng chọn $\mu$ | (R5) | $\mu_{\lim,1} = 0.139458$, $\mu_{\lim,2} = 0.071683 \Rightarrow \mu = 0.057347$ ($c_{\text{eff}} = \mu k_2 = 0.7372$) | Thỏa mãn chặt |
| Tốc độ suy giảm $\alpha$ và hằng số dư $\Delta$ | (R7), (R8) | $\alpha = 0.037530\text{ s}^{-1}$, $\Delta = 6.105738 \times 10^{-5} \ge 0$ | Tường minh |
| Điều kiện bất biến $\Delta/\alpha < h$ | (R9) | `1.626899 × 10^-3 < 9.500000 × 10^-3` (biên an toàn $\approx 5.8\times$) | **ĐẠT (INVARIANT)** |
| Cận cuối cùng trong $\Omega_{\text{res}}$ | (R11) | $|e_x| \le 0.0570\text{ m},\; |e_y| \le 0.0807\text{ m},\; |e_\theta| \le 16.81^\circ$ | Kiểm chứng được |
