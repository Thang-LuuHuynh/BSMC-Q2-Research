# Báo Cáo Tích Hợp Kiểm Định Bằng Chứng, Phân Bổ Bảng/Hình và Kế Hoạch Thực Nghiệm (`anti_integrated_18.md`)

- **Tài liệu nguồn đối chiếu:**
  - `D:/AA1-phanmeM/orca/test1/BSMC_v2.pdf` (`v2`, 11 trang)
  - `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf` (`v6`, 17 trang A4, 18 Hình, 16 Bảng, 39 Phương trình, 15 Tài liệu tham khảo)
  - Phản biện chéo đã thống nhất: [sol_peer_18.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/sol_peer_18.md), [deep_peer_18.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/deep_peer_18.md), và chỉ đạo điều phối trong [review_18_workflow.md](file:///C:/Users/luuth/orca/workspaces/test1/Paper-BSMC/review_18_workflow.md).
- **Nguyên tắc tích hợp:** Không chỉnh sửa bài báo gốc; không bịa đặt dữ liệu; giữ nguyên mọi kết quả bất lợi (`C1.0`, `E1.0`); không suy diễn straw-man cho `SMC_H`; giữ các quy định phụ thuộc venue ở trạng thái `pending` (chờ author kit/CFP); tách bạch tuyệt đối **bằng chứng hiện có (`n=1`)** với **đề xuất thực nghiệm mới (`3–5` lần chạy độc lập)**.

---

## 1. Các Nguyên Tắc & Hiệu Đính Kỹ Thuật Bắt Buộc

1. **Giữ nguyên `C1.0` và `E1.0` như các trường hợp bất lợi được bảo lưu (`adverse retained cases`):**
   - `C1.0` (`v6` tr. 13, Bảng XIV: BSMC `3.54 cm` > Backstepping `2.57 cm`; `v6` tr. 16, Bảng XVI: peak `21.20 cm` > `4.17 cm`, `P5 = 29.6%`, `T5,10 = 8.32 s`) là **adverse observed case / counterexample**, **không** gọi là "statistical outlier" vì chỉ có `n = 1` run mỗi ô.
   - `E1.0` (`v6` tr. 13, Bảng XIV: BSMC `2.87 cm` > Backstepping `2.67 cm`, dù cửa sổ khởi động `P5 = 100%`, `T5,10 = ND`) là **adverse whole-run case**, phản ánh khác biệt giữa cửa sổ toàn trình và cửa sổ khởi động 10 s.
2. **Không suy diễn straw-man / unfairness cho `SMC_H`:**
   - `SMC_H` (`v6` tr. 11, Bảng XI: `k1 = k2 = k3 = 0`, `Ks1 = 0.024`, `Ks2 = 0.050`) được giữ nguyên với nhãn **"recorded hardware SMC-labeled profile (`SMC_H`)"**. Không gọi `SMC_H` là "untuned" hay "straw man"; thay vào đó bổ sung **Comparison Contract**: `SMC_H` không tương đương với benchmark SMC mô phỏng (PT (25)–(26)) và không dùng để kết luận công bằng ở cấp thuật toán.
3. **Tách biệt các đại lượng kỹ thuật hay bị nhầm lẫn:**
   - **Hệ số lọc encoder `0.30`** khác với **tuổi ảnh camera tối đa `0.30 s`** (`v6` tr. 11).
   - **PWM deadzone (`12%`)** (`v2` tr. 4, Bảng I) khác với **error deadband** (vùng chết sai số trong `bsmc_circle`, `v6` tr. 11). Không có bằng chứng khẳng định deadband làm hệ thực mất ổn định khi chưa có mã nguồn và mô hình đầy đủ.
   - **Thử nghiệm bước nhảy trong `v2` (tr. 5: `0 -> 0.15 m/s`, `0 -> 0.3 rad/s`, `Tv = 0.296 s`, `Tw = 0.642 s`)** là hiệu chuẩn phần cứng được báo cáo, nhưng văn bản `v2` không xác nhận tường minh đây là trạng thái không tải (*unloaded*).
   - **Command step dưới tải gắn sẵn (*loaded command step*)** khác với **bước nhảy tải khi đang chuyển động (*in-motion payload step*)**.
   - **Không khẳng định toàn bộ quỹ đạo tròn nằm trong cả hai lớp biên tuyến tính** khi chưa có kiểm tra từng mẫu (*per-sample evidence*), và không nhầm lẫn lớp biên bão hòa với giới hạn cắt ngưỡng lệnh đầu ra cuối cùng.
4. **Không trình bày giả thuyết chẩn đoán như nguyên nhân đã chứng minh:**
   - Các yếu tố như che khuất camera, relocalization, hay biến thiên thời gian đến của gói tin ESP-NOW chỉ được nêu là **giả thuyết chẩn đoán / hạn chế triển khai**, không phải nguyên nhân đã chứng minh cho `C1.0` hay chênh lệch giữa các bộ điều khiển.
5. **Quy định venue-specific ở trạng thái `pending`:**
   - Không áp đặt giới hạn trang (6–8 trang), khổ giấy (Letter vs A4), độ dài abstract (150–250 từ), hay copyright/footer từ bài mẫu (S1–S10, GTSD 2022) thành quy định chính thức khi chưa có CFP/author kit của venue đích.

---

## 2. Danh Sách Hành Động Cụ Thể Theo Định Vị `v2` / `v6` (`Keep` / `Correct` / `Add` / `Move`)

| Hành động | Định vị `v2` / `v6` | Nội dung hành động cụ thể |
|---|---|---|
| **`correct`** | `v6` tr. 1 (`Abstract`) | Thay Abstract 248 từ cũ bằng bản đã hiệu đính: nêu rõ phạm vi chứng minh Lyapunov cục bộ (vận tốc hằng số dương, lý tưởng), `single-seed` mô phỏng (giảm 16.5–20.4% ở 6 trường hợp tròn có tải), `one-run-per-condition` phần cứng (thấp hơn ở 5/7 điều kiện, bất lợi ở `C1.0` và `E1.0`), đánh đổi độ chính xác–hoạt động điều khiển (figure-eight `A_omega = 1.191`), bỏ khẳng định thực nghiệm chứng minh ảnh hưởng của *model uncertainties*, *inner-loop wheel-speed control*, *wireless communication*. |
| **`keep`** | `v6` tr. 3 (PT (17)–(22)) | Giữ nguyên Mệnh đề ổn định mũ cục bộ (tuyến tính hóa `A`, Routh–Hurwitz bậc ba, $V_L = e^\top P e$). Bổ sung 1 câu nêu rõ khoảng cách với `bsmc_circle` (có error deadband, tích phân yaw bị chặn `Kyaw`, hiệu chỉnh bán kính) và mô phỏng ($g_v = 0.98, g_\omega = 0.96$). |
| **`correct`** | `v6` tr. 4–5 (PT (28)–(30), Bảng III) & `v2` tr. 4 | Thống nhất tốc độ góc tham chiếu đường tròn $\Omega = 0.108\text{ rad/s}$ ($v_r = 0.108\text{ m/s}$, chu kỳ vòng $58.18\text{ s}$ đều / $59.18\text{ s}$ có ramp 2 s), loại bỏ nhầm lẫn `0.125` trong `v2` tr. 4. Ghi rõ biên độ quỹ đạo hình số 8 (PT (32)). |
| **`keep`** | `v6` tr. 6–9 (Bảng V–IX, Hình 4–8) | Giữ nguyên toàn bộ số liệu mô phỏng `single-seed` (kể cả `A_omega = 1.191` ở Bảng V và `NR` ở Bảng IX cho `C1.5`/`E1.5`). |
| **`correct`** | `v6` tr. 8 (Hình 5), tr. 9 (Hình 7, 8), tr. 13 (Hình 15), tr. 15 (Hình 18) | Xuất lại 5 hình này thành các tệp PDF độc lập từ `matplotlib` (bỏ cắt `/CropBox` từ `payload_rmse.pdf` và `startup_comparison.pdf`). Đặc biệt **Hình 15** phải sửa nhãn `(c), (d)` thành `(a), (b)` và khôi phục **legend** đầy đủ; đồng bộ bảng màu/nét vẽ với Hình 6. |
| **`correct`** | `v6` tr. 10 (Hình 9(b)) | Thay ảnh cũ `hardware_real.jpg` (có hộp bìa *Prato / Castrol GTX* và mũi tên `picture` đứt nét) bằng `hardware_real_updated.png` (hoặc vẽ lại mũi tên vector sạch nếu giữ nhãn `1–5`), đồng nhất trục tọa độ thân robot và vị trí IMU. |
| **`keep` + `correct`** | `v6` tr. 11 (Bảng XI), tr. 13 (Bảng XIV), tr. 14–15 (Bảng XV: `7.24 vs 6.88 s`), tr. 16 (Bảng XVI) | Giữ nguyên `SMC_H`, `C1.0`, `E1.0`, và số liệu hồi phục `7.24 s` (BSMC) vs `6.88 s` (Backstepping). Bổ sung **Comparison Contract** cho `SMC_H` và giải thích `E1.0` (whole-run vs startup window). |
| **`move` / `add`** | `v2` tr. 10–11 (Bảng VII ESP-NOW) & `v6` tr. 15 (Mục VII-D) | Nếu khôi phục số liệu ESP-NOW (`median 50 ms`, `jitter 22.7–36.6 ms`, `loss 2.36–5.88%`), chỉ đặt ở mục hạn chế/bối cảnh (hoặc Supplement), ghi rõ *inter-arrival variation* không phải độ trễ một chiều và không phải nguyên nhân đã chứng minh. |
| **`add`** | `v6` tr. 17 (`References`) | Đồng bộ `paper/references.tex` với `v6` (bổ sung `[6]` Li & Zhai 2022, `[7]` Rodríguez-Arellano et al. 2023, `[14]` Khalil 2002; bổ sung 1–2 trích dẫn EKF ngắn gọn nếu cần). |

---

## 3. Kế Hoạch Thực Nghiệm & Chẩn Đoán Đề Xuất (`Proposed`, Chưa Phải Bằng Chứng Hiện Có)

> **Lưu ý:** Toàn bộ các mục dưới đây là **kế hoạch đề xuất**, tách biệt hoàn toàn với dữ liệu hiện có (`n = 1` run × 3 vòng tương quan).

1. **Ưu tiên P0 — Chẩn đoán `C1.0` (Diagnostic Priority):**
   - Kiểm tra log thô của run `C1.0` (timestamp, độ tươi ảnh camera `0.30 s`, sự kiện relocalization, vị trí đặt ban đầu, cấu hình gain) để xác định đây là sự cố đơn lẻ hay lặp lại, tuyệt đối không loại bỏ run khỏi báo cáo.
2. **Ưu tiên P0 — Lặp lại độc lập phần cứng (`3–5` runs, ưu tiên `5` runs):**
   - Tách biệt rõ **các run hiện có (`n = 1`)** với **khối thử nghiệm cân bằng mới (new balanced blocks)** cho các điều kiện trọng tâm (`N`, `C1.0`, `E1.5`, và `C1.5` nếu đủ nguồn lực).
   - Ngẫu nhiên hóa thứ tự chạy; báo cáo điểm thô, `median [IQR]` và khoảng tin cậy bootstrap 95% cho hiệu cặp đôi (*paired difference*). Dùng 3 vòng liên tiếp trong 1 run chỉ để mô tả độ phân tán nội tại (*within-run lap dispersion*), không thay thế lặp độc lập.
3. **Ưu tiên P1 — Đối chứng tách hiệu ứng cốt lõi vs khâu phụ trợ (`Gain-matched nominal`):**
   - Chạy đối chứng **gain-matched nominal controller** (giữ nguyên các vòng phụ trợ và cắt ngưỡng lệnh giống BSMC, chỉ khác khâu bù BSMC) để tách tác động thực của thuật toán cốt lõi so với khâu phụ trợ (`Kyaw`, deadband, hiệu chỉnh bán kính).
4. **Ưu tiên P1 — Quét seed mô phỏng (`20–30` seeds):**
   - Thực hiện quét `20–30` seeds độc lập với nhiễu đo/mất mẫu camera được lấy mẫu lại thực sự, tách riêng seed tinh chỉnh và seed đánh giá.
5. **Ưu tiên P2 — Thử nghiệm bước nhảy có tải & chuẩn hóa bước nhảy không tải:**
   - Nếu bổ sung `Tv = 0.296 s`, `Tw = 0.642 s` từ `v2` tr. 5, cần đính kèm log gốc và ghi rõ trạng thái tải; nếu chạy mới, phân biệt rõ *loaded command step* (tải gắn sẵn) với *in-motion payload step*.

---

## 4. Phân Bổ Bảng và Hình Đề Xuất (Main Paper vs Supplement)

| Đối tượng | Vị trí đề xuất | Nguồn dữ liệu / Script | Hành động | Ưu tiên |
|---|---|---|---|---|
| **Hình 15** (`payload_rmse_hardware.pdf`) | **Main** (Mục VII-B) | `build_assets.py` / `build_integrated.py` | `rerun` (xuất độc lập, sửa nhãn `(a),(b)`, thêm legend) | **P0** |
| **Hình 5, 7, 8, 18** | **Main** (hoặc Hình 7–8 sang **Supplement** nếu conference 6–8 tr.) | `build_assets.py` / `build_integrated.py` | `rerun` (xuất PDF độc lập, bỏ `/CropBox`) | **P0** |
| **Hình 9(b)** (Apparatus & trục tọa độ/IMU) | **Main** (Mục VI-A) | `figures/hardware_real_updated.png` | `correct` (ảnh sạch, mũi tên vector nếu giữ `1–5`) | **P1** |
| **Bảng VII, VIII, XV** | **Main** (Journal) / **Supplement** (Conference 6–8 tr.) | `paper/tables/*.csv` | `add` / `correct` (đồng bộ CSV nguồn còn thiếu) | **P1** |
| **Bảng đối chứng `Gain-matched nominal` & `3–5` repeats** | **Main** (khi có dữ liệu mới) | Chiến dịch thực nghiệm mới | `add` (proposed) | **P1** |
| **Bảng ESP-NOW (`v2` Bảng VII) & Bước nhảy (`Tv, Tw`)** | **Supplement** (nếu khôi phục/có log) | `manual_recovery.tex` / log gốc | `move` / `add` (có điều kiện) | **P2** |
