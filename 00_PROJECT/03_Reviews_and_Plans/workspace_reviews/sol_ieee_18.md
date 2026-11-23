# Khuyến nghị trình bày IEEE và viết tiếng Anh cho BSMC v6

## 1. Kết luận điều hành

BSMC v6 đã mạnh hơn rõ rệt so với hai bài mẫu về tính minh bạch của giả thiết, giới hạn của chứng minh, định nghĩa chỉ số, mô tả dữ liệu và cách tránh tuyên bố "thắng tuyệt đối". Điểm cần ưu tiên không phải là bổ sung thêm công thức hay đồ thị, mà là: (1) rút gọn thông điệp đầu bài; (2) tách rõ ba loại bất định; (3) bổ sung lặp thí nghiệm và bất định thống kê; (4) làm cho phương pháp có thể tái lập từ một bảng/protocol cô đọng; (5) chuẩn hóa thuật ngữ và giọng văn IEEE; và (6) chỉ áp dụng template, giới hạn trang, copyright/footer sau khi xác định đúng venue.

Không có author guidelines, call for papers hay template chính thức của venue đích trong tập nguồn được giao. Vì vậy, báo cáo này phân biệt nghiêm ngặt:

- **Thực hành quan sát được**: những gì thật sự xuất hiện trong các PDF mẫu.
- **Khuyến nghị biên tập**: suy luận độc lập nhằm làm BSMC rõ, gọn và thuyết phục hơn.
- **Quy tắc venue chính thức**: chưa thể xác nhận từ nguồn hiện có; không được lấy một bài đã xuất bản làm thay cho author guidelines.

## 2. Nguồn đã đọc và cách định vị

### Mẫu A - bài hội nghị IEEE

- **Tiêu đề**: “Indoor Mobile Robot Positioning using sensor fusion”.
- **Venue**: *2022 6th International Conference on Green Technology and Sustainable Development (GTSD)*; dòng copyright IEEE xuất hiện ở trang PDF 1.
- **Tệp**: `D:/AA1-phanmeM/orca/test1/paper_exams/GTSD_2022_paper_376.pdf`.
- **Trang dùng để so sánh**: PDF tr. 1-6 (tr. 7 không có nội dung chính).
- **Định vị chính**: Abstract/Introduction (tr. 1); Materials and Methods, kinematics, EKF (tr. 2-3); simulation và Tables 1-3 (tr. 4-5); experiment, Discussion and Conclusion, References (tr. 5-6).

### Mẫu B - bài tạp chí cùng chủ đề BSMC, không phải IEEE

- **Tiêu đề**: “Backstepping Sliding Mode Control and 1st Order Sliding Mode Control for Wheel Slip Tracking: A Comparison”.
- **Venue**: *Journal of Science & Technology*, Vol. 59, No. 2A, March 2023, DOI 10.57001/huih5804.2023.055.
- **Tệp**: `D:/AA1-phanmeM/orca/test1/paper_exams/uffile-upload-no-title31069.pdf`.
- **Trang dùng để so sánh**: PDF tr. 1-6, tương ứng trang in 137-142.
- **Định vị chính**: Abstract/Introduction (PDF tr. 1-2; trang in 137-138); dynamic model và controller design (PDF tr. 2-4; trang in 138-140); simulation, Figs. 2-6, Conclusion (PDF tr. 4-5; trang in 140-141); References (PDF tr. 6; trang in 142).
- **Vai trò trong báo cáo**: đối chứng về cấu trúc bài điều khiển và ngôn ngữ, không phải chuẩn IEEE.

### Bản cần góp ý

- **Tiêu đề hiện tại**: “Research on Trajectory Tracking of a Differential-Drive Wheeled Mobile Robot Using Backstepping Control with Sliding-Mode-Inspired Compensation”.
- **Tệp**: `D:/AA1-phanmeM/orca/test1/BSMC_v6_content_revised.pdf`.
- **Định vị**: PDF tr. 1-17; trong báo cáo gọi tắt là **v6**.

## 3. Thực hành quan sát được, không phải quy tắc chính thức

### 3.1. Mẫu A (IEEE GTSD 2022)

1. Bố cục hai cột, tiêu đề và tác giả một cột rộng ở đầu; tên hội nghị nằm ở header và copyright IEEE ở chân trang đầu (tr. 1).
2. Abstract rất ngắn, nêu bài toán, EKF, cảm biến, simulation/experiment và kết luận ở mức khái quát (tr. 1). Introduction kết thúc bằng sơ đồ tổ chức bài.
3. Phương pháp đi theo chuỗi mô hình động học -> mô hình động cơ -> EKF -> simulation -> experiment (tr. 2-5), công thức đánh số liên tục.
4. Kết quả chủ yếu dùng RMSE đơn lẻ trong Tables 1-3 và đồ thị quỹ đạo; không có số lần lặp, SD, CI hay kiểm định (tr. 4-5).
5. Caption phần lớn rất ngắn, dùng “Fig. x:” thay vì câu mô tả tự đủ nghĩa; nhiều giả thiết noise/covariance được đưa ra nhưng không gắn với bất định suy luận.
6. Phần Discussion and Conclusion gộp chung, khẳng định EKF tốt hơn dead reckoning nhưng mức độ chứng minh thống kê thấp (tr. 6).

### 3.2. Mẫu B (tạp chí không phải IEEE)

1. Bố cục hai cột nhưng typography, header/footer và hệ thống tiêu đề là của tạp chí riêng (PDF tr. 1). Có abstract song ngữ, lịch sử Received/Revised/Accepted.
2. Introduction nêu khoảng trống và đóng góp tương đối trực tiếp: thay RBFNN bằng ESO, tránh đạo hàm torque/slip, so sánh BSMC với FOSMC (PDF tr. 2).
3. Phương pháp phát triển theo model -> lumped uncertainty -> ESO -> Lyapunov/controller (Eqs. (1)-(28), PDF tr. 2-4).
4. Simulation chỉ là một điều kiện mặt đường khô/phẳng và một nhiễu sin; kết luận dựa nhiều vào Figs. 3-6, không có bảng metric định lượng, lặp độc lập hoặc thanh sai số (PDF tr. 4-5).
5. Caption ngắn và phụ thuộc nhiều vào nội dung thân bài. Kết luận thừa nhận hạn chế đo vehicle speed và scaling force, nhưng vẫn dùng từ mạnh “precisely tracked” mà không kèm sai số số học (PDF tr. 5).

### 3.3. Điều không được suy diễn

- Không thể suy ra giới hạn số trang, độ dài abstract, font, kích thước hình, cách ghi funding, biography, copyright notice hoặc định dạng references của venue đích chỉ từ hai bài mẫu.
- Header/copyright của GTSD là dấu hiệu của bản đã xuất bản, không phải chỉ dẫn để tác giả tự chèn.
- Mẫu B không phải IEEE; không nên sao chép cách viết “1st”, abstract song ngữ, header tạp chí hay kiểu tài liệu tham khảo của nó vào bản IEEE.
- Con số độ dài abstract được đề xuất dưới đây là mục tiêu biên tập, không phải giới hạn venue chính thức.

## 4. So sánh cụ thể với v6

| Hạng mục | Thực hành trong mẫu | v6 hiện tại | Khuyến nghị cụ thể |
|---|---|---|---|
| Cấu trúc | Mẫu A: Introduction -> Materials and Methods -> Simulation -> Experiment -> Discussion/Conclusion. Mẫu B: Introduction -> Model -> Controller -> Simulation -> Conclusion. | V6 có chuỗi logic tốt hơn: model (tr. 2), controller/stability (tr. 2-3), numerical protocol/results (tr. 4-9), hardware protocol/results (tr. 10-16), Discussion và Conclusion riêng (tr. 16). | Giữ cấu trúc hiện tại. Thêm một đoạn “paper organization” chỉ khi venue yêu cầu; hiện bài đã đủ dễ theo dõi, không cần câu liệt kê dài. |
| Tuyên bố đóng góp | Mẫu A nêu mục tiêu rộng, ít phân ranh novelty. Mẫu B nêu thay ESO và tránh đạo hàm nhưng bằng chứng định lượng yếu. | V6 nêu ba đóng góp rất cụ thể ở tr. 1 và chủ động giới hạn “not a new general finite-time sliding-mode design”. | Giữ cách khoanh vùng này; rút mỗi đóng góp thành một câu có động từ và vật chứng: proof (Prop./Eqs. (18)-(22)), payload model (Eqs. (3)-(7), Tables I-II), evaluation protocol (Eqs. (33)-(39), Tables V-XVI). |
| Phương pháp | Hai mẫu mô tả tuần tự, nhưng thông số và protocol còn rải rác. | V6 rất đầy đủ nhưng thông số nằm ở Tables I-IV, X-XI và nhiều đoạn văn; khác biệt numerical SMC/SMC_H dễ bị bỏ sót. | Thêm một bảng “comparison contract”: domain, controller source, gains, command limits, pose source, sample rate, horizon, initialization, exclusions, repeats. Đặt trước Results. |
| Phương trình | Mẫu A đánh số EKF liên tục nhưng có ký hiệu/ma trận chưa sạch. Mẫu B có chuỗi Lyapunov dài, nhiều lỗi tiếng Anh/ký hiệu. | V6 có Eqs. (1)-(39), giả thiết rõ và đặc biệt trung thực ở Eq. (17): không tuyên bố global negative semidefinite; Prop. tr. 3 giới hạn local exponential stability. | Giữ proof. Thêm bảng nomenclature hoặc “Symbols and units” vì cùng lúc dùng O/G, a/b, J0/JG/JO, v/vd/vcmd. Sau Eq. (22), thêm một câu “what this theorem does/does not justify” dạng ngắn; nội dung hiện đã có nhưng hơi dài. |
| Caption | Mẫu A/B có caption ngắn, thường không tự đủ nghĩa. | Caption v6 tốt hơn: Fig. 2 (tr. 6), Figs. 12-18 (tr. 12-15) nêu hàng/cột, startup, masking, smoothing, unequal protocols. | Giữ tính tự đủ nghĩa nhưng rút phần diễn giải kết quả khỏi caption. Với figure nhiều panel, thống nhất thứ tự: what -> panels -> protocol -> caveat. Tăng cỡ chữ/độ dày line cho Figs. 2, 12-15; kiểm tra ở kích thước một/two-column thực tế. |
| Bất định | Mẫu A dùng Gaussian noise/covariance và RMSE nhưng không có uncertainty của kết quả. Mẫu B dùng “total uncertainty” như nhiễu gộp mô hình, không báo uncertainty thống kê. | V6 phân biệt khá tốt prescribed numerical disturbances và hạn chế phần cứng; tr. 5 ghi rõ noise assumptions, seed, single lap; tr. 16 thừa nhận one run per condition và không cho phép statistical claims. | Tách ba khái niệm bằng tên nhất quán: **model/plant uncertainty**, **measurement noise**, **experimental/statistical uncertainty**. Bổ sung lặp độc lập để báo mean/median, SD/IQR, 95% CI và paired effect; nếu chưa có dữ liệu, hạ abstract/conclusion thành “observed in the retained run(s)”. |
| Kết quả | Mẫu A có 3 bảng RMSE; Mẫu B chủ yếu hình định tính. | V6 có metric definitions (Eqs. (33)-(39)), nhiều counterexample và protocol caveats; đây là ưu điểm lớn. | Giảm số bảng/hình trùng thông điệp. Ưu tiên một bảng chính cho nominal paths, một bảng repeated fixed-load, một bảng startup/recovery; chuyển đường cong bổ trợ và full parameter logs sang supplement nếu venue cho phép. |
| Kết luận | Hai mẫu có xu hướng tổng quát hóa từ ít điều kiện. | V6 tr. 16 nêu đúng giới hạn local proof, 6 loaded simulations, 5/7 physical conditions, counterexamples và load-step chưa kiểm tra. | Duy trì kết luận có điều kiện. Thêm số hiệu quả chính kèm denominator/repeats; tránh “can achieve” và “affect” nếu thiết kế không định danh quan hệ nhân quả. |

## 5. Khuyến nghị theo mức ưu tiên

### P0 - cần xử lý trước khi nộp

#### 5.1. Chốt venue và chạy checklist chính thức

V6 hiện không có header hội nghị, copyright/footer hay số trang hiển thị như Mẫu A; điều này **không tự động là lỗi** vì manuscript/review template có thể khác camera-ready. Sau khi chốt venue, cần đối chiếu trực tiếp author kit về page limit, paper size, anonymous review, author block, abstract/index terms, acknowledgement, reference style, supplemental material, PDF eXpress và copyright. Không tự sao chép header GTSD 2022.

#### 5.2. Rút title và abstract về một thông điệp kiểm chứng được

Title hiện tại ở v6 tr. 1 dài và mở đầu bằng cụm yếu “Research on”. Gợi ý:

> **Trajectory Tracking of a Differential-Drive Mobile Robot Using Backstepping With Bounded Sliding-Mode-Inspired Compensation**

Nếu payload là điểm bán hàng chính:

> **Payload-Aware Evaluation of Backstepping With Bounded Sliding-Mode-Inspired Compensation for Differential-Drive Robot Tracking**

Abstract v6 tr. 1 đang chiếm gần toàn bộ cột trái, đồng thời liệt kê kiến trúc PC/ROS 2/MCU/PID/EKF/AprilTag và nhiều nguồn ảnh hưởng. Mục tiêu biên tập 180-220 từ (không phải quy tắc venue): 1-2 câu problem/gap, 1 câu method, 1 câu theoretical scope, 2 câu protocol/results định lượng, 1 câu limitation. Chuyển chi tiết architecture sang Sec. VI.

Một câu kết quả nên có dạng:

> In the single-seed numerical campaign, BSMC reduced position RMSE relative to the selected backstepping profile in all six loaded cases while requiring less angular-command activity than the numerical SMC benchmark; in the one-run-per-condition hardware campaign, the same ordering occurred in five of seven fixed-load cases.

Câu này nói rõ denominator, comparator và số lần chạy; không biến quan sát thành quy luật tổng quát.

#### 5.3. Không dùng “uncertainty” cho ba đối tượng khác nhau

Ở abstract tr. 1, Sec. IV-C tr. 5 và Discussion tr. 16, nên dùng:

- **prescribed plant/model perturbations** cho thay đổi mô hình trong simulation;
- **measurement noise, dropout, and outliers** cho EKF/camera/encoder;
- **run-to-run variability / statistical uncertainty** cho độ biến thiên giữa lần chạy.

Hiện v6 chỉ lượng hóa hai nhóm đầu. Viết “model uncertainties” trong abstract dễ khiến reviewer hiểu rằng bài đã định lượng uncertainty của kết quả, trong khi tr. 16 thừa nhận one run per condition.

#### 5.4. Tạo bằng chứng lặp cho phần cứng

Table XIV và Table XVI (tr. 13, 16) hiện mỗi điểm/điều kiện là một recorded run; Figs. 15-16 nối các điểm có thể tạo cảm giác trend xác định. Thiết kế tối thiểu đề xuất:

- ít nhất 5 lần độc lập cho mỗi controller x load x placement; nếu nguồn lực hạn chế, ưu tiên N, C1.5, E1.5;
- randomize/counterbalance thứ tự controller và load;
- ghi battery state, floor condition, camera calibration, network timing, initial pose;
- báo median [IQR] khi n nhỏ/skewed, đồng thời 95% bootstrap CI cho paired difference BSMC - comparator;
- hiển thị từng run (dot) và interval, không chỉ nối mean;
- định nghĩa trước primary endpoint (ví dụ position RMSE sau 5 s) và secondary endpoints (peak, IAE, activity, startup P5).

Nếu không thể bổ sung chạy, đổi toàn bộ ngôn ngữ causal/comparative sang mô tả dữ liệu lưu trữ: “in the retained run”, “was lower”, “does not establish repeatability”. V6 đã làm điều này ở nhiều nơi; cần đồng bộ lên abstract và conclusion.

### P1 - tăng khả năng thuyết phục và tái lập

#### 5.5. Làm rõ “comparison contract”

Một reviewer có thể nhầm SMC ở Eqs. (25)-(26)/Tables III-VI với hardware `SMC_H` ở Table XI và Tables XIV-XVI. Thêm bảng một trang hoặc nửa trang:

| Domain | Label | Law/source | Gain tuning | Pose used for metric | Repeats |
|---|---|---|---|---|---|
| Numerical | Backstepping / SMC / BSMC | Eqs. ... | per-path or fixed-load | true simulated pose | one seed/traversal |
| Hardware | Backstepping / `SMC_H` / BSMC | deployed/archived profile | stored gains | camera-derived pose with masks | one run/condition |

Đổi `SMC_H` thành “hardware SMC profile (`SMC_H`)” ngay lần đầu, và không gọi kết quả numerical/hardware là validation trực tiếp của cùng một controller nếu deployed law/settings không khớp.

#### 5.6. Tinh gọn hệ thống kết quả

- Tables V-VII (tr. 6-8) có thể gộp thông điệp bằng một main table và một sensitivity figure.
- Tables VIII-IX và Figs. 6-8 (tr. 9) nên giữ vì phân biệt displacement recovery và startup; tiêu đề subsection cần nhấn mạnh đây là hai estimand khác nhau.
- Figs. 12-14 (tr. 12-13) có nhiều trace dày; giữ một figure chính, đưa full histories sang supplement/data archive.
- Fig. 15 (tr. 13) phải ghi rõ trong caption rằng lines chỉ nối tested conditions và không biểu diễn regression; v6 đã có câu này, nên thêm raw-run dots khi có repeats.
- Fig. 18/Table XVI (tr. 15-16) là ví dụ tốt về metric complementarity; giữ nhưng sắp xếp để figure và table gần nhau hơn nếu template cho phép.

#### 5.7. Tách claim, evidence và caveat theo cùng một nhịp

Mỗi đoạn Results nên theo mẫu ba câu:

1. **Claim có điều kiện**: “For the retained square run, BSMC had the lowest position RMSE.”
2. **Evidence**: trỏ Table V và nêu 2.876 cm so với 3.046/3.683 cm.
3. **Caveat/interpretation**: gain profiles differ by path; one traversal; sharp corners dominate heading RMSE.

V6 làm tốt mô hình này ở tr. 7 và tr. 16 nhưng chưa đồng nhất ở mọi subsection.

#### 5.8. Giữ chứng minh local, đừng tiếp thị như SMC finite-time

Sec. III-B/C (tr. 3) là phần mạnh: Eq. (17) công khai rằng cross-term có thể dương; Proposition chỉ chứng minh local exponential stability trong vùng smooth/inactive clipping. Cần giữ các từ **bounded**, **sliding-mode-inspired**, **local**, **constant positive forward speed**, **inactive limits** ở title/abstract/conclusion. Không dùng “robust stability”, “finite-time convergence” hoặc “disturbance rejection guarantee” cho hệ sampled hardware nếu chưa có proof tương ứng.

### P2 - hoàn thiện trình bày và tiếng Anh

#### 5.9. Chuẩn hóa thuật ngữ và capitalization

- Dùng **backstepping control** viết thường trong prose; chỉ viết hoa ở đầu câu/heading hoặc label chính thức.
- Lần đầu: “differential-drive wheeled mobile robot (DDWMR)”; sau đó ưu tiên “robot” khi không gây mơ hồ.
- Dùng nhất quán **yaw rate** thay vì xen kẽ angular velocity khi nói cùng `omega`.
- Dùng **command activity**, không gọi `A_omega` là energy; v6 đã cảnh báo đúng ở tr. 5.
- Dùng **labeled** nếu theo American English của IEEE, thay “labelled” (v6 tr. 2).
- “VietNam” trong affiliation v6 tr. 1 nên sửa thành **Vietnam**.
- Kiểm tra thống nhất “center of mass”/“centre”, “modeling”/“modelling”, “behavior”/“behaviour”; chọn American English.

#### 5.10. Sửa các mẫu câu tiếng Anh

| Vị trí v6 | Dạng hiện tại | Dạng đề nghị |
|---|---|---|
| Title, tr. 1 | “Research on Trajectory Tracking of ...” | “Trajectory Tracking of ...” |
| Abstract, tr. 1 | “can achieve accurate trajectory tracking with moderate control-input variation” | “achieved [metric] in the retained tests while `A_omega` was [value/range]”; nếu không đủ chỗ: “showed a condition-dependent accuracy-activity tradeoff.” |
| Abstract, tr. 1 | “can affect the trajectory-tracking performance” | “co-varied with tracking performance in the retained records” hoặc nêu đúng yếu tố được thao tác có kiểm soát. |
| Intro, tr. 2 | “Its SMC-labelled profile differs ...” | “The hardware SMC profile differs from the numerical SMC benchmark ...” |
| Sec. III-B, tr. 3 | “The available hardware core uses ...” | “The archived hardware implementation uses ...” |
| Results/Discussion | lặp nhiều “retained”, “archived”, “prescribed” | Định nghĩa một lần “archived dataset/protocol”, sau đó dùng “run” hoặc “scenario” khi không mất nghĩa provenance. |
| Conclusion, tr. 16 | “The remaining cases ... limit any claim of uniform superiority.” | Giữ nguyên ý; có thể rút thành “These counterexamples preclude a claim of uniform superiority.” |

#### 5.11. Câu đóng góp gợi ý

> This paper makes three scoped contributions. First, it establishes local exponential stability of the ideal compensated kinematic loop for constant positive forward speed and constant yaw rate under inactive command limits. Second, it formulates a payload model that separates centroidal inertia, parallel-axis inertia, and center-of-mass shift. Third, it evaluates archived numerical and hardware profiles using predeclared tracking, startup, recovery, and command-activity metrics, while explicitly separating the numerical benchmark from the deployed hardware configurations.

So với đoạn hiện tại ở tr. 1, bản này làm rõ động từ, phạm vi proof và bằng chứng tương ứng.

## 6. Đánh giá riêng về equations, captions và uncertainty

### 6.1. Equations

**Điểm mạnh**

- Eqs. (3)-(7), tr. 2 phân biệt offset, centroidal inertia và parallel-axis term; tốt hơn cách mô hình gộp trong hai mẫu.
- Eqs. (13)-(17), tr. 3 chỉ rõ saturation và giới hạn của đạo hàm Lyapunov.
- Eqs. (18)-(22), tr. 3 đưa proof có Routh-Hurwitz và local remainder thay vì suy luận từ semidefinite derivative.
- Eqs. (33)-(39), tr. 5 định nghĩa RMSE, activity, coverage, IAE, P5 và finite-window entry; đây là mức minh bạch hiếm thấy trong hai mẫu.

**Cần cải thiện**

- Thêm nomenclature/unit table trước Sec. II hoặc cuối Introduction.
- Nêu rõ radians treated as dimensionless chỉ một lần và bảo đảm `c`, `phi`, `K_s` có unit nhất quán.
- Kiểm tra mọi denominator/safeguard trong numerical SMC và nêu pseudocode/Algorithm 1 cho saturation, wrapping, clipping, EKF timing và masks.
- Phân biệt physical plant parameters đã đo với simulation assumptions bằng typography hoặc cột “source”; v6 đã nói bằng prose ở tr. 4 nhưng bảng nguồn sẽ dễ audit hơn.

### 6.2. Captions và hình/bảng

V6 nhìn chung vượt hai mẫu vì caption cho biết data provenance và protocol. Tuy nhiên:

- Caption không nên gánh cả kết luận; chuyển câu “this does not establish ...” vào body nếu caption dài quá ba dòng.
- Duy trì “Fig. 1.” thay vì colon; sentence case; giải nghĩa mọi acronym/line style không rõ từ legend.
- Các bảng phải ghi `n`, seed/repeats, metric window và units ngay trong title/footnote.
- Với Tables XIV-XVI, thêm “one run per cell” thật nổi bật cho đến khi có repeats.
- Kiểm tra legibility ở 100% PDF, nhất là chữ nhỏ trong Figs. 2, 12-15; tránh chỉ kiểm tra bản phóng to.

### 6.3. Báo cáo bất định

Một khung báo cáo nên dùng xuyên suốt:

1. **Aleatory/measurement variation**: noise, dropout, outlier, wireless timing.
2. **Epistemic/model uncertainty**: mass/inertia assumptions, friction, servo model, unmodeled coupling.
3. **Experimental uncertainty**: calibration, floor/battery/day effects, run-to-run variation.
4. **Inferential uncertainty**: CI cho chênh lệch metric và độ nhạy với exclusion/mask/threshold.

V6 hiện làm tốt (1)-(2), mô tả hạn chế của (3), nhưng chưa định lượng (3)-(4). Không nên dùng một cụm “uncertainties” ở abstract để đại diện cả bốn.

## 7. Checklist trước camera-ready

- [ ] Venue chính thức, template và page limit đã được xác nhận từ author kit.
- [ ] Title bỏ “Research on”; abstract rút gọn và chứa số liệu có denominator.
- [ ] Ba loại uncertainty được gọi tên riêng.
- [ ] Numerical SMC và hardware `SMC_H` không bị trình bày như cùng một implementation.
- [ ] Mọi main table có units, window, `n`, seed/repeats và rounding policy.
- [ ] Có repeated hardware runs hoặc claims được hạ xuống đúng mức one-run descriptive evidence.
- [ ] Primary endpoint và comparison family được định trước; không chọn metric sau khi xem kết quả.
- [ ] Captions tự đủ nghĩa nhưng không chứa đoạn Discussion.
- [ ] Hình đọc được ở kích thước in hai cột; raw points/intervals thay cho đường nối duy nhất khi có repeats.
- [ ] Nomenclature, units, angle wrapping, clipping và masks có thể tái lập.
- [ ] English theo American usage; “Vietnam”, “labeled”, capitalization thuật ngữ nhất quán.
- [ ] Conclusion lặp lại đúng phạm vi của Proposition và đúng số condition/run.

## 8. Phán quyết biên tập

V6 có nền tảng học thuật và tính trung thực phương pháp tốt hơn hai mẫu cung cấp. Rủi ro reviewer lớn nhất không nằm ở thiếu nội dung, mà ở việc bài dài, nhiều protocol và hình/bảng khiến thông điệp chính bị loãng, trong khi bằng chứng phần cứng vẫn chỉ một run cho mỗi condition. Nếu chỉ có thời gian cho ba việc, nên ưu tiên: **rút abstract/title**, **làm rõ numerical SMC so với hardware `SMC_H`**, và **bổ sung repeats + interval uncertainty (hoặc hạ claim tương ứng)**. Sau đó mới tối ưu template và mỹ thuật camera-ready theo quy tắc chính thức của venue đích.
