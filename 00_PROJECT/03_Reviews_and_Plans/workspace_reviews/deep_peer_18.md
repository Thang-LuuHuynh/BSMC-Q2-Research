# Peer review chéo: Sol `sol_ieee_18.md` vs Deep `deep_ieee_18.md`

**Người thực hiện:** worker `task_61cf6e1a5102`  
**Ngày:** 18-11-2026  
**Nguồn đọc:** `sol_ieee_18.md` (247 dòng), `sol_peer_18.md` (158 dòng, bản Sol phản biện Deep), `deep_ieee_18.md` (783 dòng), `BSMC_v6_content_revised.pdf`, `paper_exams/GTSD_2022_paper_376.pdf`, `paper_exams/uffile-upload-no-title31069.pdf`.  
**Phạm vi:** chỉ đọc nguồn; không sửa PDF, không sửa hai báo cáo cũ, không chạy lại toàn bộ 10 bài mẫu. Đã kiểm tra lại các anchor v6 và hai mẫu trong `paper_exams`; các mẫu còn lại chỉ spot-check khi cần đối chiếu.  
**Quy ước:** `v6 tr.X` = trang PDF; `Sol §Y` = mục trong báo cáo Sol; `Deep §Y` = mục trong báo cáo Deep.  
**Nhãn phán quyết:** **A** = đồng ý; **RD** = Deep phải sửa; **RS** = Sol phải sửa; **U** = chưa giải quyết được nếu không có venue/author kit hoặc log gốc.

---

## 0. Tóm tắt điều hành

1. **Không có xung đột dữ liệu nghiêm trọng về v6**: các con số chính (Bảng XI, XIV, XVI; PT 17–22; PT 33–39) đều khớp. Bất đồng chủ yếu là **cách suy luận** và **phạm vi áp dụng chuẩn IEEE**, không phải số liệu.
2. **Sol đúng ở điểm quan trọng nhất về provenance**: trong workspace không có CFP/author kit của venue đích, nên không được biến quan sát từ bài mẫu thành “quy định IEEE”. Deep §9 đã có caveat nhưng tiêu đề và nhiều câu vẫn quá chắc.
3. **Deep đúng ở chỗ Sol bỏ sót mẫu IEEE đã xuất bản**: GTSD 2022 là bài IEEE conference thật (7 trang, header/copyright IEEE), trong khi S1/S2 của Deep chỉ là preprint. Tuy nhiên, chính GTSD lại **vi phạm nhiều “chuẩn”** mà Deep coi là quy định: abstract 70 từ, keywords không alphabet, tên “Trong Tai, Nguyen”, “VietNam”, caption `Fig. 1:`. Điều này xác nhận lập luận của Sol: đó là **chuẩn biên tập**, không phải cổng chấp nhận.
4. **Bất đồng về số trang/float cần hạ nhiệt**: Deep dùng S1/S2 (3–11 hình, 0–1 bảng) làm chuẩn, nhưng GTSD có **15 hình + 3 bảng trong 7 trang** (18 float/7 trang ≈ 2,57 float/trang), còn v6 là 34/17 ≈ 2,0. Vậy mật độ thô của v6 **không** bất thường; vấn đề thật là bảng trùng, hình 12 panel full-width, palette không nhất quán và khoảng trắng cuối trang. Deep phải sửa benchmark này.
5. **Baseline SMCH**: Deep gọi “không công bằng/straw man” là suy diễn quá mức. V6 tr.11 đã tự nói `k1=k2=k3=0` **không đủ bằng chứng** SMCH triển khai PT (25)–(26), và “physical rankings refer to the recorded profiles”. Đúng là SMCH không phải baseline SMC like-for-like, nhưng **không được suy ra unfairness chỉ từ zero gains**; phải hỏi tác giả đó là profile legacy, pure-compensation hay lỗi cấu hình.
6. **C1.0**: Deep gọi là “outlier” và đề nghị nếu không lặp lại thì báo outlier — trái với yêu cầu không loại bỏ kết quả bất lợi đơn lẻ. V6 tr.16 nói rõ “C1.0 and E1.0 retain the opposite ordering” và “Both outcomes are retained”. C1.0 phải **giữ nguyên như counterexample**, không exclude; chỉ được chẩn đoán và báo cáo trung thực.
7. **Đồng thuận về thống kê**: cả hai đều yêu cầu repeat/CI hoặc hạ claim. Sol mạnh hơn ở “5 lần độc lập, median/IQR, bootstrap CI, predeclare endpoint”; Deep mạnh hơn ở “lap-to-lap SD và seed sweep” như biện pháp tạm thời. Hợp nhất: 3–5 repeat độc lập (ưu tiên 5), lap-to-lap chỉ là bổ sung, không thay thế.
8. **Kết luận:** giữ khung của Deep (audit định lượng, locator, tiếng Anh) nhưng sửa 14 chỗ về suy luận/benchmark; giữ khung của Sol (provenance, comparison contract, uncertainty taxonomy) nhưng sửa một số lỗi locator nhỏ. Không cần viết lại toàn bộ báo cáo.

**Bổ sung sau khi đọc `sol_peer_18.md`:** Sol nhấn thêm ba điểm mà Deep phải sửa: (i) không dùng 3 lap như `n=3` và không hứa Wilcoxon/CI với `n=3–5`; (ii) không gọi `SMCH` là legacy/untuned nếu chưa có provenance — nhãn an toàn là “recorded hardware SMC-labeled profile (`SMCH`)”; (iii) bỏ “title ≤15 từ” như một rule và sửa abstract “reduced” thành “was lower in the retained …”.

---

## 1. Phạm vi và cách kiểm tra

- Đọc toàn văn `sol_ieee_18.md` và `deep_ieee_18.md`.
- Trích lại v6 các trang 3, 5, 6, 9, 11, 13, 16 để xác minh anchor; kiểm tra trực tiếp hai PDF trong `paper_exams`.
- Không đọc lại toàn bộ 10 bài mẫu chủ đề; chỉ giữ các kết luận đã kiểm tra ở Deep, trừ khi Sol đưa ra locator mới.
- Không dùng `anti_audit_18.md`, `review_18_workflow.md` hay bất kỳ file nào khác ngoài hai báo cáo và các PDF nêu trên.

---

## 2. Bảng phán quyết theo vấn đề

| # | Vấn đề | Sol nói gì | Deep nói gì | Phán quyết | Hành động reconciled |
|---|---|---|---|---|---|
| 1 | **Provenance của “quy định IEEE”** | Không có author kit/CFP; không được lấy bài mẫu làm luật; không thể xác nhận page limit, abstract length, font, copyright, reference style (Sol §1, §3.3). | Deep §9 đặt tiêu đề “Quy định IEEE chính thức” và liệt kê abstract 150–250, index terms alphabet, US Letter, 300/600 dpi, author name order… | **RD + U** | Đổi Deep §9 thành “Chuẩn biên tập IEEE tham chiếu (chưa đối chiếu author kit)”; phân loại rõ **gate** (page limit, paper size, template, anonymity, copyright, reference style, supplement, PDF eXpress) vs **style preference** (abstract length, keyword order, `Fig.`, author comma, caption period). Không dùng bài mẫu làm gate. |
| 2 | **Bộ mẫu** | Sol dùng GTSD 2022 (IEEE conference thật) + JST 2023 (không IEEE). | Deep dùng 10 bài chủ đề, chỉ S1/S2 là IEEE-format preprint; bỏ sót `paper_exams`. | **RD** | Thêm GTSD làm **mẫu IEEE chính**; giữ 10 bài chủ đề cho độ phủ phương pháp; nói rõ “trong 10 mẫu chủ đề chỉ 2 bài IEEE-format, cộng GTSD là mẫu IEEE đã xuất bản”. Không dùng JST làm chuẩn IEEE. |
| 3 | **Abstract, keywords, tên tác giả** | Abstract nên 180–220 từ; không cần architecture; `VietNam` → `Vietnam`; dùng `labeled` (Sol §5.2, §5.9). | Deep nói 252 từ “vượt nhẹ ngưỡng 150–250”, index terms 7 “chưa alphabet”, tên “Trong Tai, Nguyen” **sai**, “VietNam” sai. | **RD** | GTSD có abstract **70 từ**, 6 keywords **không alphabet**, tên **“Trong Tai, Nguyen”**, **“VietNam”**, caption `Fig. 1:` — vẫn được xuất bản IEEE. Vậy: 252 từ (248–252 tùy tokenizer) không phải lỗi tuân thủ; 180–220 là mục tiêu biên tập. Index terms alphabet là **khuyến nghị**, không phải gate. Comma trong tên là **style preference**, không phải “sai” tuyệt đối. Vẫn nên sửa `VietNam` và thống nhất tên. |
| 4 | **Page limit/template/khổ giấy** | Chưa chốt venue thì không được áp template/page limit; v6 thiếu header/copyright **không tự động là lỗi** vì có thể là review manuscript (Sol §5.1). | Deep: 17 trang “không phải IEEE conference 6–8 trang”; A4 thay vì US Letter; nên chuyển Letter. | **U + RD** | GTSD: 7 trang, Letter, header/copyright IEEE. JST: 6 trang, A4, không IEEE. Không có CFP. Vậy: page limit/khổ giấy/copyright là **venue-specific, chưa kết luận**. Deep phải bỏ câu “17 trang không phải IEEE conference” như một phán quyết tuyệt đối; đổi thành “nếu venue 6–8 trang thì 17 là quá; nếu journal 12–28 trang thì 17 có thể chấp nhận”. Không tự chèn header GTSD. |
| 5 | **Mật độ float/benchmark** | V6 dài, nhiều protocol/hình/bảng làm loãng thông điệp; giảm bảng/hình trùng; giữ các bảng phân biệt estimand (Sol §4, §5.6). | Deep: 34 float/17 trang ≈2/trang; “mẫu IEEE 8 trang chỉ 3–11 hình, 0–1 bảng”; đề nghị cắt còn 6–7 hình, 4–5 bảng cho conference. | **RD** | Benchmark của Deep sai vì bỏ GTSD: **GTSD có 15 hình + 3 bảng trong 7 trang** (18 float, 2,57/trang), dày hơn v6. Mật độ thô không phải bất thường. Vấn đề thật: bảng trùng (V/VI, XII/XIII, IX/XVI), Hình 2 12 panel full-width, palette/legend khác nhau, khoảng trắng cuối trang. Hành động: gộp theo **thông điệp**, không theo số đếm; với conference 6–8 trang mới đưa protocol table vào supplement; với journal giữ startup/recovery. Nguyên nhân khoảng trắng (`figure*`, `\balance`, `\raggedbottom`) **chưa xác minh** nếu không có source LaTeX; chỉ nêu như giả thuyết. |
| 6 | **Cấu trúc/organization paragraph** | Giữ cấu trúc hiện tại; chỉ thêm “paper organization” nếu venue yêu cầu; bài đã dễ theo (Sol §4). | Deep: thêm đoạn organization, mở rộng Introduction. | **RD (một phần)** | Đồng ý giữ thứ tự section. Organization paragraph là **optional**, không P0; GTSD có roadmap paragraph, S1 có organization, nhưng không bắt buộc. Với conference 8 trang, bỏ; với journal, có thể thêm 2–3 câu. |
| 7 | **Introduction/Related Work** | Không trực tiếp nói intro mỏng; tập trung vào rút abstract/title, làm rõ SMC, repeats. | Deep: intro ~360 từ, 15 refs, quá mỏng so với 21–62 refs; thiếu STC/DOB comparison. | **U (một phần)** | Không xung đột số liệu: 15 refs thấp hơn corpus. Với **journal**: mở rộng 1,5–2 trang, 30–40 refs, thêm bảng so sánh định tính. Với **conference 6–8 trang**: thêm 5–8 refs trọng yếu và 1 đoạn related work, không cần 2 trang. Đây là P1, không P0. |
| 8 | **Baseline SMCH** | Phải phân biệt numerical SMC (PT 25–26) và hardware `SMC_H`; thêm “comparison contract”; không trình bày như cùng một implementation (Sol §5.5). | Deep: SMCH `k1=k2=k3=0`, RMSE 15,91–22,95 cm; gọi “không công bằng”, “straw man”, yêu cầu tune hoặc bỏ so sánh. | **RD** | Zero gains **không đủ** để kết luận unfairness. V6 tr.11 đã nói rõ zero gains không đủ bằng chứng SMCH implements (25)–(26), và physical rankings chỉ là recorded profiles. Đúng: SMCH **không phải baseline SMC like-for-like**, kết quả SMCH **không đủ** để kết luận SMC nói chung kém. Sai: suy ra “không công bằng”. Hành động: dùng nhãn trung tính **“recorded hardware SMC-labeled profile (`SMCH`)”**; chỉ gọi legacy/untuned nếu có provenance/tuning log; thêm comparison contract, bỏ suy luận SMC-vs-BSMC; tùy chọn tune SMC/STC; hỏi tác giả vì sao gains = 0. **U** về ý định/cấu hình. |
| 9 | **C1.0** | Một run/condition; không được suy diễn quá mức; hạ claim (Sol §5.4). | Deep: C1.0 là “outlier”, “điểm yếu lớn nhất”, nếu không lặp lại thì “báo outlier”, kiểm tra/fix. | **RD** | C1.0 là **adverse retained case**, không phải outlier để loại. V6 tr.16: “C1.0 and E1.0 retain the opposite ordering”, “Both outcomes are retained”. Số liệu: Bảng XIV C1.0 BSMC 3,54 vs Backstepping 2,57 cm; Bảng XVI peak 21,20 vs 4,17 cm, P5 29,6 vs 100%, T5 8,32 vs 2,04 s. Phải giữ, báo cáo, điều tra **như giả thuyết** (camera relocalization, tag occlusion, initial placement, gain profile) nhưng **không gán nguyên nhân** khi chưa có log. Nếu repeat cho thấy biến thiên, báo distribution; nếu one-off, mô tả one-run variability. **U** về nguyên nhân/repeatability. E1.0 `ND`/`P5=100` không nhất thiết là mâu thuẫn: metric/window/coverage khác nhau; cần giải thích, không “fix” bằng loại dữ liệu. |
| 10 | **Thống kê/repeat** | 5 lần độc lập/controller×load×placement; randomize; median/IQR + bootstrap CI; predeclare endpoint; nếu không, hạ claim (Sol §5.4). | Deep: 3 repeat cho N/C1.0/E1.5; 20–30 seed; lap-to-lap SD; sensitivity ±20%; 95% CI. | **A + RD** | Đồng ý mục tiêu. Hợp nhất: **không dùng 3 lap như `n=3`**; 3–5 repeat độc lập (ưu tiên 5) cho N, C1.0, E1.5 (thêm C1.5 nếu đủ nguồn lực); randomize; báo raw points + effect estimates + interval; **không hứa Wilcoxon/CI chặt với `n=3–5`** — nếu chỉ có 3–5, mô tả và nêu rõ hạn chế power; predeclare primary endpoint. Lap-to-lap SD chỉ là **within-run dispersion**, không thay thế repeat độc lập. Nếu không làm được, hạ toàn bộ abstract/conclusion về “retained run(s)”. |
| 11 | **Title/abstract content** | Bỏ “Research on”; 180–220 từ; nêu denominator “single-seed/one-run”; bỏ architecture (Sol §5.2). | Deep: title “Backstepping Trajectory Tracking of Differential-Drive Mobile Robots…”; abstract 200–230, số liệu 17–20%; có “accurate/moderate/good” đã sửa. | **A + RD** | Đồng ý bỏ “Research on”, bỏ architecture, thêm denominator. Chọn **singular** “a Differential-Drive Mobile Robot” nếu bài về một platform (chính xác hơn); giữ plural nếu muốn claim phương pháp tổng quát. Abstract 180–220, thêm “single-seed numerical campaign” và “one-run-per-condition hardware campaign” như Sol. Giữ “bounded/local/sliding-mode-inspired”; tránh “accurate/moderate/good”. |
| 12 | **Uncertainty taxonomy** | Tách 4 loại: plant/model, measurement, experimental/statistical, inferential; không dùng “uncertainty” chung (Sol §5.3, §6.3). | Deep §8 gọi chung “uncertainty”, dù có tách simulation/hardware. | **A** | Adopt Sol: đổi tên Deep §8 thành “Bất định mô hình, đo lường, thực nghiệm và suy luận”; sửa abstract “model uncertainties” → “prescribed model perturbations”; không dùng “uncertainty” để chỉ one-run variability. |
| 13 | **Caption/hình** | V6 caption tốt hơn mẫu; giữ self-contained, bỏ kết luận khỏi caption; kiểm tra legibility; thêm n/seed/window (Sol §4, §6.2). | Deep: nhiều lỗi cụ thể (Fig 6 “original colors”, Fig 8 “same conventions”, Fig 10 “Hardware Architecture.”, Fig 15 bắt đầu (c)(d), palette khác nhau). | **A + RD** | Hai bên không xung đột: caption v6 tốt hơn S1/S2 nhưng vẫn chưa camera-ready. Giữ self-contained; sửa 4 lỗi cụ thể; palette/linestyle chung; font ≥8 pt; không dùng `Fig. 1:` kiểu GTSD. Không cần viết lại toàn bộ caption. |
| 14 | **Locator Sol** | Sol dẫn GTSD/JST và v6. | Deep không kiểm tra. | **RS (nhỏ)** | GTSD references là **tr.6–7**, không phải 5–6; tr.7 là references, không phải “không có nội dung chính”; copyright IEEE nằm ở **header**, không phải footer; introduction kết thúc bằng **roadmap paragraph**, không phải “sơ đồ”. JST Figs 2–6 đều ở **tr.5**, không phải 4–5; “precisely tracked” nói về **ESO ước lượng total model uncertainty**, không phải wheel-slip tracking. V6 “single lap” ở **tr.4**, seed ở **tr.5**. |
| 15 | **Locator Deep** | — | Deep dẫn v6/S1–S10. | **RD (nhỏ)** | Deep §2.2 ghi Bảng VIII ở tr.8: **sai**, Bảng VIII ở **tr.9**. Deep ghi “references 23–62”: S1 chỉ có **21 refs**, nên range đúng là **21–62**. Deep bỏ GTSD khỏi bộ mẫu. Deep dùng benchmark “0–1 bảng” cho IEEE 8 trang: **sai** vì GTSD có 3 bảng. Các anchor v6 khác đã kiểm tra đều đúng. |
| 16 | **Template/copyright** | Không tự sao chép header GTSD; manuscript/review template có thể khác camera-ready (Sol §5.1). | Deep: “Conference có copyright notice; v6 không copyright; bổ sung theo template”; “A4 → Letter nếu IEEE conference”. | **U + RD** | Đồng ý Sol: không tự chèn header/copyright; chỉ làm theo author kit. Deep giữ câu conditional, nhưng hạ khỏi P0; A4/Letter và copyright là **U** cho đến khi có CFP. |
| 17 | **Title ≤ 15 từ** | Sol peer: không phải rule; Deep checklist ghi “Title ≤ 15 từ” như yêu cầu. | Deep §10.5 có checklist “Title ≤ 15 từ”. | **RD** | Bỏ con số 15 như rule; giữ khuyến nghị “short, specific title”. GTSD dùng title 7 từ; không có chuẩn số từ. |
| 18 | **Abstract causal/repeatability wording** | Sol peer: “reduced” và “On hardware, it reduced” gợi causal/repeatable; dùng “was lower in the retained single-seed/one-run …” | Deep abstract rewrite: “BSMC reduced …” và “On hardware, it reduced …”. | **RD** | Đổi thành “was 16.5–20.4% lower … in the retained single-seed simulations” và “the recorded BSMC profile had lower RMSE … in five of seven one-run conditions”; nêu rõ hai adverse case C1.0/E1.0. |

**Tổng hợp phán quyết:** nhiều dòng vừa RD vừa U; không có mâu thuẫn số liệu v6.

---

## 3. Kiểm tra locator

### 3.1. Anchor v6 (đã kiểm tra trực tiếp)

| Anchor | Trang thực | Trạng thái |
|---|---:|---|
| PT (3)–(7) | 2 | Đúng |
| PT (13)–(22) | 3 | Đúng; PT (17) và (22) cùng tr.3 |
| PT (33)–(39) | 5 | Đúng |
| Bảng V / VI / VII | 6 / 7 / 8 | Đúng |
| Bảng VIII / IX | 9 / 9 | Đúng; **Deep §2.2 ghi Bảng VIII ở tr.8 là sai** |
| Bảng XI | 11 | Đúng; SMCH `k1=k2=k3=0` |
| Bảng XIV | 13 | Đúng; C1.0 3,54 vs 2,57 cm |
| Bảng XVI | 16 | Đúng; C1.0 peak 21,20 vs 4,17 cm |
| Hình 12 / 13 / 14 / 15 | 12 / 12 / 13 / 13 | Đúng |
| Hình 18 | 15 | Đúng |
| “one lap” | 4 | Đúng; Sol ghi tr.5 là composite chưa chính xác |
| seed 20260721 | 5 | Đúng |

### 3.2. Mẫu GTSD 2022 (IEEE conference thật)

| Claim | Sol | Thực tế | Trạng thái |
|---|---|---|---|
| Venue, tiêu đề | GTSD 2022; “Indoor Mobile Robot Positioning using sensor fusion” | Đúng; header + ISBN/©2022 IEEE | Đúng |
| Số trang | 1–6 dùng so sánh; tr.7 không nội dung chính | 7 trang; tr.7 là **references** | **RS**: tr.7 là back matter, không trống |
| References | tr.5–6 | **tr.6–7** | **RS**: sai |
| Copyright | “chân trang đầu” | **header** dòng 1 | **RS**: sai vị trí |
| Introduction kết thúc | “sơ đồ tổ chức bài” | **roadmap paragraph** ở tr.1 | **RS**: wording |
| Tables 1–3 | tr.4–5 | Bảng 1–2 tr.4; Bảng 3 tr.5 | Đúng |
| Discussion/Conclusion | tr.6 | “V. DISCUSSION AND CONCLUSION” tr.6 | Đúng |
| Abstract ngắn, không SD/CI | Đúng | Abstract 70 từ; RMSE point estimate | Đúng |
| Keywords | Không alphabet | 6 keywords: Indoor localization, Indoor positioning, Localization, Ultra-Wideband, EKF, Sensor Fusion | Đúng |
| Author style | Không nêu | “Trong Tai, Nguyen”; “VietNam” | Bổ sung cho Deep |

### 3.3. Mẫu JST 2023 (không IEEE)

| Claim | Sol | Thực tế | Trạng thái |
|---|---|---|---|
| Venue/pages | JST 59(2A), 3/2023; PDF 1–6, printed 137–142 | Đúng | Đúng |
| Received/Revised/Accepted | Có | p1: 24/10/2022, 03/02/2023, 15/3/2023 | Đúng |
| Figs 2–6 | PDF tr.4–5 | **Tất cả ở tr.5** | **RS**: sai range |
| Conclusion + limitations | tr.5 | “5. CONCLUSION” tr.5; hạn chế vehicle speed/scaling force | Đúng |
| “precisely tracked” | Dùng như ví dụ overclaim | Câu gốc nói **“total model uncertainty can be precisely tracked by the ESO”**, không phải wheel-slip tracking | **RS**: context |
| Không có bảng metric | Đúng | Chỉ hình; không table | Đúng |

### 3.4. Bộ mẫu của Deep

- **Thiếu GTSD**: Deep bỏ sót bài IEEE conference đã xuất bản duy nhất trong `paper_exams`; đây là lỗ hổng lớn nhất về mẫu.
- **S1 chỉ 21 refs**, không phải 23; do đó range “23–62” sai, phải là **21–62**.
- **Benchmark “3–11 hình, 0–1 bảng”** dựa trên S1/S2 nhưng bỏ GTSD (15 hình, 3 bảng), nên không dùng để kết luận mật độ.
- Các anchor S1–S10 còn lại không phát hiện lỗi mới trong phạm vi spot-check.

---

## 4. Bốn bất đồng cốt lõi

### 4.1. Bài mẫu vs chuẩn IEEE chính thức

**Sol đúng về provenance, Deep đúng về nội dung chuẩn.** Không có author kit/CFP trong workspace; vì vậy:

- **Gate thật sự (phải lấy từ author kit):** page limit, paper size (Letter/A4), template, anonymity, copyright/footer, reference style, supplementary, PDF eXpress, copyright form.
- **Chuẩn biên tập IEEE (khuyến nghị, không phải gate):** abstract 150–250 từ, index terms alphabet, `Fig.` thay `Figure`, author name “Given Family”, caption self-contained, 300/600 dpi, SI units.
- **Bằng chứng GTSD:** bài IEEE đã xuất bản vẫn có abstract 70 từ, keywords không alphabet, tên có dấu phẩy, “VietNam”, caption `Fig. 1:`. Vì vậy, không được viết “v6 sai chuẩn IEEE” cho các mục này; chỉ được viết “khác chuẩn biên tập phổ biến, nên sửa nếu thuận”.
- **Deep phải sửa:** tiêu đề §9, câu “vượt nhẹ ngưỡng 150–250”, câu “tên tác giả sai”, câu “index terms chưa alphabet” như lỗi tuân thủ. Đổi thành “mục tiêu biên tập/khuyến nghị”.
- **Sol phải sửa:** nói rõ chỉ không xác nhận được **quy tắc venue**, chứ không phủ nhận sự tồn tại của chuẩn biên tập IEEE; không có căn cứ để biến chuẩn biên tập thành gate.

### 4.2. Số trang và mật độ float

- **Số trang:** v6 17 trang A4; GTSD 7 trang Letter; JST 6 trang A4. Nếu venue là conference 6–8 trang, 17 là quá; nếu journal 12–28 trang, 17 nằm trong dải mẫu. **Chưa có CFP nên chưa kết luận.** Deep phải bỏ câu “17 trang không phải IEEE conference” như phán quyết tuyệt đối; giữ như conditional.
- **Mật độ float:** GTSD 15 hình + 3 bảng = 18 float/7 trang = 2,57/trang; v6 34/17 = 2,0/trang. Vậy **mật độ thô của v6 thấp hơn GTSD**. Deep dùng S1/S2 (3–11 hình, 0–1 bảng) làm benchmark đã chọn mẫu bất lợi; phải sửa.
- **Vấn đề thật của v6:** (a) bảng trùng thông điệp (V/VI, XII/XIII, IX/XVI); (b) Hình 2 12 panel full-width, chữ nhỏ; (c) palette/legend khác nhau giữa Hình 2 và Hình 12–15; (d) khoảng trắng cuối trang 15–35% ở tr.2, 6, 9, 10, 12, 16, 17. Đây là lý do nên gộp, không phải vì “34 float là quá nhiều” so với mẫu.
- **Khuyến nghị:** gộp theo thông điệp; với conference 8 trang đưa Bảng III/IV/X/XI và Bảng IX vào supplement; với journal giữ startup/recovery vì là estimand khác nhau (Sol đúng).

### 4.3. Baseline SMCH

**Sự kiện:**
- Bảng XI tr.11: SMCH có `k1=k2=k3=0`; Backstepping/BSMC có `k1=1.163`, `k2=4.499`, `k3=3.300`.
- Bảng XIV tr.13: SMCH RMSE 15,91–22,95 cm; Backstepping 2,54–4,14; BSMC 2,48–3,54.
- V6 tr.11: “setting nominal gains to zero is not sufficient evidence that SMCH implements (25)–(26)”; “Physical rankings refer to the recorded profiles.”

**Phán quyết:** Deep **RD**. Không được nói “không công bằng/straw man” chỉ từ zero gains. Có ít nhất ba khả năng: (i) SMCH là profile legacy cố ý chỉ dùng compensation; (ii) cấu hình nhầm; (iii) profile được tune theo cách khác nhưng không lưu. Không có log/ý định tác giả thì không thể kết luận unfairness.

**Cách nói đúng:** “The recorded hardware SMC-labeled profile (`SMCH`) is not a like-for-like implementation of the numerical SMC benchmark; its RMSE cannot support a general SMC-vs-BSMC claim.” Hành động: dùng nhãn trung tính, thêm comparison contract (Sol §5.5), bỏ suy luận SMC nói chung, tùy chọn tune SMC/STC, hỏi tác giả vì sao gains = 0. Không gọi legacy/untuned nếu chưa có provenance. **U** về ý định/cấu hình.

### 4.4. C1.0

**Sự kiện:**
- Bảng XIV tr.13: C1.0 BSMC 3,54 cm vs Backstepping 2,57 cm; heading 3,86° vs 1,45°.
- Bảng XVI tr.16: C1.0 BSMC peak 21,20 cm, P5 29,6%, T5 8,32 s; Backstepping 4,17 cm, 100%, 2,04 s.
- V6 tr.16: “C1.0 and E1.0 retain the opposite ordering”; “Both outcomes are retained.”

**Phán quyết:** Deep **RD**. C1.0 **không phải outlier để loại**; đây là **adverse retained case/counterexample** mạnh nhất cho claim “uniform superiority”. Phải giữ trong mọi bảng/hình, báo cáo cả peak và RMSE, và thêm đoạn điều tra **như giả thuyết** (camera relocalization, tag occlusion, initial placement, gain profile, inner-loop PID) — **không gán nguyên nhân** khi chưa có log. Nếu repeat cho thấy C1.0 là biến thiên, báo distribution; nếu one-off, mô tả one-run variability — **không xóa, không đổi thành “outlier”**.

**E1.0 ND/P5=100:** Bảng XVI cho BSMC E1.0 `T5,10 = ND` nhưng `P5 = 100%`; đây **không nhất thiết là mâu thuẫn** vì metric/window/coverage khác nhau (P5 là phần trăm thời gian có coverage; T5,10 yêu cầu coverage ≥9,95 s). Phải giải thích trong footnote/text, không “fix” bằng loại dữ liệu. **U** về cách giải thích chính xác.

---

## 5. Những điểm hai bên đồng thuận

- V6 có nền tảng kỹ thuật tốt, minh bạch giả thiết và giới hạn chứng minh; không nên thêm công thức/đồ thị chỉ để dài.
- Giữ nguyên thứ tự section: model → control/stability → numerical protocol/results → hardware protocol/results → discussion/conclusion.
- Ấn tượng “audit report” là rủi ro; cần giảm “archived/retained/prescribed”, tăng claim–evidence.
- Abstract/title cần rút; bỏ “Research on”, bớt architecture, thêm denominator.
- Numerical SMC và hardware SMCH phải được phân biệt rõ; không trình bày như cùng một implementation.
- Thiếu repeat/CI là điểm yếu; nếu không bổ sung thì phải hạ claim.
- Caption v6 tốt hơn S1/S2 nhưng vẫn cần self-contained, n/seed/window, legibility.
- Không dùng “finite-time/robust stability/disturbance rejection guarantee” cho hệ sampled hardware khi chưa có proof tương ứng.
- `VietNam` → `Vietnam`; dùng American English (`labeled`, `modeling`).
- Không gọi `A_omega` là energy; đó là command activity.

---

## 6. Khuyến nghị hợp nhất (compact)

### P0 — trước khi nộp

1. **Lấy author kit/CFP và phân loại gate vs style.** Không tự chèn header/copyright GTSD; không áp page limit/khổ giấy khi chưa có CFP. Ghi rõ mọi mục “chuẩn biên tập” là khuyến nghị.
2. **Abstract/title 180–220 từ, có denominator.** Bỏ architecture; thêm “single-seed numerical campaign” và “one-run-per-condition hardware campaign”; bỏ “accurate/moderate/good”; giữ “bounded/local/sliding-mode-inspired”. Title singular nếu bài về một robot.
3. **Baseline + C1.0:** thêm comparison contract (domain/label/law/gains/pose/n); dùng nhãn trung tính “recorded hardware SMC-labeled profile (`SMCH`)”; bỏ suy luận SMC nói chung; **giữ C1.0** như adverse retained case, thêm đoạn điều tra như giả thuyết; giải thích E1.0 ND/P5=100. Không gọi unfair/outlier; không exclude.
4. **Thống kê:** 3–5 repeat độc lập (ưu tiên 5) cho N, C1.0, E1.5 (thêm C1.5 nếu đủ nguồn lực); randomize; báo raw points + effect estimates + interval; **không hứa Wilcoxon/CI chặt với `n=3–5`**; predeclare primary endpoint. Nếu không làm được, hạ abstract/conclusion về “retained run(s)”.
5. **Sửa các lỗi trình bày P0:** `VietNam`; `Figure` → `Fig.`; `labeled`; đơn vị `m·s`, `m²·s`, `kg·m²`; Bảng II `a` cm vs PT (3) m; Hình 15 (c)(d) → (a)(b); Hình 10 caption sentence case.

### P1 — tăng độ thuyết phục

6. **Page/float:** nếu conference 6–8 trang, dùng blueprint 8 trang và đưa protocol tables vào supplement; nếu journal, giữ 12–14 trang, gộp các cặp V/VI, XII/XIII, IX/XVI, 7+8, 5+15, 12+13; giảm khoảng trắng bằng `\balance`/`flafter`, bỏ `[H]` — nhưng coi đây là **giả thuyết**, chỉ xác nhận khi có source LaTeX.
7. **Related work:** journal mở rộng 1,5–2 trang, 30–40 refs, bảng so sánh STC/DOB/adaptive; conference thêm 5–8 refs trọng yếu và 1 đoạn, không cần organization paragraph.
8. **Caption/hình:** self-contained, bỏ kết luận khỏi caption, thêm n/seed/window; palette/linestyle chung; font ≥8 pt; kiểm tra 100%.
9. **Uncertainty taxonomy:** 4 loại (plant/model, measurement, experimental/statistical, inferential); sửa abstract “model uncertainties” → “prescribed model perturbations”; tách one-run variability.
10. **Notation/units:** nomenclature ngắn; đổi `m`/`a`/`d`/`J0`/`JO` xung đột; 3 s.f.; `m·s`, `m²·s`.

### P2 — hoàn thiện

11. Data availability, ORCID, AI disclosure, funding, supplement/video theo venue.
12. References 25–35, viết tắt tạp chí IEEE, DOI, publisher location.
13. Camera-ready checklist theo author kit, không theo GTSD.

---

## 7. Các câu cần sửa trong `deep_ieee_18.md`

| Vị trí | Câu hiện tại | Sửa thành |
|---|---|---|
| §0 #1 | “không phải một bài IEEE conference 6–8 trang” | “nếu venue là conference 6–8 trang thì 17 trang là quá; nếu journal 12–28 trang thì có thể chấp nhận” |
| §0 #2 | “34 float/17 trang… mẫu IEEE 8 trang chỉ 3–11 hình và 0–1 bảng” | “GTSD có 15 hình + 3 bảng/7 trang; mật độ v6 không bất thường; vấn đề là bảng trùng, Hình 2 12 panel, khoảng trắng” |
| §0 #5 | “Baseline SMC chưa công bằng… straw man” | “SMCH không phải baseline SMC like-for-like; zero gains không đủ kết luận unfairness; relabel và bỏ suy luận SMC nói chung” |
| §0 #10, §5.3, §10.1 | “outlier C1.0”, “nếu không lặp lại báo outlier” | “adverse retained case/counterexample; giữ nguyên, điều tra như giả thuyết, không gán nguyên nhân, không exclude” |
| §2.2 | “tr.8 … Bảng VII–VIII” | “tr.8 … Bảng VII; Bảng VIII ở tr.9” |
| §3.3 | “references 23–62” | “references 21–62” |
| §9 heading | “Quy định IEEE chính thức” | “Chuẩn biên tập IEEE tham chiếu (chưa đối chiếu author kit) và thực hành quan sát” |
| §9 abstract | “150–250 từ… vượt nhẹ ngưỡng” | “150–250 là mục tiêu biên tập; GTSD 70 từ; 252 từ không phải lỗi tuân thủ” |
| §9 author name | “tên tác giả có dấu phẩy sai” | “IEEE ưa dạng Given Family; GTSD cũng dùng dấu phẩy, nên đây là style preference, không phải gate” |
| §10.1 #5 | “cắt còn 6–7 hình, 4–5 bảng” | “gộp theo thông điệp; số lượng tùy venue; không dùng con số 6–7/4–5 làm chuẩn tuyệt đối” |
| §10.5 | “Title ≤ 15 từ” | “short, specific title; không có rule số từ” |
| §11.3 | “reduced … by 17–20%” | “was 16.5–20.4% lower … in the retained single-seed simulations” |
| §0 #5, §4.3, §6 P0 #3 | “legacy hardware profile” | “recorded hardware SMC-labeled profile (`SMCH`); legacy/untuned chỉ khi có provenance” |
| §0 #10, §8.4 | “3 repeat + paired test/Wilcoxon” | “3–5 repeat; raw points/effect estimates; không hứa Wilcoxon/CI chặt với n=3–5” |

---

## 8. Các câu cần sửa trong `sol_ieee_18.md`

| Vị trí | Câu hiện tại | Sửa thành |
|---|---|---|
| §2 Mẫu A | “References (tr. 5-6)” | “References (tr. 6–7)” |
| §2 Mẫu A | “tr. 7 không có nội dung chính” | “tr. 7 là references (back matter)” |
| §3.1 #1 | “copyright IEEE ở chân trang đầu” | “copyright IEEE ở header dòng đầu” |
| §3.1 #2 | “Introduction kết thúc bằng sơ đồ tổ chức bài” | “Introduction kết thúc bằng roadmap paragraph” |
| §3.2 #4 | “Figs. 2-6 (PDF tr. 4-5)” | “Figs. 2–6 đều ở PDF tr.5” |
| §3.2 #5 | “‘precisely tracked’ … không kèm sai số” | “câu gốc nói ESO ước lượng total model uncertainty ‘precisely’, không phải wheel-slip tracking; đây là ví dụ yếu” |
| §5.5 | “`SMC_H`” | “`SMCH` (ký hiệu của v6) hoặc định nghĩa `SMC_H` ngay lần đầu” |
| §4 (bảng Bất định) | “single lap ở tr.5” | “one lap ở tr.4; seed ở tr.5” |

Không có lỗi nội dung nghiêm trọng trong Sol; các lỗi trên là locator/wording, không làm thay đổi khuyến nghị.

---

## 9. Các điểm chưa giải quyết (cần coordinator/tác giả)

1. **Venue/CFP/author kit:** page limit, paper size, template, anonymity, copyright/footer, reference style, supplementary, PDF eXpress. Chưa có thì không thể chốt page budget hay “đúng chuẩn IEEE”.
2. **Vì sao SMCH có `k1=k2=k3=0`:** legacy, pure compensation, lỗi cấu hình, hay profile khác? Cần tác giả xác nhận; không suy đoán unfairness.
3. **C1.0 có lặp lại không:** cần rerun hoặc log; nếu không, chỉ được mô tả one-run variability. Không exclude.
4. **E1.0 `ND` nhưng `P5=100`:** cần giải thích coverage/mask; không phải outlier.
5. **Có thể chạy 5 repeat không:** nếu không, phải hạ claim; 3 repeat là tối thiểu nhưng chỉ nên mô tả, 5 là mục tiêu nếu muốn interval/effect ổn định hơn.
6. **Bản GTSD là camera-ready hay author PDF:** copyright/header cho thấy bản xuất bản, nhưng không thay thế author kit.
7. **Chuẩn IEEE chính thức:** không có bản guideline trong workspace; các kết luận “chuẩn biên tập” dựa trên kiến thức chung, cần đối chiếu IEEE Author Center/Editorial Style Manual nếu muốn trích dẫn.
8. **Thứ tự tên tác giả:** “Trong Tai Nguyen” hay “Nguyen Trong Tai” phải do tác giả xác nhận theo publication record/hộ chiếu; không tự đảo. Dấu phẩy hiện tại là bất thường, nhưng GTSD cũng dùng, nên chỉ sửa nếu tác giả đồng ý.
9. **Hard limit title/abstract:** nếu venue có giới hạn từ chính thức, phải đếm từ source LaTeX/submission system; 248–252 từ PDF không đủ để tuyên bố vi phạm.
10. **Nguyên nhân khoảng trắng/float placement:** cần source LaTeX và log build; không kết luận `figure*`, `\balance` hay `\raggedbottom` là thủ phạm chỉ từ PDF.
11. **Power thống kê với `n=3–5`:** không đủ cho Wilcoxon/CI chặt; nếu chỉ có 3–5, phải mô tả là descriptive/effect estimate, không tuyên bố significance.

---

## 10. Phán quyết cuối

- **Sol:** đúng về provenance, phạm vi bằng chứng, comparison contract, uncertainty taxonomy và mức độ thận trọng với one-run. Cần sửa một số locator/wording nhỏ; không cần đổi khuyến nghị.
- **Deep:** đúng về audit định lượng, locator v6, tiếng Anh, caption/units; nhưng **overstate** chuẩn IEEE, **overstate** mật độ float, **overstate** baseline “unfair”, và **sai framing** C1.0 là outlier. Cần sửa 14 điểm ở §7.
- **Hợp nhất:** giữ cấu trúc báo cáo Deep, thêm GTSD làm mẫu IEEE chính, hạ “quy định” thành “chuẩn tham chiếu”, giữ C1.0 như counterexample, đổi SMCH thành legacy profile + comparison contract, và dùng 3–5 repeat/CI hoặc hạ claim. Đây là bộ khuyến nghị cuối cùng nên chuyển cho tác giả.
