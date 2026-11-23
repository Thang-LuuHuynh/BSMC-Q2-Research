# Peer review chéo `deep_ieee_18.md` và `sol_ieee_18.md`

## 1. Kết luận chung

`deep_ieee_18.md` mạnh hơn `sol_ieee_18.md` ở độ rộng corpus: báo cáo DeepSeek đọc 10 bài thuộc nhiều nhóm điều khiển, trong khi báo cáo của tôi đã suy đoán quá hẹp rằng “sample papers” chủ yếu là hai tệp trong `paper_exams`. Tôi **sửa lại quan điểm của mình**: corpus 10 bài là hữu ích để quan sát thông lệ ngành, còn hai tệp trong `paper_exams` vẫn hữu ích như hai mẫu được tách riêng rõ nhất (một bài IEEE GTSD và một bài tạp chí không phải IEEE).

Tuy nhiên, báo cáo DeepSeek có ba lỗi framing quan trọng cần sửa trước khi hợp nhất:

1. biến thông lệ/khuyến nghị chung thành “quy định IEEE chính thức” khi chưa có author kit/CFP của venue đích;
2. gọi profile phần cứng `SMC_H` là “untuned”, “unfair” hoặc “straw man” khi hồ sơ không đủ để kết luận như vậy;
3. gọi C1.0 là “outlier” dù chỉ có một run cho mỗi controller-load cell.

Phán quyết chung: giữ phần kiểm kê locator, kiểm toán claim, blueprint rút gọn và góp ý tiếng Anh của DeepSeek; sửa các kết luận về venue rules, inference từ `n=1`, fairness, outlier và abstract như dưới đây.

## 2. Kiểm chứng locator và số liệu nền

### 2.1. V6

- `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf` có **17 trang**, khổ **A4 595.28 x 841.89 pt**. Điểm này trong `deep_ieee_18.md` là đúng.
- V6 có 39 phương trình đánh số (1)-(39), 18 hình, 16 bảng và 15 references; locator chính của DeepSeek từ tr. 1 đến tr. 17 nhìn chung khớp PDF.
- Abstract là một text block ở v6 tr. 1. Đếm sau khi nối các từ bị ngắt dòng cho khoảng **248 từ** bằng whitespace tokenization; DeepSeek báo **252 từ**. Chênh lệch là do quy tắc đếm từ ghép/hyphenation, không phải bất đồng nội dung. Vì vậy không nên viết “vượt ngưỡng 250” như một lỗi chắc chắn.
- Bảng XI, v6 tr. 11 đúng là ghi `k1 = k2 = k3 = 0` cho `SMC_H`, `Ks1 = 0.024`, `Ks2 = 0.050`. Nhưng cùng trang cũng ghi rõ: không có bằng chứng `SMC_H` hiện thực Eqs. (25)-(26), source triển khai không được version-pin và các auxiliary settings không được lưu đầy đủ.
- Bảng XIV, v6 tr. 13 đúng là mỗi ô gồm **một run yêu cầu ba lap liên tiếp**; các lap tương quan, không phải independent repetitions. BSMC có position RMSE thấp hơn Backstepping ở 5/7 case; hai case ngược lại là C1.0 (3.54 so với 2.57 cm) và E1.0 (2.87 so với 2.67 cm).
- Bảng XVI, v6 tr. 16 đúng là C1.0-BSMC có peak 21.20 cm, `P5 = 29.6%`, `T5,10 = 8.32 s`, so với Backstepping peak 4.17 cm. Đây là **adverse observed case**, chưa phải statistical outlier.

### 2.2. Mẫu

- S1 “A Practical Leader-Follower Tracking Control Scheme ...” có 8 trang, khổ Letter; locator I tr. 1, II tr. 2, III tr. 4, IV tr. 7, V tr. 8 trong DeepSeek là hợp lý.
- S2 “H-infinity-Optimal Tracking Controller ...” có 8 trang, khổ Letter; locator I tr. 1 đến VI tr. 6 là hợp lý. PDF không in venue, nên DeepSeek đúng khi chỉ gọi nó là IEEE-format preprint.
- Metadata page count của S3-S10 lần lượt khớp bảng DeepSeek: 14, 13, 24, 28, 13, 23, 24 và 10 trang.
- Mẫu GTSD trong `paper_exams/GTSD_2022_paper_376.pdf` có 7 trang PDF nhưng nội dung chính ở tr. 1-6; tr. 1 có header hội nghị và copyright IEEE. Đây là quan sát về bản đã xuất bản, không phải page rule của venue đích.
- Mẫu `paper_exams/uffile-upload-no-title31069.pdf` có 6 trang A4, là *Journal of Science & Technology*, không phải IEEE. Nó chỉ nên dùng để so sánh cấu trúc/ngôn ngữ BSMC.

Kết luận locator: không thấy sai lệch trang nghiêm trọng trong báo cáo DeepSeek. Bất đồng chủ yếu nằm ở **cách suy luận từ locator**, không phải số trang của PDF.

## 3. Phán quyết theo từng vấn đề

| Vấn đề | Phán quyết | Lý do và cách sửa |
|---|---|---|
| V6 có 17 trang A4 | **AGREE** | Đã xác nhận bằng metadata PDF. Có thể viết “17-page A4 manuscript”. |
| “Không phải một IEEE conference 6-8 trang” | **REVISE** | Chỉ đúng nếu CFP đích giới hạn 6-8 trang. S1/S2 có 8 trang là thông lệ quan sát, không phải rule. Viết điều kiện: “If the target CFP limits papers to 6-8 pages, the current 17-page manuscript is noncompliant.” |
| “Không thể giữ 17 trang và gọi là conference paper” | **REVISE** | Conference không đồng nghĩa một page limit duy nhất. Chưa có venue/CFP nên compliance **unresolved**. |
| A4 phải đổi sang Letter | **UNRESOLVED** | V6 đúng là A4; S1/S2 đúng là Letter. Chỉ đổi khi author kit yêu cầu. Không gán mặc định `letterpaper` thành luật của mọi venue IEEE. |
| Abstract 252 từ, vượt 150-250 | **REVISE** | Đếm hợp lý cho 248-252 tùy tokenizer. Không đủ căn cứ gọi là vi phạm; vẫn nên rút vì quá nhiều chi tiết kiến trúc và claim mơ hồ. |
| Title <=15 từ trong checklist | **REVISE/REMOVE** | Chính DeepSeek cũng nói IEEE không quy định độ dài title. Giữ khuyến nghị “short, specific title”; bỏ con số như rule. |
| 34 floats/17 trang và nhiều khoảng trắng | **AGREE về quan sát; REVISE về nguyên nhân** | Float count và whitespace là quan sát hữu ích. Không có source LaTeX nên chưa thể kết luận nguyên nhân là `figure*`, `table*`, `\balance` hoặc `\raggedbottom`. |
| Introduction/related work mỏng | **AGREE như khuyến nghị nội dung** | 15 references và Introduction ngắn so với corpus rộng. Nhưng “15-25%” hay “25-35 references” không phải rule; nên thêm tài liệu chỉ khi giúp định vị novelty/STC-DOB-adaptive baselines. |
| `n=1`, không CI | **AGREE** | V6 tự thừa nhận one run per cell và không statistical claim. Abstract/conclusion phải giữ mức descriptive. |
| Dùng ba lap để báo SD/error bar | **REVISE** | Ba lap liên tiếp là correlated segments. Có thể báo “within-run lap dispersion” để mô tả, nhưng không được dùng như independent `n=3`, không tạo CI cho controller effect, không dùng paired significance test. |
| Quét 20-30 simulation seeds | **AGREE có điều kiện** | Đây là bổ sung tốt nếu noise/dropout được resample thật sự và tuning seed tách khỏi evaluation seeds. Phải định nghĩa estimand và không chọn seed/case sau khi xem kết quả. |
| Ba repeat và Wilcoxon/Cliff's delta | **REVISE** | `n=3` quá ít để một Wilcoxon test có ý nghĩa thực hành; bootstrap CI với `n=3-5` cũng rất bất ổn. Ưu tiên raw points, effect estimates và interval phù hợp; chốt sample size/design trước, không hứa “significance”. |
| `SMC_H` là untuned/straw man/unfair | **REVISE mạnh** | Zero nominal gains không chứng minh untuned hoặc straw man vì implementation/auxiliary logic không được khôi phục đầy đủ. Kết luận đúng là `SMC_H` **không tương đương numerical SMC benchmark và không hỗ trợ algorithm-level fairness claim**. |
| Đổi tên `SMC_H` thành “legacy/untuned SMC” | **UNRESOLVED** | “Legacy” chỉ dùng nếu provenance xác nhận đây là deployed historical profile; “untuned” chỉ dùng nếu có tuning record. Cách an toàn: “recorded hardware SMC-labeled profile (`SMC_H`)”. |
| Tune lại SMC | **AGREE nếu mục tiêu là fair algorithm comparison** | Cần common tuning budget, validation data, constraints và frozen evaluation set. Nếu không làm, bỏ mọi kết luận SMC-vs-BSMC ở mức thuật toán; vẫn có thể mô tả recorded profile. |
| C1.0 là outlier | **REVISE mạnh** | Không thể xác định outlier với một observation trong cell. Gọi là “adverse case”, “counterexample to uniform improvement” hoặc “unexplained failure case”. |
| Kiểm tra camera occlusion/relocalization là nguyên nhân C1.0 | **UNRESOLVED/hypothesis** | Có thể audit timestamps/pose freshness/logs nếu tồn tại; chưa được phép viết nguyên nhân trong paper. Không loại run chỉ vì bất lợi. |
| E1.0 | **AGREE cần giữ** | E1.0 cũng là adverse whole-run case (2.87 > 2.67 cm), dù startup `P5=100%` và `T5,10=ND`. Đây không phải mâu thuẫn: metrics/window/coverage khác nhau. Cần giải thích, không “fix” bằng loại dữ liệu. |
| Wireless communication affects performance | **AGREE cần bỏ/hạ claim** | Không có controlled network comparison hoặc latency/jitter table. Cách đúng: gọi network timing là possible limitation, không phải demonstrated effect. |
| “good recovery” trong abstract | **AGREE cần sửa** | Simulation recovery và hardware pilots không cùng protocol; yaw-90 SMC safety-censored. Dùng số liệu simulation có điều kiện hoặc bỏ tính từ “good”. |
| “moderate control-input variation” | **AGREE cần sửa** | Figure-eight là counterexample: BSMC có `A_omega=1.191`, cao nhất Table V. Dùng “condition-dependent accuracy-activity tradeoff”. |
| Proof local exponential stability | **AGREE** | Locator Eqs. (18)-(22), v6 tr. 3 đúng; phải giữ constant positive speed, constant yaw rate, local neighborhood và inactive limits. |
| IEEE rules table của DeepSeek | **REVISE** | Tách thành: (a) facts in current PDF; (b) observed sample practices; (c) venue-dependent requirements to verify. Không gọi abstract length, title word count, Letter, DOI completeness, ORCID, data statement hay AI disclosure là rule cho venue chưa biết. |
| Author name punctuation/order | **AGREE về dấu phẩy bất thường; UNRESOLVED về name order** | “Trong Tai, Nguyen” không phù hợp author block thông thường. Tuy nhiên thứ tự “Trong Tai Nguyen” hay “Nguyen Trong Tai” phải do tác giả xác nhận, không tự đảo. |
| Corpus mẫu | **REVISE báo cáo của tôi** | `sol_ieee_18.md` đọc sâu hai file `paper_exams`, nhưng không đủ để gọi đó là toàn bộ sample corpus. Dùng inventory 10 bài của DeepSeek, đồng thời đánh dấu chỉ S1/S2 là IEEE-format và không có venue in trong PDF. |

## 4. Abstract: điểm đồng ý, điểm cần sửa và bản dùng ngay

### 4.1. Đánh giá abstract đề xuất trong `deep_ieee_18.md`

**Đồng ý**

- Bỏ phần liệt kê dài architecture khỏi abstract.
- Nêu phạm vi proof và kết luận “condition-dependent accuracy-activity tradeoff”.
- Đưa số 6 loaded simulations và 5/7 hardware conditions vào để claim có denominator.

**Cần sửa**

1. “The controller is evaluated against Backstepping and a numerical sliding-mode benchmark in simulation and on a low-cost platform” có thể bị đọc thành numerical SMC cũng được triển khai trên hardware. Phải tách hai domain.
2. “two saturated compensation terms reduce the residual errors” trình bày cơ chế như kết quả phổ quát. Dùng “are added to address residual errors”.
3. “reduced RMSE by 17-20%” là point estimate từ one-seed campaign. Dùng “was 16.5-20.4% lower ... in the retained single-seed simulations”.
4. “On hardware, it reduced ...” gợi causal/repeatable effect. Dùng “the recorded BSMC profile had lower RMSE ... in five of seven one-run conditions”.
5. Không nên dùng dải `1.18-6.41 cm` như thể đó là effect; đây là absolute BSMC RMSE. Nếu đưa, phải đặt nhãn rõ.

### 4.2. Abstract tiếng Anh sẵn dùng

> Differential-drive mobile robots are sensitive to actuator bandwidth, payload variation, pose-estimation error, and unmodeled disturbances. This paper studies a velocity-level backstepping controller augmented by two bounded sliding-mode-inspired compensation terms (BSMC). For the ideal continuous-time kinematic loop, a quadratic Lyapunov argument establishes local exponential stability under constant positive forward speed, constant yaw rate, exact pose feedback, and inactive command limits; the result is not a global or finite-time guarantee for the sampled hardware system. Numerical tests use one evaluation seed and include three trajectories, prescribed plant perturbations, and seven fixed-load conditions. Across the six loaded circular simulations, BSMC position RMSE was 16.5-20.4% lower than that of the selected backstepping profile, and its angular-command activity was lower than that of the numerical SMC benchmark; on the figure-eight path, however, BSMC had the highest command activity. In the hardware campaign, which contains one three-lap run per controller-load condition, the recorded BSMC profile had lower position RMSE than the recorded backstepping profile in five of seven conditions, with adverse results in C1.0 and E1.0. The evidence therefore supports a condition-dependent descriptive comparison, not uniform superiority or a repeated-trial statistical claim.

Điểm mạnh của bản này là tách proof, numerical benchmark và recorded hardware profiles; đồng thời không che hai adverse cases.

### 4.3. Các câu tiếng Anh thay trực tiếp

**Page/venue**

> The current manuscript is 17 A4 pages. Compliance with page size and page limits must be assessed against the author kit of the selected venue.

**SMC comparator**

> The hardware profile denoted `SMC_H` is reported descriptively. Because its deployed source and auxiliary settings were not fully preserved, it is neither treated as an implementation of the numerical SMC benchmark in (25)-(26) nor used to support an algorithm-level fairness claim.

**One run and three laps**

> Each controller-load cell contains one run with three consecutive laps. The laps are correlated within-run segments and are not treated as independent replicates.

**Adverse cases**

> The recorded BSMC profile had higher whole-run position RMSE than backstepping in C1.0 (3.54 versus 2.57 cm) and E1.0 (2.87 versus 2.67 cm). These retained adverse cases preclude a claim of uniform improvement; their causes cannot be identified from one run per condition.

**C1.0 startup**

> C1.0 is an unexplained failure case in the recorded startup window: BSMC reached a 21.20-cm peak error, compared with 4.17 cm for backstepping. The run is retained without exclusion, and no cause is assigned without independent diagnostic evidence.

**Within-run lap variability**

> Lap-wise values are shown only to describe within-run variation; they do not increase the number of independent experimental units beyond one run per condition.

**Wireless timing**

> Network timing was not varied independently in this campaign. It is therefore listed as a possible implementation limitation rather than a demonstrated cause of controller-performance differences.

**Figure-eight counterexample**

> On the retained figure-eight simulation, BSMC achieved the lowest position and heading RMSE but the highest angular-command activity, illustrating that accuracy and command smoothness need not improve together.

**Statistical scope**

> All hardware comparisons are descriptive. Independent randomized repetitions are required to estimate run-to-run variability or support inferential comparisons.

## 5. Danh sách khuyến nghị chung, bản gọn

1. **Chốt venue trước**: xác minh author kit/CFP về page limit, A4/Letter, anonymity, copyright, abstract, back matter và supplement; không dùng sample PDF thay quy tắc.
2. **Rút trang đầu**: title ngắn và cụ thể; author order do tác giả xác nhận; sửa `VietNam` thành `Vietnam`; abstract dùng bản thận trọng ở trên.
3. **Tách ba tầng evidence**: proven ideal-loop result; observed single-seed/single-run outcomes; hypothesized hardware causes.
4. **Tách comparator**: numerical SMC theo Eqs. (25)-(26) khác `SMC_H`; không gọi `SMC_H` fair/unfair, tuned/untuned nếu thiếu provenance.
5. **Giữ mọi adverse case**: C1.0 và E1.0 phải xuất hiện trong Results/Abstract framing; không gọi outlier, không loại trừ sau khi xem kết quả.
6. **Không giả độc lập cho ba lap**: chỉ báo within-run dispersion. Muốn CI/controller inference phải có independent randomized runs.
7. **Nếu chạy thêm simulation**: freeze tuning, resample stochastic components, dùng nhiều evaluation seeds và báo raw distributions/effect estimates.
8. **Bỏ causal claims chưa test**: đặc biệt wireless communication, camera occlusion và payload-only attribution.
9. **Giảm/gộp float theo thông điệp**: ưu tiên one main nominal table, one fixed-load table và one startup/recovery table; chuyển full traces/profiles sang supplement nếu venue cho phép.
10. **Giữ điểm mạnh của v6**: Eq. (17) và local proof có giới hạn; metric definitions; explicit one-run caveats; counterexamples; separation of simulation and hardware.

## 6. Điểm cần thêm một vòng trao đổi

Các mục sau **không thể chốt từ PDF hiện có** và cần coordinator/tác giả hoặc một audit dữ liệu tiếp theo:

1. **Venue/CFP đích là gì?** Không thể quyết định 17 trang, A4/Letter, abstract length, copyright hoặc back matter trước khi biết author kit.
2. **Tên tác giả chính thức theo hộ chiếu/publication record là gì?** Không tự đảo “Nguyen Trong Tai” và “Trong Tai Nguyen”.
3. **Provenance của `SMC_H`**: có source/version/tuning log nào chứng minh nó là legacy, tuned hay untuned không? Nếu không, chỉ gọi “recorded SMC-labeled hardware profile”.
4. **Diagnostic logs cho C1.0/E1.0**: camera freshness, tag detection, EKF innovations, command saturation, wheel speeds, battery/network timing có được lưu không? Chỉ sau audit mới được đề xuất nguyên nhân.
5. **Independent experimental runs**: ba lap hiện tại không đủ. Tác giả có thể chạy lại với randomized controller order và điều kiện cố định không?
6. **Abstract word count chính thức**: nếu venue có hard limit, đếm từ source LaTeX theo quy tắc của submission system; con số 248/252 từ PDF không đủ để tuyên bố violation.
7. **Nguyên nhân khoảng trắng/float placement**: cần source LaTeX và log build; không kết luận từ PDF rằng `figure*`, `\balance` hay `\raggedbottom` là thủ phạm.

## 7. Phán quyết cuối

- **Agree** với DeepSeek về: locator tổng thể, page count thực, mật độ float, claim audit, thiếu independent repeats, counterexample figure-eight, unsupported wireless claim, nhu cầu tách numerical/hardware SMC và rút abstract.
- **Revise** DeepSeek về: page/abstract rules, causal diagnosis, lap-as-replicate, prescribed statistical tests, title word limit, source-LaTeX causes và wording “outlier/unfair/straw man/untuned”.
- **Revise** báo cáo của tôi về: phạm vi corpus mẫu quá hẹp; nên thừa nhận inventory 10 bài của DeepSeek nhưng vẫn tách IEEE-format khỏi non-IEEE.
- **Unresolved** cho tới vòng trao đổi tiếp theo: venue, author name order, `SMC_H` provenance, adverse-case diagnostics và khả năng có independent repetitions.
