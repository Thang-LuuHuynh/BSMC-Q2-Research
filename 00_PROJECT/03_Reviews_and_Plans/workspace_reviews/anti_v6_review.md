# Báo Cáo Phản Biện Độc Lập (Independent Technical & Editorial Review) — Bản Thảo `BSMC_v6_content_revised.pdf`

- **Tài liệu mục tiêu:** `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf` (17 trang, cập nhật `2026-11-15 21:01`, 18 Hình, 16 Bảng, 39 Phương trình, 15 Tài liệu tham khảo).
- **Nguồn đối chiếu hiện có:** `D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/` (gồm `paper/main.tex`, `build/main.pdf`, `paper/main.pdf`, `paper/supplement.pdf`, `paper/sections/*.tex`, `paper/tables/*.csv`, `paper/tables/*.tex`, `paper/analysis/*.py`, `README_VI.md`, `DELIVERY_README_VI.md`, `SUPERVISOR_NOTES_VI.md`).
- **Nguyên tắc kiểm định:** Kiểm tra độc lập toàn bộ đại số/vi phân của mô hình động học – động lực học – chứng minh ổn định địa phương Routh–Hurwitz/Lyapunov; đối chiếu từng ô số liệu trong 16 bảng của PDF v6 với các file CSV hiện có; kiểm tra trực quan 17 trang PDF; phân tách rõ **(A) Lỗi đã xác minh (Verified Errors)**, **(B) Vấn đề kỹ thuật/phương pháp luận (Technical & Methodological Concerns)** và **(C) Khẳng định chưa thể xác minh do thiếu dữ liệu thô/mã nguồn (Unverified Claims / Missing Artifacts)**. Giữ nguyên mọi kết quả bất lợi cho BSMC.

---

## I. Tóm Tắt Những Gì Dự Án Đã Hoàn Thành & Các Điểm Nghẽn Trước Khi Nộp (Executive Summary)

### 1. Những gì bản thảo `v6` đã hoàn thành tốt
1. **Sửa triệt để lỗ hổng chứng minh ổn định của các bản trước:** Trong `paper/sections/control.tex` (`2026-11-07`), bài báo dùng hàm Lyapunov kinh điển $V_0 = \frac{1}{2}(e_x^2 + e_y^2) + (1-\cos e_\theta)/k_2$ và ghép bình phương tạo ra phần dư dương $+\frac{K_{s2}^2}{2k_2 v_{\min} k_3}$ nhưng không có số hạng âm theo $e_y^2$, nên không đủ để chứng minh bị chặn cho toàn bộ vector sai số $e = [e_x, e_y, e_\theta]^\top$. Bản `v6` (Mục III-B & III-C, tr. 3, PT (17)–(22)) đã chỉ rõ hạn chế này của $V_0$ và thay bằng **Mệnh đề ổn định mũ địa phương (Local Exponential Stability Proposition)** thông qua tuyến tính hóa quanh $e=0$, tiêu chuẩn Routh–Hurwitz bậc ba và hàm Lyapunov toàn phương chặt $V_L = e^\top P e$ với $A^\top P + PA = -I$. Toàn bộ biến đổi đại số của chứng minh này trong `v6` là **chính xác**.
2. **Tách biệt mô hình hình thức và thông số giả định mô phỏng:** Mục II (tr. 2, PT (1)–(7)) trình bày mô hình động học và động lực học tại trung điểm trục bánh xe $O$ dưới dạng ký hiệu tổng quát (kèm biểu thức động năng $T$ ở PT (7)), và chuyển toàn bộ thông số hình hộp chữ nhật tương đương ($L_0, W_0, L_p, W_p, J_0, J_p$) cùng bộ truyền động tương đương (PT (27)–(30), Bảng I–II) sang Mục IV-A (tr. 4) với ghi chú rõ đây là giả thiết mô phỏng, không phải quán tính đo thực nghiệm.
3. **Bổ sung định nghĩa toán học tường minh cho các chỉ số quá độ khởi động 0–10 s:** Mục IV-E (tr. 5, PT (36)–(39)) đã viết rõ công thức cho $E_0, E_{\mathrm{pk},10}, \mathrm{IAE}_{10}, P_5$ (nội suy tuyến tính trên các khoảng hợp lệ $\Delta t_k \le 0.10\,\text{s}$) và $T_{5,10}$ (theo mẫu rời rạc với điều kiện bao phủ $T_{\mathrm{cov}} \ge 9.95\,\text{s}$), khớp 100% với thuật toán trong `paper/analysis/build_integrated.py` (dòng 106–122).
4. **Minh bạch hóa giới hạn thực nghiệm và giữ nguyên mọi kết quả bất lợi của BSMC:** Bản `v6` phân biệt rõ cấu hình phần cứng $\text{SMC}_{\text{H}}$ ($k_1=k_2=k_3=0$) với benchmark SMC mô phỏng (PT (25)–(26)); nêu rõ camera AprilTag vừa tham gia hồi tiếp EKF vừa dùng để tính sai số đánh giá; khẳng định tải được gắn cố định trước khi chạy (không phải thử nghiệm bước nhảy tải khi đang chạy); chỉ có 1 lần chạy (1 seed mô phỏng, 1 run $\times$ 3 vòng liên tiếp trên phần cứng) cho mỗi ô điều kiện; và giữ đầy đủ các trường hợp BSMC kém hơn Backstepping hoặc SMC (Bảng V, VI, VII, IX, XII, XIV, XV, XVI).

### 2. Các điểm nghẽn (Blockers) bắt buộc xử lý trước khi nộp bài
1. **[BLOCKER 1 — Lệch phiên bản nghiêm trọng & Thiếu mã nguồn LaTeX của `v6`]:** File `BSMC_v6_content_revised.pdf` (17 trang, ngày `15/11/2026`) **không được biên dịch từ** `paper/main.tex` hiện có trong kho (`07/11/2026`, biên dịch ra `build/main.pdf` dài 15 trang). Gói source hiện tại thiếu mã `.tex` của `v6` (thiếu Mục III-C, PT (7), PT (18)–(22), PT (36)–(39), Bảng VII, VIII, XIII, XV, Hình 9(b) có mũi tên chú thích 1–5, và tài liệu tham khảo [6], [7], [14]).
2. **[BLOCKER 2 — Abstract mâu thuẫn trực tiếp với nội dung bài và kết quả thực tế]:** Bản `v6` khôi phục nguyên văn Abstract 248 từ cũ (từ `draft.docx`), dẫn đến việc tuyên bố thực nghiệm chứng minh ảnh hưởng của *"model uncertainties"*, *"inner-loop wheel-speed control"*, và *"wireless communication"* — trong khi chính thân bài `v6` khẳng định bất định tham số chỉ có trong mô phỏng, không có thí nghiệm tách riêng vòng kín tốc độ bánh xe hay điều kiện mạng không dây (thậm chí số liệu trễ/mất gói ESP-NOW đã bị xóa hoàn toàn khỏi thân bài `v6`). Abstract cũng không phân biệt $\text{SMC}_{\text{H}}$ với SMC mô phỏng.
3. **[BLOCKER 3 — Lỗi cắt khung PDF (PDF Box Clipping) làm mất chú giải, sai nhãn panel và để lộ dữ liệu ẩn trong 5 hình]:** Các Hình 5 (tr. 8), Hình 7 & 8 (tr. 9), Hình 15 (tr. 13) và Hình 18 (tr. 15) được tạo bằng cách gán lại `/MediaBox` và `/CropBox` trên file PDF ghép (`payload_rmse.pdf` và `startup_comparison.pdf`) thay vì xuất hình độc lập. Hậu quả: **Hình 15 (tr. 13) bị mất hoàn toàn khung chú giải (legend) và đánh số panel từ `(c)`, `(d)` thay vì `(a)`, `(b)`**; toàn bộ chữ/đường vẽ của phần bị che vẫn nằm trong luồng dữ liệu PDF (bị trình đọc văn bản/OCR/kiểm tra xuất bản quét trúng); ngoài ra bảng màu các bộ điều khiển bị đảo ngược ngay trên cùng một trang (Trang 9, 13, 15), và Hình 9(b) (tr. 10) dùng lại ảnh cũ có mũi tên LaTeX bị đứt nét/lặp đầu mũi tên.
4. **[BLOCKER 4 — Khoảng cách giữa bộ điều khiển trong chứng minh lý thuyết và bộ điều khiển thực tế]:** Mệnh đề ổn định mũ địa phương (Mục III-C) giả thiết không có khâu vùng chết (deadband), không có khâu tích phân, tốc độ đặt hằng số được thực hiện lý tưởng tức thời ($v=v_c, \omega=\omega_c$) và trạng thái phản hồi chính xác. Tuy nhiên, mã `bsmc_circle` trên phần cứng có **vùng chết sai số (error deadbands)** (triệt tiêu độ dốc tuyến tính tại $e=0$, làm mất tính chất ổn định mũ về gốc tọa độ), khâu tích phân sai số yaw có bão hòa, hiệu chỉnh bán kính theo vị trí và theo $v/\omega$; còn trong mô phỏng, hệ số khuếch đại lệnh của bộ truyền động là $g_v = 0.98 \ne 1, g_\omega = 0.96 \ne 1$ (PT (28)–(29)) khiến $e=0$ **không phải là điểm cân bằng** của hệ kín. Ngoài ra, với $\phi_1, \phi_2$ đã chọn (Bảng III, XI), trên quỹ đạo tròn bộ điều khiển làm việc hoàn toàn **bên trong lớp biên tuyến tính** ($|z| \le 1$), tức thực chất chỉ đóng vai trò tăng hệ số khuếch đại tỷ lệ tuyến tính $(\Delta k_1, \Delta k_2, \Delta k_3)$ chứ không kích hoạt chế độ trượt/bão hòa.
5. **[BLOCKER 5 — Thiếu dữ liệu kiểm chứng cho một số bảng và thiếu thư mục `audit/`]:** Thư mục `audit/` được viện dẫn trong các README hoàn toàn không tồn tại trong gói tệp. Bảng VII (tr. 8), các cột `IAE10`/`Recovery` của Bảng VIII (tr. 9), và Bảng XV (tr. 14) không có file CSV tương ứng trong `paper/tables/`. Bố cục dàn trang của `v6` bị thừa khoảng trắng lớn ở các trang 10, 11, 12, 14, 15, 17, kéo dài bài báo lên 17 trang.

---

## II. Danh Mục Phản Biện Chi Tiết Theo Mức Độ Ưu Tiên (Prioritized Review Findings)

### A. LỖI ĐÃ XÁC MINH (VERIFIED ERRORS)

#### 1. `[CRITICAL / BLOCKER]` [Verified Error] Abstract (Trang 1) đưa ra các tuyên bố thực nghiệm trái ngược với nội dung thân bài và thiếu minh bạch về $\text{SMC}_{\text{H}}$
- **Vị trí trên PDF v6:** Trang 1, cột trái, `Abstract` (câu cuối và câu thứ 5–10); đối chiếu với Mục IV-C (tr. 5), Mục V-C (tr. 8, Bảng VII), Mục VI-B (tr. 11, Bảng XI), Mục VII-D (tr. 15, cột phải, đoạn 1) và Mục VIII (tr. 16).
- **Bằng chứng cụ thể:**
  1. Câu cuối của Abstract viết: *"The experiments also show that trajectory geometry, model uncertainties, load conditions, global relocalization, inner-loop wheel-speed control, and wireless communication can affect the trajectory-tracking performance of the mobile robot."*
     - **Mâu thuẫn 1 (`model uncertainties`):** Thử nghiệm bất định tham số mô hình (giảm $30\%$ băng thông cơ cấu chấp hành, giảm $10\%$ hệ số lệnh trong Bảng VII, tr. 8) **chỉ được thực hiện trong mô phỏng**, hoàn toàn không có thí nghiệm phần cứng nào thay đổi hoặc nhận dạng bất định tham số mô hình.
     - **Mâu thuẫn 2 (`wireless communication`):** Mục VII-D (tr. 15, cột phải, dòng 1–5) khẳng định rõ: *"Wireless timing can affect the recorded loop, but the payload campaign has no matched network-condition comparison. Inter-arrival variation should not be interpreted as one-way latency or used to attribute controller differences to communication alone."* Thậm chí toàn bộ số liệu thống kê ESP-NOW cũ (trung vị `50 ms`, jitter `22.7–36.6 ms`, mất gói `2.36–5.88%` từng có trong `manual_recovery.tex`) đã bị lược bỏ khỏi PDF `v6`. Trong PDF `v6` không có bất kỳ bảng, hình hay số liệu nào về truyền thông không dây.
     - **Mâu thuẫn 3 (`inner-loop wheel-speed control`):** Bài báo không có thí nghiệm hay dữ liệu log nào tách riêng hoặc khảo sát ảnh hưởng của bộ điều khiển PID tốc độ bánh xe tầng dưới.
  2. Abstract viết: *"The simulation and experimental results show that the proposed controller can achieve accurate trajectory tracking with moderate control-input variation and good recovery from initial pose errors."* Cách viết này tạo ấn tượng BSMC vượt trội đồng nhất và có độ biến thiên điều khiển vừa phải, trong khi thực tế:
     - Trên quỹ đạo hình số 8 mô phỏng (Bảng V, tr. 6), BSMC có độ biến thiên lệnh góc **lớn nhất** trong 3 bộ điều khiển ($A_\omega = 1.191\,\text{rad/s}^2 > \text{SMC } 1.107 > \text{Backstepping } 0.903$).
     - Trong mô phỏng mang tải hình tròn (Bảng VI, tr. 7), benchmark SMC đạt RMSE vị trí **nhỏ hơn BSMC ở 6/7 trường hợp** (N, C0.5, C1.0, E0.5, E1.0, E1.5) và đỉnh sai số khởi động $E_{\mathrm{pk},10}$ **nhỏ hơn BSMC ở cả 7/7 trường hợp** (Bảng IX, tr. 9).
     - Trong thực nghiệm, cấu hình mang nhãn SMC ($\text{SMC}_{\text{H}}$) thực chất có $k_1=k_2=k_3=0$ (Bảng XI, tr. 11), không tương đương với SMC mô phỏng, và BSMC có RMSE toàn cục kém hơn Backstepping ở `Circle` cũ (`2.27` vs `2.12 cm`, Bảng XII), `C1.0` (`3.54` vs `2.57 cm`, Bảng XIV) và `E1.0` (`2.87` vs `2.67 cm`, Bảng XIV).
- **Nguyên nhân gốc:** Bản `main.tex` ngày `07/11/2026` (dòng 83–85) đã sửa Abstract thành bản 167 từ rất chuẩn xác, nhưng khi xuất `BSMC_v6_content_revised.pdf` ngày `15/11/2026`, nhóm lại chép đè Abstract 248 từ cũ từ `draft.docx` vào lại.
- **Đề xuất sửa:** Thay Abstract trên `v6` bằng phiên bản Abstract đã hiệu đính trong `paper/main.tex` (dòng 83–85), đồng thời bổ sung 1 câu nêu rõ chứng minh ổn định mũ địa phương và kết quả đánh đổi độ chính xác – hoạt động điều khiển (accuracy–activity tradeoff). Tuyệt đối bỏ khẳng định thực nghiệm chứng minh ảnh hưởng của *"model uncertainties, inner-loop wheel-speed control, and wireless communication"*.

---

#### 2. `[CRITICAL / BLOCKER]` [Verified Error] Lệch phiên bản toàn diện giữa `BSMC_v6_content_revised.pdf` (`15/11/2026`), `paper/main.tex` (`07/11/2026`), `paper/main.pdf` (`04/11/2026`) và các file README (`21/10` & `04/11/2026`)
- **Vị trí:** Toàn bộ gói tệp trong `D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/`.
- **Bằng chứng cụ thể (So sánh định lượng 4 phiên bản):**
  1. **`BSMC_v6_content_revised.pdf` (`15/11/2026`, 9.773.780 bytes, SHA-256 `c5a760fe7efe5e5f...`, 17 trang):**
     - Có 9 Mục (I–IX), 39 phương trình, 18 Hình (Figs. 1–18), 16 Bảng (Tables I–XVI), 15 Tài liệu tham khảo (`[1]`–`[15]`).
     - Có Mục III-C (*Local exponential stability of the ideal loop*, PT (18)–(22)), biểu thức động năng PT (7), định nghĩa toán học chỉ số khởi động PT (36)–(39), và 4 bảng độc lập mới: Bảng VII (tr. 8), Bảng VIII (tr. 9), Bảng XIII (tr. 12), Bảng XV (tr. 14).
     - Sử dụng lại ảnh cũ `hardware_real.jpg` kèm các mũi tên đánh số `1–5` ở Hình 9(b) (tr. 10).
  2. **`paper/main.tex` & `build/main.pdf` (`07/11/2026`, 9.588.677 bytes, SHA-256 `94f32e2c5fa63787...`, 15 trang):**
     - **Không phải là mã nguồn tạo ra `BSMC_v6_content_revised.pdf`!**
     - Dùng Abstract 167 từ; Mục II chứa luôn Bảng I–II và Hình 1; Mục III (`sections/control.tex`) vẫn dùng bất đẳng thức ghép bình phương toàn cục $\dot{V} \le -k_1 e_x^2 - \frac{v_{\min}k_3}{2k_2}\sin^2 e_\theta + \frac{K_{s2}^2}{2k_2 v_{\min}k_3}$ (không có tuyến tính hóa $A$, không có Routh–Hurwitz); chỉ có 12 bảng và 12 tài liệu tham khảo (thiếu `[6]` Li & Zhai 2022, `[7]` Rodríguez-Arellano et al. 2023, `[14]` Khalil 2002); Hình 9(b) dùng ảnh mới `hardware_real_updated.png` không có số đánh dấu.
  3. **`paper/main.pdf` & `DELIVERY_README_VI.md` (`04/11/2026`, 9.355.707 bytes, SHA-256 `c91f118cc1de1fe9...`, 15 trang):**
     - Được biên dịch từ cấu trúc cũ ghép chung mô phỏng và thực nghiệm (`sections/protocol.tex`, `sections/results.tex`, `sections/transients.tex` — hiện vẫn nằm thừa trong `paper/sections/` nhưng không được `\input` trong `paper/main.tex`). Do đó ngay trong thư mục `paper/`, file `paper/main.pdf` cũng **không khớp** với `paper/main.tex`!
  4. **`README_VI.md` & `SUPERVISOR_NOTES_VI.md` (`21/10/2026`):**
     - Mô tả bản bài chính dài **8 trang, 6 hình, 5 bảng** và phụ lục `supplement.pdf` dài 11 trang, đánh số phương trình sai số là (11)–(12), sơ đồ kiến trúc là Hình 3. Toàn bộ số trang, số thứ tự hình/bảng/phương trình trong 2 file README này đã lỗi thời so với `v6`.
  5. **Thư mục `audit/` bị thiếu hoàn toàn:** Cả `README_VI.md` (dòng 31, 84) và `DELIVERY_README_VI.md` (dòng 5, 23, 54) đều khẳng định gói bàn giao có thư mục `audit/` chứa `data_audit.json`, `integrated_data_audit.json`, `auxiliary_simulation_audit.json`, `final_quality_report.json`, `supervisor_alignment.json`, `removed_objects.json`, `legacy_config.json`, nhưng kiểm tra toàn bộ cây thư mục và file `revision_20261107_separated.zip` xác nhận **không có thư mục `audit/` nào**.
- **Đề xuất sửa:** Khôi phục và đồng bộ hóa đúng bộ mã nguồn LaTeX đã sinh ra `BSMC_v6_content_revised.pdf` vào kho lưu trữ; dọn dẹp các file `.tex` mồ côi (`protocol.tex`, `results.tex`, `transients.tex`) và cập nhật lại `README_VI.md` / `DELIVERY_README_VI.md` cho đúng cấu trúc 17 trang (hoặc bản rút gọn sau khi sửa lỗi dàn trang).

---

#### 3. `[HIGH / MAJOR]` [Verified Error] Lỗi cắt khung PDF (`/MediaBox` & `/CropBox`) ở Hình 5, 7, 8, 15, 18 làm mất hoàn toàn chú giải (legend) của Hình 15, đánh sai nhãn `(c), (d)` và để lại dữ liệu ẩn trong PDF
- **Vị trí trên PDF v6:**
  - Hình 5 (Trang 8, giữa trang): `payload_rmse_sim.pdf`
  - Hình 7 & Hình 8 (Trang 9, cột phải): `startup_simulation_nc.pdf` và `startup_simulation_loaded.pdf`
  - Hình 15 (Trang 13, cuối trang): `payload_rmse_hardware.pdf`
  - Hình 18 (Trang 15, cuối trang): `startup_hardware.pdf`
- **Bằng chứng cụ thể:**
  1. Kiểm tra trực tiếp mã PDF của các file hình trong `paper/figures/` cho thấy:
     - `payload_rmse.pdf` có `/MediaBox [ 0 0 503.03952 261.83952 ]` (chứa 4 panel `(a)`, `(b)`, `(c)`, `(d)`). File `payload_rmse_sim.pdf` chỉ sửa `/CropBox [ 0.0 127.91976 503.03952 261.83952 ]` (nửa trên), và `payload_rmse_hardware.pdf` chỉ sửa `/CropBox [ 0.0 0.0 503.03952 133.91976 ]` (nửa dưới).
     - `startup_comparison.pdf` có `/MediaBox [ 0 0 507.35952 286.75976 ]` (chứa 8 panel). Ba file `startup_simulation_nc.pdf`, `startup_simulation_loaded.pdf`, `startup_hardware.pdf` chỉ cắt góc bằng `/CropBox`.
  2. **Lỗi hiển thị trực quan trên Hình 15 (Trang 13):**
     - Hai đồ thị con của Hình 15 bị đánh nhãn là **`(c) Hardware: Centered`** và **`(d) Hardware: Offset 5 cm`** mặc dù Hình 15 chỉ có 2 đồ thị con (lẽ ra phải là `(a)` và `(b)`).
     - Nghiêm trọng hơn, vì khung legend gốc của `payload_rmse.pdf` chỉ được vẽ ở góc trên bên trái của panel `(a)` (`axes[0,0].legend(...)` ở dòng 137 của `build_assets.py`), khi cắt lấy nửa dưới làm Hình 15, **Hình 15 hoàn toàn không có legend** chú thích đường nào là Backstepping, SMC hay BSMC!
  3. **Lỗi hiển thị trực quan trên Hình 7 & Hình 8 (Trang 9):**
     - Do cắt đôi dòng trên của `startup_comparison.pdf` ở tọa độ $x = 253.68\,\text{pt}$, dòng legend gốc của matplotlib ở sát mép trên bị cắt cụt (vẫn còn sót một vệt nét đứt nhỏ phía trên bên phải chữ `Simulation: C1.0` ở Hình 7 và phía trên chữ `Simulation: C1.5` ở Hình 8).
  4. **Lỗi dữ liệu ẩn trong luồng văn bản PDF:** Vì `/CropBox` chỉ che vùng hiển thị mà không xóa đối tượng vector bên ngoài khung, trình trích xuất văn bản/OCR ở Trang 8, 9, 13, 15 đọc lặp toàn bộ tiêu đề và trục của cả 4–8 panel ẩn (tạo rác dữ liệu khi nộp qua hệ thống kiểm tra PDF của IEEE).
- **Đề xuất sửa:** Sửa script Python (`build_assets.py` và `build_integrated.py`) để xuất trực tiếp từng hình riêng biệt bằng `matplotlib` (thay vì cắt `/CropBox` trên PDF ghép): đặt lại tiêu đề Hình 15 thành `(a) Hardware: Centered` và `(b) Hardware: Offset 5 cm`, đồng thời thêm legend đầy đủ cho Hình 15.

---

#### 4. `[HIGH / MAJOR]` [Verified Error] Hình 9(b) (Trang 10) quay lại dùng ảnh cũ có mũi tên chú thích bị lỗi hiển thị (đứt đoạn/lặp đầu mũi tên) và mâu thuẫn với báo cáo bàn giao
- **Vị trí trên PDF v6:** Trang 10, Hình 9(b) `(b) Apparatus of WMR with AprilTag`.
- **Bằng chứng cụ thể:**
  1. Trong `DELIVERY_README_VI.md` (dòng 7–9) và `paper/sections/experimental_protocol.tex` (dòng 11, ngày `07/11/2026`), nhóm đã thay ảnh cũ `hardware_real.jpg` bằng ảnh mới `hardware_real_updated.png` và bỏ các số/mũi tên chỉ dẫn trên ảnh.
  2. Tuy nhiên, trên `BSMC_v6_content_revised.pdf` (Trang 10), Hình 9(b) lại dùng bức ảnh cũ chụp robot đặt trên bàn làm việc lộn xộn (thấy rõ hộp bìa cứng in chữ *"Prato / Castrol GTX"* kê dưới tấm AprilTag) và vẽ đè 5 mũi tên chỉ dẫn `1, 2, 3, 4, 5` bằng môi trường `picture` cổ điển của LaTeX.
  3. Quan sát trực quan Hình 9(b) trên Trang 10 (và dữ liệu ký tự font `line10` trong OCR: `2 ❅❅❅❘`, `3 ✟✟✟✟✯`, `4 ✏✏✏✏✮✏`, `5 ❳❳❳②❳❳`) cho thấy các mũi tên chéo `2, 3, 4, 5` được ghép từ các đoạn ký tự rời rạc nên **bị đứt khúc bậc thang, và mũi tên số 4, số 5 xuất hiện đầu mũi tên ở cả giữa thân lẫn ở đầu mút** trông rất thiếu chuyên nghiệp.
- **Đề xuất sửa:** Sử dụng ảnh `figures/hardware_real_updated.png` (như trong `experimental_protocol.tex` và `build/main.pdf`), hoặc nếu thầy hướng dẫn yêu cầu giữ các nhãn `1–5` thì phải vẽ mũi tên vector liền nét bằng `TikZ` hoặc `matplotlib` rồi xuất ra ảnh/PDF sạch, đồng thời xử lý phần hộp bìa *"Prato / Castrol GTX"* để hình ảnh thực nghiệm đạt chuẩn bài báo khoa học.

---

### B. VẤN ĐỀ KỸ THUẬT, TOÁN HỌC & PHƯƠNG PHÁP LUẬN (TECHNICAL & METHODOLOGICAL CONCERNS)

#### 5. `[HIGH / MAJOR]` [Technical Concern] Khoảng cách giữa giả thiết của Mệnh đề ổn định mũ địa phương (Mục III-C) và bộ điều khiển thực tế triển khai trên mô phỏng / phần cứng
- **Vị trí trên PDF v6:** Mục III-B & III-C, Trang 3, Phương trình (14)–(22); đối chiếu với Mục IV-A (tr. 4, PT (28)–(30)), Bảng III (tr. 5), Bảng XI (tr. 11) và Mục VI-B (tr. 11).
- **Kiểm tra toán học độc lập (Đã xác minh đại số đúng 100% cho vòng lặp lý tưởng):**
  - Với $v_d = v_r > 0, \omega_d = \omega_r$ hằng số, $v = v_c, \omega = \omega_c$, trong lân cận $|e_x| < \phi_1$ và $|e_\theta + c e_y| < \min(\phi_2, \pi)$ (cần ghi thêm $|e_\theta| < \pi$ để tránh đường cắt nhánh của $\operatorname{atan2}$ trong PT (8)–(9)), hàm $\operatorname{sat}(z) = z$ hoàn toàn tuyến tính.
  - Khai triển Taylor bậc nhất của hệ (9) với luật (14)–(15) quanh $e = [e_x, e_y, e_\theta]^\top = 0$ cho $\dot{e} = A e + r(e)$ với $\|r(e)\| = O(\|e\|^2)$ và:
    $$\alpha = k_1 + \frac{K_{s1}}{\phi_1} > 0, \quad \beta = v_r k_2 + \frac{K_{s2}c}{\phi_2} > 0, \quad \gamma = v_r k_3 + \frac{K_{s2}}{\phi_2} > 0,$$
    $$A = \begin{bmatrix} -\alpha & \omega_r & 0 \\ -\omega_r & 0 & v_r \\ 0 & -\beta & -\gamma \end{bmatrix}.$$
  - Đa thức đặc trưng $\det(\lambda I - A) = \lambda^3 + a_1 \lambda^2 + a_2 \lambda + a_3$ có:
    $$a_1 = \alpha + \gamma > 0, \quad a_2 = \alpha\gamma + v_r\beta + \omega_r^2 > 0, \quad a_3 = \alpha v_r\beta + \gamma\omega_r^2 > 0,$$
    $$a_1 a_2 - a_3 = \alpha\gamma(\alpha + \gamma) + \gamma v_r\beta + \alpha\omega_r^2 > 0.$$
    Theo tiêu chuẩn Routh–Hurwitz bậc 3, $A$ là ma trận Hurwitz với mọi $v_r > 0$ và $\omega_r \in \mathbb{R}$. Bất đẳng thức Lyapunov (22) với $A^\top P + PA = -I$ hoàn toàn chính xác.
- **Các vấn đề kỹ thuật cốt lõi giữa chứng minh và bộ điều khiển thực tế:**
  1. **Trong vùng lân cận của Mệnh đề, khâu bù BSMC thực chất chỉ là sự tăng nhẹ hệ số khuếch đại tuyến tính (Linear Gain Increment), không phải chế độ trượt:**
     - Vì chứng minh xét hoàn toàn bên trong lớp biên $|e_x| < \phi_1, |e_\theta + c e_y| < \phi_2$ nơi $\operatorname{sat}(z) = z$, luật BSMC (14)–(15) tại đó **đồng nhất về mặt toán học** với bộ điều khiển Backstepping kinh điển có hệ số khuếch đại dịch chuyển thành:
       $$k_1^{\mathrm{eff}} = k_1 + \frac{K_{s1}}{\phi_1}, \quad k_2^{\mathrm{eff}} = k_2 + \frac{K_{s2}c}{v_r \phi_2}, \quad k_3^{\mathrm{eff}} \approx k_3 + \frac{K_{s2}}{v_r \phi_2}.$$
     - Kiểm tra số học với bộ thông số quỹ đạo tròn:
       - **Mô phỏng (Bảng III, tr. 5):** $\phi_1 = 0.12893\,\text{m}$ ($12.89\,\text{cm}$), $\phi_2 = 0.21354\,\text{rad}$ ($12.23^\circ$). Trong toàn bộ 7 trường hợp tải mô phỏng (Bảng V, VI, IX), ngay cả ở tải nặng nhất E1.5, sai số vị trí cực đại toàn cục là $E_{\max} = 9.023\,\text{cm} < 12.89\,\text{cm}$ (và đỉnh khởi động $E_{\mathrm{pk},10} = 9.26\,\text{cm} < 12.89\,\text{cm}$). Tức là hàm $\operatorname{sat}(e_x/\phi_1)$ **không bao giờ chạm ngưỡng bão hòa $\pm 1$** trong suốt quá trình chạy hình tròn, mà chỉ cộng thêm $\Delta k_1 = K_{s1}/\phi_1 = 0.01164/0.12893 = 0.0903\,\text{s}^{-1}$ vào $k_1 = 0.35\,\text{s}^{-1}$ (tăng $\alpha$ từ $0.3500$ lên $0.4403\,\text{s}^{-1}$, dịch trị riêng của $A$ từ $\{-0.3666, -0.2450 \pm 0.3151j\}$ sang $\{-0.4554, -0.2888 \pm 0.3078j\}$).
       - **Phần cứng (Bảng XI, tr. 11):** $\phi_1 = 1.0\,\text{m}$ ($100\,\text{cm}$!), $\phi_2 = 1.5\,\text{rad}$ ($85.9^\circ$!). Với bề rộng lớp biên lên tới $1\,\text{m}$ và $85.9^\circ$, trong mọi thí nghiệm bám quỹ đạo tròn (sai số vài cm), bộ bù BSMC trên phần cứng **hoạt động 100% như một bộ khuếch đại tuyến tính hệ số nhỏ** ($\Delta k_1 = 0.024\,\text{s}^{-1}$ cộng vào $k_1 = 1.163\,\text{s}^{-1}$, tức chỉ tăng $\alpha$ thêm $2.06\%$, từ $1.163$ lên $1.187\,\text{s}^{-1}$!).
  2. **Khâu vùng chết (error deadbands) và khâu tích phân trên phần cứng phá vỡ giả thiết của Mệnh đề:**
     - Mục VI-B (tr. 11) thừa nhận mã nguồn `bsmc_circle` có **vùng chết sai số (error deadbands)**, **tích phân sai số yaw bị chặn**, **hiệu chỉnh vị trí hướng kính theo ramp**, và **hiệu chỉnh bán kính theo $v/\omega$ đo được**.
     - Khi có vùng chết sai số quanh $e = 0$, đạo hàm của luật điều khiển tại $e = 0$ bằng $0$ (không tồn tại ma trận Hurwitz $A$ tại lân cận đủ nhỏ quanh $e=0$), nên hệ kín **không thể hội tụ mũ về $e=0$** mà chỉ hội tụ về tập vùng chết; đồng thời khâu tích phân làm tăng bậc hệ thống từ 3 lên 4.
  3. **Trong mô phỏng (PT (28)–(30), tr. 4), $e = 0$ không phải là điểm cân bằng do $g_v = 0.98 < 1, g_\omega = 0.96 < 1$:**
     - Từ PT (28)–(29): $F = m_0 k_{v0}(g_v v_{\mathrm{cmd}} - v) - F_r$ và $\tau_O = J_0 k_{\omega 0}(g_\omega \omega_{\mathrm{cmd}} - \omega)$. Ngay cả khi không tải ($\Delta m = 0, a = 0, F_r = 0$) và không nhiễu, để giữ chuyển động tròn đều ($\dot{v}=0, \dot{\omega}=0 \implies F=0, \tau_O=0$), hệ đòi hỏi $v_{\mathrm{cmd}} = v_r / g_v = v_r / 0.98$ và $\omega_{\mathrm{cmd}} = \omega_r / g_\omega = \omega_r / 0.96$. Do luật điều khiển (14)–(15) tại $e=0$ chỉ xuất ra $v_c = v_r, \omega_c = \omega_r$, hệ bắt buộc phải duy trì một **sai số xác lập khác không ($e_{\mathrm{ss}} \ne 0$)** để tạo ra lượng bù lệnh $(1/g_v - 1)v_r$ và $(1/g_\omega - 1)\omega_r$ (cộng thêm lực cản lăn $F_r$ và ghép kênh $m a v \omega$ khi có tải). Việc BSMC giảm RMSE so với Backstepping trong mô phỏng mang tải thực chất đến từ việc tăng độ lợi vòng kín hiệu dụng $(\alpha, \beta, \gamma)$ giúp nén nhỏ sai số xác lập tĩnh này!
- **Đề xuất sửa:**
  1. Trong chứng minh Mục III-C (tr. 3), ghi rõ điều kiện lân cận gồm cả $|e_\theta| < \pi$.
  2. Trong Mục III-C hoặc Mục VIII (Discussion), giải thích rõ cơ chế vật lý: với $\phi_1, \phi_2$ lớn hơn biên độ sai số làm việc trên quỹ đạo tròn, thành phần `sat` vận hành trong vùng tuyến tính và đóng vai trò tăng độ lợi hồi tiếp hiệu dụng $(\alpha, \beta, \gamma)$, giúp giảm sai số xác lập gây ra bởi sự suy giảm độ lợi cơ cấu chấp hành ($g_v < 1, g_\omega < 1$), lực cản lăn $F_r$ và quán tính/lệch tâm của tải.

---

#### 6. `[HIGH / MAJOR]` [Methodological Concern] Phân tích nguyên nhân vì sao $\text{SMC}_{\text{H}}$ trên phần cứng có sai số rất lớn (15.91–22.95 cm) và sự nhiễm bẩn giữa quá độ khởi động (0–10 s) với RMSE toàn cục ($t \ge 5\text{ s}$)
- **Vị trí trên PDF v6:** Bảng XI (tr. 11), Bảng XIV (tr. 13), Bảng XVI (tr. 16), Hình 15–16 (tr. 13–14), Hình 18 (tr. 15).
- **Bằng chứng cụ thể:**
  1. **Vì sao $\text{SMC}_{\text{H}}$ trên phần cứng bám kém dù SMC mô phỏng bám tốt nhất ở 6/7 case tải:**
     - Trên mô phỏng, SMC dùng luật điều khiển tiến cận mặt trượt PT (25)–(26) có chứa thành phần phản hồi tuyến tính mạnh $\lambda_1 e_x$ ($\lambda_1 = 0.30$), $\lambda_2 v_d \sin e_\theta / D$ ($\lambda_2 = 2.0011$) và $K_{s2}/\phi_2 = 0.21125 / 0.12002 = 1.760\,\text{s}^{-1}$.
     - Ngược lại, trên phần cứng (Bảng XI), cấu hình $\text{SMC}_{\text{H}}$ đặt $k_1 = k_2 = k_3 = 0$ trong luật BSMC với $K_{s1} = 0.024, K_{s2} = 0.050, \phi_1 = 1.0, \phi_2 = 1.5, c = 1.0$. Thay các giá trị này vào công thức độ lợi hiệu dụng PT (18):
       $$\alpha = \frac{0.024}{1.0} = 0.024\,\text{s}^{-1}, \quad \beta = \frac{0.050 \times 1.0}{1.5} = 0.0333\,\text{m}^{-1}\text{s}^{-1}, \quad \gamma = \frac{0.050}{1.5} = 0.0333\,\text{s}^{-1}.$$
       Các hệ số phản hồi này **nhỏ hơn từ 11 đến 49 lần** so với Backstepping/BSMC ($\alpha = 1.187, \beta = 0.519, \gamma = 0.390$), làm trị riêng của ma trận $A$ rơi xuống $\{-0.0312, -0.0131 \pm 0.1228j\}$ (hằng số thời gian hội tụ $\approx 76\,\text{s}$!) và $A_\omega$ trong `hardware_metrics.csv` chỉ bằng $0.0012\,\text{rad/s}^2$ (gần như chỉ chạy vòng hở với $\omega_c \approx \omega_d$). Bài báo đã rất trung thực khi gọi tên là $\text{SMC}_{\text{H}}$ và không kết luận SMC kém tổng quát, nhưng nếu chỉ rõ con số độ lợi hiệu dụng cực nhỏ ($\alpha=0.024, \beta=\gamma=0.0333$) do đặt $\phi_1=1.0, \phi_2=1.5$ khi $k_1=k_2=k_3=0$, người đọc và phản biện sẽ hiểu ngay bản chất vật lý của hiện tượng.
  2. **Sự nhiễm bẩn của quá độ khởi động kéo dài ($t \in [5, 9]\,\text{s}$) vào RMSE toàn cục ($t \ge 5\,\text{s}$) ở Bảng XIV:**
     - Bài báo loại bỏ $5\,\text{s}$ đầu khi tính RMSE toàn cục (Bảng XIV, tr. 13), nhưng giữ nguyên `MaxError_cm` (sai số cực đại sau giây thứ 5) trong `tables/hardware_metrics.csv` (và Bảng S2 của `supplement.tex`) mà **không đưa cột `MaxError_cm` và $A_\omega$ vào Bảng XIV của bài chính**.
     - Đối chiếu `hardware_metrics.csv` (sau 5 s) với `startup_metrics.csv` (0–10 s, Bảng XVI) cho thấy:
       - Ở case **`C1.0` thực nghiệm**, BSMC bị vọt lố lúc khởi động lên $E_{\mathrm{pk},10} = 21.20\,\text{cm}$ và mãi đến $T_{5,10} = 8.32\,\text{s}$ mới vào dải $5\,\text{cm}$ (xem Hình 18, panel `Hardware: C1.0`). Do đó, trong khoảng $[5, 8.32]\,\text{s}$, sai số cực đại sau 5 s của BSMC vẫn là `MaxError_cm = 20.90 cm`, kéo RMSE cả 3 vòng (`170 s`) của BSMC tại `C1.0` lên `3.54 cm` (kém hơn Backstepping `2.57 cm`, vốn có $E_{\mathrm{pk},10} = 4.17\,\text{cm}$ và `MaxError_cm = 3.29 cm`).
       - Ngược lại, ở case **`E0.5` và `E1.5` thực nghiệm**, Backstepping bị vọt lố lúc khởi động lên $27.03\,\text{cm}$ ($T_{5,10} = \text{NR}$) và $27.92\,\text{cm}$ ($T_{5,10} = 8.76\,\text{s}$), khiến `MaxError_cm` sau 5 s của Backstepping lên tới `26.83 cm` và `27.92 cm`, làm tăng mạnh RMSE toàn cục của Backstepping (`3.69 cm` và `4.14 cm`) so với BSMC (`2.52 cm` và `3.23 cm`, với `MaxError_cm` chỉ `3.34 cm` và `5.54 cm`).
       - Ở case **`C1.5` thực nghiệm**, Backstepping có $E_{\mathrm{pk},10} = 16.17\,\text{cm}$ và $T_{5,10} = 8.64\,\text{s}$ (`MaxError_cm = 9.96 cm` sau 5 s), còn ở **`E1.0` thực nghiệm**, Backstepping có $E_{\mathrm{pk},10} = 18.31\,\text{cm}$ nhưng kịp thu về dưới $5\,\text{cm}$ tại $T_{5,10} = 4.08\,\text{s} < 5\,\text{s}$ (`MaxError_cm` sau 5 s chỉ còn `4.72 cm`), nên RMSE sau 5 s của Backstepping tại `E1.0` (`2.67 cm`) lại thấp hơn BSMC (`2.87 cm`)!
     - Vì mỗi ô chỉ có **1 lần chạy duy nhất ($n = 1$)** và sự khác biệt ở $10\,\text{s}$ đầu phụ thuộc mạnh vào trạng thái khởi tạo của bộ ước lượng EKF / góc hướng ban đầu / độ trễ bắt nhịp camera, sự đảo chiều thứ hạng giữa BSMC và Backstepping ở `C1.0`, `E1.0`, `E0.5`, `E1.5` trong Bảng XIV phần lớn phản ánh **biến thiên quá độ khởi động giữa các lần chạy đơn lẻ kéo dài qua mốc 5 s**, chứ không đơn thuần là sai số xác lập dưới tải!
- **Đề xuất sửa:**
  1. Bổ sung nhận xét định lượng này vào Mục VII-B / VII-E / VIII để liên kết chặt chẽ Bảng XIV với Bảng XVI (chỉ rõ vì sao mốc cắt 5 s không tách hết quá độ khi $T_{5,10} > 5\,\text{s}$ như ở C1.0 BSMC $8.32\,\text{s}$, C1.5 BS $8.64\,\text{s}$, E0.5 BS $\text{NR}$, E1.5 BS $8.76\,\text{s}$).
  2. Cân nhắc đưa thêm cột $E_{\max}$ (hoặc $A_\omega$) từ `hardware_metrics.csv` vào Bảng XIV để nhất quán với Bảng V/VI.

---

#### 7. `[MEDIUM / MODERATE]` [Technical Concern] Thiếu cột đơn vị trong các bảng hệ số điều khiển (Bảng III, IV, XI) và thiếu phương trình động học quỹ đạo tham chiếu
- **Vị trí trên PDF v6:**
  - Mục II-A (tr. 2, PT (1)–(2)) & Mục III-A (tr. 2, PT (8)–(9)).
  - Mục III-D (tr. 3, PT (23)–(26)).
  - Bảng III (tr. 5), Bảng IV (tr. 5), Bảng XI (tr. 11).
- **Bằng chứng cụ thể:**
  1. **Đơn vị các hệ số điều khiển:** Bảng I và Bảng II đều có dòng/cột đơn vị rõ ràng, nhưng **Bảng III, Bảng IV và Bảng XI hoàn toàn không ghi đơn vị** cho 10 tham số điều khiển. Trong phần lời (tr. 3), bài báo chỉ nêu đơn vị của $c$ là $\text{m}^{-1}$, còn lại bỏ trống đơn vị của:
     - $k_1, \lambda_1$: $\text{s}^{-1}$
     - $k_2$: $\text{m}^{-2}$
     - $k_3, \lambda_2$: $\text{m}^{-1}$ (Lưu ý: trong `control.tex` dòng 62 có ghi $\lambda_2$ có đơn vị $\text{m}^{-1}$, nhưng sang PDF `v6` tr. 3 câu này đã bị xóa)
     - $K_{s1}$: $\text{m/s}$
     - $K_{s2}$: $\text{rad/s}$ (hoặc $\text{s}^{-1}$ khi radian không thứ nguyên)
     - $\phi_1$: $\text{m}$
     - $\phi_2$: $\text{rad}$
  2. **Phương trình động học tham chiếu:** Để suy ra hệ phương trình vi phân sai số (9) từ định nghĩa sai số hệ tọa độ thân (8) và động học robot (1), quỹ đạo tham chiếu $(x_d(t), y_d(t), \theta_d(t))$ phải thỏa mãn ràng buộc không holonomic lý tưởng:
     $$\dot{x}_d = v_d \cos\theta_d, \quad \dot{y}_d = v_d \sin\theta_d, \quad \dot{\theta}_d = \omega_d.$$
     Phương trình này chưa được viết tường minh ở Mục II-A hoặc Mục III-A.
  3. **Cách làm tròn không đồng nhất giữa Bảng V (tr. 6) và Bảng VI (tr. 7) cho cùng một lần chạy `Circle` không tải (`N`):**
     - Bảng V (tr. 6) báo cáo `Circle` không tải với 3 chữ số thập phân: Backstepping `1.155 cm`, SMC `1.115 cm`, BSMC `1.177 cm`.
     - Bảng VI (tr. 7) báo cáo chính lần chạy đó (hàng `N`) với 2 chữ số thập phân: Backstepping `1.15 cm`, SMC `1.12 cm`, BSMC `1.18 cm`.
- **Đề xuất sửa:** Thêm cột `Unit` vào Bảng III và Bảng XI (hoặc ghi chú đơn vị dưới bảng/trong phần lời); viết rõ $\dot{x}_d = v_d\cos\theta_d, \dot{y}_d = v_d\sin\theta_d, \dot{\theta}_d = \omega_d$ trước PT (9); thống nhất lấy 3 chữ số thập phân (hoặc 2 chữ số thập phân) cho RMSE vị trí giữa Bảng V và Bảng VI.

---

### C. ĐỐI CHIẾU SỐ LIỆU CÁC BẢNG VỚI CSV & CÁC KHẲNG ĐỊNH CHƯA THỂ XÁC MINH DO THIẾU LOG THÔ (CSV AUDIT & UNVERIFIED CLAIMS)

#### 8. `[HIGH / MAJOR]` [Unverified Claims / Missing Artifacts] Báo cáo đối chiếu từng bảng trên PDF `v6` với kho CSV hiện có và những nội dung không thể kiểm chứng nếu không có dữ liệu thô / mã nguồn
- **Tổng hợp kết quả đối chiếu 16 bảng của `BSMC_v6_content_revised.pdf` với `paper/tables/*.csv`:**

| Bảng (Trang PDF v6) | File CSV đối chiếu trong `paper/tables/` | Trạng thái khớp số liệu | Những gì KHÔNG THỂ xác minh từ gói tệp hiện có |
|---|---|---|---|
| **Bảng I** (tr. 4): Thông số mô hình số | `scenario_parameters.csv` | **Khớp 100%** ($m_0=1.55$, $L_p=0.16, W_p=0.12$, $J_0=0.009985$, $k_{v0}=3.38, k_{\omega 0}=1.56$, $g_v=0.98, g_\omega=0.96$). $L_0=0.22, W_0=0.17, \mu=0.01$ khớp công thức tính $J_0$ và $F_r$. | Không có mã nguồn `simulate_paper_case.m` và `robustness_results.mat` để kiểm tra thực tế thực thi trong bộ giải ODE. |
| **Bảng II** (tr. 4): 7 điều kiện tải & quán tính | `scenario_parameters.csv` | **Khớp 100%** ở cả 7 hàng ($\Delta m, d_x, m, J_O, a$) tới chữ số cuối cùng. | — |
| **Bảng III** (tr. 5): Gain mô phỏng quỹ đạo tròn | *(Không có CSV trong `tables/`)* | Khớp với `simulation_protocol.tex` và `protocol.tex`. | Không có file `robustness_results.mat` hoặc `audit/data_audit.json` để trích xuất trực tiếp cấu hình `cfg.circle`. |
| **Bảng IV** (tr. 5): Gain mô phỏng vuông & số 8 | *(Không có CSV trong `tables/`)* | Khớp với `simulation_protocol.tex` và `protocol.tex`. | Không có file `single_seed_simulation_results.mat` hoặc `audit/legacy_config.json`. |
| **Bảng V** (tr. 6): Kết quả mô phỏng 3 quỹ đạo | `legacy_simulation_metrics.csv` (`legacy_simulation_rows.tex`) | **Khớp 100%** toàn bộ 9 hàng $\times$ 6 cột ($E_p, E_{\max}, E_\theta, \mathrm{IAE}, \mathrm{ISE}, A_\omega$). | Không có `single_seed_simulation_results.mat` để tính lại từ chuỗi thời gian trạng thái gốc. |
| **Bảng VI** (tr. 7): Mô phỏng 7 case tải (RMSE & $A_\omega$) | `simulation_metrics.csv` (`simulation_rows.tex`) | **Khớp 100%** toàn bộ 7 hàng $\times$ 6 cột. | Không có `robustness_results.mat` để tính lại từ chuỗi thời gian hoặc kiểm tra sai số tái tạo lệnh SMC ($<2\times 10^{-16}$). |
| **Bảng VII** (tr. 8): Kịch bản nhiễu lực/mô-men & bất định tham số | **Không có CSV trong `tables/`** | Khớp với số ghi trong lời của `results.tex` (dòng 32) và Bảng S4 của `supplement.tex`. | **Chưa thể xác minh từ CSV:** File `matlab_sim/robustness_results/metrics.csv` và `.mat` (được gọi trong `build_supplement.py` dòng 15, 19) không có trong kho. |
| **Bảng VIII** (tr. 9): Phục hồi sau bước nhảy vị trí 0.15 m (mô phỏng) | `legacy_simulation_metrics.csv` (chỉ có cột `MaxError_cm`) | Cột `Peak (cm)` (`13.702, 13.821, 13.606`) **khớp 100%** với `MaxError_cm` của `circle_push_yaw0`. | **Chưa thể xác minh từ CSV:** Hai cột `IAE10 (m s)` (`0.629, 0.787, 0.608`) và `Recovery (s)` (`5.125, 6.480, 5.025`) không có trong `legacy_simulation_metrics.csv` (CSV này chỉ lưu `IAE_m_s` toàn cục `1.053, 1.215, 1.027`). |
| **Bảng IX** (tr. 9): Quá độ khởi động 0–10 s (mô phỏng) | `startup_metrics.csv` (`startup_simulation_rows.tex`) | **Khớp 100%** toàn bộ 21 hàng $\times$ 5 cột ($E_0, E_{\mathrm{pk},10}, \mathrm{IAE}_{10}, P_5, T_{5,10}$). | Không có chuỗi thời gian $0\text{--}10\,\text{s}$ trong `robustness_results.mat` để chạy lại hàm `startup(r)`. |
| **Bảng X** (tr. 10): Thành phần phần cứng | *(Bảng định tính)* | Khớp với mô tả hệ thống. | — |
| **Bảng XI** (tr. 11): Gain phần cứng log trong chiến dịch tải | *(Không có CSV trong `tables/`)* | Khớp với `experimental_protocol.tex` và `protocol.tex`. | Không có 21 file `*_summary.json` trong `inputs/payload/set01/` và không có mã nguồn `bsmc_circle` / `smc_circle`. |
| **Bảng XII** (tr. 12): Thực nghiệm 3 quỹ đạo (Circle, Square, Eight) | `legacy_circle_nominal_metrics.csv`, `legacy_square_selected_metrics.csv`, `legacy_eight_nominal_metrics.csv` | **Khớp 100%** toàn bộ 9 hàng $\times$ 2 cột ($E_p, E_\theta$). | Không có các file CSV log thô (đường dẫn gốc `/home/hoang/Paper1/...`). |
| **Bảng XIII** (tr. 12): Sai số cạnh thẳng quỹ đạo vuông thực nghiệm | `legacy_square_selected_metrics.csv` | **Khớp 100%** với cột `straight_lateral_rmse_m` (`3.44, 8.94, 3.26 cm`) và `straight_heading_rmse_deg` (`2.11, 7.90, 2.24 deg`). | Không có log thô để kiểm tra mặt nạ lọc đoạn thẳng (lưu ý: Lateral RMSE cạnh thẳng của BS `3.44 cm` và BSMC `3.26 cm` lớn hơn cả Position RMSE toàn cục `3.22 cm` và `3.04 cm` ở Bảng XII). |
| **Bảng XIV** (tr. 13): Thực nghiệm 7 case tải cố định (RMSE vị trí & hướng) | `hardware_metrics.csv` (`hardware_rows.tex`) | **Khớp 100%** toàn bộ 7 hàng $\times$ 6 cột. | Không có 21 file CSV log thô trong `inputs/payload/set01/` để kiểm tra lại bộ lọc `camera_age_s <= 0.30 s` và `|cmd_v| > 0.005 m/s`. |
| **Bảng XV** (tr. 14): Thực nghiệm kéo lệch vị trí/góc hướng thủ công | **Không có CSV trong `tables/`** | Khớp với lời trong `manual_recovery.tex` và Bảng S6 của `supplement.tex`. | **Chưa thể xác minh từ CSV:** Trong `legacy_circle_nominal_metrics.csv`, 3 cột `disturbance_*` đều bị bỏ trống (`,,,`); hai file `disturbance_yaw0_metrics.csv` và `disturbance_yaw90_metrics.csv` không được chép vào `paper/tables/`. |
| **Bảng XVI** (tr. 16): Quá độ khởi động 0–10 s trên phần cứng | `startup_metrics.csv` (`startup_hardware_rows.tex`) | **Khớp 100%** toàn bộ 21 hàng $\times$ 5 cột (kể cả `ND` của `E1.0 BSMC` do `Coverage_s = 9.8797 s < 9.95 s`). | Không có 21 file CSV log thô để kiểm tra khoảng trống mẫu $>0.10\,\text{s}$ làm `E1.0 BSMC` bị mất $0.12\,\text{s}$ độ phủ. |

- **Các chi tiết trong lời văn của `v6` được bổ sung mới nhưng không có mã nguồn đi kèm để kiểm chứng độc lập:**
  - Mục VI-B (tr. 11) viết: *"Inspection of the available `bsmc_circle` source shows error deadbands, a bounded yaw-error integral, a ramped radial-position correction, a measured-$v/\omega$ radius correction, and final velocity/wheel limits in addition to the core law. Its combined lateral-heading variable is not wrapped before saturation."* Vì mã nguồn C++/Python của node ROS 2 `bsmc_circle` không nằm trong gói `revision_20261107_separated`, nhận định này là hợp lý và trung thực nhưng cần lưu trữ kèm mã nguồn `bsmc_circle` trong gói dữ liệu phụ trợ.
  - Mục IV-C (tr. 5) viết: *"The available tuning manifest uses seeds 20260601–20260603; the reported evaluation uses seed 20260721."* File tuning manifest này cũng không nằm trong gói hiện tại.

---

### D. VẤN ĐỀ BỐ CỤC, HÌNH VẼ & TÀI LIỆU THAM KHẢO (LAYOUT, FIGURE & REFERENCE ISSUES)

#### 9. `[MEDIUM / MODERATE]` [Editorial / Visual Issue] Không nhất quán bảng màu giữa các đồ thị trên cùng một trang (Trang 9, 13, 15) và nhãn `SMC` thay vì `SMC_H` trong legend hình thực nghiệm
- **Vị trí trên PDF v6:**
  - Trang 9: Hình 6 (cột trái) so với Hình 7 & Hình 8 (cột phải).
  - Trang 12–13: Hình 12, 13, 14 so với Hình 15.
  - Trang 14–15: Hình 16, 18 so với Hình 17.
- **Bằng chứng cụ thể:**
  1. Các hình vẽ mới từ `build_assets.py` / `build_integrated.py` (Hình 2, 3, 4, 5, 7, 8, 15, 16, 18) dùng bảng màu Okabe–Ito: **Backstepping = Xanh dương nét đứt (`#0072B2`)**, **SMC = Cam nét chấm (`#D55E00`)**, **BSMC = Xanh lá nét liền (`#009E73`)**.
  2. Các hình kế thừa từ gói cũ `figures/legacy/*.pdf`:
     - Ở Hình 6 (Trang 9): **Backstepping = Đen nét đứt**, **SMC = Đỏ nét chấm**, **BSMC = Xanh dương nét liền** (ngay cạnh Hình 7–8 nơi Xanh dương là Backstepping!).
     - Ở Hình 12, 13, 14 (Trang 12–13) và Hình 17 (Trang 15): **Backstepping = Cam**, **BSMC = Xanh dương**, **SMC = Hồng/Đỏ** (ngay trên cùng Trang 13 với Hình 15 và cùng Trang 15 với Hình 18, nơi Cam là SMC và Xanh dương là Backstepping!).
  3. Trong Hình 15, 16, 18, nhãn trong legend vẫn ghi là `SMC` thay vì `SMC_H` (dù caption đã giải thích *"SMC denotes $\text{SMC}_{\text{H}}$"*). Trong Bảng XV (tr. 14), cột Controller cũng ghi `SMC` mà không chú thích rõ đó là profile SMC cũ hay $\text{SMC}_{\text{H}}$.
- **Đề xuất sửa:** Nếu còn dữ liệu của các hình legacy (như `circle_push_yaw0` đã có sẵn trong `single_seed_simulation_results.mat`), nên vẽ lại Hình 6 bằng cùng bảng màu với Hình 2–5, 7–8; đổi nhãn legend của các hình phần cứng (Hình 15, 16, 18) từ `SMC` thành `SMC_H`.

---

#### 10. `[MEDIUM / MODERATE]` [Layout Issue] Dàn trang (Float Placement) tạo nhiều khoảng trắng lớn ở các trang 10, 11, 12, 14, 15, 17 làm bài báo kéo dài tới 17 trang
- **Vị trí trên PDF v6:** Trang 10, 11, 12, 14, 15, 17.
- **Bằng chứng cụ thể:**
  - Do lạm dụng `\FloatBarrier` hoặc đặt nhiều `figure*` / `table*` hai cột liên tiếp, LaTeX đẩy các khối văn bản qua trang mới, để trống:
    - ~35–40% diện tích nửa dưới Trang 10 (dưới Hình 10 và Bảng X);
    - ~35% cột trái Trang 11 (dưới Mục VI-B);
    - ~30% diện tích dưới Trang 12 (dưới Bảng XII và Bảng XIII);
    - ~25% diện tích dưới Trang 14 (dưới Bảng XV);
    - ~35% diện tích dưới Trang 15 (dưới Hình 18);
    - ~65% diện tích Trang 17 (Tài liệu tham khảo chỉ chiếm 1/3 đầu trang 17).
- **Đề xuất sửa:** Bỏ các lệnh `\FloatBarrier` không cần thiết giữa các tiểu mục, chuyển các bảng hẹp (như Bảng VI, VIII, XIII, XIV, XV, XVI) về bảng 1 cột (`table` thay vì `table*`) hoặc gộp Hình 7 & Hình 8 thành một hình 4 panel như `startup_simulation.pdf` để triệt tiêu khoảng trắng, rút gọn bài báo từ 17 trang về khoảng 13–14 trang chặt chẽ.

---

#### 11. `[LOW / MINOR]` [Reference & Metadata Issue] Tài liệu tham khảo [11], [13], [15], ngày truy cập/thời gian năm 2026 và cách định dạng tên tác giả trên Trang 1
- **Vị trí trên PDF v6:** Trang 1 (khối tác giả), Trang 11 (Hình 11), Trang 17 (References `[11]`, `[13]`, `[15]`).
- **Bằng chứng cụ thể:**
  1. **Trích dẫn `[13]` (Trang 17):** Để trích dẫn định lý trục song song cơ bản ($J_O = J_G + m d^2$, PT (4)–(5)), bài báo lại dẫn một trang web bài giảng đại cương của MIT OpenCourseWare (`"29.4 Parallel axis theorem," 8.01SC Classical Mechanics, MIT OpenCourseWare, 2016`). Trong bài báo IEEE, định lý cơ học cổ điển cơ bản này hoặc không cần trích dẫn, hoặc nên trích dẫn giáo trình cơ học chuẩn (ví dụ: Meriam & Kraige, *Engineering Mechanics: Dynamics*, hoặc Goldstein/Hibbeler).
  2. **Ngày tháng năm `2026` trong bài:** Các tài liệu trực tuyến `[11]`, `[13]`, `[15]` ghi `Accessed: Oct. 19, 2026`; ảnh chụp màn hình camera ở Hình 11 (tr. 11) có timestamp `2026-07-17 16:32:14`; các seed mô phỏng là `20260601–20260603` và `20260721`. Nhóm tác giả cần kiểm tra lại xem năm `2026` có khớp với thời điểm thực tế nộp bài của hội nghị/tạp chí hay do đồng hồ hệ thống đặt năm 2026 (nếu nộp ở năm lịch khác thì ngày truy cập ở tương lai sẽ bị hội đồng biên tập bắt lỗi).
  3. **Cách viết tên tác giả và quốc gia (Trang 1):** Đang viết `Trong Tai, Nguyen`, `Hoang Huy, Vu`, `Huynh Thang, Luu` (có dấu phẩy giữa tên đệm/tên gọi và họ) và `VietNam` (viết liền hoa chữ N). Chuẩn IEEE khuyến nghị bỏ dấu phẩy (`Trong Tai Nguyen` hoặc `Nguyen Trong Tai`) và viết `Vietnam` (trừ khi đây là yêu cầu bắt buộc từ mẫu riêng của đơn vị).

---

## III. Bảng Tổng Hợp Các Kết Quả Bất Lợi Cho BSMC Cần Tiếp Tục Giữ Nguyên (Preserved Unfavorable BSMC Outcomes)

Bản thảo `BSMC_v6_content_revised.pdf` đã làm rất đúng nguyên tắc liêm chính học thuật khi giữ nguyên và thảo luận các kết quả mà BSMC **không** tốt nhất. Trong mọi bản sửa tiếp theo, tuyệt đối **không** được xóa hoặc làm mờ các kết quả sau:

1. **Mô phỏng quỹ đạo tròn không tải (`Circle` / `N`, Bảng V tr. 6 & Bảng VI tr. 7):** BSMC có RMSE vị trí **cao nhất (kém nhất)** trong 3 bộ điều khiển (`1.177 cm` so với Backstepping `1.155 cm` và SMC `1.115 cm`), đồng thời có $\mathrm{IAE} = 0.590\,\text{m\,s}$ và $\mathrm{ISE} = 0.0075\,\text{m}^2\text{s}$ lớn nhất.
2. **Mô phỏng quỹ đạo hình số 8 (`Eight`, Bảng V tr. 6 & Mục VIII tr. 16):** Dù BSMC có RMSE vị trí và góc hướng thấp nhất (`1.222 cm`, `1.929 deg`), BSMC lại có **độ biến thiên lệnh vận tốc góc cao nhất** ($A_\omega = 1.191\,\text{rad/s}^2$, cao hơn cả SMC `1.107` và Backstepping `0.903\,\text{rad/s}^2$).
3. **Mô phỏng 7 điều kiện tải hình tròn (Bảng VI tr. 7):** Benchmark SMC số đạt RMSE vị trí **thấp hơn BSMC ở 6/7 trường hợp** (`N`, `C0.5`, `C1.0`, `E0.5`, `E1.0`, `E1.5`); BSMC chỉ thấp hơn SMC ở duy nhất trường hợp `C1.5` (`6.30 cm` so với `6.60 cm`). Ngoài ra, Backstepping luôn có $A_\omega$ thấp nhất ở cả 7/7 trường hợp (`0.338`–`0.366 rad/s²` so với BSMC `0.386`–`0.410 rad/s²`).
4. **Mô phỏng kịch bản nhiễu lực/mô-men và bất định tham số (Bảng VII tr. 8):** SMC có RMSE thấp hơn BSMC ở 3/4 kịch bản (`Circle Force/torque`: `4.723` vs `6.675 cm`; `Circle Parameter change`: `2.553` vs `2.730 cm`; `Eight Parameter change`: `1.962` vs `2.619 cm`).
5. **Mô phỏng quá độ khởi động 0–10 s dưới tải cố định (Bảng IX tr. 9):** SMC có đỉnh sai số $E_{\mathrm{pk},10}$ **nhỏ hơn BSMC ở cả 7/7 trường hợp** (và ở `E1.0`, SMC có $\mathrm{IAE}_{10} = 0.519\,\text{m\,s}$ nhỏ hơn BSMC `0.521 m s`). Ở cả hai trường hợp tải 1.5 kg (`C1.5` và `E1.5`), không bộ điều khiển nào đạt tiêu chuẩn $T_{5,10}$ (`NR`).
6. **Thực nghiệm 3 quỹ đạo cũ (Bảng XII & XIII tr. 12):**
   - Trên quỹ đạo `Circle` (5 vòng chọn lọc): Backstepping đạt RMSE vị trí và góc hướng tốt nhất (`2.12 cm`, `1.28 deg`), tốt hơn BSMC (`2.27 cm`, `1.52 deg`).
   - Trên quỹ đạo `Eight`: SMC đạt RMSE vị trí thấp hơn nhẹ so với BSMC (`2.66 cm` so với `2.68 cm`).
   - Trên cạnh thẳng quỹ đạo `Square` (Bảng XIII): Backstepping có Heading RMSE thấp hơn BSMC (`2.11 deg` so với `2.24 deg`, và ở Bảng XII là `22.26 deg` so với `22.59 deg`).
7. **Thực nghiệm 7 điều kiện tải cố định (Bảng XIV tr. 13):** Backstepping có RMSE vị trí **thấp hơn (tốt hơn) BSMC** ở 2/7 trường hợp: **`C1.0`** (Backstepping `2.57 cm`, `1.45 deg` so với BSMC `3.54 cm`, `3.86 deg`) và **`E1.0`** (Backstepping `2.67 cm` so với BSMC `2.87 cm`).
8. **Thực nghiệm kéo lệch thủ công (Bảng XV tr. 14):**
   - Ở `Nominal yaw`: SMC có Peak increment nhỏ nhất (`19.24 cm` so với BSMC `28.37 cm` và Backstepping `30.17 cm`), còn Backstepping có thời gian phục hồi nhanh hơn BSMC (`6.88 s` so với `7.24 s`).
   - Ở `Approx. 90° yaw`: BSMC có Peak increment (`54.19 cm`) và $\mathrm{IAE}_{10}$ (`3.778 m s`) **lớn hơn (kém hơn) Backstepping** (`52.66 cm`, `3.451 m s`), và cả 3 bộ điều khiển đều `NR`.
9. **Thực nghiệm quá độ khởi động 0–10 s (Bảng XVI tr. 16):**
   - Ở **`C0.5`**: Backstepping tốt hơn BSMC ở mọi chỉ số quá độ ($E_{\mathrm{pk},10} = 4.56\,\text{cm}$ vs $9.46\,\text{cm}$; $\mathrm{IAE}_{10} = 0.232$ vs $0.259\,\text{m\,s}$; $P_5 = 100.0\%$ vs $89.2\%$; $T_{5,10} = 2.00\,\text{s}$ vs $2.36\,\text{s}$).
   - Ở **`C1.0`**: BSMC bị vọt lố lớn nhất ($E_{\mathrm{pk},10} = 21.20\,\text{cm}$, $\mathrm{IAE}_{10} = 1.037\,\text{m\,s}$, $P_5 = 29.6\%$, $T_{5,10} = 8.32\,\text{s}$), kém xa cả Backstepping ($4.17\,\text{cm}$, $0.206\,\text{m\,s}$, $100.0\%$, $2.04\,\text{s}$) lẫn $\text{SMC}_{\text{H}}$ ($6.68\,\text{cm}$, $0.301\,\text{m\,s}$, $83.6\%$).
   - Ở **`E1.0`**: BSMC bị `ND` ở chỉ số $T_{5,10}$ do độ phủ dữ liệu camera hợp lệ chỉ đạt $9.88\,\text{s} < 9.95\,\text{s}$.

---

## IV. Khuyến Nghị Hành Động Ngắn Gọn Trước Khi Nộp (Actionable Checklist)

1. **Đồng bộ mã nguồn LaTeX:** Đưa đúng bộ file `.tex` đã biên dịch ra `BSMC_v6_content_revised.pdf` vào kho lưu trữ để làm nguồn chuẩn duy nhất.
2. **Sửa Abstract (Trang 1):** Thay bằng Abstract 167 từ của bản `07/11/2026` (bổ sung 1 câu về chứng minh ổn định mũ địa phương); loại bỏ các tuyên bố thực nghiệm không có dữ liệu về *"model uncertainties"*, *"inner-loop wheel-speed control"*, và *"wireless communication"*.
3. **Vẽ lại Hình 5, 7, 8, 15, 18 trực tiếp từ Python (không cắt `/CropBox`):** Khôi phục legend bị mất cho Hình 15 (tr. 13), đổi nhãn panel Hình 15 thành `(a), (b)`, xóa vệt legend thừa ở Hình 7–8 (tr. 9), và đổi nhãn `SMC` thành `SMC_H` trên các đồ thị phần cứng.
4. **Sửa Hình 9(b) (Trang 10):** Thay lại bằng `hardware_real_updated.png` (hoặc vẽ lại mũi tên vector chuẩn bằng TikZ trên ảnh đã làm sạch nền).
5. **Bổ sung giải thích kỹ thuật & đơn vị:** Thêm đơn vị cho Bảng III, IV, XI; bổ sung $|e_\theta| < \pi$ vào lân cận của Mệnh đề III-C; giải thích rõ vai trò tăng độ lợi tuyến tính hiệu dụng của BSMC khi làm việc bên trong lớp biên $\phi_1, \phi_2$ và sự nhiễm bẩn của quá độ khởi động $t \in [5, 9]\,\text{s}$ vào RMSE toàn cục ở Bảng XIV.
6. **Bổ sung CSV còn thiếu vào `paper/tables/`:** Chép các file CSV nguồn của Bảng VII (`robustness_results/metrics.csv`), Bảng VIII (chỉ số 10 s sau bước nhảy) và Bảng XV (`disturbance_yaw0/90_metrics.csv`) vào `paper/tables/`, đồng thời khôi phục thư mục `audit/` nếu còn lưu giữ.
