# Báo cáo rà soát độc lập: định dạng IEEE và tiếng Anh cho bản thảo BSMC v6

**Người thực hiện:** worker `task_4c88928161e8`  
**Ngày:** 18-11-2026  
**Nguồn chính:** `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf` (17 trang, A4, tạo ngày 14-11-2026)  
**Nguồn so sánh:** 10 bài mẫu trong `D:/AA1-phanmeM/orca/test1` (đã quét toàn bộ danh mục, đọc sâu 10 bài thuộc 5 nhóm chủ đề)  
**Phạm vi:** chỉ đọc file nguồn; không sửa PDF, không gửi bài ra ngoài, không dùng các file `_analysis/*.md` có sẵn để bảo đảm tính độc lập.  
**Quy ước locator:** `v6 tr.X` = trang X của PDF v6; `PT (n)` = phương trình (n); `Bảng IX`, `Hình 2` = float trong v6; `S1 tr.Y` = bài mẫu số 1, trang Y.

---

## 0. Tóm tắt điều hành

1. **v6 là một bài báo kỹ thuật trung thực và có dữ liệu tốt, nhưng đang được trình bày như một báo cáo kiểm toán nội bộ 17 trang**, không phải một bài IEEE conference 6–8 trang hay một bài journal gọn gàng. Con số định lượng: 17 trang, khoảng 8.300 từ, 252 từ abstract, 39 phương trình, 18 hình, 16 bảng, 15 tài liệu tham khảo.
2. **Mật độ float quá cao:** 34 float/17 trang (≈2 float/trang), trong khi các bài mẫu IEEE 8 trang chỉ có 3–11 hình và 0–1 bảng. Đây là nguyên nhân chính của các trang trống 15–35% ở tr.2, 6, 9, 10, 12, 16, 17.
3. **Phần Introduction/Related Work quá mỏng so với độ dài bài:** khoảng 360 từ và 15 references, so với 23–62 references ở các mẫu. Bài chưa có bảng so sánh định tính với super-twisting/disturbance-observer/adaptive, dù đã trích [6], [7].
4. **Đóng góp chưa được định vị thuyết phục:** câu “rather than a new general finite-time sliding-mode design” (v6 tr.1) là trung thực nhưng tự làm yếu bài. Cần viết lại theo hướng: luật bù bão hòa có chứng nhận ổn định địa phương, chỉ ra chính xác chỗ chứng nhận không còn hiệu lực, và một protocol đánh giá tách simulation/hardware.
5. **Baseline SMC chưa công bằng:** profile “SMCH” có `k1 = k2 = k3 = 0` (Bảng XI, v6 tr.11) và RMSE 15,91–22,95 cm (Bảng XIV, v6 tr.13), trong khi BSMC 2,48–3,54 cm. Reviewer sẽ gọi đây là straw man. Phải tune lại SMC, hoặc đổi tên thành “legacy/untuned SMC” và bỏ mọi suy luận so sánh.
6. **Thiếu thống kê:** 1 seed, 1 lap, 1 run cho mỗi ô hardware; không SD, không CI. Các mẫu cũng yếu thống kê (0/10 báo CI), nhưng top venue vẫn kỳ vọng repeat/mean±SD. Có thể cải thiện một phần mà không cần chạy lại toàn bộ: dùng 3 lap sẵn có để báo lap-to-lap SD, và quét 20–30 seed cho simulation.
7. **Thiếu hình khối điều khiển:** v6 chỉ có sơ đồ kiến trúc hardware (Hình 10, tr.10), không có block diagram của vòng điều khiển BSMC/EKF/PID. Các mẫu S4, S7, S8 đều có hình này.
8. **Trình bày chưa chuẩn IEEE:** tên tác giả có dấu phẩy sai (“Trong Tai, Nguyen”), “VietNam”, “Figure 2” thay vì “Fig. 2”, caption phụ thuộc hình khác (“same conventions as Fig. 7”), màu/legend khác nhau giữa các hình, đơn vị “m s”/“m2 s”, A4 thay vì US Letter.
9. **Tiếng Anh mang giọng “audit report”:** 74 lần “not”, 13 lần “archived”, 19 lần “SMCH”, 22 lần “NR”; nhiều câu 40–60 từ; các caveat lặp lại 3–4 lần ở các section khác nhau. Cần chuyển sang cấu trúc “claim → evidence → một caveat”, dồn limitations về Section VIII.
10. **Ba việc P0 trước khi nộp:** (i) chốt venue và page budget; (ii) viết lại title/abstract/index terms/author block; (iii) xử lý baseline SMC, outlier C1.0 hardware và bổ sung thống kê tối thiểu. Nếu không, các lỗi này sẽ bị hỏi ở vòng review đầu.

---

## 1. Phạm vi, nguồn và phương pháp

### 1.1. Nguồn đã đọc

- **BSMC v6:** 17 trang, khổ A4 (595,28 × 841,89 pt), producer `xdvipdfmx`, metadata không có title/author, ngày tạo 14-11-2026. Bố cục hai cột kiểu IEEEtran conference, nhưng không có page number, không có header/footer hội nghị, không có copyright notice.
- **10 bài mẫu** trong 5 thư mục `01_Leader_Follower_AGV_Tracking`, `02_Sliding_Mode_Super_Twisting_Control`, `03_Disturbance_Observers_Estimators`, `04_Adaptive_Intelligent_Control`, `05_7thang11`. Tiêu chí chọn: phủ đủ 5 nhóm; ưu tiên bài có thực nghiệm, bài IEEE-format, và bài mới 2022–2026; có 6 bài chỉ simulation để so sánh.
- **Không đọc** nội dung các file `_analysis/*.md` (chỉ thấy tên khi liệt kê thư mục). Mọi nhận xét về mẫu được rút trực tiếp từ PDF.

### 1.2. Cách làm

- Trích text bằng PyMuPDF, đánh dấu trang; render ảnh các trang 1, 2, 4, 6, 9, 10, 12, 16 của v6 để kiểm tra bố cục, font, caption, khoảng trắng.
- Đếm từ, abstract, index terms, phương trình, hình, bảng, references; dò các mẫu thuật ngữ và lỗi nhất quán.
- Đọc sâu 10 mẫu: trang tiêu đề, abstract, index terms/keywords, section headings, theorem/proof, caption, kết luận, back matter.
- **Giới hạn:** không có source LaTeX và log thực nghiệm, nên không thể xác minh số liệu gốc; không có CFP cụ thể, nên các “quy định IEEE” dưới đây là chuẩn chung của IEEE, phải đối chiếu lại với CFP/tạp chí đích. Số float của một số mẫu là đếm xấp xỉ từ caption.

---

## 2. Chân dung định lượng của v6

### 2.1. Các con số chính

| Hạng mục | Giá trị | Ghi chú |
|---|---:|---|
| Số trang | 17 | A4, hai cột, kiểu IEEEtran conference |
| Từ (đếm thô) | ≈8.277 | gồm cả nhãn hình/bảng |
| Abstract | 252 từ | vượt nhẹ ngưỡng 150–250 của IEEE |
| Index Terms | 7 | chưa theo alphabet, có thuật ngữ quá hẹp |
| Section | 9 (I–IX) | không có Related Work riêng |
| Phương trình | 39 | (1)–(39) |
| Hình | 18 | Hình 1–18 |
| Bảng | 16 | Bảng I–XVI |
| References | 15 | [1]–[15] |
| Tỉ lệ float | 34 float/17 trang | ≈2 float/trang |

### 2.2. Bản đồ trang

| Trang | Nội dung chính | Nhận xét bố cục |
|---|---|---|
| 1 | Title, author block, abstract, index terms, I. Introduction | Title 4 dòng; author block 3 cột lặp affiliation; abstract dài |
| 2 | II. Model (A–C), III. Control (A), PT (1)–(12) | Cuối cột phải còn trống ~15% |
| 3 | III. B–D, PT (13)–(26), Proposition | Mật độ phương trình cao |
| 4 | IV. Protocol A–C, Bảng I–II, Hình 1, PT (27)–(32) | Hình 1 đặt lệch, subcaption (a)(b) nằm trên hình |
| 5 | IV. C–E, Bảng III–IV, PT (33)–(39) | Bảng IV dày đặc, thiếu khoảng trắng sau dấu phẩy |
| 6 | V. A, Hình 2 (12 panel), Bảng V | Hình 2 full-width; cuối trang trống ~15% |
| 7 | V. B, Hình 3, Bảng VI | |
| 8 | Hình 4–5, V. C–D, Bảng VII–VIII | |
| 9 | Bảng VIII–IX, Hình 6–8 | Cuối trang trống gần 1/3 |
| 10 | VI. A, Hình 9–10, Bảng X | Cuối trang trống gần 1/3 |
| 11 | Hình 11, VI. B–C, Bảng XI, VII. A | |
| 12 | Hình 12–13, Bảng XII–XIII | Cuối trang trống ~20% |
| 13 | Hình 14, VII. B, Bảng XIV, Hình 15 | Hình 15 bắt đầu bằng (c)(d) |
| 14 | VII. C–D, Hình 16, Bảng XV | |
| 15 | Hình 17, VII. E, Hình 18 | |
| 16 | Bảng XVI, VIII. Discussion, IX. Conclusion | Cuối trang trống ~15% |
| 17 | References | Chỉ 15 references, gần nửa trang trống |

**Nhận xét:** phần “results” chiếm khoảng 9/17 trang (V + VII), trong khi Introduction chưa tới 1 trang và Discussion chỉ khoảng 0,7 trang. Tỉ lệ này ngược với kỳ vọng của một bài IEEE: phần định vị vấn đề/so sánh tài liệu thường chiếm 15–25% độ dài, results 35–45%.

### 2.3. Điểm mạnh cần giữ

- **Minh bạch nguồn gốc tham số:** Bảng I có cột “Status” phân biệt `measured mass`, `assumed rectangle`, `derived`, `prescribed` (v6 tr.4). Đây là thực hành tốt hiếm thấy; nên giữ và chuẩn hóa thành `Measured / Assumed / Derived / Prescribed`.
- **Trung thực về giới hạn của chứng minh:** PT (17) chỉ ra đạo hàm có thể dương; tr.3 nói rõ “not a global negative-semidefinite certificate”. Đây là điểm mạnh học thuật, không nên giấu.
- **Tách simulation và hardware:** protocol riêng, metric riêng, mask riêng (PT 33–39), không trộn số liệu (tr.12: “The two summaries are not pooled”).
- **Tái lập được một phần:** seed, gains, noise level, chu kỳ lấy mẫu, số lap đều được ghi.
- **Đóng góp thực tiễn:** platform giá rẻ, ROS 2, AprilTag, ESP-NOW, EKF; đây là chất liệu tốt cho một bài experimental robotics.

---

## 3. Kiểm kê 10 bài mẫu

### 3.1. Bảng tổng quan

| ID | Bài mẫu (title rút gọn) | Venue / DOI | File | Tr. | Thực nghiệm | Thống kê lặp |
|---|---|---|---|---|---:|---|---|
| S1 | A Practical Leader-Follower Tracking Control Scheme for Multiple Nonholonomic Mobile Robots in Unknown Obstacle Environments | IEEE two-column brief (preprint; PDF 2018, venue không in trong file) | `01_Leader_Follower_AGV_Tracking/A_Practical_Leader_Follower_Tracking_Control_Scheme_in_Obstacle_Environments.pdf` | 8 | Có (Pioneer 3-AT) | Không |
| S2 | H∞-Optimal Tracking Controller for Three-Wheeled Omnidirectional Mobile Robots with Uncertain Dynamics | IEEE two-column (preprint; PDF 2020, venue không in trong file) | `04_Adaptive_Intelligent_Control/H_Infinity_Optimal_Tracking_Controller_for_Three_Wheeled_Omnidirectional_Mobile_Robots.pdf` | 8 | Có | Không |
| S3 | Disturbance observer–based super-twisting sliding mode control for formation tracking of multi-agent mobile robots | Measurement and Control (SAGE), 53(5-6):908–921, 2020; DOI 10.1177/0020294020909126 | `01_Leader_Follower_AGV_Tracking/Disturbance_Observer_Based_Super_Twisting_Sliding_Mode_Control_for_Formation_Tracking.pdf` | 14 | Không | Không |
| S4 | Adaptive Super-Twisting Sliding Mode Control for Mobile Robots Based on High-Gain Observers | J. Control Sci. Eng. (Hindawi), 2020, Art. 4048507; DOI 10.1155/2020/4048507 | `02_Sliding_Mode_Super_Twisting_Control/Adaptive_Super_Twisting_Sliding_Mode_Control_for_Mobile_Robots_Based_on_High_Gain_Observers.pdf` | 13 | Không | Không |
| S5 | Barrier Function-Based Adaptive Super-Twisting Sliding Mode Control of Ducted-Fan Quadrotors | J. Intell. Robot. Syst. (Springer), 112:13, 2025; DOI 10.1007/s10846-025-02347-9 | `02_Sliding_Mode_Super_Twisting_Control/Barrier_Function_Based_Adaptive_Super_Twisting_Sliding_Mode_Control_of_Quadrotors.pdf` | 24 | Không | Không |
| S6 | Adaptive and fractional-order super-twisting (FO-STA) control for trajectory tracking of mobile robots with differential traction | AIMS Mathematics, 11(5):13589–13616, 2026; DOI 10.3934/math.2026559 | `02_Sliding_Mode_Super_Twisting_Control/Adaptive_and_Fractional_Order_Super_Twisting_FO_STA_Control_for_Mobile_Robots.pdf` | 28 | Không | Không (chỉ mean MSE) |
| S7 | Extended state observer-based finite-time adaptive sliding mode control for wheeled mobile robot | J. Control Decis. (T&F), 9(4):465–476, 2022; DOI 10.1080/23307706.2021.2024458 | `03_Disturbance_Observers_Estimators/ESO_Based_Finite_Time_Adaptive_Sliding_Mode_Control_for_Wheeled_Mobile_Robot.pdf` | 13 | Không | Không |
| S8 | Trajectory Tracking Control for Wheeled Mobile Robots with Unknown Slip Rates Based on Improved Rapid Variable Exponential Reaching Law and Sliding Mode Observer | Machines (MDPI), 13:765, 2025; DOI 10.3390/machines13090765 | `03_Disturbance_Observers_Estimators/Trajectory_Tracking_Control_for_Wheeled_Mobile_Robots_with_Unknown_Slip_Rates.pdf` | 23 | Có | Không |
| S9 | Leader-Follower Formation Tracking for Differential-Drive Wheeled Mobile Robots with Uncertainties and Disturbances based on Immune Fuzzy Quasi-Sliding Mode Control | Research Square preprint, 2023; DOI 10.21203/rs.3.rs-3092729/v1 | `01_Leader_Follower_AGV_Tracking/Leader_Follower_Formation_Tracking_for_Differential_Drive_Robots_with_Uncertainties.pdf` | 24 | Không | Không |
| S10 | Adaptive leader-follower formation control of non-holonomic mobile robots using active vision | IET Control Theory Appl., 2015; DOI 10.1049/iet-cta.2014.0019 | `05_7thang11/IET Control Theory   Appl - 2015 - Chen - Adaptive leader‐follower formation control of non‐holonomic mobile robots using.pdf` | 10 | Có | Không (chỉ SD nhiễu cảm biến) |

> Ghi chú: S1 và S2 là bản preprint IEEE-format, không in tên venue/tạp chí trong file; không nên gán bừa tên tạp chí. S3, S5, S6, S7, S8 dùng style của SAGE/Springer/AIMS/T&F/MDPI, **không phải** IEEE; vì vậy không được lấy định dạng của chúng làm chuẩn IEEE.

### 3.2. Locator đọc sâu

| ID | Trang abstract/terms | Trang theorem/proof | Trang kết quả | Trang kết luận/back matter |
|---|---|---|---|---|
| S1 | tr.1 | Theorem 1 tr.4; Theorem 2 tr.7 | tr.7–8 (experiment) | tr.8 |
| S2 | tr.1 | — (dẫn LMI, không đánh số theorem) | tr.4–6 (sim + experiment) | tr.6 |
| S3 | tr.1 | Theorem 1 tr.6, 9, 12 | tr.7–12 (simulation) | tr.12–13 |
| S4 | tr.1 | Theorem 1 tr.4; Theorem 2 tr.5 | tr.5–11 (simulation) | tr.11–12 |
| S5 | tr.1 | Theorem 1 tr.12; Lemma 1–2 tr.7 | tr.21 (simulation) | tr.22–23; Data Availability tr.23 |
| S6 | tr.1–2 | Theorem 1 tr.11 | tr.13–23 (simulation) | Discussion tr.24; Conclusion tr.25 |
| S7 | tr.1–2 | — | tr.8–10 (simulation) | tr.10 |
| S8 | tr.1 | Theorem 1 tr.9 | tr.12–20 (sim + experiment) | Limitations tr.20; Conclusion tr.21; Data Availability tr.21 |
| S9 | tr.1–2 | — | tr.12–20 (simulation) | tr.20 |
| S10 | tr.1 | Theorem 1 tr.4, 6; Theorem 2 tr.6 | tr.6–9 (sim + experiment) | tr.9 |

### 3.3. Đọc bảng kiểm kê

- **Chỉ 2/10 bài là IEEE-format thật** (S1, S2); 1 bài IET (S10); còn lại là SAGE, Hindawi, Springer, AIMS, T&F, MDPI, Research Square. Vì vậy, “quan sát từ mẫu” và “luật IEEE” phải tách bạch.
- **4/10 bài có thực nghiệm phần cứng** (S1, S2, S8, S10); 6/10 chỉ simulation. v6 có cả hai, đây là lợi thế cạnh tranh.
- **0/10 bài báo confidence interval**; 1/10 có SD (S10, và đó là SD của nhiễu cảm biến, không phải lặp thí nghiệm). Không bài nào chạy Monte Carlo. Điều này cho thấy thực hành phổ biến trong corpus là “một run đại diện”, nhưng đó là **thực hành**, không phải chuẩn IEEE.
- **Độ dài 8–28 trang**, references 23–62, hình 2–19, bảng 0–15. v6 nằm ở nửa trên về độ dài và rất cao về số bảng.
- **Caption mẫu rất khác nhau:** S1 cực ngắn (`Fig. 3. Experiment results`, tr.8), S2 dùng dấu hai chấm (`Fig. 3: ...`), S8 mô tả từng subpanel (`(a) Circular trajectory tracking curves`, tr.20). Không có một “chuẩn mẫu” duy nhất.

---

## 4. So sánh cấu trúc

### 4.1. Introduction và Related Work

**v6:** Introduction bắt đầu bằng ứng dụng, rồi 3 đoạn tài liệu ([1]–[7]), rồi contributions (i)–(iii), rồi một đoạn về implementation (tr.1–2). Tổng khoảng 360 từ; không có đoạn “The remainder of this paper is organized as follows”; không có bảng so sánh phương pháp; chỉ 15 references.

**Mẫu:**
- S1 tr.2 có danh sách contributions 1)–4) rõ ràng và đoạn organization: “The remainder of this brief is organized as follows. In Section II...”.
- S2 tr.1–3 có related work dài hơn, dẫn 23 references, kết thúc bằng đoạn đóng góp.
- S8 tr.1–2 có Introduction ~2 trang, 36 references, nêu rõ gap về slip rate.
- S5 tr.1–6 có Introduction dài, nhiều assumption/remark; Problem Formulation bắt đầu tr.7.

**Hệ quả:** với 17 trang, Introduction 360 từ là quá ngắn; reviewer sẽ hỏi “novelty so với [5]–[7] là gì?” và “tại sao không so sánh với STC/DOB?”. Cần tối thiểu 1,5–2 trang cho Introduction + Related Work, thêm 10–15 references mới (2023–2026), và một bảng so sánh định tính.

**Khuyến nghị cụ thể:**
1. Thêm đoạn “Related work” có 3 nhóm: (a) Backstepping/nonholonomic tracking [1]–[3]; (b) SMC/STC và disturbance observer [4]–[7] + 5–8 bài mới; (c) experimental validation trên WMR giá rẻ (S1, S8, S10).
2. Thêm bảng “So sánh với các họ phương pháp” với các cột: phương pháp, giả thiết nhiễu, bảo đảm ổn định, thực nghiệm, thống kê, hạn chế. Bảng này không cần số liệu mới, chỉ cần đọc tài liệu.
3. Kết thúc Introduction bằng 3–4 bullet đóng góp + 1 đoạn organization.

### 4.2. Đóng góp và định vị novelty

v6 tr.1 viết:

> “The contributions are: (i) a local exponential-stability proof for the ideal compensated loop under constant-speed references; (ii) a numerical payload model separating centroidal inertia, parallel-axis inertia, and center-of-mass shift; and (iii) separate trajectory and fixed-load comparisons using startup, tracking, and command-activity criteria. The focus is an implementation-specific analysis and evaluation, rather than a new general finite-time sliding-mode design.”

**Vấn đề:**
- (ii) là mô hình parallel-axis tiêu chuẩn, không phải đóng góp nghiên cứu; nên đổi thành “a payload-dependent evaluation protocol” hoặc đưa vào method.
- (iii) là methodology, không phải theoretical contribution; có thể giữ nhưng phải nói rõ nó cho phép phát hiện điều gì mà các study trước bỏ qua.
- Câu “rather than a new general finite-time sliding-mode design” là tự bào chữa; nên bỏ hoặc chuyển thành “We do not claim a new finite-time law; instead, we characterize...” ở Limitations.

**Cách viết lại đề xuất (tiếng Anh):**

> “This paper makes three contributions. First, it derives a bounded sliding-mode-inspired compensation law for velocity-level Backstepping and gives a local exponential-stability certificate for the ideal constant-reference loop, together with an explicit characterization of why the saturated compensation invalidates a global certificate. Second, it introduces a payload-dependent evaluation protocol that separates centroidal inertia, parallel-axis inertia, and center-of-mass shift, and reports tracking, peak, startup, and command-activity metrics under one seed and one protocol. Third, it validates the complete controller–estimator–actuator stack on a low-cost platform and identifies which hardware effects (relocalization, inner-loop PID, wireless timing) remain outside the certificate.”

Điều này biến “implementation-specific analysis” thành đóng góp có cấu trúc, không overclaim.

### 4.3. Cân bằng section và page budget

| Phần | v6 (trang) | Tỉ lệ | Mẫu IEEE 8 trang (S1/S2) | Nhận xét |
|---|---:|---:|---:|---|
| Title/abstract/intro | 1,8 | 11% | 1,5–2 | hơi mỏng về related work |
| Model + control + proof | 3,0 | 18% | 2,0–2,5 | hợp lý |
| Protocol + platform | 3,5 | 21% | 1,0–1,5 | quá dài cho conference |
| Results (V + VII) | 9,0 | 53% | 2,5–3,0 | quá dài, lặp bảng |
| Discussion + conclusion | 1,2 | 7% | 0,8–1,0 | quá mỏng so với results |
| References | 1,0 | 6% | 1,0 | chỉ 15 refs |

**Hai blueprint:**

**A. IEEE conference 6–8 trang (nếu CFP giới hạn 6–8):**
- tr.1: title, abstract 200 từ, index terms, I. Introduction (1,2 trang, gồm related work rút gọn), Hình 1 control diagram.
- tr.2: II. Model (kinematics, payload inertia, dynamics), Bảng I tham số.
- tr.3: III. Control law (10)–(17), Proposition 1 + proof sketch, Remark 1.
- tr.4: IV. Protocol rút gọn; V. Results: Hình 2 (3 trajectory panels), Bảng II metrics.
- tr.5: V. tiếp: Hình 3 (RMSE vs load + Aω), Bảng III payload; VI. Platform: Hình 4 (photo + block), Bảng IV hardware.
- tr.6: VII. Hardware results: Hình 5 (RMSE vs load), Bảng V; Hình 6 startup, Bảng VI.
- tr.7: VIII. Discussion/Limitations (0,75 trang), IX. Conclusion (0,4), References bắt đầu.
- tr.8: References (25–30), back matter.
- **Cắt:** Hình 3, 4, 5, 6, 7, 8, 11, 13, 14, 16, 17, 18; Bảng III, IV, IX, XI, XVI đưa vào supplement. Giữ 6–7 hình, 4–5 bảng.

**B. IEEE journal 12–14 trang (nếu target là tạp chí):**
- Giữ nhiều hình hơn (10–12), bảng 7–8; thêm related work 2 trang, STC/DOB baseline, Monte Carlo, model validation, timing table.
- Gộp các hình trùng (7+8, 5+15, 12+13, 14+16) và bảng trùng (V+VI, XII+XIII, IX+XVI).
- References 30–40.

### 4.4. Khoảng trắng và đặt float

Các trang tr.2, 6, 9, 10, 12, 16, 17 có khoảng trắng cuối cột 15–35%. Nguyên nhân: `figure*`/`table*` full-width chiếm chỗ, section heading bị đẩy sang trang sau, không dùng `\balance`, và một số hình quá cao.

**Khuyến nghị kỹ thuật:**
- Dùng `\begin{figure*}[t]` và đặt float ngay sau đoạn tham chiếu đầu tiên; tránh `[H]`.
- Dùng `\usepackage{flafter}` để float không xuất hiện trước khi được nhắc.
- Dùng `\balance` ở cuối tài liệu; kiểm tra `\raggedbottom`.
- Giảm chiều cao các hình 12 panel (Hình 2) bằng cách bỏ bớt row hoặc chuyển error histories sang supplement.
- Gộp bảng (xem §7) để giảm số float, không chỉ giảm kích thước.

---

## 5. So sánh claims và bằng chứng

### 5.1. Bảng kiểm toán claim

| Claim (locator) | Bằng chứng trong v6 | Đánh giá | Hành động |
|---|---|---|---|
| “accurate trajectory tracking” (abstract, tr.1) | RMSE 1,177–3,046 cm (Bảng V), 1,18–6,41 cm (Bảng VI), 2,48–3,54 cm (Bảng XIV) | Đúng nhưng mơ hồ | Thay bằng khoảng số cụ thể + điều kiện |
| “moderate control-input variation” (abstract, tr.1) | Aω 0,386 trên circle (so với SMC 1,018), nhưng 1,191 trên figure-eight (cao nhất, Bảng V) | Chỉ đúng một phần | Nói rõ “on circular/square references”; thừa nhận figure-eight ngược lại |
| “good recovery from initial pose errors” (abstract, tr.1) | Simulation: BSMC recovery 5,025 s sau 0,15 m (Bảng VIII); hardware: 7,24 s nominal, NR ở 90° (Bảng XV) | Không đúng cho hardware/90° | Đổi thành “recovers from a 0.15-m inward displacement within 5.1 s in simulation”; bỏ “good” |
| “wireless communication can affect...” (abstract, tr.1) | Không có bảng latency/jitter/dropout; chỉ có caveat tr.15 | Không có bằng chứng | Đo ESP-NOW latency (mean/p95/jitter/dropout) hoặc bỏ khỏi abstract/keywords |
| “BSMC lowers Backstepping RMSE in all six loaded simulations and five of seven physical” (conclusion, tr.16) | Đúng với Bảng VI và Bảng XIV | Chính xác, nội bộ nhất quán | Giữ; thêm giải thích cho C1.0/E1.0 |
| “The nominal figure-eight is an important counterexample... highest command activity” (tr.16) | Bảng V: 1,191 vs 0,903/1,107 | Đúng | Giữ; đây là điểm hay, nên đưa lên abstract |
| “SMCH does not meet the final-band criterion” (tr.16) | Bảng XVI: tất cả NR | Đúng nhưng baseline yếu | Tune lại hoặc đổi tên “legacy SMC”; không dùng để kết luận SMC kém |
| “local exponential stability” (Proposition, tr.3) | Proof đúng trong giả thiết constant vd>0, saturation inactive | Đúng, nhưng phạm vi hẹp | Đánh số giả thiết; thêm Remark về phạm vi |

### 5.2. Thang claim: proven / observed / hypothesized

Đề xuất tách rõ 3 tầng trong bài:
1. **Proven:** local exponential stability của ideal loop với `vd = vr > 0`, `ωd = ωr`, saturation inactive (Proposition 1).
2. **Observed:** trên 7 load cases simulation và 7 hardware cases, BSMC giảm RMSE so với Backstepping trong 6/6 và 5/7; figure-eight tăng command activity; C1.0 hardware là outlier.
3. **Hypothesized:** các yếu tố hardware (camera relocalization, PID inner loop, ESP-NOW timing) góp phần gây khác biệt; chưa isolate.

Cách này tránh việc abstract tuyên bố những điều chỉ là quan sát một run.

### 5.3. Baseline SMC và outlier C1.0

**Baseline:** Bảng XI (tr.11) cho thấy SMCH có `k1 = k2 = k3 = 0`, chỉ còn compensation; Bảng XIV (tr.13) cho RMSE 15,91–22,95 cm. Đây không phải một SMC được tune công bằng. Có 3 lựa chọn:
- **(a) Tune lại SMC** trên cùng validation seed, báo cả tuned và legacy; đây là lựa chọn tốt nhất.
- **(b) Đổi tên** thành “legacy SMC profile (SMCH)” và **bỏ mọi so sánh** “SMC vs BSMC”; chỉ dùng như một ví dụ về profile phần cứng.
- **(c) Thêm baseline STC/DOB** (S3, S4, S7) để so sánh đúng hơn; tốn công nhưng tăng độ tin cậy.

**Outlier C1.0 hardware:** Bảng XVI (tr.16) cho BSMC peak 21,20 cm, P5 29,6%, T5 8,32 s, trong khi Backstepping peak 4,17 cm; Bảng XIV cho BSMC 3,54 cm vs Backstepping 2,57 cm. Đây là điểm yếu lớn nhất về mặt thực nghiệm. Cần:
- Kiểm tra lại run C1.0 BSMC (camera relocalization? tag occlusion? initial placement?);
- Nếu lặp lại được, báo cáo như một failure case và phân tích nguyên nhân;
- Nếu không lặp lại, báo cáo là outlier với ghi chú protocol;
- Không để Bảng XVI mâu thuẫn với Bảng XIV mà không giải thích.

### 5.4. Điểm nhất quán nội bộ (nên giữ)

Đã kiểm tra chéo các con số:
- Kết luận “all six loaded simulations” khớp Bảng VI (BSMC < Backstepping ở cả 6).
- Kết luận “five of seven physical” khớp Bảng XIV (N, C0.5, C1.5, E0.5, E1.5).
- “SMC smallest RMSE on circle” khớp Bảng V (1,115 vs 1,177).
- “BSMC smallest peak on circle” khớp Bảng V (2,584).
- “BSMC best in C1.5” khớp Bảng VI (6,30 vs 6,60/7,73).
Đây là nền tảng tốt; vấn đề là framing, không phải số liệu bịa.

---

## 6. So sánh phương pháp và phương trình

### 6.1. Những gì v6 làm tốt

- Mô hình động lực học tại axle midpoint (PT 6) được dẫn từ năng lượng (PT 7), có kiểm tra positive definite.
- PT (17) là đạo hàm chính xác, không giấu số hạng dương.
- Proof dùng Routh–Hurwitz + Lyapunov quadratic, đúng chuẩn.
- Tách rõ “numerical SMC benchmark” (PT 25–26) và “SMCH hardware profile” (Bảng XI), không trộn.

### 6.2. Trình bày theorem/assumption

v6 dùng “Proposition.” không đánh số, giả thiết nằm trong prose, proof kết thúc bằng □. Các mẫu:
- S1 tr.4: “Theorem 1.” + “Proof:” + Lyapunov + LaSalle; Theorem 2 tr.7.
- S2 tr.3–4: dẫn LMI và điều kiện H∞, không dùng theorem đánh số; đây là style “derivation paper” điển hình.
- S10 tr.4, 6: Theorem 1, Theorem 2.
- S5 dùng Assumption/Theorem/Remark dày đặc.

**Khuyến nghị:** dùng môi trường chuẩn:
- `Proposition 1` (hoặc `Theorem 1`), `Assumption 1–4`, `Remark 1–2`, `Proof:` in nghiêng, □.
- Đánh số giả thiết: A1 constant `vd>0`, `ωd=ωr`; A2 ideal velocity realization; A3 saturation inactive (`|ex|<φ1`, `|σ2|<φ2`); A4 principal angle branch.
- Thêm `Remark 1` nói rõ: ngoài miền này, PT (17) có thể dương; PT (14)–(15) không bảo đảm global; các thí nghiệm ở Section V/VII không nằm trong certificate.

### 6.3. Thiếu hình khối điều khiển

v6 chỉ có Hình 10 “Hardware Architecture” (tr.10), không có sơ đồ vòng điều khiển BSMC. Các mẫu:
- S4: “Figure 2: Block diagram of the super-twisting control based on a high-gain observer.”
- S7: “Figure 2. Architecture of the control strategy.”
- S8: “Figure 1. Control block diagram.”

**Khuyến nghị:** thêm Hình 2 (hoặc Hình 1) ngay Section III:
`reference (xd,yd,θd) → error transform (8) → Backstepping (10) + compensation (14)–(15) → saturation/limits → wheel allocation (2) → robot dynamics (6) → sensors (encoders + AprilTag/EKF) → feedback`.
Chỉ rõ chỗ PT (17) không còn negative semidefinite; đây là hình giúp reviewer hiểu novelty.

### 6.4. Kiểm toán ký hiệu và đơn vị

| Vấn đề | Locator | Hệ quả | Đề xuất |
|---|---|---|---|
| `m` vừa là khối lượng vừa là mét | PT (3), Bảng I–II | nhầm đơn vị | `m_b`, `m_p`, `m_t`; đơn vị trong header |
| `a` là CoM offset, `a1,a2,a3` là hệ số đa thức | PT (3), (20) | trùng ký hiệu | `x_G`, `y_G`; `p1,p2,p3` |
| `d` là payload offset, `D` là denominator | PT (3), (25) | dễ nhầm | `d_p`, `D_σ` |
| `J0` (unloaded) vs `JO` (about axle) | PT (4)–(5), Bảng I–II | rất dễ nhầm | `J_b`, `J_O` |
| `L` wheel separation vs `L0` body length | PT (2), Bảng I | thiếu `L` trong Bảng I | thêm `L` (0,17 m) và wheel radius |
| `a` trong Bảng II đơn vị cm, PT (3) dùng m | Bảng II tr.4 | sai đơn vị | đổi header sang m hoặc ghi rõ |
| `d = 0 or 0.05 m` vs `dx = 5 cm` | Bảng I, II | không nhất quán | SI trong phương trình, cm trong bảng có header |
| `m s`, `m2 s` | Bảng V | thiếu dấu · và superscript | `m·s`, `m²·s` |
| `10−3 kg m2` | Bảng II | khó đọc | `10⁻³ kg·m²` |
| `3◦`, `90◦` | tr.5, 14 | ký hiệu độ | `3°`, `90°` (hoặc `3 deg`) |

**Khuyến nghị:** thêm NOMENCLATURE ngắn (hoặc bảng ký hiệu trong supplement) với 25–30 ký hiệu chính; đổi các ký hiệu trùng; dùng `siunitx` cho đơn vị.

### 6.5. Lỗ hổng phương pháp

1. **Không validate mô hình simulation:** plant dùng equivalent servo (PT 28–30) nhưng không so sánh với đáp ứng step của hardware. Nên thêm một hình/đoạn: step response simulated vs measured (cùng command), hoặc ít nhất giải thích vì sao `kv0, kω0, gv, gω` được chọn.
2. **Thiếu EKF Q/R:** chỉ có noise SD của camera/encoder (tr.5), không có process/measurement covariance. Thêm bảng Q/R, hoặc nói rõ “EKF tuning is fixed and reported in the repository”.
3. **Thiếu `L` trong Bảng I:** simulation dùng `L` ở PT (2) nhưng Bảng I không liệt kê; nếu dùng 0,17 m của hardware, phải ghi.
4. **Không có timing/latency table:** abstract nhắc “communication variations” nhưng không đo. Thêm bảng: mean/p95 inter-arrival, jitter, dropout, loop overrun cho ESP-NOW; hoặc bỏ claim.
5. **Không có computational cost:** thời gian chạy control loop trên PC/STM32, CPU load; reviewer thực nghiệm sẽ hỏi.
6. **Không có energy/control effort thực:** `Aω` là command activity, không phải motor energy (đã thừa nhận). Nếu có log voltage/current, thêm RMS; nếu không, nói rõ.
7. **Không có STC/DOB baseline:** đã trích [6], [7] nhưng không so sánh; thêm một baseline STC đơn giản (không cần hardware) sẽ tăng độ thuyết phục.

### 6.6. Bảng so sánh phương pháp với mẫu

| Tiêu chí | v6 BSMC | S1 barrier L–F | S2 H∞ LMI | S3 DOB+STA | S7 ESO+ASMC | S8 SMO+reaching law |
|---|---|---|---|---|---|---|
| Cấu trúc | Backstepping + saturated compensation | Barrier + obstacle avoidance | LMI full-state H∞ | DOB + super-twisting | ESO + finite-time ASMC | SMO + improved reaching law |
| Bảo đảm | Local exponential (ideal loop) | Lyapunov/LaSalle | H∞ performance | Lyapunov | Lyapunov finite-time | Theorem + Lyapunov |
| Nhiễu | Prescribed force/torque, parameter change | Unknown obstacles | Matched/unmatched | Unknown bound | Unknown disturbance | Unknown slip |
| Thực nghiệm | Có (camera-in-the-loop) | Có (Pioneer) | Có | Không | Không | Có |
| Thống kê | Không | Không | Không | Không | Không | Không |
| Điểm mạnh riêng | Minh bạch, payload protocol | Obstacle/leader-loss | Tối ưu LMI | DOB + STC | ESO | Slip observer |

Bảng này cho thấy v6 cạnh tranh về thực nghiệm, yếu hơn về xử lý nhiễu có cấu trúc và thống kê.

---

## 7. So sánh hình, bảng và caption

### 7.1. Kiểm kê hình

| Hình | Trang | Nội dung | Vấn đề | Hành động |
|---|---:|---|---|---|
| 1 | 4 | Centered/offset payload | Subcaption (a)(b) nằm **trên** hình; hình khá lớn | Đưa subcaption xuống dưới; giảm kích thước; có thể đưa supplement |
| 2 | 6 | 12 panel trajectory + error | Quá dày; font trục ~5–6 pt; khó đọc khi in | Giảm còn 2×3 (trajectory + position error); bỏ row heading/commands |
| 3 | 7 | Command histories 6 panel | Trùng thông tin với Hình 2 | Supplement hoặc gộp 1 row |
| 4 | 8 | N/E1.5 error + command | Chỉ 2 case, 4 panel | Giữ nếu cần; hoặc gộp vào Hình 2 |
| 5 | 8 | RMSE vs added mass | 2 panel, không error bar | Giữ; thêm error bar/CI |
| 6 | 9 | Recovery sau pose jump | Caption nói “original figure’s controller colors are retained” | Regenerate với palette chung; bỏ meta |
| 7 | 9 | Startup N/C1.0 | 2 panel | Gộp với Hình 8 thành 2×2 |
| 8 | 9 | Startup C1.5/E1.5 | Caption “same conventions as Fig. 7” | Gộp; caption tự chứa |
| 9 | 10 | Robot rendering + photo | Nhãn 1–5 không có leader line; rendering không nhãn | Thêm leader line/scale; có thể bỏ rendering |
| 10 | 10 | Hardware architecture | Caption “Hardware Architecture.” Title Case + period | Sentence case; thêm control diagram riêng |
| 11 | 11 | Test area | Chỉ là ảnh, ít thông tin | Gộp với Hình 9 hoặc supplement |
| 12 | 12 | Physical trajectories | Màu khác Hình 2/13; legend lặp | Palette chung; gộp với Hình 13 |
| 13 | 12 | Physical errors 9 panel | 2 legend mỗi cột; quá nhỏ | Bỏ legend phụ; dùng global legend |
| 14 | 13 | Physical commands | Trùng Hình 12/13 | Supplement |
| 15 | 13 | RMSE vs mass hardware | Bắt đầu bằng (c)(d) | Đổi thành (a)(b) hoặc gộp với Hình 5 thành 2×2 |
| 16 | 14 | Paths + errors N/C1.5/E1.5 | 6 panel | Supplement hoặc gộp |
| 17 | 15 | Displacement pilots | 3 panel, khó đọc | Giữ 1 panel nominal; 90° supplement |
| 18 | 15 | Hardware startup | 4 panel | Gộp với Hình 7/8? Không; giữ 1 hình |

**Vấn đề xuyên suốt:**
- **Màu/legend không nhất quán:** Hình 2 dùng Backstepping xanh dương, SMC cam, BSMC xanh lá; Hình 12 dùng Backstepping xanh dương, BSMC teal, SMC hồng. Cùng một controller phải cùng màu/linestyle trong toàn bài.
- **Caption phụ thuộc hình khác:** Hình 8 “same conventions as Fig. 7”; Hình 6 “original figure’s controller colors are retained”. IEEE khuyến nghị caption tự chứa (self-contained).
- **Chữ trong hình quá nhỏ:** Hình 2, 13, 14, 16 có tick label ước lượng 5–7 pt; sau khi in hai cột sẽ khó đọc. Tối thiểu 8 pt.
- **Hình 15 bắt đầu (c)(d):** lỗi đánh nhãn rõ ràng; reviewer sẽ phát hiện ngay.
- **Hình 1 subcaption trên hình:** bố cục lạ; subcaption nên ở dưới từng panel.
- **Hình 9 nhãn 5 nằm trên sàn:** không rõ trỏ vào caster; cần leader line.
- **Hình 10 chữ trong box nhỏ:** tăng font, giảm text, dùng màu nhạt hơn.

**Caption mẫu đề xuất:**

> `Fig. 7. Startup position error during the first 10 s for the unloaded (N) and 1.0-kg centered (C1.0) cases (one run per controller; simulation seed 20260721). Dashed line: 5-cm band; shaded region: 2-s reference ramp.`

> `Fig. 8. Startup position error for C1.5 and E1.5, using the same axes and masks as Fig. 7 (one run per controller; seed 20260721).`

> `TABLE IX. Fixed-load startup metrics over the first 10 s (one run per controller–load cell; simulation seed 20260721). NR: no qualifying final-band entry; ND: coverage below 9.95 s.`

Không dùng “same conventions as Fig. 7” mà không định nghĩa; nếu muốn tránh lặp, định nghĩa một “global caption note” ở đầu Section V.

### 7.2. Kiểm kê bảng

| Bảng | Trang | Nội dung | Vấn đề | Hành động |
|---|---:|---|---|---|
| I | 4 | Nominal parameters | “Status” chữ thường; thiếu `L`; `J0` dễ nhầm | Chuẩn hóa Status; thêm `L`, wheel radius; đổi `J_b` |
| II | 4 | 7 load cases | Title “INERTIA” số ít; header `a` cm; nhiều chữ số | “INERTIAS”; header rõ; 3 s.f.; gộp với I |
| III | 5 | Circular gains | 4 chữ số thập phân; nhiều dấu “–” | 3 s.f.; supplement |
| IV | 5 | Square/eight gains | Chuỗi “0.708,33.917,16.433” không khoảng trắng | Tách cột hoặc thêm space; supplement |
| V | 6 | Nominal metrics | `m s`, `m2 s`; lặp path label | `m·s`, `m²·s`; `\multirow` |
| VI | 7 | Payload RMSE/Aω | Lặp N row với Bảng V | Gộp hoặc bỏ N row |
| VII | 8 | Extra scenarios | OK | Giữ |
| VIII | 9 | Recovery | “0.15-m” vs “0.15 m” | Thống nhất |
| IX | 9 | Numerical startup | Lặp controller 3 lần; “C0.5” thiếu space | `\multirow`; thêm space |
| X | 10 | Hardware components | Ít thông tin, có thể chuyển text | Supplement |
| XI | 11 | Hardware gains | Quan trọng cho reproducibility | Giữ; thêm cột “tuned/legacy” |
| XII | 12 | Physical tracking | Tách khỏi XIII, mask khác | Gộp với XIII + footnote |
| XIII | 12 | Straight-edge errors | Mask khác XII | Gộp |
| XIV | 13 | Fixed-payload hardware | SMCH 15,91–22,95 cm làm lệch scale | Tách panel hoặc footnote “untuned legacy” |
| XV | 14 | Displacement pilots | NR nhiều, khó so sánh | Giữ; giải thích |
| XVI | 16 | Physical startup | E1.0 ND nhưng P5=100; C1.0 outlier | Giải thích/fix; thêm n |

**Vấn đề chung:**
- **Quá nhiều bảng cho một bài conference:** 16 bảng, trong đó nhiều bảng là protocol/gain (I–IV, X–XI) hoặc lặp (V/VI, IX/XVI, XII/XIII). Chỉ nên giữ 4–5 bảng trong main text.
- **Độ chính xác không nhất quán:** Bảng V 3 chữ số thập phân, Bảng XII 2 chữ số, Bảng III 4 chữ số. Nên dùng 3 s.f. và nêu rõ “values rounded”.
- **Đơn vị:** `m s`, `m2 s`, `10−3 kg m2` cần sửa; `a` cm vs m cần sửa.
- **Caption dài như đoạn văn:** nhiều caption chứa caveat/method; nên đưa caveat vào text hoặc footnote, giữ caption 1–3 câu.
- **Bảng XIV và XVI mâu thuẫn trực giác:** Bảng XIV C1.0 BSMC tệ hơn Backstepping; Bảng XVI C1.0 BSMC peak 21,20 cm; trong khi E1.0 BSMC startup tốt nhưng T5 ND. Cần một đoạn giải thích hoặc kiểm tra lại run.

### 7.3. So sánh caption với mẫu

- **S1 (IEEE brief):** caption cực ngắn, có khi quá ngắn (`Fig. 3. Experiment results`, tr.8) — không nên bắt chước.
- **S2 (IEEE):** dùng `Fig. 3:` dấu hai chấm, không phải chuẩn IEEE (nên là `Fig. 3.`); caption mô tả nội dung.
- **S8 (MDPI):** caption mô tả từng subpanel rất rõ (`(a) Circular trajectory tracking curves. (b) ...`, tr.20) — đây là mô hình tốt cho phần mô tả subpanel, dù style không phải IEEE.
- **S5 (Springer):** nhiều bảng, caption ngắn; back matter đầy đủ (Data Availability, Author Contribution).
- **Kết luận:** v6 nên đặt mục tiêu caption tự chứa, mô tả subpanel, có n/seed/window, không phụ thuộc hình khác; đây là mức tốt hơn S1/S2 và tương đương S8.

---

## 8. Báo cáo độ bất định (uncertainty)

### 8.1. Hiện trạng v6

- Simulation: 1 seed `20260721`, 1 lap, 1 run cho mỗi controller–case (Bảng V, VI, IX).
- Hardware: 1 run (3 lap liên tiếp) cho mỗi controller–load cell; các lap là “correlated segments, not independent repetitions” (tr.11).
- Không có SD, CI, error bar, boxplot; không có Monte Carlo.
- Bài nói rõ: “no confidence interval or statistical-significance claim is made” (tr.11); “one observation per condition cannot distinguish repeatable load effects from trial-to-trial variation” (tr.13).
- Đây là **trung thực**, nhưng làm yếu khả năng thuyết phục.

### 8.2. Mẫu

- 0/10 bài báo CI; 1/10 có SD (S10, SD của nhiễu cảm biến); 0/10 Monte Carlo.
- 6/10 chỉ simulation; ngay cả các bài simulation cũng chỉ 1 run.
- S8 có abstract định lượng (`20.56%`, `61.43%`, tr.1) nhưng không có SD/CI; S5 có abstract định lượng (`~50%`, `~18%`, `~80%`, `~5%`, tr.1) nhưng không có SD.
- Kết luận: thực hành phổ biến là **point estimate + representative run**; đây là chuẩn cộng đồng thấp, không phải chuẩn IEEE. Bài muốn nổi bật nên làm tốt hơn mẫu.

### 8.3. Kế hoạch cải thiện (không cần thí nghiệm mới)

1. **Lap-to-lap SD:** mỗi run hardware có 3 lap; tính RMSE/IAE cho từng lap, báo mean ± SD (n = 3 lap, correlated). Ghi rõ “within-run lap variability, not independent trials”. Việc này dùng dữ liệu sẵn có, rất nên làm.
2. **Seed sweep simulation:** chạy 20–30 seed cho 3 case đại diện (N, C1.0, E1.5) × 3 controller; báo mean ± 95% CI; thêm boxplot. Chi phí thấp vì simulation 1 lap ~59 s.
3. **Sensitivity ±20%:** quét `J0`, `Jp`, `m` ±20% và `kv0, kω0` ±10%; báo RMSE range. Đây là “uncertainty” về mô hình, rất phù hợp với bài.
4. **Error bars:** thêm vào Hình 5 và Hình 15 (RMSE vs mass); nếu chưa có repeat, dùng within-run lap SD.
5. **n trong caption:** mọi bảng/hình ghi `n = 1 run` hoặc `n = 3 laps`; seed; window.
6. **Clarify E0:** E0 hardware 0,01–0,04 cm (Bảng XVI) là “first valid sample after motion onset”, không phải initial placement error. Đổi tên hoặc thêm cột “placement offset”.
7. **Worst-case:** báo min/max bên cạnh mean; đặc biệt C1.0 peak 21,20 cm.
8. **Effect size:** nếu có repeat, dùng paired Wilcoxon signed-rank và Cliff’s delta; với n nhỏ, báo cả median/IQR.

### 8.4. Kế hoạch cải thiện (cần thí nghiệm mới)

- 3 repeat × 3 case trọng yếu (N, C1.0, E1.5), thứ tự controller randomized; báo mean ± SD và paired test.
- Đo ESP-NOW: mean/p95 inter-arrival, jitter, dropout, loop overrun; thêm bảng.
- Đo camera calibration RMS, tag pose noise, dropout; nếu có thể, dùng một camera thứ hai/motion capture làm ground truth độc lập.
- Đo motor voltage/current để có energy metric thực, thay vì chỉ `Aω`.

### 8.5. Cách báo cáo

- Dùng mẫu: `mean ± SD (n = ...), 95% CI [...]`.
- Trong bảng: thêm cột `n`, `SD`, `CI` hoặc footnote.
- Trong text: “BSMC reduced RMSE by 17–20% (paired, n = 3 seeds; 95% CI ...)”; tránh “significantly” nếu không có test.
- Nếu không thể làm thống kê, hạ giọng: “descriptive case study”, “representative run”, “observed in this campaign”; không dùng “superior”, “outperforms”.

---

## 9. Quy định IEEE chính thức và thực hành quan sát

### 9.1. Bảng tách bạch

| Hạng mục | Quy định IEEE (chuẩn chung) | Quan sát trong 10 mẫu | v6 và hành động |
|---|---|---|---|
| Template/khổ giấy | IEEEtran conference mặc định US Letter (8,5×11 in), hai cột, 10-pt Times; camera-ready theo CFP | 2 bài IEEE-format (S1, S2) dùng Letter; bài khác dùng khổ riêng của tạp chí | v6 A4 (595×842 pt); nếu nộp IEEE conference, chuyển sang Letter hoặc xác nhận CFP cho phép A4 |
| Giới hạn trang | Do CFP quy định; conference thường 6–8 trang; journal có thể tính phí vượt trang | 8–28 trang | v6 17 trang; cần chốt venue trước khi cắt |
| Abstract | 150–250 từ, tự chứa, không citation/phương trình | Đa số 150–250; S5/S8 có số liệu định lượng | v6 252 từ; cắt còn 200–230, thêm số |
| Index Terms | Xếp theo alphabet, chữ thường trừ proper noun, dùng IEEE Taxonomy | S1 không alphabet (`Mobile robots, leader-follower, formation...`); S5 keywords không alphabet | v6 7 terms, không alphabet; sửa còn 6 terms |
| Heading | Section số La Mã, small caps; subsection in nghiêng, title case | S1/S2 theo kiểu IEEE; S3–S9 theo style tạp chí | v6 subsection sentence case; đổi sang Title Case |
| Theorem | Đánh số Theorem/Proposition/Lemma; Proof in nghiêng; QED | S1 Theorem 1/2; S4 Theorem 1/2; S5 Theorem 1 + Lemma 1–2; S10 Theorem 1/2; S2 không đánh số | v6 “Proposition.” không số; đánh số, thêm Assumption/Remark |
| Figure caption | Dưới hình, `Fig. 1.`, tự chứa, cited theo thứ tự | S1 quá ngắn; S2 dùng `:`; S8 mô tả subpanel tốt | v6 mixed `Figure`/`Fig.`; caption phụ thuộc hình khác; sửa |
| Table caption | Trên bảng, `TABLE I`, small caps, không period | S3–S9 style khác; S1/S2 đúng hơn | v6 phần lớn đúng; `Hardware Architecture.` sai |
| References | IEEE style, tên tạp chí viết tắt, ≤6 tác giả liệt kê hết, có DOI | S1/S2/S10 IEEE; S3 SAGE; S7 APA | v6 15 refs, thiếu abbreviation/location; mở rộng 25–35 |
| Đơn vị | SI; khoảng trắng giữa số và đơn vị; dấu `·` cho tích | Đa số dùng SI nhưng style khác nhau | v6 `m s`, `m2 s`, `10−3 kg m2`; sửa |
| Tên tác giả | Given name(s) + Family name, không dấu phẩy; affiliation có city/country | S1/S2 đúng kiểu | v6 `Trong Tai, Nguyen` sai; sửa |
| Độ phân giải hình | Ảnh 300 dpi, line art 600 dpi; nhúng font | PDF vector/ảnh hỗn hợp | v6 9,7 MB, nhiều ảnh raster; nén/vector hóa, kiểm tra PDF eXpress |
| Copyright/page number | Conference có copyright notice; camera-ready thường không page number | S1/S2 không header hội nghị (preprint) | v6 không copyright; bổ sung theo template |
| Thống kê | **Không có quy định bắt buộc** | 0/10 CI; 1/10 SD | v6 không; đây là kỳ vọng reviewer, không phải luật |
| Data availability | Khuyến khích; một số tạp chí yêu cầu | S4, S5, S8 có statement | v6 không; thêm |
| AI disclosure | Theo chính sách hiện hành của IEEE; AI không được là author; khai báo nếu dùng | Không thấy trong mẫu | v6 không; thêm nếu có |
| ORCID | Khuyến khích | S9 có ORCID | v6 không; thêm nếu có |

### 9.2. Những điều **không phải** luật IEEE

- Không quy định số references, số hình, số bảng.
- Không bắt buộc có section “Related Work” riêng, “Limitations”, hay “Future Work”.
- Không bắt buộc thống kê/repeat/CI.
- Không quy định độ dài title (chỉ khuyến nghị ngắn gọn).
- Không quy định palette màu; nhưng phải đọc được khi in đen trắng.
- Không quy định thứ tự section cụ thể; nhưng cấu trúc I–IX của v6 là hợp lý.

### 9.3. Bài học từ mẫu

- **S1:** mô hình tốt cho contributions + organization + experiment; caption quá ngắn, không nên bắt chước.
- **S2:** mô hình tốt cho simulation/experiment và derivation LMI; dùng `Fig. 3:` không chuẩn IEEE.
- **S3/S7:** cho thấy cùng chủ đề nhưng venue khác dùng reference style khác (SAGE numbered, T&F APA); không lấy làm chuẩn IEEE.
- **S5:** back matter đầy đủ (Author Contribution, Data Availability, Declarations) — nên học cho journal.
- **S8:** abstract có số liệu định lượng và section Limitations riêng — nên học, dù style MDPI.
- **S9:** preprint có placeholder “First Author” ở tr.2 — bài chưa sẵn sàng nộp; tránh mọi dấu hiệu tương tự.

---

## 10. Khuyến nghị trình bày IEEE cho BSMC

### 10.1. P0 — phải làm trước khi nộp

1. **Chốt venue và page budget.** Nếu là IEEE conference 6–8 trang, phải cắt khoảng 50% nội dung/float. Nếu là journal 12–14 trang, có thể giữ nhiều hơn nhưng vẫn phải gộp float và mở rộng related work. Không thể vừa giữ 17 trang vừa gọi là conference paper.
2. **Sửa title/author/affiliation.**
   - Title hiện tại 4 dòng, 18 từ, có “Research on” và “Using”. Đề xuất: **“Backstepping Trajectory Tracking of Differential-Drive Mobile Robots With Bounded Sliding-Mode-Inspired Compensation”** (13 từ), hoặc bản journal: “...: Simulation and Hardware Evaluation”.
   - Author: bỏ dấu phẩy giữa given name và family name. Chọn nhất quán **“Trong Tai Nguyen”**, **“Hoang Huy Vu”**, **“Huynh Thang Luu”** (hoặc thứ tự Việt Nam “Nguyen Trong Tai” nếu tác giả muốn). Sửa “VietNam” → “Vietnam”; “&” → “and”; thống nhất “Graduate School” cho tác giả là nghiên cứu sinh, hoặc bỏ.
   - Gộp affiliation chung của 3 tác giả thành một block để tiết kiệm chiều cao; dùng `\thanks` cho corresponding author.
3. **Viết lại abstract (200–230 từ) và index terms.**
   - Bỏ chi tiết kiến trúc ROS 2/ESP-NOW/AprilTag khỏi abstract; thêm 2–3 con số; định nghĩa BSMC; bỏ “good recovery” và “wireless communication” nếu chưa có số.
   - Index terms còn 6, alphabet: `AprilTag localization, backstepping control, differential-drive wheeled mobile robot, extended Kalman filter, sliding-mode control, trajectory tracking.`
4. **Xử lý baseline SMC và outlier C1.0.** Tune lại SMC hoặc đổi tên “legacy SMC”; kiểm tra/giải thích C1.0 hardware; thêm ít nhất một đoạn diagnosis.
5. **Cắt/gộp float.** Danh sách tối thiểu:
   - Gộp Hình 7 + 8 thành 1 hình 2×2.
   - Gộp Hình 5 + 15 thành 1 hình 2×2 (simulation/hardware × centered/offset), sửa nhãn (a)–(d).
   - Gộp Hình 12 + 13 thành 1 hình 3 cột × 2 row (trajectory + error) hoặc bỏ Hình 13.
   - Bỏ/đưa supplement: Hình 3, 4, 11, 14, 16, 17, 18.
   - Gộp Bảng I + II; V + VI; XII + XIII; IX + XVI (hoặc một trong hai vào supplement).
   - Đưa supplement: Bảng III, IV, X, XI.
   - Kết quả conference: 6–7 hình, 4–5 bảng.
6. **Chuẩn hóa references.** Tăng lên 25–35; viết tắt tên tạp chí theo IEEE; thêm publisher location cho sách [4]; thêm DOI cho [3], [8]; thêm 8–10 bài 2023–2026 về STC/DOB/adaptive WMR.
7. **Kiểm tra template/khổ giấy.** Nếu IEEE conference: dùng `\documentclass[conference]{IEEEtran}` với `letterpaper`; kiểm tra PDF eXpress, font embedding, copyright notice. Nếu CFP cho phép A4, ghi rõ.

### 10.2. P1 — nên làm

1. **Thêm control block diagram** (Section III) như §6.3.
2. **Đánh số theorem/assumption/remark**; proof in nghiêng; QED.
3. **Thêm NOMENCLATURE ngắn** hoặc bảng ký hiệu; đổi các ký hiệu trùng (`m`, `a`, `d`, `J0/JO`).
4. **Chuẩn hóa đơn vị/độ chính xác:** `m·s`, `m²·s`, `10⁻³ kg·m²`, 3 s.f., `5 cm`/`5-cm` nhất quán.
5. **Sửa caption:** self-contained, có n/seed/window, không “same conventions as Fig. 7”, không “original colors retained”.
6. **Thống nhất palette/linestyle** toàn bài; kiểm tra in đen trắng; font trong hình ≥8 pt.
7. **Sửa cross-reference:** dùng `Fig.` trong text, `Figs. X and Y`; thêm “Section IV-B” khi cần; đảm bảo mọi float được cite theo thứ tự.
8. **Giảm khoảng trắng:** `\balance`, `flafter`, bỏ `[H]`, giảm chiều cao hình.
9. **Thêm EKF Q/R, `L`, wheel radius, timing table** vào protocol/supplement.
10. **Thêm Data Availability, funding, acknowledgment** theo venue.

### 10.3. P2 — tùy venue

- ORCID, biography, graphical abstract, video supplementary.
- AI-use disclosure.
- Supplementary code/config (nếu được phép).
- Bản tiếng Việt của abstract nếu hội nghị yêu cầu.

### 10.4. Blueprint conference 8 trang (tóm tắt)

| Trang | Nội dung | Float |
|---|---|---|
| 1 | Title, abstract 200 từ, index terms, I. Intro (related work rút gọn) | Fig. 1 control diagram |
| 2 | II. Model (PT 1–9), Bảng I | Bảng I |
| 3 | III. Control (PT 10–17), Proposition 1, Remark 1 | — |
| 4 | IV. Protocol rút gọn, V. Results | Fig. 2 trajectories; Bảng II metrics |
| 5 | V. Payload + activity | Fig. 3 RMSE/activity; Bảng III |
| 6 | VI. Platform, VII. Hardware results | Fig. 4 platform; Bảng IV hardware; Fig. 5 RMSE |
| 7 | VII. Startup, VIII. Discussion/Limitations, IX. Conclusion | Fig. 6 startup; Bảng V startup |
| 8 | References + back matter | — |

### 10.5. Checklist camera-ready

- [ ] Đúng template/khổ giấy, đúng page limit.
- [ ] Abstract 150–250 từ, không citation/equation.
- [ ] Index terms alphabet, 5–6 terms.
- [ ] Tên tác giả/affiliation đúng, không dấu phẩy sai.
- [ ] Mọi hình/bảng được cite trong text, đúng thứ tự.
- [ ] Caption self-contained, `Fig.`/`TABLE`.
- [ ] Đơn vị SI, dấu ·, superscript.
- [ ] References IEEE style, abbreviated journals, DOI.
- [ ] Font nhúng, hình ≥300/600 dpi, PDF eXpress pass.
- [ ] Copyright notice/paper ID theo CFP.
- [ ] Không còn “TODO”, “archived”, “logs”, tên file code.
- [ ] Data availability/funding/AI disclosure.

---

## 11. Khuyến nghị tiếng Anh

### 11.1. Chẩn đoán tổng quát

v6 viết **rõ ràng, mạch lạc, kỹ thuật chính xác**, nhưng giọng văn là **báo cáo kiểm toán nội bộ** (“archived”, “logs”, “tuning manifest”, “source”, “recorded profiles”) chứ không phải bài báo khoa học. Các đặc điểm:

- **Quá nhiều phủ định:** 74 lần “not”, 12 “does not”, 12 “are not”, 4 “cannot”. Việc thừa nhận giới hạn là tốt, nhưng lặp lại ở mọi section làm người đọc mất niềm tin vào đóng góp.
- **Lặp caveat:** cùng một ý (“one run”, “camera in feedback”, “not physical inertia”) xuất hiện ở tr.4, 5, 10, 11, 13, 16.
- **Câu dài:** nhiều câu 40–60 từ, đặc biệt trong abstract và Introduction.
- **Nominalization:** “Inspection of the available ... source shows”, “Substitution into V0 gives”, “The implementation limits...”.
- **Thuật ngữ không nhất quán:** `Figure` (8 lần) vs `Fig.` (21 lần); `SMC-labelled` (UK) vs `modeling` (US); `5-cm` (6) vs `5 cm` (5); `seven` vs `7`; `NR`/`ND` dùng trong bảng nhưng không định nghĩa ở text; `SMCH` 19 lần.
- **Giọng bị động:** tốt cho procedure, nhưng làm phần contribution kém trực tiếp.

### 11.2. Sửa cấp câu (before → after)

| # | Locator | Before (v6) | After (đề xuất) | Lý do |
|---|---|---|---|---|
| 1 | tr.1, title | “Research on Trajectory Tracking of a Differential-Drive Wheeled Mobile Robot Using Backstepping Control with Sliding-Mode-Inspired Compensation” | “Backstepping Trajectory Tracking of Differential-Drive Mobile Robots With Bounded Sliding-Mode-Inspired Compensation” | bỏ “Research on/Using”, ngắn hơn, đúng Title Case |
| 2 | tr.1, author | “Trong Tai, Nguyen1,2,*” | “Trong Tai Nguyen^{1,2,*}” | IEEE không dùng dấu phẩy giữa given/family name |
| 3 | tr.1, abstract | “The simulation and experimental results show that the proposed controller can achieve accurate trajectory tracking with moderate control-input variation and good recovery from initial pose errors.” | “In simulation, BSMC reduced position RMSE by 17–20% relative to Backstepping across six loaded cases (1.18–6.41 cm) while keeping yaw-command activity at most 0.41 rad/s² on the loaded circular tests. On hardware, it reduced position RMSE in five of seven fixed-load cases (2.48–3.54 cm).” | thay tính từ mơ hồ bằng số liệu có điều kiện |
| 4 | tr.1, intro | “This study examines velocity-level Backstepping with bounded sliding-mode-inspired compensation, abbreviated BSMC in the logs.” | “This study considers velocity-level Backstepping with bounded sliding-mode-inspired compensation, referred to as BSMC hereafter.” | bỏ “logs” — ngôn ngữ nội bộ |
| 5 | tr.2 | “The symbolic model does not constitute identification of physical inertias.” | “Experimental identification of the physical inertias is left for future work.” | chuyển phủ định sang hướng hành động |
| 6 | tr.3 | “The explicit angle mapping reproduces the numerical implementation. The available hardware core uses unwrapped σ2; both expressions coincide locally about zero.” | “Equation (16) matches the numerical implementation; the hardware core uses the unwrapped angle, and the two expressions coincide near zero.” | ngắn hơn, bỏ “available core” |
| 7 | tr.4 | “These dimensions and the derived inertias are simulation assumptions. They are not physical inertia measurements.” | “These dimensions and inertias are simulation assumptions, not measured physical values.” | gộp 2 câu, giữ ý |
| 8 | tr.5 | “These are numerical test conditions, not experimentally identified noise or floor properties.” | “These values are prescribed test conditions rather than identified noise or floor properties.” | bớt phủ định, dùng “rather than” |
| 9 | tr.6 | “Figure 2 compares all three controllers on the three trajectories.” | “Fig. 2 compares the three controllers on the three trajectories.” | IEEE dùng “Fig.” |
| 10 | tr.9, caption | “The original figure’s controller colors are retained; its legend applies locally.” | “Controllers use the palette defined in Fig. 2.” (sau khi regenerate) | caption phải self-contained, không meta |
| 11 | tr.11 | “Inspection of the available bsmc_circle source shows error deadbands, a bounded yaw-error integral, a ramped radial-position correction, a measured-v/ω radius correction, and final velocity/wheel limits in addition to the core law.” | “The deployed controller also includes error deadbands, a bounded yaw-error integral, a ramped radial-position correction, a measured-speed radius correction, and final velocity and wheel limits, none of which are covered by (14)–(15).” | bỏ tên file code, dùng active/concise |
| 12 | tr.11 | “The summaries do not preserve every auxiliary setting or a version-pinned deployed smc_circle source.” | “The archived summaries omit some auxiliary settings, and the deployed SMC source was not version-pinned.” | rõ hơn, bớt “do not preserve” |
| 13 | tr.13 | “These are single-run observations.” | “Each condition was run once; the results are therefore descriptive.” | nêu rõ n, giọng khoa học |
| 14 | tr.14 | “the yaw-90° SMC trial was safety-censored” | “the 90° SMC trial was stopped for safety” | bỏ jargon “censored” |
| 15 | tr.16 | “Cross-domain absolute errors should not be equated.” | “Absolute errors from simulation and hardware are not directly comparable because the plant, initial conditions, and pose source differ.” | giải thích lý do, không chỉ cấm đoán |
| 16 | tr.16 | “The exact deployed SMC source and all auxiliary settings are not recoverable from the supplied records.” | “The deployed SMC source and some auxiliary settings were not archived, so the SMC results describe a legacy profile rather than a tuned benchmark.” | nêu hệ quả khoa học |
| 17 | tr.2 | “A. Geometry and kinematics” | “A. Geometry and Kinematics” | IEEE headline style |
| 18 | tr.4 | “SEVEN LOAD CONDITIONS AND ASSUMED SIMULATION INERTIA” | “SEVEN LOAD CONDITIONS AND ASSUMED SIMULATION INERTIAS” | số nhiều |
| 19 | tr.1 | “SMC-labelled hardware profile” (tr.11) | “SMC-labeled hardware profile” | IEEE dùng US spelling |
| 20 | tr.5 | “m s”, “m2 s” (Bảng V) | “m·s”, “m²·s” | đơn vị SI |

### 11.3. Abstract rewrite (bản đề xuất, ~200 từ)

> Differential-drive wheeled mobile robots (DDWMRs) are widely used in indoor service and transport, but their tracking accuracy is limited by nonholonomic constraints, actuator bandwidth, payload variation, and pose-estimation error. This paper presents a velocity-level Backstepping controller with bounded sliding-mode-inspired compensation (BSMC) for trajectory tracking. The nominal Backstepping law provides the main control action, and two saturated compensation terms reduce the residual errors caused by disturbances and model mismatch. For constant positive forward speed and constant yaw rate, a quadratic Lyapunov argument establishes local exponential stability of the ideal continuous-time loop and shows why the saturated compensation does not yield a global certificate. The controller is evaluated against Backstepping and a numerical sliding-mode benchmark in simulation and on a low-cost platform that combines ROS 2, an Extended Kalman Filter, AprilTag localization, and ESP-NOW telemetry. In simulation, BSMC reduced position RMSE by 17–20% relative to Backstepping across six loaded cases (1.18–6.41 cm) while keeping yaw-command activity at most 0.41 rad/s² on the loaded circular tests. On hardware, it reduced position RMSE in five of seven fixed-load cases (2.48–3.54 cm). These results show a condition-dependent accuracy–activity tradeoff rather than uniform superiority.

**Lưu ý:** kiểm tra lại các số 17–20%, 1,18–6,41 cm, 0,41 rad/s² với bảng gốc trước khi dùng; nếu chọn bản journal, thêm 1 câu về figure-eight counterexample.

### 11.4. Index terms rewrite

Hiện tại (tr.1): `Backstepping control, sliding-mode-inspired compensation, differential-drive wheeled mobile robot, trajectory tracking, ESP-NOW wireless communication, AprilTag localization, Extended Kalman Filter.`

Đề xuất (alphabet, 6 terms):
`AprilTag localization, backstepping control, differential-drive wheeled mobile robot, extended Kalman filter, sliding-mode control, trajectory tracking.`

Lý do: bỏ “sliding-mode-inspired compensation” (không phải taxonomy term), bỏ “ESP-NOW wireless communication” (quá hẹp), dùng “sliding-mode control” (chuẩn), “extended Kalman filter” (chuẩn).

### 11.5. Bảng thuật ngữ nhất quán

| Nên dùng | Tránh | Ghi chú |
|---|---|---|
| BSMC (định nghĩa một lần) | “the proposed controller” xuyên suốt | định nghĩa trong abstract và intro |
| Fig. 2 | Figure 2 | IEEE style |
| hardware profile | recorded/logged hardware profile | giảm jargon |
| deployed controller | available hardware core | bỏ tên file code |
| one run per condition | single-run observations | rõ n |
| numerical SMC benchmark | SMC (khi muốn nói cả hai) | phân biệt với SMCH |
| legacy SMC profile (SMCH) | SMC-labelled profile | rõ baseline |
| position RMSE | Ep (trong prose) | ký hiệu để trong bảng/công thức |
| command activity | Aω (trong prose) | định nghĩa |
| 5 cm / 5-cm (adj) | lẫn lộn | nhất quán |
| m·s | m s | SI |
| Vietnam | VietNam | chính tả |
| SMC-labeled | SMC-labelled | US spelling |
| startup | start-up | nhất quán |
| figure-eight | eight / Figure-eight | nhất quán |
| DC motor | D.C. motor | IEEE |

### 11.6. Đoạn văn: từ “audit” sang “research”

**Hiện tại (tr.16, Discussion):**

> “The numerical results identify a condition-dependent accuracy–activity compromise. BSMC improves loaded tracking relative to the selected Backstepping profile while requiring less command variation than the numerical SMC benchmark. The nominal figure-eight is an important counterexample to a blanket smoothness claim: BSMC has the highest command activity there. The local Lyapunov proof explains convergence of the ideal constant-reference core near zero error; the recorded trajectories additionally exercise startup, curvature changes, estimation, and finite-bandwidth actuation.”

**Đề xuất:**

> “The numerical results show a condition-dependent accuracy–activity tradeoff. BSMC reduced position RMSE relative to the selected Backstepping profile in all six loaded cases, while using less yaw-command activity than the numerical SMC benchmark in five of six. The figure-eight, however, reverses the activity ranking: BSMC has the highest command activity there, so the compensation does not uniformly smooth the command. The local Lyapunov argument explains convergence only near zero error for constant references; startup, curvature reversals, estimation, and finite-bandwidth actuation remain outside its scope.”

Thay đổi: bỏ “identify”, “important counterexample”, “blanket claim”; thêm số cụ thể; giữ caveat nhưng ngắn hơn.

### 11.7. Checklist nhất quán

- [ ] `Fig.` trong text; `Figs. X and Y`; caption `Fig. X.`
- [ ] `TABLE` + số La Mã; caption trên bảng.
- [ ] US spelling: `modeling`, `labeled`, `behavior`, `center`.
- [ ] `Vietnam`, `Ho Chi Minh City`, `Vietnam National University`.
- [ ] `5 cm` (noun) vs `5-cm` (adjective); `0.15 m` vs `150 mm`.
- [ ] `m·s`, `m²·s`, `rad/s²`, `kg·m²`.
- [ ] `Section IV-B`, `Fig. 2`, `Table I`, `(17)`.
- [ ] `NR`/`ND` định nghĩa ở text trước khi dùng.
- [ ] `SMCH` định nghĩa một lần; không dùng lẫn với “SMC”.
- [ ] Tense: past cho procedure, present cho kết quả.
- [ ] Voice: active cho contribution, passive cho procedure.
- [ ] Không còn “archived”, “logs”, “tuning manifest”, “source”, tên file code.

---

## 12. Kế hoạch hành động

| Ưu tiên | Việc | Thời gian ước tính | Output |
|---|---|---|---|
| P0 | Chốt venue/CFP, page budget | 0,5 ngày | quyết định conference vs journal |
| P0 | Sửa title, author, affiliation, abstract, index terms | 1 ngày | trang 1 mới |
| P0 | Tune lại SMC hoặc đổi tên legacy; kiểm tra C1.0 | 2–3 ngày | baseline công bằng + diagnosis |
| P0 | Cắt/gộp hình bảng theo blueprint | 2 ngày | bản 8 trang hoặc 12–14 trang |
| P0 | References 25–35, chuẩn IEEE | 1 ngày | bibliography mới |
| P1 | Control block diagram | 0,5 ngày | Hình 2 mới |
| P1 | Theorem/Assumption/Remark numbering | 0,5 ngày | Section III mới |
| P1 | Nomenclature + sửa ký hiệu/đơn vị | 1 ngày | bảng ký hiệu + units |
| P1 | Caption/legend/palette toàn bài | 1 ngày | hình/bảng nhất quán |
| P1 | EKF Q/R, L, timing table | 1 ngày | protocol đầy đủ |
| P2 | Lap-to-lap SD, seed sweep, sensitivity | 2–3 ngày | bảng/hình uncertainty |
| P2 | ESP-NOW latency, independent pose | 3–5 ngày | bảng timing/validation |
| P2 | Data availability, ORCID, AI disclosure | 0,5 ngày | back matter |

---

## 13. Rủi ro và điều cần kiểm chứng

1. **CFP cụ thể:** các kết luận về page limit/khổ giấy có thể thay đổi theo hội nghị; phải đọc CFP trước khi cắt.
2. **Math audit:** báo cáo này không thẩm định lại toàn bộ chứng minh; nên có một reviewer độc lập kiểm tra PT (17)–(22), đặc biệt dấu của số hạng cuối và miền hiệu lực của Routh–Hurwitz.
3. **Số liệu gốc:** các con số trong báo cáo lấy từ PDF; nếu PDF đã cũ so với log mới nhất, phải đối chiếu lại.
4. **Baseline SMC:** nếu tác giả chọn tune lại, kết quả có thể thay đổi toàn bộ kết luận “BSMC tốt hơn SMC”; cần chấp nhận khả năng đó.
5. **Outlier C1.0:** nếu không kiểm tra lại, đây là lỗi dễ bị reviewer phát hiện nhất.
6. **Mẫu IEEE-format:** S1/S2 là preprint, không phải bản camera-ready đã copy-edit; không nên coi là chuẩn tuyệt đối.
7. **Quy định IEEE:** báo cáo dựa trên chuẩn chung; các tạp chí cụ thể có thể có yêu cầu riêng (structured abstract, highlights, graphical abstract).

---

## 14. Phụ lục A — Bản đồ locator v6

| Trang | Nội dung | Locator hữu ích |
|---|---|---|
| 1 | Title, authors, abstract, index terms, I. Introduction | abstract; contributions; “abbreviated BSMC in the logs” |
| 2 | II. Model A–C; III. A; PT (1)–(12) | PT (6), (8), (10), (12); “does not constitute identification” |
| 3 | III. B–D; PT (13)–(26); Proposition | PT (17), (19), (20), (25)–(26); “reproduces the numerical implementation” |
| 4 | IV. A–C; Bảng I–II; Hình 1; PT (27)–(32) | Bảng I Status; “simulation assumptions” |
| 5 | IV. C–E; Bảng III–IV; PT (33)–(39) | PT (33)–(39); “tuning manifest” |
| 6 | V. A; Hình 2; Bảng V | Bảng V; Hình 2 |
| 7 | V. B; Hình 3; Bảng VI | Bảng VI; “accuracy–activity compromise” |
| 8 | Hình 4–5; V. C–D; Bảng VII–VIII | Bảng VII; Bảng VIII |
| 9 | Bảng VIII–IX; Hình 6–8 | Bảng IX; Hình 6 caption |
| 10 | VI. A; Hình 9–10; Bảng X | Hình 10 caption; hardware values |
| 11 | Hình 11; VI. B–C; Bảng XI; VII. A | Bảng XI; “Inspection of ...” |
| 12 | Hình 12–13; Bảng XII–XIII | Bảng XII–XIII; “not pooled” |
| 13 | Hình 14; VII. B; Bảng XIV; Hình 15 | Bảng XIV; “single-run observations” |
| 14 | VII. C–D; Hình 16; Bảng XV | Bảng XV; “safety-censored” |
| 15 | Hình 17; VII. E; Hình 18 | Hình 17–18 |
| 16 | Bảng XVI; VIII. Discussion; IX. Conclusion | Bảng XVI; “Cross-domain absolute errors” |
| 17 | References [1]–[15] | bibliography |

## 15. Phụ lục B — Locator mẫu

| ID | Title đầy đủ | Section pages |
|---|---|---|
| S1 | A Practical Leader-Follower Tracking Control Scheme for Multiple Nonholonomic Mobile Robots in Unknown Obstacle Environments | I tr.1; II tr.2; III tr.4; IV tr.7; V tr.8 |
| S2 | H∞-Optimal Tracking Controller for Three-Wheeled Omnidirectional Mobile Robots with Uncertain Dynamics | I tr.1; II tr.2; III tr.3; IV tr.4; V tr.5; VI tr.6 |
| S3 | Disturbance observer–based super-twisting sliding mode control for formation tracking of multi-agent mobile robots | Intro tr.1; simulation tr.7–12; conclusion tr.12–13 |
| S4 | Adaptive Super-Twisting Sliding Mode Control for Mobile Robots Based on High-Gain Observers | Intro tr.1; simulation tr.5–11; conclusion tr.11–12 |
| S5 | Barrier Function-Based Adaptive Super-Twisting Sliding Mode Control of Ducted-Fan Quadrotors | Intro tr.1; simulation tr.21; conclusion tr.22–23 |
| S6 | Adaptive and fractional-order super-twisting (FO-STA) control for trajectory tracking of mobile robots with differential traction | Intro tr.1–2; stability tr.10; simulation tr.13–23; discussion tr.24; conclusion tr.25 |
| S7 | Extended state observer-based finite-time adaptive sliding mode control for wheeled mobile robot | Intro tr.2; simulation tr.8–10; conclusion tr.10 |
| S8 | Trajectory Tracking Control for Wheeled Mobile Robots with Unknown Slip Rates Based on Improved Rapid Variable Exponential Reaching Law and Sliding Mode Observer | Intro tr.1; sim+exp tr.12–20; limitations tr.20; conclusion tr.21 |
| S9 | Leader-Follower Formation Tracking for Differential-Drive Wheeled Mobile Robots with Uncertainties and Disturbances based on Immune Fuzzy Quasi-Sliding Mode Control | Intro tr.2–4; simulation tr.12–20; conclusion tr.20 |
| S10 | Adaptive leader-follower formation control of non-holonomic mobile robots using active vision | Intro tr.1–2; theorems tr.4–6; sim+exp tr.6–9; conclusion tr.9 |

## 16. Phụ lục C — Checklist IEEE camera-ready

- [ ] Template đúng, khổ giấy đúng, page limit đúng.
- [ ] Title ≤ 15 từ, Title Case, không “Research on/Study on”.
- [ ] Author names đúng thứ tự, không dấu phẩy; affiliation đủ city/country.
- [ ] Abstract 150–250 từ, self-contained, không citation/equation, có số liệu.
- [ ] Index Terms alphabet, 5–6 terms, lowercase trừ proper noun.
- [ ] Section heading La Mã + Title Case; subsection Title Case.
- [ ] Theorem/Proposition/Assumption/Remark đánh số; Proof/QED đúng.
- [ ] Mọi hình/bảng được cite theo thứ tự; caption self-contained.
- [ ] `Fig.` trong text; `TABLE` trên bảng.
- [ ] Đơn vị SI, dấu ·, superscript; 3 s.f. nhất quán.
- [ ] References IEEE style, abbreviated journals, DOI, publisher location.
- [ ] Hình ≥300/600 dpi; font nhúng; PDF eXpress pass.
- [ ] Copyright notice/paper ID theo CFP.
- [ ] Data availability/funding/AI disclosure.
- [ ] Không còn jargon nội bộ (“archived”, “logs”, “source”, tên file code).
- [ ] Không còn “Figure” trong text; không còn caption phụ thuộc hình khác.
- [ ] Palette/linestyle nhất quán; đọc được khi in đen trắng.
- [ ] Không còn trang trống bất thường; `\balance`/`flafter` đã dùng.

---

### Kết luận ngắn

v6 có **nội dung kỹ thuật đáng tin và dữ liệu thực nghiệm có giá trị**, nhưng đang bị **định dạng quá dài, quá nhiều float, phần intro/related work quá mỏng, baseline SMC chưa công bằng, và văn phong kiểu audit report**. Nếu chỉ sửa hình thức mà không sửa baseline/thống kê/claim, bài vẫn sẽ bị hỏi ở review. Ưu tiên: chốt venue → cắt/gộp float → viết lại abstract/title/author → xử lý SMCH và C1.0 → thêm thống kê tối thiểu → chuẩn hóa caption/units/references.

