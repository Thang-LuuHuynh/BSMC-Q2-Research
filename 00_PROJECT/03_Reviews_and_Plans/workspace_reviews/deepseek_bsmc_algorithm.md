# Audit độc lập thuật toán BSMC: hạng \(K_{s2}\), Lyapunov và giới hạn của chứng minh

**Người audit:** DeepSeek (worker độc lập, Orca task `task_9dde8ecd2ba0`)  
**Ngày:** 2026-11-17  
**Nguồn chính:** `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf`, các phương trình (8)–(26).  
**Nguồn đối chiếu:** `12thang11/revision_20261107_separated/paper/sections/control.tex`, `protocol.tex`, `experimental_protocol.tex`.  
**AGENTS.md:** đã tìm ở workspace, các thư mục cha của `D:/AA1-phanmeM/orca/test1`, `C:/Users/luuth`, `C:/Users/luuth/.codex`, `C:/Users/luuth/.claude` — **không có file AGENTS.md nào**. Vì vậy audit này tuân theo yêu cầu trực tiếp của task.  
**Tính độc lập:** toàn bộ suy dẫn dưới đây được làm trước khi đọc bất kỳ báo cáo Anti/Codex nào; các file `anti_v6_review.md`, `codex_bsmc_independent.md` không được mở. Không sửa file gốc; chỉ tạo file này và các script kiểm tra tạm trong workspace.

---

## 0. Tóm tắt điều hành (TL;DR)

1. **Phương trình (17) là đúng.** Đạo hàm chính xác của \(V_0\) dưới luật bù (14)–(15), trong mô hình động học lý tưởng, là
   \[
   \dot V_0=-k_1e_x^2-\frac{v_dk_3}{k_2}\sin^2e_\theta
   -K_{s1}e_x\operatorname{sat}(e_x/\phi_1)
   -\frac{K_{s2}}{k_2}\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2).
   \]
   Các số hạng \( \omega_c e_x e_y\) triệt tiêu chính xác; không có xấp xỉ nào ở bước này.

2. **Hạng \(K_{s2}\) đúng là bất định dấu và có thể dương.** Khi \(\sin e_\theta\) và \(\operatorname{sat}(\bar\sigma_2/\phi_2)\) ngược dấu, số hạng cuối dương, tức làm \(V_0\) có thể tăng cục bộ. Đã tìm **phản ví dụ số** ngay trong vùng \(|e_x|<\phi_1,|\sigma_2|<\phi_2\) mà chứng minh dùng: với gain vòng tròn mô phỏng, tại \(e=(0,-0.1,0.001)\) có \(\dot V_0=+1.295\times10^{-6}>0\) và \(|\sigma_2|=0.199<\phi_2=0.21354\). Vì vậy **\(V_0\) không phải hàm Lyapunov của vòng có bù**.

3. **Nhưng điều đó không làm bộ điều khiển mất ổn định địa phương.** Ma trận tuyến tính hóa \(A\) ở (19) là đúng; đa thức đặc trưng và điều kiện Routh–Hurwitz (20)–(21) là đúng; chứng minh với \(V_L=e^\top P e\) ở (22) là hợp lệ dưới các giả thiết đã nêu. Hạng \(K_{s2}\) không phá chứng minh địa phương: nó đi vào \(\beta,\gamma\) với dấu dương, không làm mất ổn định; trong dải gain đã khảo sát nó còn làm mode chậm bớt âm.

4. **Không cần chặn \(K_{s2}\) cho tính ổn định địa phương lý tưởng.** Với mọi \(K_{s2}\ge 0\) hữu hạn, \(A\) vẫn Hurwitz; thậm chí \(a_1a_2-a_3\) là đa thức bậc hai theo \(x=K_{s2}/\phi_2\) với **cả ba hệ số dương**. Chặn \(K_{s2}\) (chính xác hơn: chặn tỉ số \(K_{s2}/\phi_2\), hoặc chặn \(K_{s2}\) theo biên độ cơ cấu chấp hành) chỉ cần cho: (i) ước lượng ultimate boundedness từ \(V_0\) (số dư \(\sim K_{s2}^2\)); (ii) giữ \(\sigma_2\) trong dải tuyến tính/ bão hòa mềm để có một *miền* hút định lượng; (iii) giới hạn vận tốc/gia tốc bánh và tránh limit cycle do bão hòa; (iv) bài toán disturbance rejection/reaching. Đây là các khẳng định khác với “ổn định địa phương”.

5. **Kết luận về “flaw”:** cái sai (nếu có) là **chứng minh dùng \(V_0\) toàn cục**, không phải bộ điều khiển. Bản v6 đã tự nói rõ (17) “is not a global negative-semidefinite certificate” và chỉ tuyên bố ổn định mũ **địa phương**; bản `control.tex` cũng chỉ nói “practical boundedness interpretation rather than an unsupported global asymptotic-stability claim”. Vì vậy, xét theo văn bản v6, không có tuyên bố sai nghiêm trọng; nhưng có các **lỗ hổng trình bày/định lượng** cần siết: ước lượng miền chứng minh nhỏ hơn điều kiện đầu mô phỏng; điều kiện “clipping inactive” đang gánh phần lớn việc thu nhỏ miền; và \(V_L\) không tuần hoàn theo \(e_\theta\) nên không dùng được toàn cục.

6. **Các điểm cần nói rõ trong bản thảo:** (a) giả thiết tham chiếu hằng là thiết yếu cho \(A\) hằng và \(e=0\) là equilibrium; (b) (17) vẫn đúng cho tham chiếu biến thiên, nhưng chứng minh \(P\) hằng thì không; (c) wrap \(\sigma_2\) gây nhảy và **đảo dấu** khi \(|\sigma_2|>\pi\), trong khi hardware dùng \(\sigma_2\) không wrap — hai đường implementation khác nhau toàn cục; (d) clipping cuối làm vector trường không trơn và có thể active ngay trong tập \(|e_x|<\phi_1,|\sigma_2|<\phi_2\) nếu hiểu theo nghĩa tập hợp; (e) không được suy ra code triển khai từ bảng gain: chính PDF nói source `bsmc_circle` có deadband, tích phân sai số góc, hiệu chỉnh bán kính, hiệu chỉnh \(v/\omega\), giới hạn cuối, và không wrap \(\sigma_2\); source `smc_circle` triển khai không có sẵn.

---

## 1. Phạm vi, giả thiết và quy ước

### 1.1. Những gì được kiểm tra

- Các phương trình (8)–(26) của PDF v6: định nghĩa sai số, động học sai số, luật danh định, \(V_0\), luật bù, \(\dot V_0\) chính xác, tuyến tính hóa, Routh–Hurwitz, \(V_L\), và SMC số.
- Đối chiếu với `control.tex` (bản 7-Nov, không có chứng minh \(V_L\)) và các bảng gain trong `protocol.tex`, `experimental_protocol.tex`.
- Kiểm tra số bằng script `_bsmc_check.py` (symbolic + numeric) và `_bsmc_scan2.py` (quét \(K_{s2}\), điều kiện đầu).

### 1.2. Giả thiết toán học (đánh số để không giấu)

- **A1 — Động học lý tưởng:** \(v=v_c\), \(\omega=\omega_c\) tức thì, không trễ servo, không sampling, không nhiễu, không EKF. Đây là giả thiết của Proposition, không phải của robot thật.
- **A2 — Phản hồi pose chính xác:** \(x,y,\theta\) đo chính xác; \(e_x,e_y,e_\theta\) tính đúng theo (8).
- **A3 — Tham chiếu khả vi và “feasible”:** \(\dot x_d=v_d\cos\theta_d\), \(\dot y_d=v_d\sin\theta_d\), \(\dot\theta_d=\omega_d\). Khi đó (9) đúng cho tham chiếu biến thiên; Proposition giới hạn thêm \(v_d=v_r>0,\omega_d=\omega_r\) hằng.
- **A4 — Không cắt nhánh góc:** \(e_\theta\in(-\pi,\pi)\), \(|\sigma_2|<\pi\), và \(\bar\sigma_2=\sigma_2\) trong vùng đang xét.
- **A5 — Không bão hòa biên:** \(|e_x|<\phi_1\), \(|\sigma_2|<\phi_2\), nên \(\operatorname{sat}\) là hàm tuyến tính (trơn) trong vùng.
- **A6 — Clipping cuối không active:** \(v_c,\omega_c\) nằm strict bên trong giới hạn cuối. Đây là giả thiết riêng, không suy ra từ A5.
- **A7 — Gain:** \(k_1,k_2,k_3,c,\phi_1,\phi_2>0\), \(K_{s1},K_{s2}\ge0\), \(v_r>0\).
- **A8 — Bỏ qua động lực học bánh và động lực học thân:** mô hình chỉ là động học sai số (9); không có \(M\dot\nu+\dots\) của mục II-C trong vòng chứng minh.

Nếu bất kỳ giả thiết nào bị vi phạm, kết luận “ổn định mũ địa phương” không còn được bảo đảm bởi chứng minh này — dù robot có thể vẫn chạy tốt trên thực tế.

### 1.3. Quy ước dấu và đơn vị

- \(e_\theta=\theta_d-\theta\) (rad), \(e_x,e_y\) (m), \(c\) (m\(^{-1}\)), \(\sigma_2=e_\theta+ce_y\) (rad), \(\phi_1\) (m), \(\phi_2\) (rad), \(K_{s1}\) (m/s), \(K_{s2}\) (rad/s).
- \(\operatorname{sat}(z)=\max(-1,\min(1,z))\).
- \(\bar\sigma_2=\operatorname{atan2}(\sin\sigma_2,\cos\sigma_2)\in(-\pi,\pi]\).
- \(V_0=\tfrac12(e_x^2+e_y^2)+(1-\cos e_\theta)/k_2\).

---

## 2. Sai số, động học sai số và \(V_0\) danh định

### 2.1. Định nghĩa sai số (8)

\[
e_x=(x_d-x)\cos\theta+(y_d-y)\sin\theta,\quad
e_y=-(x_d-x)\sin\theta+(y_d-y)\cos\theta,
\]
\[
e_\theta=\operatorname{atan2}\!\big(\sin(\theta_d-\theta),\cos(\theta_d-\theta)\big).
\]

Đây là sai số trong hệ thân robot. \(e_\theta\) được wrap về \((-\pi,\pi]\). **Điểm quan trọng:** wrap này là một hàm không trơn tại \(\theta_d-\theta=\pm\pi\); mọi chứng minh Lyapunov dùng \(e_\theta\) như biến thực chỉ đúng trên một nhánh.

### 2.2. Động học sai số (9)

Với A3 và A4, lấy đạo hàm trực tiếp:

\[
\dot e_x=\omega e_y-v+v_d\cos e_\theta,\qquad
\dot e_y=-\omega e_x+v_d\sin e_\theta,\qquad
\dot e_\theta=\omega_d-\omega.
\]

Tôi đã kiểm tra lại từng bước; không có số hạng \(\dot\theta_d\) bị bỏ sót vì nó đã nằm trong \(\omega_d\). Đây là hệ **chính xác** cho mọi tham chiếu khả vi, không chỉ tham chiếu hằng.

### 2.3. Luật danh định (10) và \(V_0\) (11)–(12)

\[
v_c^{\rm BS}=v_d\cos e_\theta+k_1e_x,\qquad
\omega_c^{\rm BS}=\omega_d+v_d(k_2e_y+k_3\sin e_\theta).
\]

Với \(V_0=\tfrac12(e_x^2+e_y^2)+(1-\cos e_\theta)/k_2\), thay \(v=v_c^{\rm BS},\omega=\omega_c^{\rm BS}\):

\[
\dot V_0
=e_x\dot e_x+e_y\dot e_y+\frac{\sin e_\theta}{k_2}\dot e_\theta.
\]

Các số hạng thế năng:

\[
e_x(\omega e_y)+\;e_y(-\omega e_x)=0,
\]
\[
e_y\,v_d\sin e_\theta-\frac{\sin e_\theta}{k_2}\,v_dk_2e_y=0.
\]

Còn lại:

\[
\boxed{\dot V_0=-k_1e_x^2-\frac{v_dk_3}{k_2}\sin^2e_\theta\le0.}
\]

Đây là (12). Lưu ý: \(\dot V_0\) **nửa xác định âm**, không phụ thuộc \(e_y\); \(e_y\) chỉ được “ổn định gián tiếp” qua \(e_\theta\). Đó là lý do cần một lập luận chặt hơn (LaSalle hoặc tuyến tính hóa + Lyapunov bậc hai).

---

## 3. Đạo hàm đầy đủ khi có bù: kiểm tra (17)

### 3.1. Luật bù (14)–(16)

\[
v_c=v_d\cos e_\theta+k_1e_x+K_{s1}\operatorname{sat}(e_x/\phi_1),
\]
\[
\omega_c=\omega_d+v_d(k_2e_y+k_3\sin e_\theta)+K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2),
\]
\[
\sigma_2=e_\theta+ce_y,\qquad
\bar\sigma_2=\operatorname{atan2}(\sin\sigma_2,\cos\sigma_2).
\]

### 3.2. Thay vào (9)

Với A1 (bỏ qua chỉ số “c” cho gọn):

\[
\dot e_x=\omega e_y-k_1e_x-K_{s1}\operatorname{sat}(e_x/\phi_1),
\]
\[
\dot e_y=-\omega e_x+v_d\sin e_\theta,
\]
\[
\dot e_\theta=-v_d(k_2e_y+k_3\sin e_\theta)-K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2).
\]

Chú ý dấu: số hạng \(v_d\cos e_\theta\) trong \(v_c\) triệt tiêu với \(v_d\cos e_\theta\) trong \(\dot e_x\); số hạng \(K_{s2}\) trong \(\omega_c\) xuất hiện với dấu **trừ** trong \(\dot e_\theta\) vì \(\dot e_\theta=\omega_d-\omega\).

### 3.3. Tính \(\dot V_0\) chính xác

\[
\dot V_0
=e_x\big[\omega e_y-k_1e_x-K_{s1}\operatorname{sat}(e_x/\phi_1)\big]
+e_y\big[-\omega e_x+v_d\sin e_\theta\big]
+\frac{\sin e_\theta}{k_2}\big[-v_dk_2e_y-v_dk_3\sin e_\theta-K_{s2}\operatorname{sat}(\bar\sigma_2/\phi_2)\big].
\]

Triệt tiêu:

- \(e_x\omega e_y-e_y\omega e_x=0\),
- \(e_yv_d\sin e_\theta-\frac{\sin e_\theta}{k_2}v_dk_2e_y=0\).

Kết quả:

\[
\boxed{
\dot V_0
=-k_1e_x^2-\frac{v_dk_3}{k_2}\sin^2e_\theta
-K_{s1}e_x\operatorname{sat}(e_x/\phi_1)
-\frac{K_{s2}}{k_2}\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2).
}
\]

Đây đúng là (17). **Kiểm tra số:** với gain vòng tròn mô phỏng, tại \(e=(0,-0.1,0.001)\), công thức cho \(+1.295272\times10^{-6}\), còn đạo hàm số của \(V_0\) dọc quỹ đạo cho \(+1.295275\times10^{-6}\) — sai khác tuyệt đối \(\sim3\times10^{-12}\), tức khớp trong sai số số. Vậy (17) không có lỗi đại số.

### 3.4. Ba nhận xét cấu trúc

1. **Hạng \(K_{s1}\) luôn \(\le0\):** vì \(e_x\) và \(\operatorname{sat}(e_x/\phi_1)\) cùng dấu, nên \(-K_{s1}e_x\operatorname{sat}\le0\). Đây là số hạng tiêu tán thực sự.
2. **Hạng \(K_{s2}\) bất định dấu:** \(-\frac{K_{s2}}{k_2}\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2)\). Nó âm khi \(\sin e_\theta\) và \(\operatorname{sat}\) cùng dấu, dương khi ngược dấu. Vì \(\sigma_2=e_\theta+ce_y\), việc \(e_y\) lớn và ngược dấu \(e_\theta\) có thể làm \(\operatorname{sat}\) ngược dấu \(\sin e_\theta\).
3. **Không có số hạng \(e_y^2\):** \(\dot V_0\) là hàm **affine theo \(e_y\)** khi \(e_\theta\) cố định (trong dải tuyến tính). Do đó \(V_0\) không thể là hàm Lyapunov cho vòng kín có bù: chỉ cần chọn \(e_y\) đủ lớn ngược dấu là \(\dot V_0>0\), cho đến khi \(\operatorname{sat}\) bão hòa và chặn lại ở mức \(\frac{K_{s2}}{k_2}|\sin e_\theta|\).

---

## 4. Dấu của hạng \(K_{s2}\): phân tích và phản ví dụ

### 4.1. Điều kiện dấu

Đặt
\[
T_2=-\frac{K_{s2}}{k_2}\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2).
\]
Vì \(K_{s2}/k_2>0\):

- \(T_2>0\) khi \(\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2)<0\).
- Trong dải tuyến tính \(|\bar\sigma_2|<\phi_2\): \(\operatorname{sat}(\bar\sigma_2/\phi_2)=\sigma_2/\phi_2=(e_\theta+ce_y)/\phi_2\), nên
  \[
  T_2=-\frac{K_{s2}}{k_2\phi_2}\,e_\theta(e_\theta+ce_y)+O(e_\theta^3).
  \]
  Dấu dương khi \(e_\theta(e_\theta+ce_y)<0\), tức \(e_\theta\) và \(e_y\) ngược dấu và \(|ce_y|>|e_\theta|\).

### 4.2. Dạng toàn phương của \(\dot V_0\) trong dải tuyến tính

Khai triển đến bậc hai (dùng \(\sin e_\theta\approx e_\theta\), \(\operatorname{sat}\approx\sigma_2/\phi_2\)):

\[
\dot V_0\approx
-\Big(k_1+\frac{K_{s1}}{\phi_1}\Big)e_x^2
-\frac{K_{s2}c}{k_2\phi_2}e_\theta e_y
-\Big(\frac{v_dk_3}{k_2}+\frac{K_{s2}}{k_2\phi_2}\Big)e_\theta^2.
\]

Khối \((e_y,e_\theta)\) có ma trận đối xứng
\[
\begin{bmatrix}
0 & -\dfrac{K_{s2}c}{2k_2\phi_2}\\[2mm]
-\dfrac{K_{s2}c}{2k_2\phi_2} & -\Big(\dfrac{v_dk_3}{k_2}+\dfrac{K_{s2}}{k_2\phi_2}\Big)
\end{bmatrix},
\]
có định thức \(-\big(\frac{K_{s2}c}{2k_2\phi_2}\big)^2<0\). Vậy dạng toàn phương **bất định** (indefinite), không phải nửa xác định âm. Đây là lý do toán học chính khiến \(V_0\) thất bại, không phải một “lỗi dấu” đơn lẻ.

### 4.3. Phản ví dụ số (gain vòng tròn mô phỏng)

Gain: \(k_1=0.3500\), \(k_2=12.8544\), \(k_3=4.6899\), \(c=2.0000\), \(K_{s1}=0.01164\), \(K_{s2}=0.01841\), \(\phi_1=0.12893\), \(\phi_2=0.21354\), \(v_d=0.108\) m/s, \(\omega_d=0.108\) rad/s.

| \(e=(e_x,e_y,e_\theta)\) | \(\sigma_2\) | Trong vùng \(|e_x|<\phi_1,|\sigma_2|<\phi_2\)? | \(\dot V_0\) |
|---|---:|---|---:|
| \((0,-0.1,0.001)\) | \(-0.1990\) | Có | \(+1.295\times10^{-6}\) |
| \((0,-0.05,0.002)\) | \(-0.0980\) | Có | \(+1.157\times10^{-6}\) |
| \((0,-0.1,0.01)\) | \(-0.1900\) | Có | \(+8.803\times10^{-6}\) |
| \((0,-0.02,0.05)\) | \(+0.0100\) | Có | \(-1.018\times10^{-4}\) |
| \((0,0.1,-0.001)\) | \(+0.1990\) | Có | \(+1.295\times10^{-6}\) |

Quét toàn bộ dải \(|e_x|<\phi_1,|\sigma_2|<\phi_2\) (với \(e_x=0\)): \(\dot V_0\) đạt cực đại **\(+1.089\times10^{-5}\)** tại \(e=(0,0.1057,-0.01495)\). Giá trị này nhỏ nhưng **dương**, và nằm gọn trong vùng mà chứng minh gọi là “sufficiently small neighborhood”. Đây là phản ví dụ trực tiếp cho mệnh đề “\(\dot V_0\le0\) trong vùng địa phương” — một mệnh đề mà bản v6 **không** đưa ra, nhưng người đọc dễ suy ra từ (17).

Với gain hardware (\(k_1=1.163,k_2=4.499,k_3=3.300,c=1,K_{s1}=0.024,K_{s2}=0.050,\phi_1=1.0,\phi_2=1.5\), \(v_d=0.108\)):

| \(e\) | \(\sigma_2\) | \(\dot V_0\) |
|---|---:|---:|
| \((0,-0.1,0.001)\) | \(-0.0990\) | \(+6.543\times10^{-7}\) |
| \((0,-0.02,0.05)\) | \(+0.0300\) | \(-2.090\times10^{-4}\) |
| \((0,-1.485,0.06)\) | \(-1.425\) | \(+3.483\times10^{-4}\) (cực đại quét) |

Vậy hiện tượng không phụ thuộc bộ gain: nó là hệ quả cấu trúc của \(\sigma_2=e_\theta+ce_y\).

### 4.4. Phản ví dụ này bác bỏ điều gì, không bác bỏ điều gì

- **Bác bỏ:** mọi nỗ lực dùng \(V_0\) làm chứng chỉ Lyapunov toàn cục hoặc “địa phương trong cùng vùng \(A\)” cho vòng có bù. Cũng bác bỏ cách đọc (17) như “\(\dot V_0\le0\) vì các số hạng bù chỉ làm giảm”.
- **Không bác bỏ:** tính ổn định của bộ điều khiển. \(V_0\) chỉ là một hàm ứng viên *không phù hợp*; việc \(\dot V_0>0\) tại một điểm không nói gì về việc quỹ đạo có rời xa 0 hay không. Muốn kết luận mất ổn định phải chỉ ra một quỹ đạo không hội tụ (hoặc một hàm Lyapunov khác bị vi phạm), không phải một hàm ứng viên thất bại.

**Mô phỏng minh họa (lý tưởng, liên tục):** từ \(e_0=(0,-0.1,0.001)\), \(V_0\) tăng từ \(5.000039\times10^{-3}\) lên \(5.000298\times10^{-3}\) trong 0.05 s, đúng như \(\dot V_0>0\); nhưng \(V_L=e^\top Pe\) giảm đơn điệu, và \(\|e\|\) hội tụ về 0 (sau khi tăng tạm thời từ 0.100 lên 0.181 tại \(t=2\) s, rồi giảm còn \(5.8\times10^{-3}\) tại \(t=10\) s và \(2.1\times10^{-15}\) tại \(t=120\) s). Đây là minh họa rõ ràng cho “chứng minh sai” khác với “bộ điều khiển bất ổn”: quỹ đạo có thể tăng theo chuẩn Euclid trong một giai đoạn ngắn mà vẫn ổn định mũ theo chuẩn có trọng số \(P\).

---

## 5. Tuyến tính hóa, ma trận \(A\), Routh–Hurwitz

### 5.1. Hệ số tuyến tính hóa (18)

Trong vùng A4–A6, \(\operatorname{sat}\) là identity và \(\bar\sigma_2=\sigma_2\). Định nghĩa:

\[
\alpha=k_1+\frac{K_{s1}}{\phi_1},\qquad
\beta=v_rk_2+\frac{K_{s2}c}{\phi_2},\qquad
\gamma=v_rk_3+\frac{K_{s2}}{\phi_2}.
\]

Với \(v_r>0\) và các gain dương, \(\alpha,\beta,\gamma>0\). Đây là (18).

### 5.2. Ma trận Jacobian (19)

Tôi tính Jacobian bằng tay và kiểm tra bằng sai phân hữu hạn tại \(e=0\):

\[
A=
\begin{bmatrix}
-\alpha & \omega_r & 0\\
-\omega_r & 0 & v_r\\
0 & -\beta & -\gamma
\end{bmatrix}.
\]

**Kiểm tra số:** với gain vòng tròn mô phỏng, sai khác lớn nhất giữa \(A\) lý thuyết và Jacobian sai phân là \(5.6\times10^{-12}\); với hardware là \(7.5\times10^{-12}\). Vậy (19) đúng.

**Ghi chú quan trọng:** \(A\) chứa \(\omega_r\) ở hai vị trí \((1,2)\) và \((2,1)\), và \(v_r\) ở \((2,3)\). Nếu ai đó bỏ số hạng \(-\omega_r e_x\) trong \(\dot e_y\) hoặc \(+\omega_r e_y\) trong \(\dot e_x\), \(A\) sẽ sai và kết luận Routh có thể đổi. Ở đây không có lỗi đó.

### 5.3. Đa thức đặc trưng (20)

\[
p(\lambda)=\det(\lambda I-A)
=\lambda^3+a_1\lambda^2+a_2\lambda+a_3,
\]
\[
a_1=\alpha+\gamma,\qquad
a_2=\alpha\gamma+v_r\beta+\omega_r^2,\qquad
a_3=\alpha v_r\beta+\gamma\omega_r^2.
\]

Đây là (20). Kiểm tra symbolic bằng SymPy cho đúng từng hệ số.

### 5.4. Routh–Hurwitz (21)

Với đa thức bậc ba monic, điều kiện Hurwitz là \(a_1>0,a_3>0,a_1a_2-a_3>0\). Ta có:

\[
a_1a_2-a_3
=\alpha\gamma(\alpha+\gamma)+\gamma v_r\beta+\alpha\omega_r^2>0.
\]

Đây là (21). **Kiểm tra số:**

| Gain set | \(\alpha\) | \(\beta\) | \(\gamma\) | \(a_1a_2-a_3\) | Eigenvalues \(A\) |
|---|---:|---:|---:|---:|---|
| Vòng tròn, mô phỏng | 0.44028 | 1.56070 | 0.59272 | 0.37462 | \(-0.4554,\;-0.2888\pm0.3078j\) |
| Vòng tròn, hardware | 1.18700 | 0.51923 | 0.38973 | 0.76512 | \(-1.1777,\;-0.1995\pm0.1434j\) |
| Vuông, mô phỏng | 0.84127 | 3.57151 | 1.79141 | 4.60743 | \(-1.5629,\;-0.8413,\;-0.2285\) |
| Figure-eight, mô phỏng | 0.47700 | 2.46672 | 2.86566 | 5.27601 | \(-2.7768,\;-0.4770,\;-0.0888\) |

Cả bốn đều Hurwitz. Lưu ý figure-eight có eigenvalue chậm \(-0.0888\) (thời gian \(\sim 11\) s), phù hợp với việc figure-eight có curvature biến thiên và là ca có command activity cao nhất cho BSMC trong bài.

**Cảnh báo quan trọng:** với square và figure-eight, bảng trên chỉ là kiểm tra Jacobian tại **một điểm làm việc** (\(v_d=0.10,\omega_d=0\)); square có heading nhảy bậc tại góc và figure-eight có \(\omega_d(t)\) biến thiên, nên **không** được suy ra ổn định dọc cả path từ bảng này. Nó chỉ xác nhận rằng bộ gain không tạo ra Jacobian bất ổn tại điểm làm việc đó.

### 5.5. \(K_{s2}\) có phá Hurwitz không? Kiểm tra giải tích

Đặt \(x=K_{s2}/\phi_2\ge0\). Thay \(\beta=v_rk_2+cx\), \(\gamma=v_rk_3+x\) vào \(a_1a_2-a_3\). SymPy cho:

\[
a_1a_2-a_3=A_0+A_1x+A_2x^2,
\]
với
\[
A_2=k_1+\frac{K_{s1}}{\phi_1}+cv_r>0,
\]
\[
A_1=\frac{K_{s1}^2}{\phi_1^2}+\frac{2K_{s1}k_1}{\phi_1}
+\frac{2K_{s1}k_3v_r}{\phi_1}+ck_3v_r^2+k_1^2+2k_1k_3v_r+k_2v_r^2>0,
\]
\[
A_0=\frac{K_{s1}^2k_3v_r}{\phi_1^2}
+\frac{2K_{s1}k_1k_3v_r}{\phi_1}
+\frac{K_{s1}k_3^2v_r^2}{\phi_1}
+\frac{K_{s1}\omega_r^2}{\phi_1}
+k_1^2k_3v_r+k_1k_3^2v_r^2+k_1\omega_r^2+k_2k_3v_r^3>0.
\]

Vì mọi hệ số dương, \(a_1a_2-a_3>0\) với **mọi** \(K_{s2}\ge0\), không chỉ \(K_{s2}\) nhỏ. Đây là câu trả lời giải tích cho câu hỏi “có cần chặn \(K_{s2}\) cho ổn định địa phương không?”: **không**.

**Kiểm tra số** (vòng tròn mô phỏng, các gain khác cố định):

| \(K_{s2}\) | max Re eigenvalue | \(a_1a_2-a_3\) | \(\lambda_{\max}(P)\) | Tốc độ bảo đảm \(1/(4\lambda_{\max})\) |
|---:|---:|---:|---:|---:|
| 0 | \(-0.2504\) | 0.2922 | 14.736 | 0.01697 |
| 0.01841 | \(-0.2888\) | 0.3746 | 14.201 | 0.01760 |
| 0.1 | \(-0.4063\) | 0.8572 | 12.963 | 0.01929 |
| 1 | \(-0.3373\) | 18.895 | 11.410 | 0.02191 |
| 10 | \(-0.3036\) | 1481.6 | 11.093 | 0.02254 |
| \(10^3\) | \(-0.2980\) | \(1.4397\times10^7\) | 11.055 | 0.02262 |
| \(10^6\) | \(-0.2979\) | \(1.4392\times10^{13}\) | 11.054 | 0.02262 |

Trong dải này, tăng \(K_{s2}\) **không** làm mất ổn định; nó làm chậm mode góc bớt (max Re âm hơn) và giảm nhẹ \(\lambda_{\max}(P)\), tức cải thiện tốc độ bảo đảm. Đây là bằng chứng số củng cố kết luận giải tích. Tất nhiên, đây là tuyến tính hóa; hành vi toàn cục với \(K_{s2}\) rất lớn vẫn có thể xấu do bão hòa (xem §8).

---

## 6. Chứng minh Lyapunov bậc hai đầy đủ: đúng, nhưng địa phương và định lượng hẹp

### 6.1. Cấu trúc chứng minh (22)

Vì \(A\) Hurwitz, tồn tại duy nhất \(P=P^\top>0\) giải
\[
A^\top P+PA=-I.
\]
Đặt \(V_L(e)=e^\top Pe\). Viết hệ kín dưới dạng
\[
\dot e=Ae+r(e),\qquad \|r(e)\|=O(\|e\|^2).
\]
Khi đó, trên một quả cầu đủ nhỏ \(B_\rho\) tồn tại \(K>0\) sao cho \(\|r(e)\|\le K\|e\|^2\), và
\[
\dot V_L=-e^\top e+2e^\top Pr(e)
\le -\|e\|^2+2\|P\|\,K\|e\|^3
=-\|e\|^2\big(1-2\|P\|K\|e\|\big).
\]
Nếu \(\|e\|\le 1/(4\|P\|K)\) thì \(2\|P\|K\|e\|\le 1/2\), nên
\[
\boxed{\dot V_L\le -\tfrac12\|e\|^2.}
\]
Đây là (22).

### 6.2. Vùng bất biến trơn

Cần kiểm tra rằng một tập mức nhỏ của \(V_L\) nằm gọn trong vùng mà:
1. \(\operatorname{sat}(e_x/\phi_1)=e_x/\phi_1\) (tức \(|e_x|<\phi_1\)),
2. \(\operatorname{sat}(\bar\sigma_2/\phi_2)=\sigma_2/\phi_2\) (tức \(|\sigma_2|<\phi_2\) và \(|\sigma_2|<\pi\)),
3. clipping cuối không active,
4. \(e_\theta\) không chạm nhánh \(\pm\pi\).

Tất cả các điều kiện này đều là **điều kiện mở** chứa \(e=0\). Cụ thể, nếu \(\|e\|<\rho\) thì:
- \(|e_x|\le\|e\|<\rho\), nên cần \(\rho\le\phi_1\);
- \(|\sigma_2|=|e_\theta+ce_y|\le\sqrt{1+c^2}\,\|e\|\), nên cần \(\rho\le\phi_2/\sqrt{1+c^2}\);
- \(|e_\theta|\le\|e\|<\rho\), nên cần \(\rho<\pi\);
- clipping: \(\omega_c-\omega_r\) là hàm trơn triệt tiêu tại 0, nên tồn tại \(\rho_{\rm clip}>0\) để \(|v_c-v_r|,|\omega_c-\omega_r|\) nằm trong biên.

Chọn
\[
\rho=\min\Big(\phi_1,\frac{\min(\phi_2,\pi)}{\sqrt{1+c^2}},\rho_{\rm clip},\frac{1}{4\|P\|K}\Big),
\]
và \(c_0=\lambda_{\min}(P)\rho^2\). Khi đó \(\{V_L\le c_0\}\subset B_\rho\) và là **bất biến dương** vì trên biên \(\dot V_L<0\). Đây là bước “smooth invariant neighborhood” mà chứng minh cần; bản v6 nói bằng lời (“A small sublevel set of \(V_L\) remains within this neighborhood”), và lập luận là đúng, nhưng nên viết rõ \(\rho\) như trên.

**Lưu ý về câu chữ của bản thảo:** câu “Choose a neighborhood with \(|e_x|<\phi_1\), \(|e_\theta+ce_y|<\min(\phi_2,\pi)\), and inactive final clipping” **không** định nghĩa một quả cầu; tập đó còn chứa những điểm rất xa 0 (ví dụ \(e_y\) lớn, \(e_\theta\) gần \(-\pi\) nhưng \(\sigma_2\) vẫn nhỏ). Trong tập đó, \(\omega_c\) có thể vượt giới hạn 0.85 rad/s: tôi tính được cực đại \(| \omega_c|=2.453\) rad/s cho gain mô phỏng và \(1.042\) rad/s cho hardware, tại \(e_y\approx1.68\) hoặc \(2.0\), \(e_\theta\approx-\pi\). Vì vậy điều kiện “inactive final clipping” **không** tự động đúng trên toàn tập đó; cần hiểu là “thành phần liên thông chứa 0 của giao các điều kiện” hoặc đơn giản là dùng quả cầu \(B_\rho\). Đây là lỗi **trình bày/định lượng**, không phải lỗi logic: vì gần 0 thì clipping luôn inactive, nên tồn tại \(\rho_{\rm clip}>0\).

### 6.3. Tốc độ mũ

Từ \(\dot V_L\le-\frac{1}{2}\|e\|^2\le-\frac{1}{2\lambda_{\max}(P)}V_L\):

\[
V_L(t)\le V_L(0)e^{-t/(2\lambda_{\max}(P))},
\]
và vì \(\lambda_{\min}(P)\|e\|^2\le V_L\le\lambda_{\max}(P)\|e\|^2\):

\[
\boxed{
\|e(t)\|\le\sqrt{\frac{\lambda_{\max}(P)}{\lambda_{\min}(P)}}\;\|e(0)\|\;
e^{-t/(4\lambda_{\max}(P))}.
}
\]

Đây là tốc độ mũ **bảo đảm** (lower bound), không phải tốc độ thực. Với gain vòng tròn mô phỏng:

\[
P=\begin{bmatrix}
1.6587 & -2.1324 & -0.2410\\
-2.1324 & 13.8347 & 0.1728\\
-0.2410 & 0.1728 & 0.8751
\end{bmatrix},
\quad
\lambda_{\min}=0.7863,\;\lambda_{\max}=14.2007.
\]

Tốc độ bảo đảm cho \(\|e\|\) là \(1/(4\times14.2007)=0.01760\) s\(^{-1}\) (hằng số thời gian \(\sim57\) s). Với hardware, \(\lambda_{\max}=10.3243\), tốc độ \(0.02421\) s\(^{-1}\) (\(\sim41\) s). Đây là các tốc độ **rất chậm** so với hội tụ quan sát trong mô phỏng (ví dụ \(\|e\|\) từ 0.1 xuống \(5.8\times10^{-3}\) trong 10 s). Chứng minh chỉ bảo đảm một tốc độ tối thiểu; không có gì mâu thuẫn.

### 6.4. Bán kính được bảo đảm: nhỏ hơn điều kiện đầu mô phỏng

Tôi ước lượng \(K\) bằng cách lấy mẫu \(r(e)=f(e)-Ae\) trên các quả cầu nhỏ:

| Gain set | \(K_{\rm emp}\) | \(\|P\|_2\) | Bán kính ước lượng \(1/(4\|P\|K_{\rm emp})\) |
|---|---:|---:|---:|
| Vòng tròn, mô phỏng | \(\sim1.615\) | 14.2007 | \(\sim0.0109\) m |
| Vòng tròn, hardware | \(\sim0.584\) | 10.3243 | \(\sim0.0415\) m |

Đây là ước lượng thô (chưa phải cận trên chặt; \(K_{\rm emp}\) lấy mẫu nên có thể thiếu điểm xấu). Tuy vậy nó đủ để nêu một **cảnh báo định lượng**: nếu \(K_{\rm emp}\) xấp xỉ đúng, vùng bảo đảm chỉ cỡ 1 cm (mô phỏng) hoặc 4 cm (hardware), trong khi điều kiện đầu mô phỏng của bài có chuẩn \(\sqrt{0.03^2+0.02^2+(3^\circ)^2}\approx0.063\) m. Khi đó các mô phỏng số **không** nằm trong vùng được Proposition bảo đảm; chúng là các thử nghiệm hiệu năng riêng, không phải kiểm chứng định lượng của định lý. Một cận \(K\) chặt hơn có thể làm bán kính lớn hơn; bản thảo nên tính toán cận đó hoặc nói rõ đây là minh họa ngoài vùng bảo đảm.

### 6.5. \(V_L\) không tuần hoàn: hệ quả toàn cục

\(V_0\) dùng \(1-\cos e_\theta\), tuần hoàn và liên tục qua nhánh \(\pm\pi\). \(V_L=e^\top Pe\) **không** tuần hoàn: nó coi \(e_\theta\) và \(e_\theta+2\pi\) là hai điểm khác nhau. Vì vậy \(V_L\) chỉ dùng được trong một nhánh góc; không thể mở rộng trực tiếp thành chứng minh toàn cục mà không sửa \(V_L\) thành dạng tuần hoàn (ví dụ dùng \(e_\theta\) wrapped trong một hàm tuần hoàn, hoặc ghép nhiều bản đồ). Bản v6 chỉ tuyên bố địa phương nên điều này không phải lỗi, nhưng cần nói rõ để tránh hiểu nhầm.

---

## 7. Có cần chặn \(K_{s2}\) không? Tách ba loại khẳng định

Câu hỏi “chặn \(K_{s2}\)” thường bị gộp ba vấn đề khác nhau. Tách ra:

### 7.1. Ổn định mũ địa phương của vòng lý tưởng

**Không cần chặn.** Như §5.5, \(A\) Hurwitz với mọi \(K_{s2}\ge0\) hữu hạn. \(K_{s2}\) đi vào \(\beta,\gamma\) với dấu dương, không làm mất ổn định; trong dải đã khảo sát, tăng \(K_{s2}\) còn làm mode chậm bớt âm (max Re eigenvalue từ \(-0.2504\) tại \(K_{s2}=0\) xuống \(-0.2888\) tại \(K_{s2}=0.01841\), rồi \(\sim-0.30\) ở \(K_{s2}\) lớn). Vậy nếu chỉ hỏi “có tồn tại lân cận ổn định mũ không?”, câu trả lời là **có, với mọi \(K_{s2}\) hữu hạn**, miễn các giả thiết A1–A7 đúng.

### 7.2. Một miền hút/ tốc độ **định lượng** cho trước

**Cần ràng buộc, nhưng không phải “chặn \(K_{s2}\)” đơn thuần — mà là chặn tỉ số \(K_{s2}/\phi_2\) và/hoặc \(K_{s2}\) theo biên cơ cấu chấp hành.** Lý do:

- Bán kính \(\rho\) ở §6.2 có một ràng buộc \(\rho_{\rm clip}\): khi \(K_{s2}\) lớn, \(\rho_{\rm clip}\sim1/K_{s2}\) trở thành ràng buộc chi phối. Cụ thể, gần 0,
  \[
  \omega_c-\omega_r\approx \beta e_y+\gamma e_\theta
  =\Big(v_rk_2+\frac{K_{s2}c}{\phi_2}\Big)e_y+\Big(v_rk_3+\frac{K_{s2}}{\phi_2}\Big)e_\theta.
  \]
  Để \(|\omega_c-\omega_r|\le \Delta\omega\), cần \(\|e\|\lesssim \Delta\omega/(\beta+\gamma)\), tức \(\rho_{\rm clip}\sim1/K_{s2}\) khi \(K_{s2}\) lớn. Vậy miền bảo đảm **co lại** theo \(1/K_{s2}\). Một chặn trên \(K_{s2}\) (hoặc một thiết kế \(\phi_2\) tương ứng) là cần thiết nếu muốn một miền hút tối thiểu cho trước.
- Tương tự, \(K_{s2}\) lớn làm \(\beta,\gamma\) lớn, có thể làm \(\omega_c\) bão hòa sớm, kích hoạt limit cycle/ chattering — ngoài phạm vi chứng minh trơn.

### 7.3. Ultimate boundedness từ \(V_0\) và disturbance/reaching

**Cần chặn để cận có nghĩa.** Từ (17), bỏ hạng \(K_{s1}\le0\) và dùng \(\operatorname{sat}\in[-1,1]\):

\[
\dot V_0\le -k_1e_x^2-\frac{v_dk_3}{k_2}\sin^2e_\theta+\frac{K_{s2}}{k_2}|\sin e_\theta|.
\]
Với \(v_d\ge v_{\min}>0\), hoàn thành bình phương (như `control.tex`):
\[
\dot V_0\le -k_1e_x^2-\frac{v_{\min}k_3}{2k_2}\sin^2e_\theta
+\frac{K_{s2}^2}{2k_2v_{\min}k_3}.
\]
Đây là một bất đẳng thức **đúng** (dù hơi lỏng; hằng số chặt là \(K_{s2}^2/(4k_2v_{\min}k_3)\)). Số dư tỉ lệ \(K_{s2}^2\), do đó biên độ cuối cùng của \(e_x\) và \(\sin e_\theta\) tỉ lệ \(K_{s2}\) (căn bậc hai của số dư chia cho hệ số tiêu tán), nhưng **không** cho \(e_y\to0\) (vì không có \(e_y^2\)), và **không** cho asymptotic stability. Đây chính là “practical boundedness interpretation” mà `control.tex` nói. Chặn \(K_{s2}\) nhỏ làm số dư nhỏ, nhưng đó là yêu cầu của một khẳng định khác (ultimate boundedness), không phải của ổn định địa phương.

**Kết luận §7:** Không cần chặn \(K_{s2}\) cho **sự tồn tại** ổn định mũ địa phương lý tưởng. Cần ràng buộc \(K_{s2}/\phi_2\) (và \(K_{s2}\) theo giới hạn cơ cấu chấp hành) cho **miền hút định lượng**, cho **ultimate boundedness/dung sai nhiễu**, và cho **thiết kế reaching/chattering**. Đây là ba khẳng định khác nhau; không nên dùng cái này để che cái kia.

---

## 8. Tham chiếu biến thiên, wrap, clipping, lý tưởng vs triển khai

### 8.1. Tham chiếu biến thiên (time-varying)

- **(17) vẫn đúng** cho \(v_d(t),\omega_d(t)\) khả vi, vì (9) đúng và không có xấp xỉ nào trong suy dẫn; chỉ cần không cắt nhánh góc.
- **Chứng minh \(A\) hằng thì không đúng:** với \(v_d(t),\omega_d(t)\), \(A=A(t)\), và \(e=0\) không còn là equilibrium theo nghĩa cứng (nó là quỹ đạo tham chiếu). Muốn có ổn định mũ đều cần một hàm Lyapunov phụ thuộc tham số \(P(v_d,\omega_d)\), giả thiết \(\dot v_d,\dot\omega_d\) bị chặn và “đủ chậm”, hoặc một lập luận uniform stability. Bản v6 **chỉ** tuyên bố cho hằng số; điều này đúng và nên giữ.
- **Đối tượng bị ảnh hưởng:** figure-eight có curvature biến thiên; square có heading nhảy bậc tại góc. Cả hai **không** được Proposition bảo đảm. Bản thảo đã nói rõ (“does not include ... discontinuous square corners, or time-varying figure-eight curvature”); audit xác nhận đây là giới hạn thật, không phải câu miễn trừ hình thức.
- **Khởi động \(v_d=0\):** Proposition yêu cầu \(v_r>0\). Nếu \(v_d=0\) và \(K_{s2}=0\) thì \(\beta=\gamma=0\), \(A\) có eigenvalue 0 và không Hurwitz; chứng minh không áp dụng. Khi \(K_{s2}>0\), \(\beta,\gamma\) vẫn dương, nhưng đây là trường hợp **ngoài** giả thiết đã phát biểu; không được suy ra ổn định từ chứng minh hiện tại mà không kiểm tra riêng.

### 8.2. Wrap góc

- **Wrap \(e_\theta\):** cần thiết để sai số góc nằm trong \((-\pi,\pi]\), nhưng tạo nhánh tại \(\pm\pi\). Trong lân cận 0, wrap là identity; chứng minh địa phương ổn. Toàn cục, \(V_0\) vẫn liên tục (nhờ \(1-\cos e_\theta\)) nhưng \(V_L\) thì không (như §6.5).
- **Wrap \(\sigma_2\) (16):** khác biệt nghiêm trọng hơn. Với \(\phi_2=1.5\), \(\sigma_2=3.5\) cho \(\bar\sigma_2=-2.783\), \(\operatorname{sat}(\bar\sigma_2/\phi_2)=-1\), trong khi \(\operatorname{sat}(\sigma_2/\phi_2)=+1\). Tức wrap **đảo dấu** bù góc khi \(|\sigma_2|>\pi\). Đây là một discontinuity thật trong vector trường, có thể gây chattering/limit cycle mà chứng minh trơn không phủ.
- **Khác biệt numerical vs hardware:** PDF nói numerical dùng \(\bar\sigma_2\) wrap, còn hardware dùng \(\sigma_2\) **không wrap**; hai biểu thức chỉ trùng trong lân cận 0. Vì vậy “cùng luật” ở (14)–(15) không mô tả đúng cả hai triển khai toàn cục. Đây là điểm cần nêu trong phần implementation, và cũng là lý do không được suy ra hành vi hardware từ mô phỏng số.

### 8.3. Clipping / giới hạn cuối

- Các giới hạn: \(v_{\rm cmd}\in[0,0.18]\) m/s (square có \(v_{\min}=0.02\)), \(|\omega_{\rm cmd}|\le0.85\) rad/s. Khi active, \(v\ne v_c\) hoặc \(\omega\ne\omega_c\), nên (9) với \(\omega=\omega_c\) **không còn đúng**; vector trường có thêm hàm \(\min/\max\) không trơn.
- Trong lân cận 0, nếu \(v_r,\omega_r\) nằm strict trong biên thì clipping inactive; đây là nội dung A6. Nhưng **tập** \(|e_x|<\phi_1,|\sigma_2|<\phi_2\) không đủ để bảo đảm điều đó (xem §6.2: \(|\omega_c|\) có thể tới 2.45 rad/s). Cần dùng quả cầu nhỏ hoặc phát biểu “thành phần liên thông chứa 0”.
- Khi clipping active trong quá trình quá độ (ví dụ square, khởi động, góc cua), không có bảo đảm Lyapunov từ chứng minh này. Bản thảo đã nói “active command limits require additional analysis”; audit đồng ý, và nhấn mạnh rằng đây không phải chi tiết nhỏ vì square/figure-eight là hai trong ba benchmark chính.

### 8.4. Lý tưởng vs triển khai: không suy ra code từ gain

- Proposition giả thiết **exact pose feedback, ideal continuous-time velocity realization**. Robot thật có: sampling 20–25 Hz (chu kỳ 0.04–0.05 s), servo vòng bánh có trễ, EKF, deadband, nhiễu camera, trượt bánh, bão hòa động cơ.
- PDF tự thừa nhận source `bsmc_circle` có thêm: deadband sai số, tích phân sai số góc có chặn, hiệu chỉnh vị trí bán kính có ramp, hiệu chỉnh bán kính theo \(v/\omega\) đo được, giới hạn vận tốc/bánh cuối; và \(\sigma_2\) không wrap. Source `smc_circle` triển khai không có sẵn. Vì vậy **không thể** kết luận “robot đã chạy đúng (14)–(15)” chỉ từ bảng gain; cũng không thể kết luận “setting nominal gains to zero” là đủ để tái tạo Backstepping.
- Hệ quả cho audit: mọi kết luận ổn định trong báo cáo này là cho **mô hình lý tưởng**. Các kết quả thực nghiệm trong bài là **đánh giá hiệu năng** của một profile đầy đủ, không phải kiểm chứng định lý. Bản thảo đã phân biệt khá rõ; cần giữ và có thể nhấn mạnh hơn.

---

## 9. Phán quyết: “chứng minh không hợp lệ” hay “bộ điều khiển bất ổn”?

| Khẳng định | Đánh giá | Lý do |
|---|---|---|
| (17) là đạo hàm chính xác của \(V_0\) | **Đúng** | Suy dẫn từng bước; kiểm tra số sai khác tuyệt đối \(\sim3\times10^{-12}\). |
| \(\dot V_0\le0\) toàn cục cho vòng có bù | **Sai** | Hạng \(K_{s2}\) bất định dấu; phản ví dụ dương. |
| \(V_0\) là hàm Lyapunov cho vòng có bù | **Sai** | Dạng toàn phương \((e_y,e_\theta)\) bất định; không có \(e_y^2\). |
| \(A\) ở (19) là Jacobian đúng | **Đúng** | Kiểm tra symbolic + sai phân hữu hạn. |
| \(A\) Hurwitz theo Routh (21) | **Đúng** | \(a_1,a_3>0\), \(a_1a_2-a_3>0\); kiểm tra số 4 gain set. |
| \(A\) Hurwitz với mọi \(K_{s2}\ge0\) | **Đúng** | \(a_1a_2-a_3=A_0+A_1x+A_2x^2\), mọi hệ số dương. |
| Chứng minh \(V_L\) (22) hợp lệ | **Đúng** dưới A1–A7 | Cần chọn \(\rho\) cẩn thận; phần “neighborhood” nên viết rõ hơn. |
| Ổn định mũ **địa phương** của vòng lý tưởng | **Đúng** | Hệ quả của Hurwitz + remainder bậc hai. |
| Ổn định **toàn cục** / miền hút lớn | **Không được chứng minh** | \(V_L\) không tuần hoàn; wrap/clipping/saturation phá cấu trúc; không có claim này trong v6. |
| Bộ điều khiển **bất ổn** | **Không có bằng chứng** | Mô phỏng lý tưởng từ phản ví dụ vẫn hội tụ; \(A\) Hurwitz; quét thăm dò \(K_{s2}\le5\), 6 điều kiện đầu đều hội tụ; v6 chỉ claim local. |
| Chặn \(K_{s2}\) cần cho ổn định địa phương | **Sai** | §5.5. |
| Chặn \(K_{s2}\) cần cho miền hút định lượng / ultimate boundedness / actuator | **Đúng, có điều kiện** | §7.2–7.3. |

**Kết luận cốt lõi:** “Ks2 flaw” là **lỗi của chứng chỉ \(V_0\)**, không phải lỗi của bộ điều khiển. Bản v6 đã tự nhận (17) không phải chứng chỉ toàn cục và chỉ claim ổn định địa phương; xét về mặt toán học, chứng minh địa phương đứng vững. Cái còn thiếu là: (i) phát biểu miền/ bán kính rõ ràng; (ii) thừa nhận bán kính bảo đảm (theo ước lượng) có thể nhỏ hơn điều kiện đầu mô phỏng; (iii) xử lý wrap \(\sigma_2\) và clipping như các discontinuity thực sự, không chỉ “additional analysis”; (iv) không dùng “implemented” lẫn lộn giữa numerical và hardware.

Nếu người dùng/ phản biện muốn một kết luận mạnh hơn “local exponential”, thì cần **một chứng minh khác**, không phải chỉnh vài dấu trong (17). Cụ thể: một hàm Lyapunov tuần hoàn theo \(e_\theta\), một xử lý sector cho \(\operatorname{sat}\), một lập luận cho clipping, và một lập luận uniform cho tham chiếu biến thiên.

---

## 10. Đề xuất (tất cả **CHƯA KIỂM CHỨNG** — untested)

> Mục này chỉ nêu hướng; không có đề xuất nào đã được chứng minh hay mô phỏng trong audit này. Không nên đưa vào bản thảo như một kết quả.

1. **Nếu muốn \(V_0\) thành chứng chỉ địa phương thực sự:** đặt \(c=0\) (tức \(\sigma_2=e_\theta\)), khi đó trong dải tuyến tính
   \[
   \dot V_0=-\Big(k_1+\frac{K_{s1}}{\phi_1}\Big)e_x^2
   -\Big(\frac{v_dk_3}{k_2}+\frac{K_{s2}}{k_2\phi_2}\Big)e_\theta^2\le0.
   \]
   Nhưng mất coupling \(e_y\) vào kênh góc, có thể giảm hiệu năng bám ngang. **Chưa kiểm chứng.**
2. **Giữ \(c\ne0\) nhưng đổi hàm Lyapunov:** thêm số hạng cross, ví dụ
   \[
   V_\mu=V_0+\mu\,e_y\sin e_\theta
   \]
   hoặc \(V_\mu=V_0+\frac{\mu}{2}(e_\theta+ce_y)^2\), chọn \(\mu\) để khử hạng bất định \(e_\theta e_y\) và bảo đảm \(V_\mu>0\), \(\dot V_\mu<0\) trong một lân cận. Cần kiểm tra positive definiteness và tính bị chặn của \(\dot V_\mu\). **Chưa kiểm chứng.**
3. **Dùng \(V_L\) với sector bound cho \(\operatorname{sat}\):** thay vì giả thiết \(\operatorname{sat}\) tuyến tính, dùng bất đẳng thức sector toàn cục (vì \(\operatorname{sat}\) nằm trong sector \([0,1]\)) và một hàm Lyapunov tuần hoàn theo \(e_\theta\). Đây là hướng cho một chứng minh bán toàn cục, nhưng phức tạp hơn nhiều. **Chưa kiểm chứng.**
4. **Tham chiếu biến thiên:** dùng \(P(v_d,\omega_d)\) giải Lyapunov equation theo tham số, giả thiết \(\dot v_d,\dot\omega_d\) bị chặn và \(\|P(v)\|\le\bar p\), \(\|\dot P\|\le\bar q\), rồi thêm số hạng \(\bar q\|e\|^2\) vào \(\dot V_L\); cần \(\bar q\) đủ nhỏ so với \(1/(2\lambda_{\max})\). **Chưa kiểm chứng.**
5. **Thiết kế gain:** nếu cần một miền hút tối thiểu \(r_0\), giữ \((\beta+\gamma)r_0\) dưới biên \(\Delta\omega\) (điều kiện bậc nhất từ clipping), tức
   \[
   \Big(v_rk_2+\frac{K_{s2}c}{\phi_2}+v_rk_3+\frac{K_{s2}}{\phi_2}\Big)r_0\lesssim\Delta\omega,
   \]
   đồng thời \(K_{s2}\) đủ lớn để reject disturbance. Đây chỉ là gợi ý; cần tối ưu hai mục tiêu, và lưu ý \(r_0\) trộn đơn vị m/rad theo quy ước rad không thứ nguyên. **Chưa kiểm chứng.**
6. **Implementation:** wrap \(\sigma_2\) nhất quán trên cả numerical và hardware, hoặc ghi rõ hai biến thể; log source/ version của `bsmc_circle`; thêm test cho \(|e_y|\) lớn để phát hiện đảo dấu \(\operatorname{sat}\) khi \(|\sigma_2|>\pi\). **Chưa kiểm chứng** (đây là đề xuất vận hành, không phải toán).

---

## Phụ lục A — Ký hiệu

| Ký hiệu | Ý nghĩa | Đơn vị |
|---|---|---|
| \(e_x,e_y\) | sai số dọc/ngang trong hệ thân | m |
| \(e_\theta\) | sai số góc, wrap \((-\pi,\pi]\) | rad |
| \(v,\omega\) | vận tốc dài/góc thực | m/s, rad/s |
| \(v_d,\omega_d\) | feedforward tham chiếu | m/s, rad/s |
| \(k_1,k_2,k_3\) | gain backstepping danh định | —, —, — |
| \(K_{s1},K_{s2}\) | biên độ bù trượt | m/s, rad/s |
| \(\phi_1,\phi_2\) | độ rộng boundary layer | m, rad |
| \(c\) | hệ số coupling ngang-góc | m\(^{-1}\) |
| \(\sigma_2\) | biến trượt tổng hợp \(e_\theta+ce_y\) | rad |
| \(\bar\sigma_2\) | \(\sigma_2\) được wrap | rad |
| \(V_0\) | hàm ứng viên gốc (11) | — |
| \(V_L\) | \(e^\top Pe\) (22) | — |
| \(A\) | Jacobian hệ kín tại 0 (19) | — |
| \(P\) | nghiệm \(A^\top P+PA=-I\) | — |
| \(\alpha,\beta,\gamma\) | hệ số tuyến tính hóa (18) | — |

## Phụ lục B — Số liệu kiểm tra

### B.1. Gain dùng trong audit

| Gain | Vòng tròn mô phỏng (PDF Table III) | Vòng tròn hardware (PDF Table XI) |
|---|---:|---:|
| \(k_1\) | 0.3500 | 1.163 |
| \(k_2\) | 12.8544 | 4.499 |
| \(k_3\) | 4.6899 | 3.300 |
| \(K_{s1}\) | 0.01164 | 0.024 |
| \(K_{s2}\) | 0.01841 | 0.050 |
| \(\phi_1\) | 0.12893 | 1.0 |
| \(\phi_2\) | 0.21354 | 1.5 |
| \(c\) | 2.0000 | 1.0 |
| \(v_d=\omega_d\) | 0.108 | 0.108 |

Nguồn: PDF Table III và Table XI; khớp với `protocol.tex` Table `tab:simgains` và `experimental_protocol.tex` Table `tab:hwgains`.

### B.2. Kiểm tra symbolic

- Đa thức đặc trưng: \(\lambda^3+(\alpha+\gamma)\lambda^2+(\alpha\gamma+v_r\beta+\omega_r^2)\lambda+(\alpha v_r\beta+\gamma\omega_r^2)\). Khớp (20).
- \(a_1a_2-a_3=\alpha\gamma(\alpha+\gamma)+\gamma v_r\beta+\alpha\omega_r^2\). Khớp (21).
- \(a_1a_2-a_3\) theo \(x=K_{s2}/\phi_2\): bậc hai với ba hệ số dương (xem §5.5).

### B.3. Kiểm tra số

- Jacobian sai phân vs \(A\): sai khác \(5.6\times10^{-12}\) (mô phỏng), \(7.5\times10^{-12}\) (hardware).
- \(\dot V_0\) công thức vs đạo hàm số dọc quỹ đạo: sai khác tuyệt đối \(\sim3\times10^{-12}\).
- Eigenvalues \(A\): xem bảng §5.4.
- \(P\): đối xứng đến \(3.3\times10^{-16}\); eigenvalues dương.
- Mô phỏng lý tưởng từ \(e_0=(0,-0.1,0.001)\): \(V_L\) giảm đơn điệu (bước tăng lớn nhất \(\sim3\times10^{-26}\)); \(\|e\|\) tăng tạm thời 0.100 → 0.181 tại \(t=2\) s rồi hội tụ; \(V_0\) tăng nhẹ 0.05 s đầu rồi giảm. Đây là minh họa “\(V_0\) thất bại nhưng hệ vẫn ổn định”.
- Bán kính ước lượng (với \(K_{\rm emp}\)): 0.0109 m (mô phỏng), 0.0415 m (hardware), nhỏ hơn \(\|e_0\|=0.063\) m của mô phỏng bài báo; đây là cảnh báo định lượng, không phải cận chặt.
- Wrap \(\sigma_2\): \(\sigma_2=3.5\) cho \(\operatorname{sat}(\bar\sigma_2/\phi_2)=-1\) nhưng \(\operatorname{sat}(\sigma_2/\phi_2)=+1\) (với \(\phi_2=1.5\)).
- Trong tập \(|e_x|<\phi_1,|\sigma_2|<\phi_2\): \(\max|\omega_c|=2.453\) rad/s (mô phỏng), \(1.042\) rad/s (hardware), vượt giới hạn 0.85.

### B.4. Script kiểm tra

- `_bsmc_check.py`: symbolic + numeric + counterexample + simulation + K estimate.
- `_bsmc_scan2.py`: quét \(K_{s2}\in\{0,0.01841,0.1,0.5,1,5\}\) và 6 điều kiện đầu, mô phỏng lý tưởng 60 s. **Kết quả thăm dò:** tất cả 36 trường hợp đều hội tụ về 0 (final \(\|e\|\le3\times10^{-7}\)), không thấy mất ổn định. Đây **không phải chứng minh**; nó chỉ cho thấy không có phản ví dụ bất ổn trong phạm vi quét hẹp này. Một phiên bản nặng hơn (9 điều kiện đầu, 120 s, \(K_{s2}\) tới 20) đã bị dừng vì quá chậm; không dùng kết quả.

---

## Phụ lục C — Những chỗ tôi **không** đọc/ không suy ra

- Không đọc `anti_v6_review.md`, `codex_bsmc_independent.md`, `anti_bsmc_algorithm_task.md`.
- Không suy ra code triển khai từ bảng gain; không khẳng định robot thật chạy đúng (14)–(15).
- Không khẳng định bộ điều khiển bất ổn toàn cục; không khẳng định nó ổn định toàn cục.
- Không sửa file gốc trong `D:/AA1-phanmeM/...`; chỉ tạo file này và script tạm trong workspace.

---

*Hết báo cáo audit độc lập.*
