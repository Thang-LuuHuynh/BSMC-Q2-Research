# Audit quyết định cuối cho `anti_integrated_18.md`

## Phán quyết

**PASS có điều kiện.** Báo cáo tích hợp đã xử lý đúng các điểm lớn: giữ C1.0/E1.0, không gọi C1.0 là outlier, không kết luận `SMC_H` là straw man, tách `n=1` khỏi kế hoạch lặp mới, không biến inter-arrival thành one-way latency, và giữ venue rules ở trạng thái pending. Trước khi dùng làm kế hoạch sửa bài, cần sửa 7 điểm vật chất dưới đây.

## Các điểm đạt

1. **Adverse cases:** số liệu khớp PDF và CSV.
   - Bảng XIV, v6 tr. 13: C1.0 BSMC 3.54 cm so với Backstepping 2.57 cm; E1.0 2.87 so với 2.67 cm.
   - Bảng XVI, v6 tr. 16 và `startup_metrics.csv`: C1.0-BSMC peak 21.20 cm, `P5=29.6%`, `T5,10=8.32 s`; E1.0-BSMC `P5=100%` nhưng coverage 9.8797 s nên `T5,10=ND`.
   - Cách gọi “adverse retained case/counterexample” là đúng; không loại run.
2. **`SMC_H`:** Bảng XI, v6 tr. 11 đúng là `k1=k2=k3=0`, `Ks1=0.024`, `Ks2=0.050`. Nhãn “recorded hardware SMC-labeled profile” và việc không dùng nó cho algorithm-level fairness claim là đúng.
3. **Recovery:** Bảng XV, v6 tr. 14 đúng là nominal-yaw recovery 6.88 s (Backstepping) và 7.24 s (BSMC); yaw-90 SMC safety-censored. Anti giữ đúng phạm vi pilot, không biến thành controlled ranking.
4. **Numerical values:** dải giảm RMSE 16.5-20.4% ở sáu loaded simulations và `A_omega=1.191 rad/s^2` cho figure-eight BSMC khớp Bảng V-VI/CSV.
5. **Step/load terminology:** anti phân biệt đúng command step, fixed preinstalled load startup và in-motion payload step. V6 không có in-motion load change.
6. **ESP-NOW framing:** “inter-arrival variation không phải one-way latency” và “không dùng để giải thích controller differences” là đúng.

## Danh sách phải sửa

### FIX 1 - Xác định source chuẩn trước khi sửa (P0)

Local TeX không phải source chính xác của PDF v6:

- `paper/main.tex` sửa lần cuối 7-11-2026; build tương ứng là 15 trang.
- `BSMC_v6_content_revised.pdf` tạo 14-11-2026; 17 trang.
- Local `references.tex` chỉ có 12 mục, trong khi v6 có 15 và chứa Li-Zhai, Rodriguez-Arellano, Khalil.
- Local `main.tex` đã có abstract khác v6; `experimental_protocol.tex` đã trỏ tới `hardware_real_updated.png`, trong khi v6 vẫn hiển thị ảnh cũ có callout 1-5.

**Sửa anti:** thêm bước đầu tiên “locate/reconstruct the exact v6 LaTeX source or make a controlled diff against the 7-Nov separated source”. Không đồng bộ ngược từ source cũ sang v6 một cách mù quáng.

### FIX 2 - Không “thống nhất” 0.125 thành 0.108 giữa v2 và v6 (P0)

V2 tr. 4 dùng circle `Omega=0.125 rad/s`, `v_d=0.125 m/s`. V6 tr. 4 dùng một protocol khác: `Omega=0.108 rad/s`, một vòng khoảng 59.18 s với ramp 2 s. Không có bằng chứng 0.125 là typo.

**Sửa anti:** viết “v2 and v6 use different reported reference protocols; use 0.108 only for the v6 simulation and do not retroactively correct v2 without provenance.” Con số 58.18 s ở tốc độ hằng và 59.18 s với ramp là đúng cho v6.

### FIX 3 - Chỉ Hình 15 có lỗi panel nhìn thấy bắt buộc; không nâng CropBox thành lỗi P0 cho 5 hình

Kiểm tra trực quan v6:

- Hình 15 tr. 13 thực sự chỉ có hai panel hardware nhưng nhãn `(c),(d)` và không có legend tại hình. Đây là lỗi cần sửa thành `(a),(b)` và thêm legend/encoding tự đủ nghĩa.
- Hình 5, 7, 8 và 18 hiển thị đúng các panel dự kiến. Các file split dùng nonzero MediaBox/CropBox, nhưng cropping PDF hợp lệ và không tự nó là lỗi khoa học hay lỗi hiển thị.

**Sửa anti:** Hình 15 = P0. Việc xuất lại Hình 5/7/8/18 thành file độc lập = cleanup/maintainability P1-P2, chỉ nâng lên P0 nếu build đích cho thấy clipping, font hoặc bounding-box defect.

### FIX 4 - `hardware_real_updated.png` không loại bỏ chữ Prato/Castrol và không chứng minh trục/IMU (P1)

Ảnh updated bỏ callout/mũi tên cũ và cho góc nhìn sạch hơn, nhưng vẫn nhìn thấy rõ chữ **Prato** và **Castrol GTX** trên tấm đỡ. Ảnh cũng không tự xác nhận vị trí IMU hay body-coordinate axes.

**Sửa anti:** nói đúng tác dụng: “replace the annotated old image with the cleaner unannotated image already referenced by `experimental_protocol.tex`.” Nếu mục tiêu là loại logo/chữ hoặc thêm trục/IMU, cần một ảnh/crop/annotation mới có căn cứ phần cứng; không tuyên bố file hiện tại đã làm được.

### FIX 5 - ESP-NOW loss chỉ là legacy reported estimate, chưa được raw-log verification (P0 nếu đưa lại)

V2 Bảng VII, tr. 11 có median khoảng 50 ms, jitter 22.7-36.6 ms và loss 2.36-5.88%. Tuy nhiên audit local files không tìm thấy raw packet log, sequence denominator, loss formula hoặc matched network-condition data. `manual_recovery.tex` chỉ lặp lại các con số; nó không phải nguồn dữ liệu.

**Sửa anti:** nguồn phải ghi “v2 Table VII / legacy manuscript”, không phải `manual_recovery.tex`. Chỉ đưa vào Supplement như **previously reported estimates not independently reverified**, hoặc bỏ. Muốn gọi là measured loss trong bản mới phải có raw log, sequence accounting, observation window và công thức loss.

### FIX 6 - Step calibration cũng chỉ có legacy paper provenance (P0 nếu dùng để identify model)

V2 tr. 5 báo command steps `0 -> 0.15 m/s`, `0 -> 0.3 rad/s`, `Tv=0.296 s`, `Tw=0.642 s`; trạng thái tải không được nêu. Không tìm thấy raw step logs trong source tree. V6/local `model.tex` cố ý ghi `kv0=3.38`, `komega0=1.56` là **prescribed**, “no archived step-response record is used to claim actuator identification.”

**Sửa anti:** có thể dẫn các giá trị như legacy reported calibration nếu nêu rõ unknown load/provenance, nhưng không dùng để đổi status của v6 từ prescribed sang identified. Chỉ nâng thành identification evidence khi có log và fit procedure.

### FIX 7 - Sửa repeat/CI và gain-matched protocol (P1)

Kế hoạch `3-5` independent runs là hướng đúng, nhưng bootstrap 95% CI/paired difference không nên được hứa trước với `n=3-5`: interval sẽ rất bất ổn, và “paired” chỉ hợp lệ khi có block/pairing được định nghĩa trước.

**Sửa anti:**

- randomize controller order within prespecified blocks (day/battery/floor/load); define the experimental unit as one independently restarted run;
- report all raw run values and median/IQR; treat CI with very small `n` as exploratory, not confirmatory;
- three consecutive laps remain within-run dispersion only;
- define sample size and analysis before collecting data; do not prescribe Wilcoxon/bootstrap solely because `n` is small;
- for the gain-matched ablation, version-pin code/config and keep estimator, deadbands, `Kyaw`, radius correction, command limits, initialization and tuning budget identical; change only the BSMC compensation terms;
- Table XI alone does not prove the current Backstepping-vs-BSMC records form this ablation, because auxiliary settings/source were not fully preserved.

## Main paper vs Supplement - quyết định sửa gọn

- **Main:** Hình 15 sau khi sửa; Bảng XIV; adverse C1.0/E1.0; Comparison Contract; local-proof scope; một summary startup/recovery nếu abstract/conclusion vẫn claim recovery/startup.
- **Main hoặc Supplement tùy venue:** Hình 5 và Hình 18. Nếu payload/startup là contribution chính thì giữ main; nếu không, main giữ summary metric và chuyển full histories.
- **Supplement hợp lý:** Bảng VII additional numerical scenarios và full startup traces Hình 7-8 khi page budget chặt.
- **Không chuyển cả Bảng VIII và XV ra Supplement nếu main text vẫn claim recovery.** Ít nhất key recovery values/protocol limitations phải ở main; có thể chuyển bảng đầy đủ sang supplement.
- **ESP-NOW Table VII của v2 và legacy step calibration:** Supplement hoặc omit cho tới khi có provenance; không dùng làm causal evidence.
- Mọi phân bổ cuối vẫn phụ thuộc venue/author kit; anti đã đúng khi giữ page rules ở trạng thái pending.

## Các kiểm chứng còn thiếu

1. Exact v6 source/version và diff với `revision_20261107_separated`.
2. Raw ESP-NOW logs, sequence numbers, loss denominator/formula và acquisition window.
3. Raw velocity-step logs, load state, sampling rate và fit/calibration method.
4. Version-pinned deployed controller code/config cho Backstepping, BSMC và `SMC_H`.
5. Diagnostic logs C1.0/E1.0: camera freshness/detection, EKF innovation, command saturation, wheel speed, battery và network timestamps.
6. A prespecified independent-repeat/blocking/randomization plan; lap segments không thay thế mục này.
7. Per-sample checks nếu muốn claim trajectory nằm trong boundary layers hoặc limits inactive.
8. A rebuilt PDF from the chosen authoritative source, followed by visual verification of all changed panels/captions and reconciliation of every generated table to CSV/legacy source.

## Kết luận audit

Sau các sửa trên, `anti_integrated_18.md` là một decision plan an toàn. Hai correction quan trọng nhất là: **không hòa 0.125 của v2 vào protocol 0.108 của v6**, và **không dùng local TeX ngày 7-11 như thể nó là exact source của v6 ngày 14-11**. Các số C1.0/E1.0, Table XV và numerical percentages đã kiểm tra đều khớp; phần còn lại chủ yếu là provenance và experimental-design discipline.
