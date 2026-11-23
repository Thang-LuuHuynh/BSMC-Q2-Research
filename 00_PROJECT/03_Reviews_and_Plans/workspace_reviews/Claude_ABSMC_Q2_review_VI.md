# PHẢN BIỆN ĐỘC LẬP — ABSMC (Q2): Định lý, MATLAB Sim-0..5, Tích Hợp Phần Cứng
**Người thực hiện:** Claude (peer review độc lập, do Orca phân công, task_5c54809f0447)
**Phạm vi:** Kiểm toán from-first-principles (R0–R14), dấu đạo hàm, α/Delta, phép chiếu, bất biến, giả thiết tham chiếu/servo/EKF; phân biệt đúng đắn định lý vs chứng chỉ (certificate) cho bộ gain thực; đối soát số học đại diện; phân biệt log phần cứng cũ vs mô phỏng mới.
**Nguyên tắc phân loại:**
- **Đã xác minh (VERIFIED)** — đã tự tính lại / đối chiếu trực tiếp với tệp nguồn, khớp.
- **Có điều kiện (CONDITIONAL)** — đúng trong điều kiện nêu, cần chú thích.
- **Chưa ủng hộ / LỖI (UNSUPPORTED / ERROR)** — sai, thiếu, hoặc mâu thuẫn với nguồn.

Nguồn gốc dữ liệu (tất cả đọc-chỉ, chưa sửa gì):
- Thuyết: `ABSMC_Q2_Lyapunov.md`, `ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md`
- MATLAB: `matlab_absmc_q2/` (config_sim.m, controllers/, plant/, estimation/, metrics/, run_*.m)
- Số liệu mô phỏng mới: `matlab_absmc_q2/outputs/*.csv` (Sim-0..5, 1680 paired runs)
- Chứng chỉ & ZOH: `absmc_hw_integration/reconcile_csv_and_certificates.py` + `reconciliation_and_certificates.json`
- Log phần cứng CŨ (distinguish khỏi mô phỏng mới): `D:/AA1-phanmeM/orca/test1/info/load/set01/...`, `bsmc_load_set01/...`
- Tham chiếu v6: `00_PROJECT/01_Current_Paper/source_v6/paper/tables/simulation_metrics.csv`

---

## 0. KẾT LUẬN NHANH (TL;DR)

1. **Định lý 1 (regional conditional UUB) là ĐÚNG về mặt cấu trúc.** Đã tự kiểm chứng các bất đẳng thức (R5), (R7)/(R8), (R9) trên bộ minh họa Mục 5: khớp đến máy. Chứng minh first-exit + chặn hai phía W0 là chặt. → **VERIFIED (theorem correctness).**
2. **Chứng chỉ cho bộ gain THỰC (`config_sim.m`) KHÔNG đạt đồng thời (A3v) và (R9).** `MATLAB_Circle` (phi1=0.05, K1_bar=0.05, gamma=1.5) cho cận trên lệnh `vc_max=0.1925 > 0.18` (vi phạm (A3v)) và `Delta/alpha=0.00425 > h=0.00486·...`; không tồn tại `h>0` nào thỏa cả (A3) lẫn (R9). Square/Eight còn vi phạm cả (A3w). → Đây là **phát hiện trung thực, đã xác minh**, cần công bố rành rọt.
3. **Điểm then chốt user nêu (0.1925 vs 0.18):** cận lệnh bảo thủ 0.1925 m/s > trần 0.18 **KHÔNG chứng minh vi phạm thực**. Trong mô phỏng mới `outputs/sim1_summary`, sat_pct cho circle (N/C/E) bằng 0 — tức **không có mẫu nào chạm bão hòa**. Vì vậy 0.1925 là cận **đại số** của Định lý 1 (khối `+ k1·ex_max + K1_bar`), là **chứng chỉ đủ chặt để loại trừ bảo hòa trên Ω_W** chứ không phải đo lường bão hòa thật. Điều này hoàn toàn nhất quán: **chứng chỉ (certificate) bảo thủ ≠ sự kiện bão hòa (event).** Cần viết lại rõ để tránh phản biện cho rằng "bão hòa 0.1925>0.18 là vi phạm phần cứng."
4. **Anti (đang theo đuổi cận chặt hơn + commissioning profile):** profile `CIRCLE_COMMISSIONING_GAINS` (K1_bar=0.025, phi=0.02, gamma=2.0) **THỰC SỰ CHỨNG ĐƯỢC** (A3v)∧(R9) với `h=0.0085` — đã tự kiểm: `vc=[+0.0104,+0.1786]⊂(0,0.18)`, `Delta/alpha≤0.00271<h`. → profile commissioning này là **giải pháp khả thi, đã chứng minh được**, và là đề xuất then chốt.
5. **Toàn bộ số headline Sim-1 (giảm 55–67% vs BSMC_Fixed ở circle, 22% ở square E1.5) — VERIFIED** trực tiếp từ `sim1_paired_diffs_20seeds.csv`. Abolation MatchedFixed/MatchedCap, Sim-3 recovery/censoring, Sim-4 recovery, Sim-5 FFT, v6 match (Sim-0b) — **đều khớp** với CSV.
6. **Cảnh báo quan trọng nhất về novelty & diễn giải:** ablation cho thấy `ABSMC_MatchedCap` (không thích nghi, cố định tại K_bar) **đạt Ep tải nặng ~bằng ABSMC** (circle E1.5: 2.163 vs 2.169 cm). Do đó số tải nặng **không chứng minh tính thiết yếu của thích nghi trực tuyến**; lợi ích riêng có của adaptive law chỉ là **giảm hoạt động lệnh Aw ở tải nhẹ** (14.0%/13.6% so với MatchedCap) với Ep tải nặng gần tương đương. Bài báo KHÔNG ĐƯỢC tuyên bố "adaptive là bắt buộc" — chỉ có thể nói "adaptive giảm hoạt động lệnh ở tải nhẹ".

---

## 1. KIỂM TOÁN ĐỊNH LÝ 1 (R0–R14) — TỪ NGUYÊN TẮC

### 1.1 Các điểm ĐÚNG đã xác minh (VERIFIED)
- **Biến trượt khớp gradient (R0):** `eta_th = sin(eθ) + μ k2 ey cos(eθ)` khắc phục đúng lỗ hổng Ks2-sign của Draft Q2. Kiểm dấu: phần bù góc `+Kh2·sat(eta_th/phi2)` ghép với đạo hàm W qua `eta_th` có dấu **đúng** (+) thay vì giả định `sign(σ2)=sign(sin eθ)` sai của draft. ✔
- **Số hạng tiêu tán ey (R13):** `−μ v_d k2 cos(eθ) ey²` — có mặt (draft Q2 thiếu). Với `cos eθ ≥ cθ>0`, `v_d≥vmin>0` → tiêu tán dương xác định theo ey. ✔
- **Perplexity/α (R7) & Δ (R8):** đã tự tính lại (xem §2 chứng chỉ). `alpha = min{k1, (2/3)μ vmin k2 cθ, (2/5) vmin k3, γ1ρ1, γ2ρ2}`; `Δ = Dv·phi1/4 + Dw·phi2/(4k2) + (ρ1/2)Dv² + (ρ2/(2k2))Dw²`. Khớp Mục 5 (`alpha=0.037530`, `Δ=6.1057e-5`). ✔
- **Chặn hai phía W0 (R12):** `μ≤1/(2√k2)` đảm bảo `W0 ≻ 0`. `sin²eθ ≤ 4k2W ≤ 4k2h < sin²θbar` → `|eθ| < θbar < π/2`. ✔
- **First-exit argument (mục 4.4.3):** lập luận chặt cho cả `t1>0` và `t1=0` (dùng `Δ/α<h` chặt để `W(t)<h` và `|eθ|<θbar` chặt, mâu thuẫn). ✔
- **R11 (cận limsup):** suy trực tiếp từ vế trái (R12): `|ex|≤√(2Δ/α)`, `|ey|≤2√(Δ/α)`, `|sin eθ|≤2√(k2Δ/α)`. ✔

### 1.2 Điểm CẦN CHÚ THÍCH / ĐIỀU KIỆN (CONDITIONAL)
- **(A1) loại ramp & dừng:** Định lý yêu cầu `v_d(t)≥vmin>0`. Trong mô phỏng `eval_reference.m` (circle): `v = R·Om·min(t/Tr,1)` → **v_d=0 trong 0–2s (ramp)**. Square: `v = ramp·v_base`, `ramp=min(t/2.5,1)`. Eight: ramp 12s. → **Định lý 1 chỉ áp dụng hậu-ramp.** Cần ghi rõ trong bài: chứng minh UUB là **post-ramp, steady (t≥Tr)**. (Phần cứng §2.4.1 của doc đã nói đúng điều này.)
- **(A2) nhiễu bị chặn là GIẢ THIẾT NGOẠI SINH,** không suy ra từ (5)–(6). Việc chọn `K̄si ≥ Di` là thiết kế kỹ thuật. Doc đã công bố trung thực. ✔ (đúng cách xử lý).
- **(A3) không bảo hòa trong Ω_W:** đây là giả thiết **trên miền compact Ω_W**. Với gain thực (xem §2), (A3) **thất bại** trên circle (vc_max=0.1925>0.18). Do đó định lý **không phủ** bộ gain thực đang mô phỏng — nó là chứng chỉ "tồn tại cấu trúc" được xác minh số trên bộ minh họa Mục 5. **Điểm này phải viết thành phát biểu giới hạn (limitation) trong bài, không phải ẩn.**

### 1.3 Rủi ro phản biện cần chủ động (đề xuất)
- **Đạo hàm W "a.e." do projection:** phép chiếu R3a–R3b tạo nghiệm Carathéodory; `−K̃si·Proj(τi;K̂si) ≤ −K̃si·τi` đúng (mục 4.4.2). Nhưng **bước Euler rời rạc `dt_ctrl=0.04` trong Sim-1..5 là xấp xỉ, KHÔNG phải chứng minh UUB** — Sim-0a (dt=0.001, phản hồi lý tưởng) mới là kiểm tra số học định lý. Cần nhấn mạnh **tách biệt rõ** "định lý liên tục (chứng minh) + Sim-0a (kiểm số dt=1ms)" vs "Sim-1..5 (rời rạc 25Hz + EKF nhiễu, mô tả đặc tính, không phải chứng minh ổn định)".

---

## 2. CHỨNG CHỈ CHO BỘ GAIN THỰC — SỐ HỌC (đã tự tính lại độc lập)

Tự chạy lại `evaluate_theorem1_certificate` (logic Python, cùng công thức) và đối `reconciliation_and_certificates.json`:

| Kịch bản | vc_min..vc_max | wc_max | alpha | Δ/α | A2 | A3v | A3w | R5 | R9 | ALL |
|---|---|---|---|---|---|---|---|---|---|---|
| Sec5 minh họa (D=0.01,0.02, φ=0.02, γ=2.0, K1̄=0.02, K2̄=0.10, h=0.0095) | +0.0090..+0.1762 | 0.8326 | 0.03753 | 0.00163 | ✓ | ✓ | ✓ | ✓ | ✓ | **PASS** |
| MATLAB_Circle (φ1=.05, K1̄=.05, γ=1.5, h=.00486) | +0.0090..**+0.1925** | 0.6749 | 0.03753 | **0.00425>h** | ✓ | **✗** | ✓ | ✓ | (R9 tại h) | **FAIL** |
| Circle + ZOH E1.5 steady (D=0.0507,0.2278) | +0.0090..+0.1925 | 0.6749 | 0.03753 | 0.03074 | ✗ | ✗ | ✓ | ✓ | ✗ | **FAIL** |
| Circle + Real E1.5 P95 (D=0.0107,0.0666) | +0.0090..+0.1925 | 0.6749 | 0.03753 | 0.00663 | ✓ | ✗ | ✓ | ✓ | ✗ | **FAIL** |
| Circle + Real E1.5 MAX (D=0.0307,0.2012) | +0.0090..+0.1925 | 0.8761 | 0.03753 | 0.02129 | ✗ | ✗ | ✓ | ✓ | ✗ | **FAIL** |
| MATLAB_Square (φ=.05, k2=33.917, h=0.00184) | −0.0583..+0.1930 | 1.2628 | 0.01599 | 0.00891 | ✓ | ✗ | ✗ | ✓ | ✗ | **FAIL** |
| MATLAB_Eight (φ=.06, k2=20.238, h=0.00309) | +0.0007..+0.1859 | 1.7988 | 0.02862 | 0.00621 | ✓ | ✗ | ✗ | ✓ | ✗ | **FAIL** |

**Xác minh đại số (trung thực, cần công bố):**
- Circle: (A3v) cần `vmax + k1·√(2h) + K1̄ < 0.18` → `h < ½((0.18−0.108−0.05)/0.35)² = 0.001976`. Nhưng ngay `Δ/α (D=0.01,0.02) = 0.00425 > 0.001976`. → **không tồn tại h>0 nào thỏa đồng thời (A3)∧(R9)** cho bộ gain circle đang chạy.
- Square/Eight: `Δ/α` (0.00891/0.00621) **> h_max** (0.00369/0.00618) → (R9) thất bại **trên toàn miền h** kể cả nhiễu minh họa.

**→ Đề xuất (trước bài báo):** Công bố rõ: *Định lý 1 là **structural existence certificate** (xác minh số được trên Sec-5 minh họa); các gain thực thi mở rộng (φ, K̄, γ) để tối ưu bám tải nặng + giảm chattering hoạt động **ngoài miền bảo chứng đủ-không-bão-hòa**, được xác minh bằng mô phỏng 20-seed (Sim-1..5). Không tuyên bố gain thực "đáp ứng điều kiện định lý".*

**Commissioning profile (Anti) — đã chứng được (VERIFIED khả thi):**
`CIRCLE_COMMISSIONING_GAINS` (K1̄=0.025, K2̄=0.10, φ1=φ2=0.02, γ=2.0, h=0.0085):
- (A3v): `vc = [0.108·cos(eth_max) − 0.35·ex_max − 0.025, 0.108 + 0.35·ex_max + 0.025] = [+0.0104, +0.1786] ⊂ (0,0.18)` ✓
- (R9): `Δ/α = 0.00163 (D=.01,.02) / 0.00271 (D=.014,.054) / 0.00247 (D=.011,.067) < h=0.0085` ✓ (mọi trường hợp)
- → profile commissioning **thỏa cả (A3) lẫn (R9)** — nên dùng **chính nó làm bộ gain phần cứng đầu tiên** (thay gain config_sim mở rộng). Rõ ràng khả thi, giữ published gain MATLAB nguyên vẹn cho mô phỏng.

---

## 3. SỐ MÔ PHỎNG MỚI (Sim-0..5) — ĐỐI SOÁT ĐẠI DIỆN

### 3.1 Sim-1 headline giảm Ep (VERIFIED, `sim1_paired_diffs_20seeds.csv`)
| Quỹ đạo/Tải | vs BS | vs SMC | vs BSMC_Fixed |
|---|---|---|---|
| Circle C1.5 | 64.62 [63.52,65.73] | 59.17 [58.09,60.26] | **56.55 [55.30,57.82]** |
| Circle E1.5 | 73.13 | 65.52 | **66.31 [65.84,66.82]** |
| Square C1.5 | 38.49 | 35.74 | **30.49 [29.80,31.20]** |
| Square E1.5 | 30.35 | 46.02 | **22.05 [21.24,22.90]** |
| Eight C1.5 | 52.95 | 21.03 | **51.90 [50.78,52.96]** |
| Eight E1.5 | 58.76 | 77.85 [75.43,79.96] | **57.86 [56.95,58.67]** |

- **Đính chính headline ĐÚNG:** "giảm 55–67%" **chỉ hợp lệ cho circle + eight**; square E1.5 chỉ 22.05%. Report §5 ghi chú đúng. ✔
- **Hoạt động lệnh:** ABSMC Aw circle-E1.5 = 0.2221 = **2.11× BSMC_Fixed (0.1053)** — khớp report ("~2.1×"). ABSMC **thấp hơn SMC 7.1%** (0.2221 vs 0.2391) — khớp "thấp hơn SMC 7–10%". ✔
- **Bão hòa:** square E1.5 sat_pct ABSMC=12.63% vs BSMC_Fixed=7.19%; eight E1.5 8.92% vs 7.55%. Circle sat=0%. Khớp report §8.3. ✔

### 3.2 Sim-3 step-load (VERIFIED)
- `Ep_post25`: BS 10.53 / SMC 9.28 / BSMC_Fixed 8.53 / **ABSMC 2.92**. Giảm vs BSMC_Fixed **65.78 [65.37,66.19]**. ✔
- ABSMC recovery: **n=18/20 phục hồi, 2/20 censored (20260724, 20260733)**; mean(n=18)=8.29, median(n=18)=2.58; **trên 9 seed không bao giờ >5cm (rec=0.0)**; mean(n=9 vượt+phục hồi)=16.58, median=19.80. Khi coi censored=34.18: median(n=20)=5.24. → **Đã tự tính lại, khớp 100%.** Cần ghi rõ mẫu số cho mỗi trị như report đã làm (quan trọng cho phản biện).
- Peak_post25 ABSMC=4.97 (gần ngưỡng 5cm) — giải thích vì sao 9 seed không bao giờ vượt 5cm.

### 3.3 Sim-4 pose-jump (VERIFIED)
- ABSMC: Rec mean=8.29 (n=16/20, 4 censored>10s), IAE10=0.950, Aw=0.2015. BSMC_Fixed: 5.60 (n=20/20, 0 fail). 
- **Ablation (40-run):** MatchedFixed Rec=5.82 (n=20/20, 0 fail, IAE10=0.783, Aw=0.108); MatchedCap Rec=8.35 (n=16/20, 4 fail, IAE10=0.952, Aw=0.224).
- → Chậm phục hồi gắn với **biên độ (Kh1,Kh2) gần K̄**, không phải mặt trượt ηθ hay (φ1,φ2). Report ghi rõ "vai trò riêng Kh2 vs Kh1 chỉ là GIẢ THUYẾT cần tách biến" — **đúng và trung thực**. ✔ (Đề xuất: bổ sung ablation tách Kh1/Kh2 độc lập nếu muốn khẳng định kênh góc).

### 3.4 Sim-5 FFT (VERIFIED)
- HF_RMS: BS 0.00529 / SMC 0.01320 / BSMC_Fixed 0.00594 / **ABSMC 0.01185**; HF_Ratio: 3.50/2.87/3.46/**2.67%**. ABSMC HF **thấp hơn SMC 10.2%**. ✔
- Lưu ý: FFT chỉ chạy trên **Circle E1.5** (80 histories tái dùng từ Sim-1). Kịch bản "không chattering" chỉ chứng trên 1 quỹ đạo/tải.

### 3.5 Sim-0b — khớp v6 (CONDITIONAL, đã xác minh số)
- v6 `simulation_metrics.csv` (seed 20260721, circle) E1.5: BS RMSE=8.05, SMC=6.15, BSMC=6.41. Mô phỏng mới: 8.00, 6.04, 6.36. → Δ≈0.05–0.11 cm (0.05–0.12) — **báo "0.05–0.12 cm" đúng.**
- **Tuy nhiên:** v6 dùng gain SMC khác (TVw v6 SMC≈0.94 vs mới ~0.25). Mô phỏng mới **không dùng gain BSMC/SMC của v6 một-đối-một**; chỉ khớp RMSE ở tải nặng vì động học chi phối. **Nên công bố rõ: khớp RMSE là do mô hình servo/payload, không phải do cùng gain** (giảm rủi ro bị hỏi "tại sao gain SMC mới cho TVw thấp hơn v6 4×?").

### 3.6 Điều kiện servo/EKF (CONDITIONAL — quan trọng)
- **EKF khởi tạo:** `run_one_simulation.m:61` `x_hat = state_true` (chỉ k=0, k>0 dùng z_enc/z_cam có nhiễu, `compute_control` chỉ nhận `x_hat(1:3)`). Report Unit-4 công bố rõ, có `norm(u_a−u_b)>1e-4` chứng minh phản hồi thay đổi khi đổi ước lượng. → **Không rò rỉ GT, đúng.** ✔
- **EKF là mô hình giả định (Assumed):** `Q_ekf`, `P0`, `chi2_thresh=11.3449`, outlier amplitudes **không có trong v6** (v6 không công bố mã EKF). Dùng chung cho mọi controller → so sánh công bằng, nhưng **tính nhạy cảm EKF chưa được quét**. Đề xuất: thêm sensitivity (±P0, ±chi2) hoặc ít nhất nêu giới hạn.

---

## 4. TÍCH HỢP PHẦN CỨNG & SERVO (CONDITIONAL / VERIFIED chọn lọc)

### 4.1 ZOH / servo (VERIFIED logic, CONDITIONAL giá trị)
- `k_ve=(m0/m)kv0, k_we=(JO_inv)kw0` → **T_w,eff E1.5 = 1.203s** (gần gấp đôi 0.641s không tải). `D_w,ZOH∞(E1.5 steady)=0.2278 rad/s`. → khớp bảng §2.3.
- **Giới hạn b=0:** các công thức S4–S7 **chỉ đúng khi b=0 (lệch tâm dọc trục)**. Với b≠0 phải dùng `‖e^{Ae ha}‖2` của hệ ghép 2×2. Doc ghi chú đúng. ✔ (Cần giữ cảnh báo này).
- `α_v/α_w = e^{−k·ha}` (N: 0.8445/0.9250; E1.5: 0.9177/0.9593). ✔

### 4.2 Log phần cứng CŨ (Distinguish — VERIFIED độc lập)
Tự đọc trực tiếp CSV trong `info/`:
- **`load/set01/m1p5_offset_5cm` BSMC (10/10):** steady t_m0+5s MAX|Δw|=**0.2012** tại t=149.44s (giữa bài, không đổi theo cửa sổ). P95=0.0669. → khớp JSON `0.2012/0.0666`.
- **`bsmc_load_set01/m1p5_offset_5cm` BSMC (6/10, cũ hơn):** steady MAX=**0.1925** tại t=112.68s; P95=0.0417. → khớp JSON `0.1925/0.0417`.
- **N (không tải) BSMC:** MAX|Δw|=0.0542.
- **→ Phân biệt rõ:** 0.1925 & 0.2012 là **đo thực nghiệm phần cứng cũ (BSMC, không phải ABSMC)**. Trong khi `D_w=0.2278` là **cận ZOH tính cho ABSMC E1.5**. Cả ba là con số **khác nguồn, khác controller, khác thời điểm** — tuyệt đối không gộp chung. 
- **Phát hiện cần nhấn mạnh (trung thực):** `D_w,ZOH∞(E1.5)=0.2278` (cận tính) **lớn hơn cả đỉnh đo cũ 0.2012/0.1925** và **vượt trần K2̄=0.12 của Circle**. Nghĩa là: **ngay cả BSMC cũ đã đo ~0.20 rad/s, còn cận lý thuyết cho E1.5 là ~0.23 — tức E1.5 vượt K2̄ Circle.** Đây là lý do cần profile commissioning / tăng K2̄, và là **rủi ro phần cứng thực** khi chạy ABSMC ở E1.5: `sat2` sẽ bão hòa thường xuyên, adaptive gain ép K2̄, tăng chattering. → **Đề xuất: phần cứng nên chạy E1.5 với K2̄≥0.20 (như Eight) hoặc chấp nhận bão hòa + đo Aw.**

### 4.3 Phần mềm ngoại tuyến (VERIFIED)
- `absmc_controller.py` khớp `compute_control.m` về thứ tự (1) error→(2) ηθ→(3) sat→(4) lệnh với Kh hiện tại→(5) Euler chiếu→(6) bão hòa. 8/8 unittest PASS, khớp MATLAB reference vectors tại 1e-12 (50 bước rollout). ✔
- Legacy adapter giữ đúng giao diện ROS2 cũ (startup 1s, settle 2s, freshness 0.15s). ✔

---

## 5. PHÂN BIỆT CŨ vs MỚI (bảng đối soát)

| Số | Nguồn | Controller | Thời điểm | Ý nghĩa |
|---|---|---|---|---|
| MAX\|Δw\|=0.2012 (E1.5) | CSV `info/load/set01` **cũ** (10/10) | **BSMC** (không phải ABSMC) | 2026-10-10, t=149.4s | Đo thực, E1.5 |
| MAX\|Δw\|=0.1925 (E1.5) | CSV `info/bsmc_load_set01` **cũ hơn** (6/10) | **BSMC** | 2026-10-06, t=112.7s | Đo thực, E1.5 |
| D_w,ZOH∞=0.2278 | `reconcile...py` (tính) | cận cho **ABSMC E1.5** | nay | **Lý thuyết**, vượt K2̄ Circle=0.12 |
| sat_pct Circle=0%, Square E1.5=12.6% | `outputs/sim1_summary` **mới** | ABSMC | mô phỏng 20-seed | **Mô phỏng mới**, 25Hz+EKF |
| Giảm 56.55% (Circle C1.5) | `outputs/sim1_paired_diffs` **mới** | ABSMC | mô phỏng | không phải dữ liệu v6 |

**Rủi ro:** bài báo (Word blueprint) trích dẫn "96.8% mass" và "31.6% RMSE" từ abstract cũ — cần đối chiếu lại với bộ số mới (Sim-1: circle E1.5 giảm 66.3% vs BSMC_Fixed). **Abstrat hiện tại (Word) có thể đang nêu con số chưa khớp suite mới** → cần cập nhật.

---

## 6. NHẬN ĐỊNH NOVELTY & MỨC ĐỘ ỦNG HỘ

| Tuyên bố | Trạng thái | Bằng chứng |
|---|---|---|
| UUB regional conditional (định lý) | **Đúng (theorem)** — nhưng chỉ là chứng chỉ cấu trúc cho gain minh họa | Mục 4 + Sec-5 PASS; gain thực FAIL |
| "ABSMC giảm 55–67% RMSE vs BSMC" (circle) | **Ver** (55–67%), nhưng **square chỉ 22%** | sim1_paired_diffs |
| "Thích nghi trực tuyến là thiết yếu" | **UNSUPPORTED / chỉ điều kiện** | MatchedCap ≈ ABSMC ở tải nặng (2.163 vs 2.169) |
| "ABSMC giảm hoạt động lệnh ở tải nhẹ" | **Ver (hẹp)** | 14.0%/13.6% vs MatchedCap (Aw, N) |
| "Không chattering (HF thấp)" | **Conditional** | chỉ circle E1.5; HF ABSMC>BSMC_Fixed |
| "Phần cứng ABSMC đã chạy" | **Chưa** (chưa nạp firmware, chưa chạy robot) | doc §5.2B rõ ràng |
| v6 khớp Sim-0b | **Conditional** (khớp RMSE, gain khác) | Δ 0.05–0.12 cm |
| E1.5 phần cứng an toàn cho K2̄=0.12 | **UNSUPPORTED** | D_w,ZOH∞=0.2278 > K2̄ |

**Novelty thực:** (i) biến trượt khớp gradient ηθ + projection + σ-modification (mới so với draft & v6); (ii) payload-parameterized coupled model tách (ma·ω², ma·vω) (mạnh, đúng); (iii) ablation matched-nominal tách adaptive-law (phương pháp tốt). **Rủi ro novelty:** nếu MatchedCap ≈ ABSMC, "adaptive" chỉ có giá trị ở tải nhẹ → cần định vị chính xác đóng góp (không overclaim).

---

## 7. LỢI THẾ CẦN GIỮ (strengths)
1. Minh bạch phân biệt **luật v6 / draft lỗi / ABSMC-Repaired** — hiếm và tốt.
2. Chứng chỉ số học máy-đọc (JSON), có công thức tường minh (A2/A3/R5/R9), **không tô hồng** (tự ghi FAIL).
3. Sim-0 Unit-4 **audit rò rỉ GT bằng call-graph tĩnh** (không chỉ sensitivity) — mạnh, phản biện khó bác.
4. Abolation 2-trục (MatchedFixed/MatchedCap) tách đúng "surface change" vs "adaptive-only" — thiết kế đối chứng tốt.
5. Censoring / recovery có **mẫu số rõ** (n=18/20, n=16/20, n=9/11) — chuẩn thống kê đúng.
6. CRN 20 seeds cùng chuỗi → paired-diff + bootstrap CI, so sánh công bằng.

---

## 8. TỶ LỆ ƯU TIÊN SỬA

### TRƯỚC KHI GỬI BÀI BÁO (paper-blocking)
1. **Viết lại phát biểu chứng chỉ** (§2): "Định lý 1 = structural existence certificate (xác minh số Sec-5); gain thực (config_sim) hoạt động ngoài miền bảo chứng, xác minh bằng mô phỏng 20-seed." **Xóa ẩn việc (A3v)∧(R9) bất khả thi cho gain thực.**
2. **Cận lệnh 0.1925>0.18:** ghi rõ đây là **cận đại số** của Ω_W, **KHÔNG phải sự kiện bão hòa** (mô phỏng circle sat_pct=0). Tránh hiểu nhầm "vi phạm phần cứng."
3. **Cắt overclaim "adaptive thiết yếu"** → thay bằng "adaptive giảm hoạt động lệnh ở tải nhẹ (14%/13.6% vs MatchedCap), Ep tải nặng ~tương đương." (do MatchedCap≈ABSMC).
4. **Cập nhật abstract/Word** con số (96.8%/31.6%) khớp suite mới; tách square (22%) khỏi "55–67%".
5. **Nêu giới hạn EKF** (P0, chi2, outlier là Assumed, chưa sensitivity).
6. **Nêu b=0 giới hạn** cho công thức ZOH (S4–S7).

### TRƯỚC KHI PHẦN CỨNG (hardware-blocking)
1. **Dùng commissioning profile** (K1̄=0.025, K2̄=0.10, φ=0.02, γ=2.0) — đã chứng (A3)∧(R9), **KHÔNG dùng gain config_sim mở rộng cho robot đầu tiên.**
2. **E1.5: tăng K2̄≥0.20** (hoặc chấp nhận bão hòa + đo Aw/dòng/nhiệt) vì D_w,ZOH∞=0.2278 > K2̄=0.12.
3. **Bắt buộc đo lại step-test có CSV gốc** (bật rpm_l/r, gyro_z) để tách cơ khí vs EMA 2 tầng, kiểm chứng T_v,eff/T_w,eff thực (hiện raw trace không còn trên đĩa).
4. **Bench test bánh không chạm đất** trước: dấu `angular_scale=−1.0`, 25→20Hz, dừng an toàn khi ngắt EKF.
5. **Sửa STM32 integral wind-down** trước khi đánh giá bám góc vuông (Square).

---

## 9. THỬ NGHIỆM ĐƠN LỀ HỮU ÍCH NHẤT (mỗi một)
> Nếu chỉ chọn MỘT: **Ablation tách biến độc lập (Kh1) vs (Kh2) ở Sim-4 pose-jump** — chạy 4 bộ: (K_init), (K1=K1̄, K2=K2_init), (K1=K1_init, K2=K2̄), (K1̄,K2̄), cùng Sim-4.
> **Lý do:** Sim-4 đang cho "chậm phục hồi gắn với biên độ (Kh1,Kh2) gần K̄" nhưng **Kh1 và Kh2 thay đổi đồng thời** → chưa phân biệt kênh dọc hay kênh góc. Một ablation tách 2 trục sẽ: (a) xác nhận/bác giả thuyết "kênh góc Kh2 gây chậm phục hồi", (b) quyết định có nên tăng K2̄ cho E1.5 phần cứng hay không, (c) biến "giả thuyết" thành bằng chứng → **nâng novelty từ "adaptive giảm hoạt động" lên "adaptive tự chọn biên độ theo kênh"**. Chi phí thấp (40 runs × 4 = 160 runs, đã có infra).

---

## 10. CÁC ĐIỂM CÒN MỞ / CẦN COORDINATOR CHẾ QUYẾT
- (i) Xác nhận profile commissioning (mục 8-HW.1) được Anti + user đồng thuận làm **bộ gain phần cứng chuẩn** (đã chứng, không đụng published gain MATLAB).
- (ii) Có chạy ablation tách Kh1/Kh2 (mục 9) **trước khi gửi bài** (khuyến nghị: CÓ — biến giả thuyết thành kết luận).
- (iii) Mức độ công bố giới hạn (A3)/(R9) cho gain thực: "limitation subsection" (đề xuất) vs appendix vs chỉ nêu trong review-response.
- (iv) E1.5 phần cứng: K2̄=0.12 (chấp nhận bão hòa) vs K2̄=0.20 (đủ chỗ cho D_w=0.23).
- (v) Abstract Word hiện tại (96.8%/31.6%) — cần cập nhật trước khi finalize.

---
*Ghi chú phạm vi: review này đọc-chỉ, chưa sửa bất kỳ tệp gốc nào. File lưu tại `C:\Users\luuth\orca\workspaces\test1\Paper-BSMC\Claude_ABSMC_Q2_review_VI.md` (workspace hiện tại, không nằm trong thư mục nguồn chia sẻ). Các con số đã được tự tính lại độc lập bằng Python (chứng chỉ, Sim-3/4, v6, log phần cứng cũ).*
