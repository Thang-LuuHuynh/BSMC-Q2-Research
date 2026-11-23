# Báo Cáo Kiểm Định Tổng Hợp Bản Thảo BSMC (`anti_audit_18.md`)

- **Đối tượng kiểm định:**
  - `D:/AA1-phanmeM/orca/test1/BSMC_v2.pdf` (11 trang)
  - `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf` (17 trang, 18 Hình, 16 Bảng, 39 Phương trình, 15 Tài liệu tham khảo)
  - Gói mã nguồn & bảng/log: `D:/AA1-phanmeM/orca/test1/12thang11/revision_20261107_separated/` (`paper/sections/*.tex`, `paper/tables/*.csv`, `paper/analysis/*.py`, `paper/references.tex`)
  - Báo cáo kiểm định trước đó: [anti_v6_review.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/anti_v6_review.md)
- **Nguyên tắc:** Không bịa đặt số liệu, không chỉnh sửa tệp nguồn bài báo gốc. Mọi quyết định đều gắn định vị chính xác (trang, mục, bảng, hình, phương trình, dòng tệp nguồn) và phân loại hành động: `retain` (giữ), `add` (bổ sung), `remove` (loại bỏ), `move` (di chuyển), `correct` (sửa), `rerun` (chạy/xuất lại).

---

## 1. Kiểm Định Các Đề Xuất Của Claude

| Hạng mục đề xuất | Định vị trong `v6` / nguồn | Bằng chứng kiểm tra | Quyết định |
|---|---|---|---|
| **1.1. Khôi phục số liệu ESP-NOW (5/10/20 m, inter-arrival jitter `22.7–36.6 ms`, loss `2.36–5.88%`, median `50 ms`)** | `v6` Mục VII-D (tr. 15, cột phải); `manual_recovery.tex` (dòng 15); `BSMC_v2.pdf` | `manual_recovery.tex` (dòng 15) có ghi nhận median `~50 ms`, jitter `22.7–36.6 ms`, loss `2.36–5.88%`, nhưng nhấn mạnh *inter-arrival regularity không phải độ trễ một chiều* và không có thí nghiệm so sánh điều kiện mạng tương đương. | **`move` / `add` (có điều kiện):** Chỉ đưa vào phần bối cảnh/hạn chế (Mục VII-D hoặc Phụ lục), tuyệt đối không dùng để quy kết nguyên nhân chênh lệch giữa các bộ điều khiển và không đưa vào Abstract. |
| **1.2. Thử nghiệm bước nhảy không tải cơ cấu chấp hành (`Tv = 0.296 s`, `Tw = 0.642 s`)** | `v6` Mục IV-A (PT (28)–(30), tr. 4); `BSMC_v2.pdf` | Trong `v6`, mô hình truyền động PT (28)–(30) được ghi chú là giả thiết mô phỏng. Nếu `Tv = 0.296 s`, `Tw = 0.642 s` có log bước nhảy không tải gốc từ phần cứng thì có giá trị tham chiếu, nhưng không được trộn lẫn thành thông số định danh của mọi cấu hình có tải. | **`add` (nếu có log gốc) / `remove` (nếu thiếu log):** Chỉ bổ sung nếu đính kèm được file log đo thực tế và tách bạch rõ đây là đáp ứng không tải; không suy diễn sang trường hợp có tải. |
| **1.3. Phần cứng: deadzone `12%`, hệ số bánh `1.22`, bộ lọc `0.30`, tần số `20 Hz`** | `v6` Mục VI-A/B (tr. 10–11): vòng điều khiển `20 Hz`, tuổi ảnh camera tối đa `0.30 s`, `bsmc_circle` có vùng chết sai số | Tần số `20 Hz` và ngưỡng tuổi ảnh `0.30 s` đã có mặt trong `v6`. Deadzone `12%` và hệ số `1.22` nếu lấy từ mã nhúng thực tế cần ghi rõ nguồn tệp firmware/cấu hình; lưu ý vùng chết sai số làm triệt tiêu độ dốc tuyến tính tại `e = 0`, tạo khoảng cách với chứng minh ổn định mũ địa phương (Mục III-C). | **`correct` / `add`:** Giữ `20 Hz` và `0.30 s`; chỉ bổ sung deadzone `12%` và `1.22` nếu trích dẫn đúng nguồn firmware và ghi rõ tác động làm mất tính chất ổn định mũ tại `e = 0`. |
| **1.4. Tích phân yaw (Eq. 22 và `Kyaw`)** | `v6` Mục III-C (PT (22), tr. 3) vs Mục VI-B (tr. 11) | PT (22) trong `v6` là chứng minh Lyapunov cho luật lý tưởng không có khâu tích phân. Trong thực nghiệm (`bsmc_circle`), mã phần cứng có thêm tích phân sai số góc hướng bị chặn (`Kyaw`). | **`correct`:** Tách bạch rõ PT (22) áp dụng cho mô hình lý tưởng; khâu tích phân yaw bị chặn chỉ là khâu phụ trợ trên phần cứng `bsmc_circle` và nằm ngoài phạm vi chứng minh Mục III-C. |
| **1.5. Tổng quan tài liệu EKF** | `v6` Mục II / VI-A | EKF 5 trạng thái được dùng làm bộ quan sát phản hồi, không phải đóng góp thuật toán chính của bài báo. | **`add` (ngắn gọn):** Chỉ bổ sung 1–2 trích dẫn chuẩn về EKF cho DDWMR/AprilTag để hoàn chỉnh ngữ cảnh, tránh kéo dài làm loãng trọng tâm BSMC. |

---

## 2. Đánh Giá Phương Pháp Luận, Thực Nghiệm & Các Trường Hợp Thử Nghiệm

| Hạng mục | Thực trạng trong `v6` & nguồn | Quyết định & Hành động |
|---|---|---|
| **Ablation (Nghiên cứu cắt bỏ)** | Chưa có bảng ablation tách riêng từng thành phần (`Ks1`, `Ks2`, `c`, tích phân yaw, deadband). | **`add` (mô phỏng) / `retain` (hạn chế phần cứng):** Ghi nhận rõ chưa có ablation phần cứng; nếu cần, chỉ chạy ablation trên mô phỏng cho `Ks1`, `Ks2`, `c`. |
| **Repeats & Seeds** | Mô phỏng: 1 seed. Phần cứng: 1 run × 3 vòng liên tiếp cho mỗi ô điều kiện (Bảng XIV, tr. 13). | **`retain` + `correct`:** Giữ nguyên dữ liệu 1 run nhưng phải giữ nguyên cảnh báo trong `v6` rằng các vòng liên tiếp không phải lặp độc lập và không thể tách biến thiên giữa các lần chạy. |
| **Equivalent gains (Hệ số tương đương)** | Với `phi1 = 0.12893`, `phi2 = 0.21354`, trên quỹ đạo tròn bộ điều khiển làm việc bên trong lớp biên tuyến tính (`|z| <= 1`). | **`correct`:** Nêu minh bạch rằng bên trong lớp biên, số hạng bù `sat` hoạt động như bộ khuếch đại tỷ lệ tuyến tính tương đương `(\Delta k1, \Delta k2, \Delta k3)`. |
| **Loaded step (Bước nhảy tải)** | `v6` Mục VII-E (tr. 15) đã làm rõ tải được gắn cố định trước khi chạy. | **`retain`:** Giữ nguyên cách diễn đạt chính xác của `v6` (*fixed-payload*, không phải *loaded step* khi đang chạy). |
| **So sánh $E_0$ & Independent pose** | Mục IV-E (Bảng IX, tr. 9) có $E_0 = 3.61\text{ cm}$ đồng nhất; phần cứng dùng chung camera AprilTag cho cả EKF lẫn đánh giá sai số (`v6` tr. 11). | **`retain`:** Giữ nguyên minh bạch hóa về camera dùng chung (không có hệ tham chiếu độc lập như motion capture) và không gộp số liệu $E_0$ phần cứng với pilot cũ. |
| **Link logs** | Thiếu thư mục `audit/` dù `README_VI.md` và `DELIVERY_README_VI.md` có liệt kê. | **`correct`:** Đồng bộ lại kho lưu trữ/README hoặc bổ sung link log kiểm định thực tế. |
| **$\text{SMC}_{\text{H}}$** | Bảng XI (tr. 11) & Bảng XIV (tr. 13): `k1=k2=k3=0`, RMSE `15.91–22.95 cm`, kém xa mô phỏng. | **`retain`:** Giữ nguyên kết quả bất lợi và giữ nguyên nhãn phân biệt $\text{SMC}_{\text{H}}$ (cấu hình phần cứng) với SMC mô phỏng. |
| **Square pilot & $90^\circ$ pilot** | Hình 14(b) (tr. 13), Hình 17(c) (tr. 15): góc vuông nhảy bậc $90^\circ$ bất liên tục; thử nghiệm yaw-$90^\circ$ của SMC bị cắt an toàn (*safety-censored*). | **`retain` (như pilot quan sát):** Giữ nguyên nhưng không dùng để xếp hạng định lượng ngang hàng với chiến dịch tải cố định. |
| **Startup NR / ND & Robustness (Bảng VII)** | Bảng IX (tr. 9): `C1.5` và `E1.5` đều `NR` (không vào dải 5 cm trong 10 s); Bảng VII (tr. 8): nhiễu lực/mô-men và giảm 30% băng thông / 10% gain. | **`retain`:** Giữ nguyên `NR` và Bảng VII (lưu ý bổ sung file CSV nguồn cho Bảng VII nếu còn thiếu). |

---

## 3. Kiểm Tra Bản Vẽ, Hiển Thị PDF Thực Tế (Figs 5, 7, 8, 15, 18) & Các Con Số

### 3.1. Bản vẽ trục tọa độ robot & IMU phần cứng
- **Hình 9(b) (`v6` tr. 10):** Đang dùng ảnh cũ `hardware_real.jpg` (có hộp bìa *"Prato / Castrol GTX"* và 5 mũi tên LaTeX `picture` bị đứt khúc/lặp đầu mũi tên). Trong `experimental_protocol.tex` (`07/11/2026`) đã có ảnh sạch `hardware_real_updated.png`.
- **Quyết định:** **`correct`** — Thay bằng `hardware_real_updated.png` (hoặc vẽ lại mũi tên vector sạch bằng TikZ/matplotlib nếu cần giữ chú thích `1–5`), đồng thời đảm bảo sơ đồ trục tọa độ thân robot và vị trí gắn IMU nhất quán với Mục II-A.

### 3.2. Kiểm tra trực quan PDF thực tế của Hình 5, 7, 8, 15, 18 (`BSMC_v6_content_revised.pdf`)
Kiểm tra trực tiếp ảnh render `v6_page-08.png`, `v6_page-09.png`, `v6_page-13.png`, `v6_page-15.png`:
1. **Hình 5 (`v6` tr. 8, `v6_page-08.png`):** Hiển thị `(a) Simulation: Centered` và `(b) Simulation: Offset 5 cm`, có legend ở `(a)`. Tuy nhiên được tạo bằng `/CropBox` từ `payload_rmse.pdf` nên còn dữ liệu ẩn của nửa dưới trong luồng PDF -> **`rerun` (xuất PDF độc lập)**.
2. **Hình 7 & Hình 8 (`v6` tr. 9, `v6_page-09.png`):** Được cắt bằng `/CropBox` từ `startup_comparison.pdf`; còn sót vệt nét đứt bị cắt cụt phía trên `Simulation: C1.0` (Hình 7) và `Simulation: C1.5` (Hình 8), đồng thời bảng màu khác với Hình 6 ngay bên cạnh -> **`rerun` (xuất PDF độc lập)**.
3. **Hình 15 (`v6` tr. 13, `v6_page-13.png`) — LỖI NGHIÊM TRỌNG:** Do cắt nửa dưới của `payload_rmse.pdf` bằng `/CropBox`, hai panel bị đánh nhãn sai là **`(c) Hardware: Centered`** và **`(d) Hardware: Offset 5 cm`** (lẽ ra là `(a)` và `(b)`), và **mất hoàn toàn khung chú giải (legend)** -> **`rerun` (bắt buộc xuất lại từ `matplotlib` với `(a)`, `(b)` và legend đầy đủ)**.
4. **Hình 18 (`v6` tr. 15, `v6_page-15.png`):** Hiển thị 4 panel `Hardware: N, C1.0, C1.5, E1.5` với legend ở trên, nhưng vẫn dùng `/CropBox` từ `startup_comparison.pdf` -> **`rerun` (xuất PDF độc lập để loại bỏ dữ liệu ẩn)**.

### 3.3. Kiểm tra chéo các con số & trích dẫn
- **`0.125` vs `0.108`:** Trong `v6` (tr. 4, Mục IV-A) và `simulation_protocol.tex` (dòng 3), quỹ đạo tròn chuẩn có $R = 1.0\text{ m}$, $\Omega = 0.108\text{ rad/s} \Rightarrow v_r = 0.108\text{ m/s}$ (không dùng `0.125`). Cần giữ thống nhất `0.108` trên toàn bài.
- **Biên độ quỹ đạo hình số 8:** Cần ghi rõ biên độ $x, y$ và tần số góc của quỹ đạo số 8 (PT (32) trong `v6` tr. 4) khớp với mã mô phỏng/thực nghiệm.
- **Thời gian hồi phục `7.24 s` vs `6.88 s`:** Khớp chính xác giữa `manual_recovery.tex` (dòng 3: `6.88 / NR / 7.24 s` cho Backstepping / SMC / BSMC) và `v6` (tr. 15, `v6_page-15.png` / văn bản Mục VII-D).
- **Trích dẫn (`[1]`–`[15]`):** `v6` có 15 tài liệu tham khảo, nhưng `paper/references.tex` (`07/11/2026`) chỉ có 12 mục (thiếu `[6]` Li & Zhai 2022, `[7]` Rodríguez-Arellano et al. 2023, `[14]` Khalil 2002). Cần đồng bộ `references.tex` với bản `v6`.

---

## 4. Bảng Tổng Hợp Các Bảng và Hình Đề Xuất

| Đối tượng | Nguồn dữ liệu / Script | Hành động | Ưu tiên |
|---|---|---|---|
| **Hình 15** (`payload_rmse_hardware.pdf`) | `build_assets.py` / `build_integrated.py` | `rerun` (xuất độc lập, sửa nhãn `(a),(b)`, thêm legend) | **P0 (Bắt buộc)** |
| **Hình 5, 7, 8, 18** | `build_assets.py` / `build_integrated.py` | `rerun` (xuất PDF độc lập, bỏ `/CropBox` clipping) | **P0 (Bắt buộc)** |
| **Hình 9(b)** (Apparatus) | `figures/hardware_real_updated.png` | `correct` (thay ảnh cũ, vẽ mũi tên vector sạch nếu giữ nhãn `1–5`) | **P1 (Cao)** |
| **Bảng VII, VIII, XV** | `paper/tables/*.csv` | `add` / `correct` (bổ sung file CSV nguồn còn thiếu để kiểm chứng) | **P1 (Cao)** |
| **Bảng ESP-NOW (ngữ cảnh)** | `manual_recovery.tex` (dòng 15) | `move` / `add` (chỉ đặt ở bối cảnh/hạn chế nếu khôi phục) | **P2 (Trung bình)** |
| **Bảng bước nhảy không tải (`Tv, Tw`)** | Log thực nghiệm (nếu có) | `add` nếu có log gốc, `remove` nếu không có | **P2 (Trung bình)** |
