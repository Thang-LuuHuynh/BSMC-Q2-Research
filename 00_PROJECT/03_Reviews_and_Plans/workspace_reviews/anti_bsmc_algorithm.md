# Báo Cáo Kiểm Toán Độc Lập Thuật Toán Điều Khiển BSMC và Chứng Minh Ổn Định Lyapunov

**Tác giả thực hiện:** Agent Kiểm toán Độc lập (Antigravity)  
**Ngày thực hiện:** 17/11/2026  
**Phạm vi kiểm toán:** Kiểm toán độc lập thuật toán điều khiển Backstepping có bù lấy cảm hứng từ trượt bị chặn (Bounded Sliding-Mode-Inspired Compensation – BSMC), phân tích chi tiết nghi vấn về hạng góc $K_{s2}$, đối chiếu hai phiên bản tài liệu gốc, chứng minh chặt chẽ tính ổn định mũ cục bộ theo Lyapunov, và đánh giá đầy đủ các giả thiết lý thuyết so với triển khai thực tế.

---

## 1. Đối Chiếu Nguồn Tư Liệu và Phân Biệt Phiên Bản (Source Locators & Version Audit)

Quá trình kiểm toán được thực hiện độc lập dựa trên hai nguồn tài liệu chính có niên đại và cấu trúc lập luận khác nhau:

1. **Phiên bản LaTeX tách phần (gọi tắt là `control.tex` / Bản 07/11/2026):**
   - Tệp chính: [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L1-L72) (biên dịch ra [main.pdf](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/main.pdf)).
   - Các tệp giao thức và thông số đi kèm: [model.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/model.tex#L1-L97), [simulation_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/simulation_protocol.tex#L1-L68), [experimental_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/experimental_protocol.tex#L1-L75), và bản tiền nhiệm [protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/protocol.tex#L1-L150).
2. **Phiên bản PDF cải biên (gọi tắt là `BSMC_v6` / Bản 15/11/2026):**
   - Tệp chính: [BSMC_v6_content_revised.pdf](file:///D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf) (17 trang), đặc biệt Mục III (*Tracking Controllers and Local Stability*, trang 2–3, Phương trình (8)–(26)), Mục IV (*Numerical Simulation Protocol*, trang 4–5, Bảng I–IV), và Mục VI (*Experimental Platform and Protocol*, trang 10–11, Bảng X–XI).
3. **Kiểm tra `AGENTS.md`:**
   - Đã rà soát toàn bộ cây thư mục `D:/AA1-phanmeM/orca` và `C:/Users/luuth/orca`; không tồn tại tệp `AGENTS.md` nào trong workspace. Quá trình kiểm toán tuân thủ nghiêm ngặt quy tắc bảo toàn hiện trạng: không chỉnh sửa bất kỳ tệp gốc nào và không đọc báo cáo của các agent khác trước khi hoàn tất toàn bộ chứng minh độc lập.

### Bảng 1: Đối chiếu chi tiết phương trình và tuyên bố ổn định giữa hai phiên bản

| Nội dung / Khẳng định | Phiên bản `control.tex` (07/11/2026) | Phiên bản `BSMC_v6_content_revised.pdf` (15/11/2026) | Đánh giá tính hiệu lực toán học |
| :--- | :--- | :--- | :--- |
| **Sai số hệ tọa độ thân** $(e_x, e_y, e_\theta)$ | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L4-L8) – Phương trình `\eqref{eq:body_errors}` | Trang 2, Mục III-A, Phương trình (8) | **Giống nhau hoàn toàn.** $e_\theta \in [-\pi,\pi]$ qua hàm $\operatorname{atan2}$. |
| **Động học sai số lý tưởng** $(\dot e_x, \dot e_y, \dot e_\theta)$ | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L10-L14) – Phương trình `\eqref{eq:error_dynamics}` | Trang 2, Mục III-A, Phương trình (9) | **Giống nhau hoàn toàn.** Đúng bên ngoài điểm cắt nhánh $e_\theta = \pm\pi$. |
| **Bộ điều khiển Backstepping danh định** $(v_c^{\rm BS}, \omega_c^{\rm BS})$ | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L16-L28): Dùng $V = \frac{1}{2}(e_x^2+e_y^2) + \frac{1-\cos e_\theta}{k_2}$, suy ra $\dot V = -k_1 e_x^2 - \frac{v_d k_3}{k_2}\sin^2 e_\theta \le 0$. Dùng nguyên lý bất biến LaSalle để kết luận hội tụ tiệm cận. | Trang 2, Mục III-A, Phương trình (10)–(12): Cùng $V_0$ và $\dot V_0$, nhưng lưu ý rõ $\dot V_0$ chỉ bán xác định âm (không phạt trực tiếp $e_y$) và chuyển sang chứng minh ổn định mũ cục bộ chặt chẽ ở Mục III-C. | **Lưu ý kỹ thuật:** Hệ động học sai số phụ thuộc vào $(v_d(t), \omega_d(t))$. Nếu $v_d, \omega_d$ biến thiên theo thời gian, hệ là **không dừng (non-autonomous)** nên nguyên lý LaSalle cổ điển trong `control.tex` không áp dụng trực tiếp được (cần định lý Barbalat/LaSalle-Yoshizawa hoặc xét hệ dừng khi $v_d=v_r, \omega_d=\omega_r$ hằng số). Bản `BSMC_v6` đã sửa điểm này bằng cách xét hệ dừng với vận tốc tham chiếu hằng số. |
| **Luật điều khiển BSMC** $(v_c, \omega_c)$ và $\bar\sigma_2$ | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L33-L43) – Phương trình `\eqref{eq:bsmc_v}`–`\eqref{eq:bsmc_w}` | Trang 3, Mục III-B, Phương trình (13)–(16) | **Công thức giống nhau,** nhưng `BSMC_v6` (trang 3, cột trái; trang 11, Mục VI-B) ghi nhận rõ hơn: bản mô phỏng dùng $\bar\sigma_2 = \operatorname{atan2}(\sin\sigma_2,\cos\sigma_2)$, còn mã nguồn phần cứng hiện có (`bsmc_circle`) dùng $\sigma_2$ **không bọc góc (unwrapped)** trước khi bão hòa. |
| **Đạo hàm $\dot V_0$ của BSMC và tuyên bố bị chặn (Boundedness)** | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L46-L55): Đưa ra bất đẳng thức $\dot V \le -k_1 e_x^2 - \frac{v_{\min}k_3}{2k_2}\sin^2 e_\theta + \frac{K_{s2}^2}{2k_2 v_{\min}k_3}$ và tuyên bố điều này *"supports a practical boundedness interpretation"* (hỗ trợ cách diễn giải bị chặn thực용). | Trang 3, Mục III-B, Phương trình (17) và đoạn văn ngay dưới: Viết phương trình chính xác (17) và **bác bỏ** lập luận của `control.tex`: *"A bound with a positive residual and no negative $e_y$ term also cannot alone prove boundedness of the complete error vector."* | **Phát hiện quan trọng:** Tuyên bố *"practical boundedness"* trong `control.tex` (dòng 51–55) là **không đủ cơ sở toán học** (xem chứng minh tại Mục 3.3 dưới đây). Bản `BSMC_v6` đã nhận diện đúng lỗ hổng này và loại bỏ bất đẳng thức hoàn thành bình phương khỏi lập luận chứng minh. |
| **Chứng minh ổn định mũ cục bộ (Strict Local Exponential Stability)** | **Không có** trong `control.tex`. | Trang 3, Mục III-C, *Proposition* và Phương trình (18)–(22): Tuyến tính hóa quanh $e=0$ với $v_d=v_r>0, \omega_d=\omega_r$ hằng số, kiểm tra Routh–Hurwitz bậc 3, dùng hàm Lyapunov toàn phương $V_L = e^\top P e$ từ $A^\top P + PA = -I$. | **Đúng về mặt toán học** đối với hệ lý tưởng thời gian liên tục khi vận tốc tham chiếu là hằng số và các bộ bão hòa/giới hạn lệnh chưa kích hoạt. |
| **Benchmark SMC số** $(v_c^{\rm SMC}, \omega_c^{\rm SMC})$ | [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L57-L70) – Phương trình `\eqref{eq:smc_w}`–`\eqref{eq:smc_v}` | Trang 3, Mục III-D, Phương trình (23)–(26) | **Giống nhau,** nhưng `BSMC_v6` bổ sung rõ đạo hàm $\dot s_2 = \omega_d + \lambda_2 v_d \sin e_\theta - (1+\lambda_2 e_x)\omega$ tại Phương trình (24). |

---

## 2. Dẫn Xuất Từng Bước Động Học Sai Số và Đạo Hàm Lyapunov $\dot V_0$

### 2.1. Dẫn xuất chính xác động học sai số khung thân — Phương trình (8)–(9) trong `BSMC_v6` / `\eqref{eq:body_errors}`–`\eqref{eq:error_dynamics}` trong `control.tex`

Xét robot vi sai (DDWMR) lăn phẳng không trượt ngang tại trung điểm trục bánh chủ động $O$, với động học chuẩn (Phương trình (1) trong `BSMC_v6`, [model.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/model.tex#L4-L7)):
$$\dot x = v\cos\theta, \qquad \dot y = v\sin\theta, \qquad \dot\theta = \omega.$$
Quỹ đạo tham chiếu khả vi liên tục $(x_d(t), y_d(t), \theta_d(t))$ thỏa mãn động học không holonomic với vận tốc tiến tham chiếu $v_d(t)$ và vận tốc góc tham chiếu $\omega_d(t)$:
$$\dot x_d = v_d\cos\theta_d, \qquad \dot y_d = v_d\sin\theta_d, \qquad \dot\theta_d = \omega_d.$$

Đặt $\Delta x = x_d - x$, $\Delta y = y_d - y$, và $\Delta\theta = \theta_d - \theta$. Sai số trong hệ tọa độ gắn với thân robot (body frame) được định nghĩa tại Phương trình (8) (`BSMC_v6`, trang 2) và [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L4-L8):
$$\begin{aligned}
e_x &= \Delta x \cos\theta + \Delta y \sin\theta, \\
e_y &= -\Delta x \sin\theta + \Delta y \cos\theta, \\
e_\theta &= \operatorname{atan2}\!\left(\sin(\theta_d-\theta), \cos(\theta_d-\theta)\right) \in [-\pi, \pi].
\end{aligned}$$

**Bước 1 – Tính $\dot e_x$:**  
Lấy đạo hàm theo thời gian của $e_x$:
$$\begin{aligned}
\dot e_x &= (\dot x_d - \dot x)\cos\theta + (\dot y_d - \dot y)\sin\theta + \dot\theta\left(-\Delta x \sin\theta + \Delta y \cos\theta\right) \\
&= (v_d\cos\theta_d - v\cos\theta)\cos\theta + (v_d\sin\theta_d - v\sin\theta)\sin\theta + \omega e_y \\
&= v_d(\cos\theta_d\cos\theta + \sin\theta_d\sin\theta) - v(\cos^2\theta + \sin^2\theta) + \omega e_y \\
&= v_d\cos(\theta_d - \theta) - v + \omega e_y.
\end{aligned}$$
Vì $e_\theta \equiv \theta_d - \theta \pmod{2\pi}$, ta luôn có $\cos(\theta_d - \theta) = \cos e_\theta$ và $\sin(\theta_d - \theta) = \sin e_\theta$ tại mọi điểm. Do đó:
$$\dot e_x = \omega e_y - v + v_d\cos e_\theta.$$

**Bước 2 – Tính $\dot e_y$:**  
Lấy đạo hàm theo thời gian của $e_y$:
$$\begin{aligned}
\dot e_y &= -(\dot x_d - \dot x)\sin\theta + (\dot y_d - \dot y)\cos\theta - \dot\theta\left(\Delta x \cos\theta + \Delta y \sin\theta\right) \\
&= -(v_d\cos\theta_d - v\cos\theta)\sin\theta + (v_d\sin\theta_d - v\sin\theta)\cos\theta - \omega e_x \\
&= v_d(\sin\theta_d\cos\theta - \cos\theta_d\sin\theta) - v(-\cos\theta\sin\theta + \sin\theta\cos\theta) - \omega e_x \\
&= v_d\sin(\theta_d - \theta) - \omega e_x = -\omega e_x + v_d\sin e_\theta.
\end{aligned}$$

**Bước 3 – Tính $\dot e_\theta$:**  
Với mọi trạng thái nằm ngoài nhát cắt nhánh (branch cut) $\theta_d - \theta \equiv \pm\pi \pmod{2\pi}$, ánh xạ chính tắc $e_\theta = \operatorname{atan2}(\sin\Delta\theta, \cos\Delta\theta)$ khả vi trơn và có đạo hàm:
$$\dot e_\theta = \frac{\cos\Delta\theta \cdot (\cos\Delta\theta\,\Delta\dot\theta) - \sin\Delta\theta \cdot (-\sin\Delta\theta\,\Delta\dot\theta)}{\cos^2\Delta\theta + \sin^2\Delta\theta} = \Delta\dot\theta = \omega_d - \omega.$$

**Kết luận Mục 2.1:** Hệ phương trình động học sai số (9) trong `BSMC_v6` (và `\eqref{eq:error_dynamics}` trong `control.tex`) là **hoàn toàn chính xác** trên miền $e_\theta \in (-\pi, \pi)$.

---

### 2.2. Dẫn xuất đạo hàm hàm ứng viên Lyapunov $V_0$ cho Backstepping danh định và BSMC

Xét hàm ứng viên kiểu Kanayama (Phương trình (11) trong `BSMC_v6`, dòng 22 trong [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L21-L23)) với $k_2 > 0$:
$$V_0(e_x, e_y, e_\theta) = \frac{1}{2}\left(e_x^2 + e_y^2\right) + \frac{1 - \cos e_\theta}{k_2}.$$
Trên miền $e_\theta \in (-\pi, \pi)$, $V_0(e) \ge 0$ và $V_0(e) = 0 \iff (e_x, e_y, e_\theta) = (0,0,0)$.

Lấy đạo hàm của $V_0$ dọc theo quỹ đạo của hệ động học sai số lý tưởng (9) với giả thiết thực thi vận tốc lý tưởng $v = v_c$ và $\omega = \omega_c$:
$$\begin{aligned}
\dot V_0 &= e_x \dot e_x + e_y \dot e_y + \frac{\sin e_\theta}{k_2}\dot e_\theta \\
&= e_x\left(\omega_c e_y - v_c + v_d\cos e_\theta\right) + e_y\left(-\omega_c e_x + v_d\sin e_\theta\right) + \frac{\sin e_\theta}{k_2}\left(\omega_d - \omega_c\right).
\end{aligned}$$
Hai hạng tử ghép chéo $+\omega_c e_x e_y$ và $-\omega_c e_x e_y$ triệt tiêu nhau hoàn toàn với mọi $\omega_c$:
$$\dot V_0 = e_x\left(v_d\cos e_\theta - v_c\right) + \frac{\sin e_\theta}{k_2}\left(k_2 v_d e_y + \omega_d - \omega_c\right). \tag{2.1}$$

#### Trường hợp A: Bộ điều khiển Backstepping danh định (Phương trình (10) trong `BSMC_v6` / dòng 17–18 trong `control.tex`)
Thay $v_c^{\rm BS} = v_d\cos e_\theta + k_1 e_x$ và $\omega_c^{\rm BS} = \omega_d + v_d(k_2 e_y + k_3\sin e_\theta)$ vào (2.1):
$$\begin{aligned}
v_d\cos e_\theta - v_c^{\rm BS} &= -k_1 e_x, \\
k_2 v_d e_y + \omega_d - \omega_c^{\rm BS} &= -v_d k_3\sin e_\theta.
\end{aligned}$$
Do đó:
$$\dot V_0 = -k_1 e_x^2 - \frac{v_d k_3}{k_2}\sin^2 e_\theta \le 0 \quad (\text{khi } k_1, k_2, k_3 > 0,\, v_d \ge 0).$$
Kết quả này khớp chính xác với Phương trình (12) trong `BSMC_v6` và Phương trình `\eqref{eq:nominal_vdot}` trong `control.tex`.

#### Trường hợp B: Bộ điều khiển BSMC (Phương trình (14)–(16) trong `BSMC_v6` / `\eqref{eq:bsmc_v}`–`\eqref{eq:bsmc_w}` trong `control.tex`)
Luật điều khiển BSMC có dạng:
$$\begin{aligned}
v_c &= v_d\cos e_\theta + k_1 e_x + K_{s1}\operatorname{sat}(e_x/\phi_1), \\
\omega_c &= \omega_d + v_d(k_2 e_y + k_3\sin e_\theta) + K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2),
\end{aligned}$$
trong đó $\sigma_2 = e_\theta + c e_y$ ($c > 0$) và $\bar\sigma_2 = \operatorname{atan2}(\sin\sigma_2, \cos\sigma_2)$ (hoặc $\bar\sigma_2 = \sigma_2$ trong mã nguồn phần cứng). Thay vào (2.1), ta có:
$$\begin{aligned}
v_d\cos e_\theta - v_c &= -k_1 e_x - K_{s1}\operatorname{sat}(e_x/\phi_1), \\
k_2 v_d e_y + \omega_d - \omega_c &= -v_d k_3\sin e_\theta - K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2).
\end{aligned}$$
Thay hai biểu thức trên vào (2.1) thu được đạo hàm chính xác:
$$\dot V_0 = -k_1 e_x^2 - \frac{v_d k_3}{k_2}\sin^2 e_\theta - K_{s1} e_x \operatorname{sat}(e_x/\phi_1) - \frac{K_{s2}}{k_2}\sin e_\theta \operatorname{sat}(\bar\sigma_2/\phi_2). \tag{2.2}$$
Công thức (2.2) khớp hoàn toàn với Phương trình (17) trong `BSMC_v6` (trang 3).

---

## 3. Phân Tích Nghi Vấn $K_{s2}$: Dấu của Hạng Bù Góc, Phản Ví Dụ Cụ Thể và Phân Biệt Lỗi Ứng Viên Lyapunov Với Mất Ổn Định Vòng Kín

### 3.1. Phân tích dấu của từng thành phần trong $\dot V_0$

Với $k_1, k_2, k_3, c, \phi_1, \phi_2 > 0$, $v_d > 0$ và $K_{s1}, K_{s2} \ge 0$:
1. **Hạng dọc danh định:** $-k_1 e_x^2 \le 0$.
2. **Hạng dọc bù BSMC:** Vì $\operatorname{sat}(e_x/\phi_1)$ luôn cùng dấu với $e_x$, ta có:
   $$-K_{s1} e_x \operatorname{sat}(e_x/\phi_1) = -K_{s1}|e_x|\min\!\left(1, \frac{|e_x|}{\phi_1}\right) \le 0 \quad \forall e_x \in \mathbb{R}.$$
   Như vậy, thành phần bù dọc $K_{s1}$ luôn củng cố tính âm của $\dot V_0$.
3. **Hạng góc danh định:** $-\frac{v_d k_3}{k_2}\sin^2 e_\theta \le 0$.
4. **Hạng góc bù BSMC ($K_{s2}$):**
   $$\Delta\dot V_{K_{s2}} := -\frac{K_{s2}}{k_2}\sin e_\theta \operatorname{sat}(\bar\sigma_2/\phi_2).$$
   Để $\Delta\dot V_{K_{s2}} \le 0$, ta cần $\sin e_\theta$ và $\operatorname{sat}(\bar\sigma_2/\phi_2)$ cùng dấu. Tuy nhiên, biến kết hợp ngang–hướng là $\sigma_2 = e_\theta + c e_y$.
   - Khi $e_\theta$ và $e_y$ **trái dấu** và $|c e_y| > |e_\theta|$ (nhưng vẫn đủ nhỏ để $|\sigma_2| < \pi$), dấu của $\bar\sigma_2 = \sigma_2 = e_\theta + c e_y$ bị quyết định bởi $c e_y$, tức là **ngược dấu** với $e_\theta$ (và ngược dấu với $\sin e_\theta$).
   - Khi đó, $\sin e_\theta \cdot \operatorname{sat}(\bar\sigma_2/\phi_2) < 0$, dẫn đến:
     $$\Delta\dot V_{K_{s2}} = -\frac{K_{s2}}{k_2}\sin e_\theta \operatorname{sat}(\bar\sigma_2/\phi_2) > 0.$$
   - Hơn nữa, ngay trong lân cận gốc $(0,0,0)$, khi $e_\theta \to 0$ nhưng $e_y \ne 0$, hạng âm danh định $-\frac{v_d k_3}{k_2}\sin^2 e_\theta = \mathcal{O}(e_\theta^2)$ là bậc hai theo $e_\theta$, trong khi hạng dương $\Delta\dot V_{K_{s2}} \approx -\frac{K_{s2} c}{k_2 \phi_2} e_\theta e_y = \mathcal{O}(|e_\theta e_y|)$ là bậc một theo $e_\theta$. Do đó, với **mọi giá trị $K_{s2} > 0$ bất kỳ dù nhỏ đến đâu**, luôn tồn tại miền trạng thái mở gần gốc tọa độ mà tại đó $\Delta\dot V_{K_{s2}}$ áp đảo $-\frac{v_d k_3}{k_2}\sin^2 e_\theta$ và làm cho $\dot V_0 > 0$.

### 3.2. Phản ví dụ số học cụ thể (Concrete Counterexample) với bộ thông số thực của bài báo

Sử dụng chính bộ thông số mô phỏng đường tròn của bài báo (Bảng III trong `BSMC_v6` trang 5 / Bảng `\ref{tab:simgains}` trong [simulation_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/simulation_protocol.tex#L25-L37)):
$$v_d = v_r = 0.108\text{ m/s}, \quad \omega_d = \omega_r = 0.108\text{ rad/s},$$
$$k_1 = 0.3500, \quad k_2 = 12.8544, \quad k_3 = 4.6899, \quad c = 2.0000\text{ m}^{-1},$$
$$K_{s1} = 0.01164, \quad K_{s2} = 0.01841, \quad \phi_1 = 0.12893, \quad \phi_2 = 0.21354.$$

Xét trạng thái sai số rất nhỏ nằm hoàn toàn trong vùng tuyến tính của cả hai hàm bão hòa và không kích hoạt giới hạn vận tốc:
$$e_{\rm ce} = \begin{bmatrix} e_x \\ e_y \\ e_\theta \end{bmatrix} = \begin{bmatrix} 0\text{ m} \\ -0.05\text{ m} \\ +0.01\text{ rad} \end{bmatrix}.$$
Kiểm tra các điều kiện vùng tuyến tính:
- $|e_x| = 0 < \phi_1 = 0.12893$.
- $\sigma_2 = e_\theta + c e_y = 0.01 + 2.0(-0.05) = -0.09\text{ rad} \in (-\pi, \pi)$, nên $\bar\sigma_2 = -0.09\text{ rad}$.
- $|\bar\sigma_2| = 0.09 < \phi_2 = 0.21354$, nên $\operatorname{sat}(\bar\sigma_2/\phi_2) = \frac{-0.09}{0.21354} \approx -0.4214667$.

Tính từng thành phần của $\dot V_0(e_{\rm ce})$ theo công thức (2.2):
1. Hạng theo $e_x$: $-k_1 e_x^2 - K_{s1} e_x \operatorname{sat}(e_x/\phi_1) = 0$.
2. Hạng góc danh định:
   $$-\frac{v_r k_3}{k_2}\sin^2(0.01) = -\frac{0.108 \times 4.6899}{12.8544}\sin^2(0.01) \approx -3.940225 \times 10^{-6}\text{ s}^{-1}.$$
3. Hạng bù góc $K_{s2}$:
   $$-\frac{K_{s2}}{k_2}\sin(0.01)\operatorname{sat}\!\left(\frac{-0.09}{0.21354}\right) = -\frac{0.01841}{12.8544}\sin(0.01)(-0.4214667) \approx +6.036122 \times 10^{-6}\text{ s}^{-1}.$$
4. Tổng đạo hàm $\dot V_0$:
   $$\dot V_0(e_{\rm ce}) = -3.940225 \times 10^{-6} + 6.036122 \times 10^{-6} = +2.095897 \times 10^{-6} > 0.$$

Ngay cả khi $e_x \ne 0$, chẳng hạn tại $e_{\rm ce,2} = [0.002\text{ m}, -0.05\text{ m}, 0.01\text{ rad}]^\top$, ta vẫn có:
$$\dot V_0(e_{\rm ce,2}) = +3.347706 \times 10^{-7} > 0.$$
Hơn nữa, nếu $e_x = 0$, $e_\theta = \arcsin\!\left(\frac{K_{s2}}{2 v_r k_3}\right) \approx 0.018173\text{ rad}$ ($\approx 1.04^\circ$) và $e_y \le -\frac{\phi_2 + e_\theta}{c} \approx -0.1159\text{ m}$ (sao cho $\operatorname{sat}(\bar\sigma_2/\phi_2) = -1$), thì $\dot V_0$ đạt giá trị dương cực đại là:
$$\dot V_{0,\max} = \frac{K_{s2}^2}{4 k_2 v_r k_3} \approx +1.301393 \times 10^{-5} > 0.$$

### 3.3. Tại sao bất đẳng thức trong `control.tex` (dòng 46–55) không chứng minh được tính bị chặn?

Trong [control.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/control.tex#L46-L55), tác giả sử dụng $|\operatorname{sat}(\bar\sigma_2/\phi_2)| \le 1$ và hoàn thành bình phương:
$$\begin{aligned}
-\frac{v_d k_3}{k_2}\sin^2 e_\theta + \frac{K_{s2}}{k_2}|\sin e_\theta| &= -\frac{v_d k_3}{2k_2}\sin^2 e_\theta - \frac{v_d k_3}{2k_2}\left(|\sin e_\theta| - \frac{K_{s2}}{v_d k_3}\right)^2 + \frac{K_{s2}^2}{2 k_2 v_d k_3} \\
&\le -\frac{v_{\min} k_3}{2k_2}\sin^2 e_\theta + \frac{K_{s2}^2}{2 k_2 v_{\min} k_3},
\end{aligned}$$
từ đó suy ra phương trình (52)–(53) trong `control.tex`:
$$\dot V_0 \le -k_1 e_x^2 - \frac{v_{\min} k_3}{2k_2}\sin^2 e_\theta + \frac{K_{s2}^2}{2 k_2 v_{\min} k_3}.$$
Về mặt đại số, bất đẳng thức này **đúng**. Tuy nhiên, việc dùng bất đẳng thức này để kết luận *"supports a practical boundedness interpretation"* (hỗ trợ diễn giải bị chặn thực dụng cho sai số) là **sai về mặt lý thuyết Lyapunov** vì hai lý do:
1. **Thiếu thành phần phạt âm theo $e_y$:** Hàm $V_0 = \frac{1}{2}(e_x^2 + e_y^2) + \frac{1-\cos e_\theta}{k_2}$ phụ thuộc vào cả 3 biến $(e_x, e_y, e_\theta)$, nhưng vế phải của bất đẳng thức trên chỉ có hạng âm theo $e_x^2$ và $\sin^2 e_\theta$, hoàn toàn **không có hạng âm theo $e_y^2$**.
2. **Không tồn tại miền ngoài mà $\dot V_0 < 0$:** Để áp dụng định lý bị chặn cuối cùng đều (Ultimate Boundedness – Khalil, Định lý 4.18), ta cần $\dot V_0 \le -W_3(e) < 0$ với mọi $e$ nằm ngoài một quả cầu compact. Ở đây, trên toàn bộ mặt phẳng $e_x = 0, e_\theta = 0$ với $|e_y| \to \infty$ tùy ý, vế phải của bất đẳng thức dương ($+ \frac{K_{s2}^2}{2 k_2 v_{\min} k_3} > 0$), và ngay cả đạo hàm chính xác $\dot V_0$ cũng chỉ bằng $0$ (không âm thực sự). Do đó, không thể kết luận $V_0(t)$ bị chặn từ bất đẳng thức có phần dư dương khi hàm tiêu tán chỉ bán xác định theo $(e_x, e_\theta)$.
3. **Bản `BSMC_v6` đã sửa triệt để lỗi này:** Tại trang 3, cột trái, ngay sau Phương trình (17), `BSMC_v6` viết rõ: *"Because $e_y$ enters $\sigma_2$, the last term can be positive. Thus (17) is not a global negative-semidefinite certificate. A bound with a positive residual and no negative $e_y$ term also cannot alone prove boundedness of the complete error vector."* Khẳng định này trong `BSMC_v6` là hoàn toàn chuẩn xác.

### 3.4. Phân biệt rõ: "Ứng viên Lyapunov $V_0$ thất bại" khác với "Hệ kín mất ổn định"

Cần phân biệt rạch ròi hai khái niệm cơ bản trong lý thuyết điều khiển phi tuyến:
- **Sự thất bại của hàm ứng viên $V_0$ (Failed Lyapunov Candidate):** Hàm $V_0 = \frac{1}{2}(e_x^2 + e_y^2) + \frac{1-\cos e_\theta}{k_2}$ được thiết kế riêng cho cấu trúc Backstepping danh định để khử ghép chéo $\pm k_2 v_d e_y \sin e_\theta$ và làm cho hệ số góc của $\dot e_\theta$ tỷ lệ thuần túy với $-\sin e_\theta$. Khi thêm hạng bù $\omega_{\rm comp} = K_{s2}\operatorname{sat}((e_\theta + c e_y)/\phi_2)$, hạng $c e_y$ đi vào kênh $\dot e_\theta = \omega_d - \omega_c$. Vì $V_0$ không có tích chéo giữa $e_y$ và $e_\theta$, đạo hàm $\dot V_0$ chỉ nhân $\dot e_\theta$ với $\frac{\sin e_\theta}{k_2}$, biến thành phần phản hồi âm hữu ích $-\frac{K_{s2} c}{\phi_2} e_y$ trong $\dot e_\theta$ thành hạng tích chéo không xác định dấu $-\frac{K_{s2} c}{k_2 \phi_2} e_y \sin e_\theta$ trong $\dot V_0$.
- **Bản chất vật lý và toán học của hạng $K_{s2}$ trong hệ kín:** Trong phương trình động học sai số (9):
  $$\dot e_y = -\omega_c e_x + v_d\sin e_\theta \approx -\omega_r e_x + v_r e_\theta,$$
  $$\dot e_\theta = \omega_d - \omega_c \approx -\left(v_r k_2 + \frac{K_{s2} c}{\phi_2}\right) e_y - \left(v_r k_3 + \frac{K_{s2}}{\phi_2}\right) e_\theta.$$
  Ở đây, $e_y$ và $e_\theta$ tạo thành một hệ dao động bậc hai (tương tự vị trí ngang và góc hướng):
  - Hạng $K_{s2}\frac{c}{\phi_2} e_y$ đóng vai trò **tăng độ cứng phục hồi ngang (lateral restoring stiffness)** từ $\beta_0 = v_r k_2$ lên $\beta = v_r k_2 + \frac{K_{s2} c}{\phi_2} > \beta_0$.
  - Hạng $K_{s2}\frac{1}{\phi_2} e_\theta$ đóng vai trò **tăng hệ số cản góc (angular damping)** từ $\gamma_0 = v_r k_3$ lên $\gamma = v_r k_3 + \frac{K_{s2}}{\phi_2} > \gamma_0$.
- **Kiểm chứng trực tiếp tại phản ví dụ $e_{\rm ce} = [0, -0.05, +0.01]^\top$:**  
  Tại $e_{\rm ce}$, robot đang lệch sang phải quỹ đạo ($e_y = -0.05\text{ m} < 0$) nhưng mũi robot mới chỉ hướng nhẹ vào quỹ đạo ($e_\theta = +0.01\text{ rad}$). Vì $\sigma_2 = e_\theta + c e_y = -0.09 < 0$, hạng bù $K_{s2}$ tạo ra $\omega_{\rm comp} < 0$, làm cho $\dot e_\theta = \omega_r - \omega_c > 0$, tức là **quay mũi robot mạnh hơn nữa về phía quỹ đạo tham chiếu** để nhanh chóng triệt tiêu sai số ngang $e_y = -0.05\text{ m}$. Trong khoảnh khắc đầu đó, vì $|e_\theta|$ tăng nhẹ từ $0.01\text{ rad}$ lên để đón đầu sai số ngang, hàm $V_0$ (vốn không chứa hạng ghép chéo $e_y e_\theta$) ghi nhận $\dot V_0 = +2.096 \times 10^{-6} > 0$. Nhưng với hàm Lyapunov toàn phương chặt $V_L = e^\top P e$ (xem Mục 4), tại chính điểm $e_{\rm ce}$ đó ta có:
  $$V_L(e_{\rm ce}) = 3.450152 \times 10^{-2}, \qquad \dot V_L(e_{\rm ce}) = -1.848532 \times 10^{-3} < -0.5\|e_{\rm ce}\|_2^2 = -1.300000 \times 10^{-3} < 0.$$
  Như vậy, **hệ kín hoàn toàn ổn định mũ cục bộ**; việc $\dot V_0 > 0$ chỉ là hệ quả của việc dùng lại hàm ứng viên $V_0$ không có hạng chéo của Backstepping danh định.

---

## 4. Kiểm Tra Tuyến Tính Hóa Cục Bộ, Tiêu Chuẩn Routh–Hurwitz và Chứng Minh Lyapunov Chặt Chẽ Đầy Đủ

Mục này kiểm tra độc lập Mục III-C của `BSMC_v6` (trang 3, Phương trình (18)–(22)) và bổ sung đầy đủ các bước xây dựng lân cận bất biến (invariant neighborhood), chặn phần dư phi tuyến $\mathcal{O}(\|e\|^2)$, và chặn tốc độ hội tụ tường minh mà bản tóm tắt trong bài báo đã lược giản.

### 4.1. Giả thiết của Mệnh đề (Proposition trong `BSMC_v6`, trang 3)
1. Vận tốc tham chiếu hằng số: $v_d(t) \equiv v_r > 0$ và $\omega_d(t) \equiv \omega_r \in \mathbb{R}$.
2. Điểm làm việc danh định $(v_r, \omega_r)$ nằm hoàn toàn bên trong giới hạn lệnh cuối cùng: $v_{\min} < v_r < v_{\max}$ và $|\omega_r| < \omega_{\max}$.
3. Phản hồi tư thế chính xác $(x,y,\theta)$ và thực thi vận tốc lý tưởng thời gian liên tục ($v = v_c, \omega = \omega_c$).
4. Các hệ số bộ điều khiển cố định thỏa mãn: $k_1, k_2, k_3, c, \phi_1, \phi_2 > 0$ và $K_{s1}, K_{s2} \ge 0$.

### 4.2. Xây dựng miền trơn $\mathcal{U}$ và phép khai triển tuyến tính hóa

Xét miền mở quanh gốc tọa độ $e = [e_x, e_y, e_\theta]^\top = 0$:
$$\mathcal{U} = \left\{ e \in \mathbb{R}^3 : |e_x| < \phi_1,\; |e_\theta| < \pi,\; |e_\theta + c e_y| < \min(\phi_2, \pi),\; v_{\min} < v_c(e) < v_{\max},\; |\omega_c(e)| < \omega_{\max} \right\}.$$
Vì $v_c(0) = v_r \in (v_{\min}, v_{\max})$ và $\omega_c(0) = \omega_r \in (-\omega_{\max}, \omega_{\max})$ và các hàm cấu thành đều liên tục, $\mathcal{U}$ là một lân cận mở chứa gốc $e = 0$.

Trên $\mathcal{U}$:
- Nhánh cắt góc không bị chạm tới: $\bar\sigma_2 = \operatorname{atan2}(\sin\sigma_2, \cos\sigma_2) = \sigma_2 = e_\theta + c e_y$ (do đó bản mô phỏng bọc góc và bản phần cứng không bọc góc **trùng khít hoàn toàn** trên $\mathcal{U}$).
- Hai hàm bão hòa hoạt động trong vùng tuyến tính:
  $$\operatorname{sat}(e_x/\phi_1) = \frac{e_x}{\phi_1}, \qquad \operatorname{sat}(\bar\sigma_2/\phi_2) = \frac{e_\theta + c e_y}{\phi_2}.$$
- Giới hạn cắt lệnh cuối cùng không kích hoạt: $v = v_c$ và $\omega = \omega_c$.

Định nghĩa ba tham số dương tổng hợp như Phương trình (18) trong `BSMC_v6`:
$$\alpha = k_1 + \frac{K_{s1}}{\phi_1} > 0, \qquad \beta = v_r k_2 + \frac{K_{s2} c}{\phi_2} > 0, \qquad \gamma = v_r k_3 + \frac{K_{s2}}{\phi_2} > 0.$$
Khi đó, trên $\mathcal{U}$, các lệnh vận tốc viết thành:
$$\begin{aligned}
v_c(e) &= v_r\cos e_\theta + \alpha e_x, \\
\omega_c(e) &= \omega_r + \beta e_y + v_r k_3\sin e_\theta + \frac{K_{s2}}{\phi_2} e_\theta = \omega_r + \beta e_y + \gamma e_\theta - v_r k_3(e_\theta - \sin e_\theta).
\end{aligned}$$
Đặt $\tilde\omega(e) := \omega_c(e) - \omega_r = \beta e_y + v_r k_3\sin e_\theta + \frac{K_{s2}}{\phi_2} e_\theta$. Thay $v = v_c(e)$ và $\omega = \omega_c(e)$ vào hệ động học sai số (9):
$$\begin{aligned}
\dot e_x &= (\omega_r + \tilde\omega(e)) e_y - (v_r\cos e_\theta + \alpha e_x) + v_r\cos e_\theta = -\alpha e_x + \omega_r e_y + e_y \tilde\omega(e), \\
\dot e_y &= -(\omega_r + \tilde\omega(e)) e_x + v_r\sin e_\theta = -\omega_r e_x + v_r e_\theta - e_x \tilde\omega(e) - v_r(e_\theta - \sin e_\theta), \\
\dot e_\theta &= \omega_r - \omega_c(e) = -\beta e_y - \gamma e_\theta + v_r k_3(e_\theta - \sin e_\theta).
\end{aligned}$$
Do đó, hệ phi tuyến trên $\mathcal{U}$ được biểu diễn chính xác dưới dạng:
$$\dot e = A e + r(e), \tag{4.1}$$
với ma trận Jacobian $A$ tại $e = 0$ (khớp chính xác Phương trình (19) trong `BSMC_v6`):
$$A = \begin{bmatrix} -\alpha & \omega_r & 0 \\ -\omega_r & 0 & v_r \\ 0 & -\beta & -\gamma \end{bmatrix}, \tag{4.2}$$
và vector phần dư phi tuyến chính xác $r(e) = [r_x(e), r_y(e), r_\theta(e)]^\top$:
$$r(e) = \begin{bmatrix} e_y \tilde\omega(e) \\ -e_x \tilde\omega(e) - v_r(e_\theta - \sin e_\theta) \\ v_r k_3(e_\theta - \sin e_\theta) \end{bmatrix}, \qquad \tilde\omega(e) = \beta e_y + v_r k_3\sin e_\theta + \frac{K_{s2}}{\phi_2} e_\theta. \tag{4.3}$$

### 4.3. Đa thức đặc trưng và kiểm tra tiêu chuẩn Routh–Hurwitz bậc 3

Tính đa thức đặc trưng $p(\lambda) = \det(\lambda I - A)$:
$$\begin{aligned}
p(\lambda) &= \det \begin{bmatrix} \lambda + \alpha & -\omega_r & 0 \\ \omega_r & \lambda & -v_r \\ 0 & \beta & \lambda + \gamma \end{bmatrix} \\
&= (\lambda + \alpha)\left[\lambda(\lambda + \gamma) + v_r\beta\right] - (-\omega_r)\left[\omega_r(\lambda + \gamma)\right] \\
&= (\lambda + \alpha)(\lambda^2 + \gamma\lambda + v_r\beta) + \omega_r^2(\lambda + \gamma) \\
&= \lambda^3 + (\alpha + \gamma)\lambda^2 + (\alpha\gamma + v_r\beta + \omega_r^2)\lambda + (\alpha v_r\beta + \gamma\omega_r^2).
\end{aligned}$$
Các hệ số của $p(\lambda) = \lambda^3 + a_1\lambda^2 + a_2\lambda + a_3$ là:
$$a_1 = \alpha + \gamma, \qquad a_2 = \alpha\gamma + v_r\beta + \omega_r^2, \qquad a_3 = \alpha v_r\beta + \gamma\omega_r^2. \tag{4.4}$$
Kết quả (4.4) khớp chính xác với Phương trình (20) trong `BSMC_v6`.

**Kiểm tra điều kiện Routh–Hurwitz cho đa thức bậc 3:**
- Vì $v_r > 0$ và $\alpha, \beta, \gamma > 0$, dễ thấy $a_1 > 0$, $a_2 > 0$, và $a_3 > 0$.
- Xét định thức Routh phụ $a_1 a_2 - a_3$:
  $$\begin{aligned}
  a_1 a_2 - a_3 &= (\alpha + \gamma)(\alpha\gamma + v_r\beta + \omega_r^2) - (\alpha v_r\beta + \gamma\omega_r^2) \\
  &= \alpha^2\gamma + \alpha v_r\beta + \alpha\omega_r^2 + \alpha\gamma^2 + \gamma v_r\beta + \gamma\omega_r^2 - \alpha v_r\beta - \gamma\omega_r^2 \\
  &= \alpha\gamma(\alpha + \gamma) + \gamma v_r\beta + \alpha\omega_r^2.
  \end{aligned} \tag{4.5}$$
  Vì $\alpha > 0, \beta > 0, \gamma > 0, v_r > 0$ và $\omega_r^2 \ge 0$, cả ba số hạng trong (4.5) đều không âm và ít nhất hai số hạng đầu dương thực sự:
  $$a_1 a_2 - a_3 = \alpha\gamma(\alpha + \gamma) + \gamma v_r\beta + \alpha\omega_r^2 > 0.$$
  Kết quả (4.5) khớp hoàn toàn với Phương trình (21) trong `BSMC_v6`. Theo tiêu chuẩn Routh–Hurwitz bậc 3, ma trận $A$ là **Hurwitz** (mọi trị riêng của $A$ đều có phần thực âm thực sự) với mọi bộ thông số thỏa mãn giả thiết!

> **Nhận xét mở rộng về hồ sơ phần cứng $\text{SMC}_{\rm H}$:**  
> Ngay cả khi $k_1 = k_2 = k_3 = 0$ như trong cấu hình phần cứng $\text{SMC}_{\rm H}$ (Bảng XI `BSMC_v6`), miễn là $K_{s1} > 0, K_{s2} > 0, c > 0, \phi_1 > 0, \phi_2 > 0$, ta vẫn có $\alpha = K_{s1}/\phi_1 > 0$, $\beta = K_{s2}c/\phi_2 > 0$, $\gamma = K_{s2}/\phi_2 > 0$, nên ma trận tuyến tính hóa $A$ vẫn là Hurwitz (dù các trị riêng rất gần trục ảo do $K_{s1}, K_{s2}$ nhỏ).

### 4.4. Xây dựng hàm Lyapunov chặt $V_L(e)$, miền bất biến $\Omega_{c^*}$ và chặn tốc độ hội tụ mũ

Vì $A$ là Hurwitz, theo Định lý Lyapunov cho hệ tuyến tính (Khalil, *Nonlinear Systems*, 3rd ed., Theorem 4.6), với mọi ma trận đối xứng xác định dương $Q = Q^\top > 0$ (chọn $Q = I_3$ như trong `BSMC_v6`), tồn tại duy nhất ma trận đối xứng xác định dương $P = P^\top > 0$ thỏa mãn phương trình Lyapunov:
$$A^\top P + P A = -I_3. \tag{4.6}$$
Xét hàm Lyapunov toàn phương:
$$V_L(e) = e^\top P e.$$
Với $\lambda_{\min}(P) > 0$ và $\lambda_{\max}(P) = \|P\|_2 > 0$ là trị riêng nhỏ nhất và lớn nhất của $P$, ta có chặn toàn phương hai phía:
$$\lambda_{\min}(P)\|e\|_2^2 \le V_L(e) \le \lambda_{\max}(P)\|e\|_2^2 \quad \forall e \in \mathbb{R}^3. \tag{4.7}$$

#### Bước 1: Bán kính quả cầu Euclidean $B_{r_{\mathcal{U}}} \subset \mathcal{U}$ bảo đảm vùng tuyến tính và không bão hòa lệnh
Với mọi $e \in \mathbb{R}^3$:
- $|e_x| \le \|e\|_2$, nên $|e_x| < \phi_1$ được bảo đảm nếu $\|e\|_2 < r_{\rm sat,1} := \phi_1$.
- Theo bất đẳng thức Cauchy–Schwarz, $|e_\theta + c e_y| \le \sqrt{1 + c^2}\sqrt{e_y^2 + e_\theta^2} \le \sqrt{1 + c^2}\|e\|_2$. Ngoài ra $|e_\theta| \le \|e\|_2$. Do đó $|e_\theta + c e_y| < \min(\phi_2, \pi)$ và $|e_\theta| < \pi$ được bảo đảm nếu:
  $$\|e\|_2 < r_{\rm sat,2} := \frac{\min(\phi_2, \pi)}{\sqrt{1 + c^2}}.$$
- Đối với giới hạn lệnh vận tốc dài $v_c(e) = v_r\cos e_\theta + \alpha e_x$: vì $|1 - \cos e_\theta| \le \frac{1}{2}e_\theta^2 \le \frac{1}{2}\|e\|_2^2$, ta có $|v_c(e) - v_r| \le \frac{v_r}{2}\|e\|_2^2 + \alpha\|e\|_2$. Đặt $\Delta v_{\rm lim} := \min(v_{\max} - v_r, v_r - v_{\min}) > 0$. Điều kiện $v_{\min} < v_c(e) < v_{\max}$ được bảo đảm nếu:
  $$\|e\|_2 < r_{\text{clip},v} := \frac{-\alpha + \sqrt{\alpha^2 + 2 v_r \Delta v_{\rm lim}}}{v_r}.$$
- Đối với giới hạn lệnh vận tốc góc $\omega_c(e)$: vì $|\sin e_\theta| \le |e_\theta|$ và $\beta, v_r k_3, K_{s2}/\phi_2 > 0$, ta có:
  $$|\tilde\omega(e)| = \left|\beta e_y + v_r k_3\sin e_\theta + \frac{K_{s2}}{\phi_2} e_\theta\right| \le \beta|e_y| + \gamma|e_\theta| \le \sqrt{\beta^2 + \gamma^2}\sqrt{e_y^2 + e_\theta^2} \le \sqrt{\beta^2 + \gamma^2}\|e\|_2.$$
  Đặt $\Delta\omega_{\rm lim} := \omega_{\max} - |\omega_r| > 0$. Điều kiện $|\omega_c(e)| < \omega_{\max}$ được bảo đảm nếu:
  $$\|e\|_2 < r_{\text{clip},\omega} := \frac{\omega_{\max} - |\omega_r|}{\sqrt{\beta^2 + \gamma^2}}.$$

Vậy với bán kính:
$$r_{\mathcal{U}} := \min\!\left(r_{\rm sat,1},\; r_{\rm sat,2},\; r_{\text{clip},v},\; r_{\text{clip},\omega}\right) > 0, \tag{4.8}$$
mọi trạng thái trong quả cầu mở $B_{r_{\mathcal{U}}} = \{e \in \mathbb{R}^3 : \|e\|_2 < r_{\mathcal{U}}\}$ đều nằm hoàn toàn trong $\mathcal{U}$.

#### Bước 2: Chặn tường minh hằng số Lipschitz bậc hai $K$ của phần dư $r(e)$ trên $B_{r_{\mathcal{U}}}$
Tách vector phần dư $r(e)$ tại (4.3) thành tổng hai vector $r(e) = r_1(e) + r_2(e)$:
$$r_1(e) = \begin{bmatrix} e_y \tilde\omega(e) \\ -e_x \tilde\omega(e) \\ 0 \end{bmatrix}, \qquad r_2(e) = \begin{bmatrix} 0 \\ -v_r(e_\theta - \sin e_\theta) \\ v_r k_3(e_\theta - \sin e_\theta) \end{bmatrix}.$$
- Với $r_1(e)$:
  $$\|r_1(e)\|_2 = \sqrt{e_x^2 + e_y^2}\,|\tilde\omega(e)| \le \|e\|_2 \left(\sqrt{\beta^2 + \gamma^2}\|e\|_2\right) = \sqrt{\beta^2 + \gamma^2}\,\|e\|_2^2.$$
- Với $r_2(e)$: sử dụng bất đẳng thức giải tích cơ bản $|e_\theta - \sin e_\theta| \le \frac{|e_\theta|^3}{6} \le \frac{r_{\mathcal{U}}}{6}e_\theta^2 \le \frac{r_{\mathcal{U}}}{6}\|e\|_2^2$ với mọi $\|e\|_2 < r_{\mathcal{U}}$, ta có:
  $$\|r_2(e)\|_2 = v_r\sqrt{1 + k_3^2}\,|e_\theta - \sin e_\theta| \le \frac{v_r r_{\mathcal{U}}\sqrt{1 + k_3^2}}{6}\|e\|_2^2.$$
Áp dụng bất đẳng thức tam giác, với mọi $e \in B_{r_{\mathcal{U}}}$:
$$\|r(e)\|_2 \le \|r_1(e)\|_2 + \|r_2(e)\|_2 \le K\|e\|_2^2, \qquad K := \sqrt{\beta^2 + \gamma^2} + \frac{v_r r_{\mathcal{U}}\sqrt{1 + k_3^2}}{6} > 0. \tag{4.9}$$

#### Bước 3: Đạo hàm $\dot V_L(e)$ và bán kính ổn định chặt $r^*$
Tính đạo hàm $\dot V_L(e)$ dọc theo quỹ đạo của (4.1) trên $B_{r_{\mathcal{U}}}$:
$$\begin{aligned}
\dot V_L(e) &= (Ae + r(e))^\top P e + e^\top P (Ae + r(e)) \\
&= e^\top (A^\top P + P A) e + 2 e^\top P r(e) \\
&= -\|e\|_2^2 + 2 e^\top P r(e).
\end{aligned}$$
Áp dụng bất đẳng thức Cauchy–Schwarz và (4.9):
$$2 e^\top P r(e) \le 2\|P\|_2 \|e\|_2 \|r(e)\|_2 \le 2\|P\|_2 K \|e\|_2^3.$$
Chọn bán kính:
$$r_{\rm quad} := \frac{1}{4\|P\|_2 K} > 0, \qquad r^* := \min\!\left(r_{\mathcal{U}},\, r_{\rm quad}\right) > 0. \tag{4.10}$$
Khi đó, với mọi $e \in B_{r^*} = \{e \in \mathbb{R}^3 : \|e\|_2 < r^*\}$, ta có $2\|P\|_2 K \|e\|_2 \le \frac{1}{2}$, suy ra:
$$\dot V_L(e) \le -\|e\|_2^2 + \frac{1}{2}\|e\|_2^2 = -\frac{1}{2}\|e\|_2^2 < 0 \quad \forall e \in B_{r^*} \setminus \{0\}. \tag{4.11}$$

#### Bước 4: Tập mức dưới bất biến dương (Positively Invariant Sublevel Set) và chặn hội tụ mũ
Chọn mức năng lượng:
$$c^* := \lambda_{\min}(P) (r^*)^2 > 0, \qquad \Omega_{c^*} := \left\{ e \in \mathbb{R}^3 : V_L(e) \le c^* \right\}. \tag{4.12}$$
Với mọi $e \in \Omega_{c^*}$ (hay nghiêm ngặt hơn $V_L(e) < c^*$), theo (4.7) ta có:
$$\lambda_{\min}(P)\|e\|_2^2 \le V_L(e) < c^* = \lambda_{\min}(P)(r^*)^2 \implies \|e\|_2 < r^* \implies e \in B_{r^*} \subset \mathcal{U}.$$
Trên toàn bộ $\Omega_{c^*}$, $\dot V_L(e) \le -\frac{1}{2}\|e\|_2^2 \le 0$, nên mọi quỹ đạo xuất phát tại $e(0) \in \Omega_{c^*}$ không bao giờ rời khỏi $\Omega_{c^*}$ với mọi $t \ge 0$ ($\Omega_{c^*}$ là tập compact bất biến dương). Đặc biệt, mọi trạng thái đầu thỏa mãn:
$$\|e(0)\|_2 < r_{\rm in} := \sqrt{\frac{\lambda_{\min}(P)}{\lambda_{\max}(P)}}\,r^*$$
đều kéo theo $V_L(e(0)) \le \lambda_{\max}(P)\|e(0)\|_2^2 < \lambda_{\min}(P)(r^*)^2 = c^*$, tức là $e(0) \in \Omega_{c^*}$.

Từ (4.7) và (4.11), trên $\Omega_{c^*}$ ta có bất đẳng thức vi phân tuyến tính:
$$\dot V_L(e(t)) \le -\frac{1}{2}\|e(t)\|_2^2 \le -\frac{1}{2\lambda_{\max}(P)} V_L(e(t)).$$
Giải bất đẳng thức vi phân này theo bổ đề so sánh (Comparison Lemma) cho mọi $t \ge 0$:
$$V_L(e(t)) \le V_L(e(0)) e^{-\frac{t}{2\lambda_{\max}(P)}}.$$
Kết hợp với $\lambda_{\min}(P)\|e(t)\|_2^2 \le V_L(e(t))$ và $V_L(e(0)) \le \lambda_{\max}(P)\|e(0)\|_2^2$, ta thu được chặn hội tụ mũ tường minh cho toàn bộ vector sai số $e(t) = [e_x(t), e_y(t), e_\theta(t)]^\top$:
$$\|e(t)\|_2 \le \sqrt{\frac{\lambda_{\max}(P)}{\lambda_{\min}(P)}}\,\|e(0)\|_2 \exp\!\left(-\frac{t}{4\lambda_{\max}(P)}\right) \quad \forall t \ge 0,\; \forall e(0) \in \Omega_{c^*}. \tag{4.13}$$
Điều này hoàn tất chứng minh chặt chẽ 100% cho Mệnh đề trong Mục III-C của `BSMC_v6`. $\blacksquare$

### Bảng 2: Kết quả tính toán định lượng các tham số Routh–Hurwitz và Lyapunov $V_L$ cho các bộ gain trong bài báo

| Đại lượng | Sim Circle BSMC (Bảng III) | Sim Circle Backstepping (Bảng III) | Hardware Circle BSMC (Bảng XI) | Sim Square BSMC – Cạnh thẳng ($\omega_r=0$, Bảng IV) |
| :--- | :--- | :--- | :--- | :--- |
| $(v_r\text{ [m/s]},\, \omega_r\text{ [rad/s]})$ | $(0.108,\, 0.108)$ | $(0.108,\, 0.108)$ | $(0.108,\, 0.108)$ | $(0.100,\, 0.000)$ |
| $(\alpha,\, \beta,\, \gamma)$ | $(0.440282,\, 1.560702,\, 0.592723)$ | $(0.350000,\, 1.388275,\, 0.506509)$ | $(1.187000,\, 0.519225,\, 0.389733)$ | $(0.841271,\, 3.571511,\, 1.791414)$ |
| $(a_1,\, a_2,\, a_3)$ | $(1.033004,\, 0.441185,\, 0.081126)$ | $(0.856509,\, 0.338876,\, 0.058385)$ | $(1.576733,\, 0.530354,\, 0.071108)$ | $(2.632685,\, 1.864215,\, 0.300461)$ |
| Định thức Routh $a_1 a_2 - a_3$ | **$+0.374620 > 0$** | **$+0.231866 > 0$** | **$+0.765118 > 0$** | **$+4.607431 > 0$** |
| Trị riêng $\lambda(A)$ | $-0.4554,\; -0.2888 \pm 0.3078i$ | $-0.3666,\; -0.2450 \pm 0.3151i$ | $-1.1777,\; -0.1995 \pm 0.1434i$ | $-1.5629,\; -0.8413,\; -0.2285$ |
| $\lambda_{\min}(P),\; \lambda_{\max}(P) = \|P\|_2$ | $0.786349,\; 14.200716$ | $0.913958,\; 14.761774$ | $0.424057,\; 10.324272$ | $0.285352,\; 12.757014$ |
| Bán kính miền trơn $r_{\mathcal{U}}$ | $0.095498$ | $0.095498$ | $0.060491$ | $0.133315$ |
| Hằng số phần dư bậc hai $K$ | $1.677707$ | $1.486032$ | $0.652975$ | $3.998508$ |
| Bán kính Lyapunov $r^* = \min(r_{\mathcal{U}}, \frac{1}{4\|P\|_2 K})$ | $0.010493$ | $0.011397$ | $0.037084$ | $0.004902$ |
| Hệ số khuếch đại $\sqrt{\lambda_{\max}(P)/\lambda_{\min}(P)}$ | $4.2496$ | $4.0189$ | $4.9342$ | $6.6863$ |
| Tốc độ suy giảm bảo đảm $\frac{1}{4\lambda_{\max}(P)}$ [$\text{s}^{-1}$] | $0.017605$ | $0.016936$ | $0.024215$ | $0.019597$ |

---

## 5. Đánh Giá Điều Kiện Hệ Số $K_{s2}$ So Với Tuyên Bố Trượt / Tiến Tới Mặt Trượt (Sliding / Reaching Claim)

Một câu hỏi cốt lõi của nhiệm vụ kiểm toán là: *"Liệu có thiếu điều kiện ràng buộc nào lên hệ số $K_{s2}$ hay không, hay vấn đề thực sự nằm ở một tuyên bố trượt/tiến tới mặt trượt (sliding/reaching claim) không có cơ sở?"*

### 5.1. Có thiếu điều kiện ràng buộc lên $K_{s2}$ đối với tính ổn định cục bộ không?
**Trả lời: KHÔNG.**  
Trong chứng minh ổn định mũ cục bộ (Mục 4):
- Với mọi $k_1, k_2, k_3, c, \phi_1, \phi_2 > 0$, $v_r > 0$, và **mọi $K_{s1} \ge 0, K_{s2} \ge 0$ bất kỳ**, các hệ số $\alpha = k_1 + K_{s1}/\phi_1$, $\beta = v_r k_2 + K_{s2}c/\phi_2$, và $\gamma = v_r k_3 + K_{s2}/\phi_2$ đều dương thực sự.
- Thậm chí khi tăng $K_{s2} > 0$, cả $\beta$ và $\gamma$ đều tăng lên so với bộ điều khiển Backstepping danh định ($K_{s2}=0$), làm tăng cả $a_1, a_2, a_3$ lẫn biên độ dương của $a_1 a_2 - a_3 = \alpha\gamma(\alpha+\gamma) + \gamma v_r\beta + \alpha\omega_r^2$.
- Không có bất kỳ ngưỡng trên hay ngưỡng dưới ẩn nào của $K_{s2}$ bị bỏ sót trong định lý ổn định mũ cục bộ của hệ liên tục lý tưởng. (Lưu ý duy nhất là khi $K_{s2}/\phi_2$ lớn hơn, bán kính không bão hòa lệnh $r_{\text{clip},\omega} = \frac{\omega_{\max}-|\omega_r|}{\sqrt{\beta^2+\gamma^2}}$ sẽ thu hẹp lại theo tỷ lệ nghịch, điều đã được tính đến trong định nghĩa miền lân cận $\mathcal{U}$).

### 5.2. Có tồn tại điều kiện chọn $K_{s2} > 0$ nào giúp $\dot V_0 \le 0$ trên một lân cận mở quanh gốc không?
**Trả lời: KHÔNG.**  
Như đã chứng minh tại Mục 3.1, trong biểu thức $\dot V_0$:
$$\dot V_0 = -k_1 e_x^2 - K_{s1}e_x\operatorname{sat}(e_x/\phi_1) - \frac{v_d k_3}{k_2}\sin^2 e_\theta - \frac{K_{s2}}{k_2}\sin e_\theta \operatorname{sat}\!\left(\frac{e_\theta + c e_y}{\phi_2}\right),$$
nếu xét đường thẳng $e_x = 0$ và $e_\theta = -\frac{c}{2} e_y$ với $e_y \to 0^+$ (hoặc $0^-$), ta có $e_\theta + c e_y = \frac{c}{2}e_y = -e_\theta$, nên gần gốc tọa độ:
$$\dot V_0 \approx -\frac{v_d k_3}{k_2} e_\theta^2 + \frac{K_{s2}}{k_2\phi_2} e_\theta^2 = \frac{1}{k_2}\left(\frac{K_{s2}}{\phi_2} - v_d k_3\right) e_\theta^2.$$
Ngay cả khi chọn $\frac{K_{s2}}{\phi_2} < v_d k_3$, ta chỉ cần chọn $e_\theta = -\varepsilon e_y$ với $0 < \varepsilon < \frac{K_{s2}c}{\phi_2 v_d k_3 + K_{s2}}$ thì gần gốc tọa độ:
$$\dot V_0 \approx \frac{\varepsilon e_y^2}{k_2}\left[\frac{K_{s2}(c - \varepsilon)}{\phi_2} - v_d k_3 \varepsilon\right] > 0!$$
Nói cách khác, **không tồn tại bất kỳ điều kiện chọn $K_{s2} > 0$ nào** có thể cứu vãn tính nửa xác định âm của $\dot V_0$ trong một lân cận mở chứa gốc tọa độ, bởi vì $\sin^2 e_\theta$ triệt tiêu bậc hai khi $e_\theta \to 0$ trong khi $\sin e_\theta \cdot c e_y$ chỉ triệt tiêu bậc một theo $e_\theta$.

### 5.3. Tại sao BSMC không phải là bộ điều khiển trượt thực thụ (True Sliding Mode Control) trên mặt $\sigma_2 = e_\theta + c e_y = 0$?
Đạo hàm thời gian thực sự của biến kết hợp $\sigma_2 = e_\theta + c e_y$ (bên ngoài điểm cắt nhánh) dọc theo nghiệm của hệ động học sai số (9) là:
$$\begin{aligned}
\dot\sigma_2 &= \dot e_\theta + c \dot e_y = (\omega_d - \omega) + c(-\omega e_x + v_d\sin e_\theta) \\
&= \omega_d + c v_d\sin e_\theta - (1 + c e_x)\omega.
\end{aligned} \tag{5.1}$$
Đối chiếu (5.1) với hai bộ điều khiển trong bài báo:
1. **Benchmark SMC số (Phương trình (23)–(26) trong `BSMC_v6` / `\eqref{eq:smc_w}`–`\eqref{eq:smc_v}` trong `control.tex`):**  
   Với $s_2 = \operatorname{atan2}(\sin(e_\theta + \lambda_2 e_y), \cos(e_\theta + \lambda_2 e_y))$, phương trình (24) viết đúng $\dot s_2 = \omega_d + \lambda_2 v_d\sin e_\theta - (1 + \lambda_2 e_x)\omega$. Để áp đặt luật tiến tới mặt trượt (reaching law) $\dot s_2 = -K_{s2}\operatorname{sat}(s_2/\phi_2)$, bộ điều khiển SMC số **bắt buộc phải chia cho mẫu số $D = 1 + \lambda_2 e_x$** và phải đưa $\omega_c^{\rm SMC} e_y$ vào kênh vận tốc dài $v_c^{\rm SMC}$ để khử nhiễu chéo:
   $$\omega_c^{\rm SMC} = \frac{\omega_d + \lambda_2 v_d\sin e_\theta + K_{s2}\operatorname{sat}(s_2/\phi_2)}{1 + \lambda_2 e_x}.$$
   Khi đó (nếu $|D| \ge 0.25$ không bị kẹp và lệnh không bão hòa), ta thực sự có $\dot s_2 = -K_{s2}\operatorname{sat}(s_2/\phi_2)$, nên $s_2 \dot s_2 = -K_{s2} s_2 \operatorname{sat}(s_2/\phi_2) \le 0$.
2. **Bộ điều khiển BSMC (Phương trình (14)–(15) trong `BSMC_v6`):**  
   BSMC chỉ cộng trực tiếp $K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2)$ vào luật góc Backstepping danh định mà không chia cho $(1 + c e_x)$ và không khử các hạng danh định theo $\sigma_2$. Nếu thay $\omega = \omega_c$ từ (15) vào (5.1), đạo hàm của $\sigma_2$ dưới tác dụng của BSMC là:
   $$\dot\sigma_2 = \omega_d + c v_d\sin e_\theta - (1 + c e_x)\left[\omega_d + v_d(k_2 e_y + k_3\sin e_\theta) + K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2)\right]$$
   $$= -c e_x \omega_d + v_d(c - k_3 - c k_3 e_x)\sin e_\theta - (1 + c e_x) v_d k_2 e_y - (1 + c e_x) K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2). \tag{5.2}$$
   Rõ ràng từ (5.2), tích $\sigma_2 \dot\sigma_2$ **không hề xác định âm**, và mặt $\sigma_2 = 0$ **không phải là một đa tạp trượt bất biến (invariant sliding manifold)**.

**Kết luận Mục 5:** Vấn đề hoàn toàn không phải là thiếu điều kiện chọn $K_{s2}$, mà là: nếu bất kỳ văn bản nào gọi BSMC là bộ điều khiển trượt thỏa mãn điều kiện tiến tới mặt trượt $\sigma_2 \dot\sigma_2 \le 0$ thì đó là **tuyên bố không có cơ sở (unsupported sliding/reaching claim)**. Đáng ghi nhận là cả `control.tex` và `BSMC_v6` đều đã sửa tên phương pháp thành *"Backstepping Control with Sliding-Mode-Inspired Compensation"* (Bù lấy cảm hứng từ chế độ trượt) và khẳng định rõ tại trang 3 `BSMC_v6`: *"Saturation softens discontinuous sign switching inside a boundary layer; it does not itself establish finite-time reaching or eliminate actuator oscillation."*

---

## 6. Phân Biệt Rạch Ròi Giữa Mô Hình Lý Tưởng và Các Điều Kiện Triển Khai Thực Tế

Để đảm bảo tính trung thực học thuật tuyệt đối, báo cáo kiểm toán tách biệt rõ phạm vi hiệu lực của chứng minh Lyapunov lý tưởng với các yếu tố trong mô phỏng số và thực nghiệm phần cứng (dựa trên các số liệu và mã nguồn thực tế có trong kho lưu trữ, tuyệt đối không suy diễn bằng chứng ngoài hồ sơ):

### 6.1. Quỹ đạo tham chiếu: Hằng số so với Biến thiên theo thời gian / Không trơn
- **Phạm vi của chứng minh Lyapunov (`BSMC_v6` Mục III-C):** Chỉ chứng minh cho vận tốc tham chiếu hằng số $v_d(t) \equiv v_r > 0$ và $\omega_d(t) \equiv \omega_r$ (áp dụng cho đường tròn tốc độ hằng số sau giai đoạn ramp hoặc đoạn thẳng tốc độ hằng số).
- **Giai đoạn khởi động (Startup ramp):** Trên đường tròn (Phương trình (31) `BSMC_v6`, [simulation_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/simulation_protocol.tex#L4-L6)), $v_d(t) = R\Omega\min(t/2, 1)$ bắt đầu từ $v_d(0) = 0\text{ m/s}$ trong 2 giây đầu. Tại $t = 0$, $v_d(0) = 0$ làm cho $\beta(0) = K_{s2}c/\phi_2$ và hạng $a_{23} = v_d(0) = 0$ trong ma trận $A(t)$, nên tại đúng thời điểm $t=0$ sai số ngang $e_y$ mất khả năng điều khiển tức thời (uncontrollable at zero forward speed).
- **Quỹ đạo hình số 8 (Figure-eight – Phương trình (32) `BSMC_v6`):** Độ cong và $\omega_d(t)$ biến thiên liên tục theo thời gian (với ramp 12 giây). Hệ sai số là hệ tuyến tính biến thiên theo thời gian (LTV) quanh gốc $\dot e = A(t)e + r(t,e)$; tính Hurwitz tại từng thời điểm đóng băng (frozen-time Hurwitz) của $A(t)$ không tự động suy ra ổn định mũ nếu không có chặn tốc độ biến thiên $|\dot\omega_d(t)|, |\dot v_d(t)|$.
- **Quỹ đạo hình vuông (Square):** Tại 4 đỉnh góc vuông, góc hướng tham chiếu $\theta_d$ nhảy bậc $90^\circ$ (bất liên tục), gây ra bước nhảy tức thời cho $e_\theta$ và đẩy trạng thái ra ngoài vùng tuyến tính $\mathcal{U}$. Do đó hình vuông chỉ là bài kiểm tra ứng suất chuyển góc (corner-negotiation stress test), không thuộc phạm vi của định lý ổn định cục bộ.

### 6.2. Thực thi lý tưởng thời gian liên tục so với Hệ lấy mẫu rời rạc và Bộ ước lượng EKF
- **Chứng minh lý tưởng:** Giả thiết đo chính xác $(x,y,\theta)$ tức thời và bộ điều khiển tác động liên tục theo thời gian.
- **Mô phỏng số (`BSMC_v6` Mục IV-C, trang 4–5; [build_assets.py](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/analysis/build_assets.py#L43-L68)):**
  - Bước tích phân hệ động lực học: $\Delta t = 0.005\text{ s}$ ($200\text{ Hz}$).
  - Chu kỳ tính toán bộ điều khiển: $T_c = 0.040\text{ s}$ ($25\text{ Hz}$, giữ bậc không ZOH giữa các lần cập nhật).
  - Chu kỳ cơ cấu chấp hành và cảm biến: $T_a = 0.050\text{ s}$, $T_s = 0.050\text{ s}$ ($20\text{ Hz}$).
  - Bộ điều khiển trong mô phỏng không dùng trạng thái thật $(x,y,\theta)$ mà dùng **trạng thái ước lượng từ bộ lọc EKF 5 trạng thái** $[\hat x, \hat y, \hat\theta, \hat v, \hat\omega]^\top$ chịu nhiễu đo camera ($\sigma_x=\sigma_y=0.06\text{ m}, \sigma_\theta=3^\circ$), xác suất mất mẫu camera $0.005$, xác suất ngoại lai $0.002$, và nhiễu vận tốc encoder ($\sigma_v=0.010\text{ m/s}, \sigma_\omega=0.030\text{ rad/s}$). Điều này được xác nhận trực tiếp tại dòng 61–62 của [build_assets.py](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/analysis/build_assets.py#L61-L62) (`est = r['estimate']`).
- **Thực nghiệm phần cứng (`BSMC_v6` Mục VI, trang 10–11; [experimental_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/experimental_protocol.tex#L18-L75)):**
  - Cấu trúc 2 tầng: PC chạy ROS 2 (tạo quỹ đạo, EKF, bộ điều khiển vòng ngoài ở chu kỳ $0.04\text{ s}$), truyền lệnh qua cầu không dây ESP32/ESP-NOW xuống vi điều khiển STM32F411 chạy vòng kín PID tốc độ bánh xe ở tần số danh định $20\text{ Hz}$.
  - Camera gắn trần chụp AprilTag ($0.150\text{ m}$) vừa cấp phép đo cho EKF trong vòng phản hồi, vừa được dùng để tính sai số đánh giá (với độ trễ tuổi mẫu tối đa $\le 0.30\text{ s}$), nên không phải là hệ đo kiểm chứng độc lập (not independent ground truth).

### 6.3. Bão hòa (Saturation), Bọc góc (Wrapping) và Các thành phần phụ trợ trong mã phần cứng
- **Bọc góc $\bar\sigma_2$:** Trong mô phỏng số, $\bar\sigma_2 = \operatorname{atan2}(\sin(e_\theta + c e_y), \cos(e_\theta + c e_y))$ được bọc vào $[-\pi, \pi]$ trước khi chia cho $\phi_2$. Ngược lại, trong mã nguồn phần cứng hiện có (`bsmc_circle`, được ghi nhận tại `BSMC_v6` trang 3 cột trái và trang 11 Mục VI-B), biến kết hợp $\sigma_2 = e_\theta + c e_y$ **không được bọc góc** trước khi đưa vào hàm $\operatorname{sat}$. Hai biểu thức này đồng nhất khi $|\sigma_2| < \pi$ (nên có cùng tuyến tính hóa cục bộ tại $e=0$), nhưng khác nhau khi sai số lớn làm $|\sigma_2| > \pi$.
- **Giới hạn cắt lệnh cuối cùng (Command clipping):** Mọi bộ điều khiển đều bị cắt ngưỡng đầu ra tại $0 \le v_{\rm cmd} \le 0.18\text{ m/s}$ (riêng hình vuông dùng $0.02 \le v_{\rm cmd} \le 0.18\text{ m/s}$) và $|\omega_{\rm cmd}| \le 0.85\text{ rad/s}$. Khi sai số khởi động hoặc nhiễu lớn làm lệnh chạm ngưỡng này, phản hồi vòng kín bị bão hòa và nằm ngoài miền hiệu lực $\mathcal{U}$ của chứng minh Lyapunov cục bộ.
- **Các hiệu chỉnh phụ trợ trên phần cứng (`BSMC_v6` trang 11, Mục VI-B; [experimental_protocol.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/experimental_protocol.tex#L47-L67)):**
  - Mã `bsmc_circle` trên phần cứng còn chứa: vùng chết sai số (error deadbands), khâu tích phân sai số góc hướng bị chặn (bounded yaw-error integral), hiệu chỉnh vị trí hướng kính theo ramp (ramped radial-position correction), hiệu chỉnh bán kính theo tỷ số $v/\omega$ đo được, và giới hạn tốc độ bánh xe.
  - Hồ sơ phần cứng mang nhãn $\text{SMC}_{\rm H}$ có $k_1 = k_2 = k_3 = 0, K_{s1}=0.024, K_{s2}=0.050$ (Bảng XI `BSMC_v6`) và thiếu mã nguồn `smc_circle` đã triển khai thực tế trong kho lưu trữ, nên **không tương đương** với bộ điều khiển SMC số tại Phương trình (25)–(26).

### 6.4. Giả thiết động lực học cơ cấu chấp hành (Actuator Dynamics), Tải trọng và Nhiễu
- **Chứng minh lý tưởng:** Giả thiết $v \equiv v_c$ và $\omega \equiv \omega_c$ tức thời (bỏ qua quán tính thân xe, quán tính tải và trễ vòng vận tốc).
- **Mô hình động lực học và servo trong mô phỏng (`BSMC_v6` Phương trình (6), (28)–(30); [model.tex](file:///D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/paper/sections/model.tex#L79-L96)):**
  - Động lực học tại trung điểm trục bánh xe $O$ với khối lượng tổng $m = m_0 + \Delta m$, mô men quán tính $J_O = J_0 + J_p + \Delta m d^2$, và độ lệch trọng tâm tổng $(a,b)$:
    $$\begin{bmatrix} m & -mb \\ -mb & J_O \end{bmatrix} \begin{bmatrix} \dot v \\ \dot\omega \end{bmatrix} + \begin{bmatrix} -m a \omega^2 \\ m a v \omega \end{bmatrix} = \begin{bmatrix} F \\ \tau_O \end{bmatrix}.$$
  - Cơ cấu chấp hành được mô hình hóa bằng bộ servo lực/mô-men tương đương:
    $$F = m_0 k_{v0}(g_v v_{\rm cmd} - v) - F_r, \qquad \tau_O = J_0 k_{\omega 0}(g_\omega \omega_{\rm cmd} - \omega), \qquad F_r = \mu \Delta m g \tanh(v/0.01),$$
    với $k_{v0} = 3.38\text{ s}^{-1}, k_{\omega 0} = 1.56\text{ s}^{-1}, g_v = 0.98, g_\omega = 0.96, \mu = 0.01$.
  - **Hệ quả quan trọng đối với hệ kín:** Vì $g_v = 0.98 \ne 1$ và $g_\omega = 0.96 \ne 1$ (cùng với lực cản lăn $F_r$, các số hạng ghép ly tâm/Coriolis $-ma\omega^2, mav\omega$ khi tải đặt lệch tâm $d_x = 5\text{ cm}$, và nhiễu gia tốc cộng thêm gồm thiên lệch $0.004\text{ m/s}^2$, $0.012\text{ rad/s}^2$ cùng thành phần điều hòa), vận tốc thực $(v, \omega)$ luôn có độ lệch xác lập và độ trễ pha hữu hạn so với $(v_{\rm cmd}, \omega_{\rm cmd})$. Khi tải $\Delta m$ tăng từ $0$ lên $1.5\text{ kg}$, băng thông hiệu dụng của vòng vận tốc suy giảm theo tỷ lệ $k_v = k_{v0}m_0/m$ và $k_\omega = k_{\omega 0}J_0/J_O$.

---

## 7. Đề Xuất Bộ Điều Khiển Thay Thế (Gắn Nhãn Rõ: Đề Xuất Mới Cần Xác Thực Mới)

> **CẢNH BÁO HỌC THUẬT (MANDATORY LABEL):**  
> Các cấu trúc điều khiển dưới đây là **ĐỀ XUẤT LÝ THUYẾT MỚI (NEW PROPOSALS REQUIRING NEW VALIDATION)** nhằm minh họa cách khôi phục chứng minh Lyapunov toàn cục/bán toàn cục hoặc luật trượt chính xác nếu nhóm tác giả muốn thay đổi thuật toán trong tương lai. Chúng **KHÔNG PHẢI** là thuật toán BSMC đã được chạy trong 21 kịch bản mô phỏng và 21 lần chạy thực nghiệm của bài báo hiện tại, và **tuyệt đối không được dùng** để giải thích dữ liệu đã lưu nếu không thực hiện mô phỏng và thực nghiệm lại từ đầu.

1. **Phương án Đề xuất Mới 1 (Sửa đổi hạng bù góc để tương thích trực tiếp với ứng viên $V_0$ của Kanayama):**  
   Nếu muốn giữ nguyên hàm ứng viên $V_0 = \frac{1}{2}(e_x^2 + e_y^2) + \frac{1-\cos e_\theta}{k_2}$ và có $\dot V_0 \le 0$ trên toàn miền $e_\theta \in (-\pi, \pi)$ mà không bị đảo dấu bởi $e_y$, hạng bù góc phải chọn biến trượt thuần túy theo góc hướng $\sigma_2^{\rm new} = e_\theta$ (hoặc $\sin e_\theta$):
   $$\omega_c^{\rm new,1} = \omega_d + v_d(k_2 e_y + k_3\sin e_\theta) + K_{s2}\operatorname{sat}(e_\theta/\phi_2).$$
   Khi đó $-\frac{K_{s2}}{k_2}\sin e_\theta \operatorname{sat}(e_\theta/\phi_2) \le 0$ với mọi $e_\theta \in [-\pi, \pi]$. Tuy nhiên, phương án này làm mất tác dụng tăng độ cứng phục hồi ngang trực tiếp $\frac{K_{s2}c}{\phi_2}e_y$ của biến kết hợp $\sigma_2 = e_\theta + c e_y$.
2. **Phương án Đề xuất Mới 2 (Thiết kế Backstepping–SMC kết hợp dùng biến góc ảo $\theta_e^* = -\arctan(c v_d e_y)$):**  
   Nếu muốn đưa $e_y$ vào mặt trượt $\sigma_2$ đồng thời bảo toàn chứng minh Lyapunov phi tuyến chặt, phải định nghĩa sai số góc ảo thông qua phép đổi biến Backstepping chuẩn (tương tự Jiang & Nijmeijer [2]) và bù đạo hàm của biến ảo $\dot\theta_e^*$ trong lệnh $\omega_c$. Phương án này làm thay đổi hoàn toàn công thức điều khiển, cần tính đạo hàm $\dot e_y$ (hoặc chia cho $1 + c e_x$ như benchmark SMC số ở Phương trình (25)–(26)) và bắt buộc phải xác thực lại bằng mô phỏng cũng như thực nghiệm mới.

**Khuyến nghị cho bài báo hiện tại (`BSMC_v6`):**  
Không cần và không nên thay đổi luật điều khiển BSMC đã triển khai. Cách xử lý trong `BSMC_v6` (giữ nguyên luật BSMC (14)–(16), chỉ rõ tại Phương trình (17) rằng $V_0$ không cho chứng chỉ nửa xác định âm toàn cục vì $e_y$ nằm trong $\sigma_2$, và chứng minh ổn định mũ cục bộ chặt chẽ bằng hàm Lyapunov toàn phương $V_L = e^\top P e$ tại Mục III-C) là **hoàn toàn trung thực, chính xác về toán học và nhất quán 100% với dữ liệu đã lưu**.

---

## 8. Đánh Giá Độ Bất Định và Các Điểm Chưa Đầy Đủ Trong Hồ Sơ (Uncertainty & Limitations Audit)

1. **Chứng minh trong `BSMC_v6` là đúng nhưng trình bày tóm tắt:** Mục III-C của `BSMC_v6` đã nêu đúng ma trận $A$, đa thức đặc trưng $p(\lambda)$, điều kiện Routh–Hurwitz $a_1 a_2 - a_3 > 0$ và bất đẳng thức $\dot V_L \le -\frac{1}{2}\|e\|_2^2$, nhưng chưa viết tường minh biểu thức giải tích của vector phần dư $r(e)$, hằng số $K$, và bán kính miền bất biến $\Omega_{c^*}$. Toàn bộ các đại lượng này đã được dẫn xuất đầy đủ tại Mục 4 của báo cáo này để sẵn sàng đưa vào tài liệu giải trình chi tiết (Stage 2).
2. **Sự khác biệt giữa `control.tex` và `BSMC_v6_content_revised.pdf`:** Тệp `control.tex` trong thư mục `revision_20261107_separated` vẫn còn giữ đoạn hoàn thành bình phương (dòng 45–55) và chưa có Mục III-C (chứng minh ổn định mũ cục bộ). Nếu nhóm tác giả biên dịch từ `control.tex` cũ thì sẽ thiếu chứng minh chặt chẽ đã có trong `BSMC_v6_content_revised.pdf`.
3. **Bất định về mã nguồn phần cứng và mô phỏng:**
   - Tệp `matlab_sim/simulate_paper_case.m` (được nhắc tới trong `README_VI.md` dòng 66) không nằm trong gói `revision_20261107_separated` hiện tại và được ghi nhận là thiếu đoạn khởi tạo biến trước vòng lặp; việc kiểm toán số liệu mô phỏng dựa trên tệp lịch sử trạng thái đã lưu (`robustness_results.mat` / các bảng CSV).
   - Mã nguồn triển khai thực tế của nhánh `smc_circle` trên phần cứng ($\text{SMC}_{\rm H}$) và một số thông số phụ trợ không có trong kho lưu trữ, nên không thể kiểm tra tương đương mã nguồn giữa $\text{SMC}_{\rm H}$ và công thức lý thuyết.
   - Mô men quán tính thực của robot ($J_0$) và tải ($J_p$) trên phần cứng chưa được đo thực nghiệm (trong CSV phần cứng các cột `base_jz_kg_m2` và `total_jz_kg_m2` để trống `NaN`); các giá trị hình chữ nhật đồng nhất trong Bảng I–II chỉ là giả thiết mô phỏng.
   - Mỗi ô thử tải chỉ có 1 lần chạy (1 seed trong mô phỏng, 1 lần chạy 3 vòng liên tiếp trên phần cứng), và tải được gắn cố định trước khi chạy (không có thử nghiệm thay đổi tải đột ngột khi đang chuyển động).
