# Báo Cáo Thực Thi & Kiểm Toán Bộ Mô Phỏng MATLAB R2023a — ABSMC-Repaired (Q2, Bản Đã Rà Soát)

**Ngày cập nhật:** 2026-11-23  
**Môi trường:** MATLAB R2023a (`9.14`, `D:\AA-phanmem\MAtLABBbbbbBB\bin\matlab.exe`, Windows; lõi mô phỏng/chỉ số/FFT viết bằng Base MATLAB thuần, chỉ dùng `Parallel Computing Toolbox 7.8` cho `parfor` độc lập theo hạt giống)  
**Thư mục mã nguồn & dữ liệu:** `D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2/`  
**Phạm vi tuyên bố:** Nghiên cứu **chỉ dựa trên mô phỏng (simulation-only)** — không có tuyên bố thực nghiệm phần cứng; không tinh chỉnh hệ số bộ điều khiển để khớp số công bố `v6`.

---

## 1. Lệnh Chạy Lại Tái Lập (Exact Rerun Commands)

- **Chạy thử nghiệm nhanh (Pilot, 2 seeds):**
  ```powershell
  matlab -batch "cd('D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2'); run_all_experiments('pilot')"
  ```
- **Chạy toàn bộ bộ thí nghiệm chính (Full, 20 paired seeds `20260721:20260740`):**
  ```powershell
  matlab -batch "cd('D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2'); run_all_experiments('full')"
  ```
- **Chạy gói kiểm toán bổ sung (GT static audit, CI giảm tương đối, `Sim-1` startup traces, `Sim-3` per-seed recovery/censoring, ablation khớp tham số danh định, và xuất đủ 5 hình PDF/PNG):**
  ```powershell
  matlab -batch "cd('D:/AA1-phanmeM/orca/test1/00_PROJECT/02_Q2_Development/matlab_absmc_q2'); run_revision_addenda()"
  ```

---

## 2. Ánh Xạ Nguồn → Mã Nguồn & Kiểm Toán Tham Số (`config_sim.m`)

### 2.1. Bảng ánh xạ mã nguồn

| Thành phần | Tài liệu nguồn | Tệp MATLAB |
|---|---|---|
| Tham số hệ thống, servo, nhiễu, hệ số 4 bộ điều khiển | `v6` `model.tex`, `simulation_protocol.tex`, Bảng I, III, IV; `ABSMC_Q2_Lyapunov.md` | `config_sim.m` |
| 7 cấu hình tải trọng (`N, C0.5, C1.0, C1.5, E0.5, E1.0, E1.5`) | `source_v6/paper/analysis/scenario_parameters.csv` | `plant/payload_params.m` |
| 3 quỹ đạo tham chiếu (`circle`, `square`, `eight`) | `v6` `simulation_protocol.tex` | `trajectories/eval_reference.m` |
| Động lực học 2-DOF ghép nối + ma sát lăn + servo bậc 1 | `v6` `model.tex` Eqs. (11)–(13) | `plant/step_plant_rk4.m` (`dt = 0.005 s`, RK4) |
| Chuỗi nhiễu ngẫu nhiên chung (CRN, 20 seeds) | `v6` `simulation_protocol.tex` | `estimation/generate_noise_stream.m` |
| Bộ lọc EKF 5 trạng thái `[x, y, theta, v, omega]` | `v6` `model.tex` + giả định EKF rõ ràng | `estimation/ekf_5state_step.m` |
| 4 bộ điều khiển chính + 2 bộ ablation (`ABSMC_MatchedFixed`, `ABSMC_MatchedCap`) | `v6` Eqs. (10),(13)–(15),(25)–(26); `ABSMC_Q2_Lyapunov.md` (`R0`–`R3b`) | `controllers/compute_control.m` |
| Bộ chạy đơn lẻ, chỉ số ổn định/khởi động, FFT một phía | `v6` Sec. V + Kế hoạch Q2 | `run_one_simulation.m`, `metrics/compute_metrics.m`, `metrics/compute_fft_activity.m` |
| Kiểm tra nhất quán số & kiểm toán GT (`Sim-0`) | `ABSMC_Q2_Lyapunov.md`, `v6` `simulation_metrics.csv` | `run_sim0_validation.m` |
| Bộ chạy tổng, gói kiểm toán bổ sung & xuất 5 hình độc lập | `MATLAB_Q2_plan.md` | `run_all_experiments.m`, `run_revision_addenda.m`, `plot_all_figures.m` |

### 2.2. Tham số thực tế trong `config_sim.m` (`Sourced` vs `Assumed` vs `Proposed`)

1. **`Sourced` (trích trực tiếp từ `v6`):**
   - Khung gầm & tải: `m0 = 1.55 kg`, `L0 = 0.22 m`, `W0 = 0.17 m`, `Lp = 0.16 m`, `Wp = 0.12 m`, `J0 = 0.009984583 kg·m²`, `g = 9.81 m/s²`, `mu_roll = 0.01`, `kv0 = 3.38 s⁻¹`, `kw0 = 1.56 s⁻¹`, `gv = 0.98`, `gw = 0.96`.
   - Thời gian & bão hòa: `dt_plant = 0.005 s` (`200 Hz`), `dt_ctrl = 0.040 s` (`25 Hz`), `dt_sens = 0.050 s` (`20 Hz`), `dt_act = 0.050 s` (`20 Hz` ZOH); sai số đầu `e0 = [0.03 m, -0.02 m, 3°]`; giới hạn `v_cmd in [0, 0.18] m/s`, `w_cmd in [-0.85, 0.85] rad/s`.
   - Nhiễu cảm biến & nhiễu gia tốc: camera `sig_cam_xy = 0.06 m`, `sig_cam_th = 3.0°`, `p_dropout = 0.005`, `p_outlier = 0.002`; encoder `sig_enc_v = 0.010 m/s`, `sig_enc_w = 0.030 rad/s`; nhiễu gia tốc `dv_bias = 0.004 m/s²`, `dw_bias = 0.012 rad/s²`, sin `0.010 m/s² @ 0.20 Hz` và `0.025 rad/s² @ 0.17 Hz`.
   - Hệ số backstepping danh định (`v6` Table III–IV, **dùng chung giống hệt nhau** cho `BS`, `BSMC_Fixed`, và `ABSMC`):
     - `Circle`: `k1 = 0.3500, k2 = 12.8544, k3 = 4.6899` (`BSMC_Fixed`: `c = 2.0000, Ks1 = 0.01164, Ks2 = 0.01841, phi1 = 0.12893, phi2 = 0.21354`).
     - `Square`: `k1 = 0.708, k2 = 33.917, k3 = 16.433` (`BSMC_Fixed`: `c = 1.214, Ks1 = 0.00850, Ks2 = 0.05184, phi1 = 0.06378, phi2 = 0.35000`).
     - `Eight`: `k1 = 0.457, k2 = 20.238, k3 = 21.478` (`BSMC_Fixed`: `c = 0.617, Ks1 = 0.00500, Ks2 = 0.13701, phi1 = 0.25000, phi2 = 0.19086`).
2. **`Assumed` (cố định giống hệt nhau cho mọi bộ điều khiển do `v6` không công bố mã nguồn EKF):**
   - `outlier_xy = 0.25 m`, `outlier_th = 20°`, `Q_ekf = diag([1e-5, 1e-5, 1e-5, 5e-4, 2e-3])`, `P0 = diag([0.02^2, 0.02^2, (2°)^2, 0.02^2, 0.05^2])`, cổng Mahalanobis `chi2_thresh = 11.3449`.
3. **`Proposed` (`ABSMC-Repaired` R0–R3b, công bố đầy đủ mọi khác biệt so với `BSMC_Fixed`):**
   - Giữ nguyên `(k1, k2, k3)` và khởi tạo `(K1_init, K2_init) = (Ks1, Ks2)` của `BSMC_Fixed`, nhưng thay đổi 3 thành phần:
     1. Mặt trượt góc `eta_th = sin(eth) + mu * k2 * ey * cos(eth)` (`mu = 0.057347 / 0.025 / 0.030` cho Circle / Square / Eight) thay cho `wrap(eth + c * ey)`.
     2. Lớp biên chặt hơn: `(phi1, phi2)` = `(0.05, 0.08)` (Circle), `(0.05, 0.10)` (Square), `(0.06, 0.10)` (Eight).
     3. Luật thích nghi chiếu rời rạc `dt_ctrl = 0.04 s` với `gamma1 = gamma2 = 1.5`, `rho1 = rho2 = 0.05`, chặn trên `(K1_bar, K2_bar)` = `(0.05, 0.12)` (Circle), `(0.05, 0.15)` (Square), `(0.05, 0.20)` (Eight).
   - **Phân biệt lý thuyết vs thực thi:** Định lý 1 (`ABSMC_Q2_Lyapunov.md`) chứng minh UUB theo vùng ở **thời gian liên tục** với phản hồi lý tưởng (`Sim-0a` kiểm tra tính nhất quán số với `dt = 0.001 s`); còn `Sim-1..5` chạy **rời rạc `25 Hz`** với phản hồi EKF nhiễu.

---

## 3. Kiểm Tra Tính Nhất Quán Số & Kiểm Toán Rò Rỉ Trạng Thái Thật (`Sim-0`)

*(Lưu ý nhãn chính xác: `Sim-0` là **kiểm tra tính nhất quán số và kiểm toán triển khai (numerical consistency & implementation audit)**, không thay thế chứng minh toán học.)*

| Kiểm tra | Nội dung kiểm toán | Kết quả |
|---|---|---|
| **Unit 1 (Numerical consistency)** | Phản đối xứng `[v, w]*C*nu = 0` (`< 1e-15`) & dấu gia tốc ghép nối RK4 | **PASS (`1`)** |
| **Unit 2 (CRN consistency)** | Chuỗi nhiễu CRN lặp lại chính xác tuyệt đối; trung bình/độ lệch chuẩn camera không chệch trên 20 seeds | **PASS (`1`)** |
| **Unit 3 (Bounds consistency)** | Bão hòa `[0, 0.18] m/s`, `[-0.85, 0.85] rad/s` & chiếu `Kh in [0, K_bar]` | **PASS (`1`)** |
| **Unit 4 (Actual GT dependency audit)** | Kiểm toán tĩnh mã nguồn `controllers/compute_control.m` và `run_one_simulation.m` (không chỉ sensitivity assertion): `ctrl_no_gt_ref = 1`, `run_passes_xhat = 1` (`run_one_simulation.m:133-134` truyền `x_hat(1:3)`), `run_no_gt_to_ctrl = 1`. **Công bố rõ ràng khởi tạo `k = 0`:** tại `run_one_simulation.m:61`, `x_hat = state_true` chỉ dùng để khởi tạo không chệch bộ lọc EKF tại `t = 0` (giống hệt nhau cho mọi bộ điều khiển); với mọi `k > 0`, `ekf_5state_step` chỉ nhận `z_enc`, `z_cam` có nhiễu (`lines 117–125`) và `compute_control` không bao giờ nhận `state_true`. | **PASS (`1`)** |
| **`Sim-0a` (Theorem 1 numerical check)** | Kiểm tra `W(t) <= W_bound(t) < h_thm` trong mô phỏng lý tưởng `dt = 0.001 s` | **PASS (`1`)** |
| **`Sim-0b` (`seed = 20260721` vs `v6`)** | Khớp `v6` `simulation_metrics.csv` trong phạm vi `0.05–0.12 cm` ở `C1.5`/`E1.5` không tinh chỉnh (`BS 8.05→8.00 cm`, `SMC 6.15→6.04 cm`, `BSMC_Fixed 6.41→6.36 cm` ở `E1.5`). | **Consistent** |

---

## 4. Hạch Toán Lượt Chạy Thực Thi Mới vs Lịch Sử Tái Sử Dụng (`runtime_summary.csv`)

Hạch toán tách bạch rõ **lượt chạy mô phỏng mới (`New_Sim_Executions`)** và **lịch sử tái sử dụng (`Reused_Histories`)** (không cộng `Sim-5` FFT hay xuất hình vào số lượt chạy mới):

| Giai đoạn | Lượt chạy mới (`New_Sim_Executions`) | Lịch sử tái sử dụng (`Reused_Histories`) | Thời gian (`s`) |
|---|---:|---:|---:|
| `Sim-0` (Numerical consistency + GT audit + 28 v6 check runs) | `29` | `0` | `14.30` |
| `Sim-1` (`3 paths × 7 loads × 4 ctrls × 20 seeds`) | **`1,680`** | `0` | `478.35` |
| `Sim-1` Startup Traces (`4 Circle loads × 4 ctrls × 20 seeds`, `0–10 s`) | `320` | `0` | `46.19` |
| `Sim-2` (Perturbations: `2 paths × 2 scenarios × 4 ctrls × 20 seeds`) | `320` | `0` | `72.29` |
| `Sim-3` (In-Motion Step Load + per-seed traces & recovery) | `80` | `0` | `18.15` |
| `Sim-4` (Pose-Jump Recovery) | `80` | `0` | `39.80` |
| `Sim-5` (FFT Analysis on `E1.5`, **tái sử dụng từ `Sim-1`**) | **`0`** | **`80`** | `0.18` |
| Ablation (`ABSMC_MatchedFixed` & `ABSMC_MatchedCap` trên `Sim-1/3/4`) | `440` | `0` | `109.29` |
| Xuất 5 hình độc lập PDF + PNG 300 dpi | `0` | `0` | `21.23` |
| **TỔNG CỘNG** | **`2,949` lượt chạy mới** *(cốt lõi `Sim-0..4` = `2,189`)* | **`80` lịch sử tái sử dụng** | **`799.78 s` (13.33 phút)** |

---

## 5. Kiểm Toán Toàn Bộ Headline: Giảm Tương Đối Với Mẫu Số & 95% Paired Bootstrap CI

Công thức chuẩn: $\text{RelRed} = \frac{\overline{E}_{p,\text{base}} - \overline{E}_{p,\text{ABSMC}}}{\overline{E}_{p,\text{base}}} \times 100\%$, kèm khoảng tin cậy bootstrap ghép cặp 95% trên 20 seeds (`outputs/sim1_paired_diffs_20seeds.csv`, `outputs/sim3_paired_diffs_20seeds.csv`):

| Thí nghiệm / Quỹ đạo / Tải | `ABSMC` `Ep` (cm) | Giảm vs `BS` `[95% CI]` (mẫu số `BS`) | Giảm vs `SMC` `[95% CI]` (mẫu số `SMC`) | Giảm vs `BSMC_Fixed` `[95% CI]` (mẫu số `BSMC_Fixed`) |
|---|---:|---:|---:|---:|
| **Circle `C1.5`** | `2.73 ± 0.24` | **`64.62%`** `[63.52, 65.73]` (`7.71 cm`) | **`59.18%`** `[58.09, 60.26]` (`6.68 cm`) | **`56.55%`** `[55.30, 57.82]` (`6.28 cm`) |
| **Circle `E1.5`** | `2.17 ± 0.10` | **`73.13%`** `[72.72, 73.55]` (`8.07 cm`) | **`65.52%`** `[65.04, 66.02]` (`6.29 cm`) | **`66.31%`** `[65.84, 66.82]` (`6.44 cm`) |
| **Square `C1.5`** | `3.06 ± 0.13` | **`38.49%`** `[37.79, 39.20]` (`4.97 cm`) | **`35.75%`** `[34.52, 36.88]` (`4.76 cm`) | **`30.49%`** `[29.80, 31.20]` (`4.40 cm`) |
| **Square `E1.5`** | `3.49 ± 0.12` | **`30.35%`** `[29.56, 31.15]` (`5.01 cm`) | **`46.02%`** `[44.88, 47.18]` (`6.46 cm`) | **`22.05%`** `[21.24, 22.90]` (`4.47 cm`) |
| **Eight `C1.5`** | `3.36 ± 0.24` | **`52.95%`** `[51.91, 53.96]` (`7.14 cm`) | **`21.03%`** `[19.81, 22.31]` (`4.25 cm`) | **`51.90%`** `[50.78, 52.96]` (`6.98 cm`) |
| **Eight `E1.5`** | `2.58 ± 0.18` | **`58.76%`** `[57.82, 59.59]` (`6.27 cm`) | **`77.85%`** `[75.43, 79.96]` (`11.67 cm`) | **`57.86%`** `[56.95, 58.67]` (`6.13 cm`) |
| **`Sim-3` Post-Step (`t>=25 s`)** | `2.92 ± 0.12` | **`72.29%`** `[71.94, 72.66]` (`10.53 cm`) | **`68.58%`** `[68.15, 68.97]` (`9.28 cm`) | **`65.78%`** `[65.37, 66.19]` (`8.53 cm`) |

> **Đính chính headline:** Mức giảm trên `Square` ở tải nặng nhỏ hơn đáng kể so với `Circle`/`Eight` (chỉ **`22.05% [21.24%, 22.90%]`** ở `Square E1.5` so với `BSMC_Fixed`, và `30.49%` ở `Square C1.5`) vì sai số góc cua vuông và bão hòa lệnh chiếm tỷ trọng lớn. Không được gộp chung `Square` vào phát biểu "giảm 55–67%".

---

## 6. Đối Chứng Khớp Tham Số Danh Định (Matched-Nominal Ablation): Phân Tách So Sánh Hằng Số `K_init` vs Chặn Trên `K_bar`

Để tránh đánh đồng kết quả của toàn bộ bộ điều khiển `ABSMC` với lợi ích riêng của luật thích nghi trực tuyến, chúng tôi chạy 2 bộ đối chứng khớp hoàn toàn tham số danh định `(k1, k2, k3)`, mặt trượt `eta_th`, và lớp biên `(phi1, phi2)` của `ABSMC` (`outputs/ablation_matched_nominal_summary_20seeds.csv`, `outputs/ablation_sim3_sim4_summary_20seeds.csv`):
- `ABSMC_MatchedFixed`: cố định `(Ks1, Ks2) = (K1_init, K2_init)` (không thích nghi).
- `ABSMC_MatchedCap`: cố định ở chặn trên `(Ks1, Ks2) = (K1_bar, K2_bar)` (không thích nghi).

### 6.1. Kết quả Ablation trên `Sim-1` (20 paired seeds)

| Quỹ đạo & Tải | `BSMC_Fixed` `Ep` / `Aw` | `MatchedFixed` `Ep` / `Aw` | `ABSMC` `Ep` / `Aw` | `MatchedCap` `Ep` / `Aw` | Giảm toàn bộ (`vs BSMC_Fixed`) | **Chênh lệch `ABSMC` vs hằng số `MatchedFixed` (`K_init`) [95% CI]** |
|---|---|---|---|---|---:|---:|
| Circle `N` | `0.914` / `0.100` | `0.935` / `0.108` | `1.029` / `0.194` | `1.085` / `0.225` | `-12.66%` | `-10.14% [-12.42, -7.96]` |
| Circle `C1.5` | `6.277` / `0.105` | `5.093` / `0.111` | `2.728` / `0.217` | `2.747` / `0.229` | `56.55%` | `46.45% [45.22, 47.83]` |
| Circle `E1.5` | `6.438` / `0.105` | `5.093` / `0.107` | `2.169` / `0.222` | `2.163` / `0.227` | `66.31%` | `57.42% [56.84, 58.01]` |
| Square `N` | `2.692` / `0.265` | `2.703` / `0.288` | `2.602` / `0.343` | `2.623` / `0.365` | `3.34%` | `3.74% [2.64, 4.80]` |
| Square `C1.5` | `4.399` / `0.293` | `4.319` / `0.314` | `3.058` / `0.376` | `3.055` / `0.389` | `30.49%` | `29.19% [28.50, 29.86]` |
| Square `E1.5` | `4.472` / `0.261` | `4.410` / `0.282` | `3.487` / `0.329` | `3.487` / `0.344` | `22.05%` | `20.94% [20.14, 21.73]` |
| Eight `N` | `1.184` / `0.340` | `1.157` / `0.410` | `1.238` / `0.414` | `1.273` / `0.479` | `-4.62%` | `-7.05% [-9.81, -4.61]` |
| Eight `C1.5` | `6.980` / `0.362` | `6.441` / `0.429` | `3.357` / `0.464` | `3.375` / `0.496` | `51.90%` | `47.88% [46.79, 48.95]` |
| Eight `E1.5` | `6.132` / `0.322` | `5.586` / `0.373` | `2.584` / `0.401` | `2.575` / `0.423` | `57.86%` | `53.74% [52.79, 54.61]` |

### 6.2. Diễn giải khoa học chính xác từ Ablation (`Sim-1`, `Sim-3`, `Sim-4`)

1. **Bộ hằng số ở chặn trên `ABSMC_MatchedCap` đạt độ chính xác tải nặng tương đương `ABSMC` mà không cần thích nghi trực tuyến:** Trên Circle `E1.5`, `ABSMC_MatchedCap` cố định tại `(K1_bar, K2_bar)` đạt `2.163 cm` so với `2.169 cm` của `ABSMC` thích nghi; trên `Sim-3` hậu bước tải (`t >= 25 s`), `ABSMC_MatchedCap` đạt `2.903 cm` so với `2.918 cm` của `ABSMC` (và trên Square `E1.5`: `3.487` vs `3.487 cm`; Eight `E1.5`: `2.575` vs `2.584 cm`). Do đó, **số liệu tải nặng không chứng minh tính thiết yếu duy nhất hay lợi ích bám tải nặng riêng có của luật thích nghi trực tuyến**.
2. **Phạm vi diễn giải đúng cho phép so sánh `ABSMC` vs `ABSMC_MatchedFixed`:** Phép đối chiếu giữa `ABSMC` và `ABSMC_MatchedFixed` (`57.42% [56.84%, 58.01%]` trên Circle `E1.5`, `20.94% [20.14%, 21.73%]` trên Square `E1.5`, `53.74% [52.79%, 54.61%]` trên Eight `E1.5`, và `61.4%` trên `Sim-3` `7.553 → 2.918 cm`) **bao gồm cả sự tăng biên độ hệ số chuyển mạch từ `(K1_init, K2_init)` lên tới `(K1_bar, K2_bar)`**. Vì vậy, kết quả này phải được trình bày rõ ràng là **so sánh của `ABSMC` với đúng cấu hình hằng số cụ thể `(K1_init, K2_init)`**, không phải bằng chứng về sự cần thiết duy nhất của thích nghi trực tuyến. Vai trò thực nghiệm hẹp hơn của thích nghi trực tuyến so với `ABSMC_MatchedCap` là giảm hoạt động lệnh góc `Aw` ở tải nhẹ `N` (`14.0%` trên Circle `N`: `0.194` vs `0.225 rad/s²`; `13.6%` trên Eight `N`: `0.414` vs `0.479 rad/s²`) mà vẫn giữ `Ep` tải nặng gần tương đương `MatchedCap` (dù `Aw` ở tải `N` vẫn cao hơn `MatchedFixed` `0.108 rad/s²` do nhiễu EKF).
3. **Phân tích `Sim-4` (`0.15 m` pose jump trên `Circle N`, ghi rõ mẫu số & giả thuyết):**
   - `ABSMC_MatchedFixed` (`K_init`): `Rec = 5.82 ± 0.24 s` (`n = 20/20` seeds), `0/20` thất bại, `IAE10 = 0.783`, `Aw = 0.108` (gần `BSMC_Fixed`: `5.60 ± 0.22 s`, `n = 20/20`, `0/20` thất bại).
   - `ABSMC`: `Rec = 8.29 ± 0.30 s` (**tính trên `n = 16/20` seeds phục hồi trong `10 s`**, `4/20` right-censored `> 10 s`), `IAE10 = 0.950`, `Aw = 0.201`.
   - `ABSMC_MatchedCap` (`K_bar`): `Rec = 8.35 ± 0.30 s` (**tính trên `n = 16/20` seeds phục hồi trong `10 s`**, `4/20` right-censored `> 10 s`), `IAE10 = 0.952`, `Aw = 0.223`.
   - **Kết luận & giả thuyết:** Ablation cho thấy sự chậm phục hồi ở `Sim-4` gắn với **biên độ hệ số chuyển mạch cao `(Kh1, Kh2)` gần `(K1_bar, K2_bar)`** chứ không phải mặt trượt `eta_th` hay `(phi1, phi2)`. Mọi giải thích quy riêng cho kênh góc `Kh2` (so với `Kh1`) hiện chỉ là **giả thuyết (hypothesis)** vì `Kh1` và `Kh2` thay đổi đồng thời giữa `MatchedFixed` và `MatchedCap` và chưa được tách biến độc lập.

---

## 7. Thời Gian Phục Hồi Sau Bước Tải `Sim-3` (Rõ Tiêu Chuẩn Dwell, Censoring & Mẫu Số Trung Vị)

Định nghĩa tiêu chuẩn phục hồi hậu bước tải (`t >= 25 s`, cửa sổ hậu bước tải `34.18 s` đến `t = 59.18 s`, lưu đầy đủ từng seed trong `outputs/sim3_step_load_traces.mat` qua `ep_all`, `Kh1_all`, `Kh2_all` và `outputs/sim3_summary_20seeds.csv`):
- **Tiêu chuẩn dwell:** Thời điểm sớm nhất sau đỉnh sai số hậu bước tải (hoặc `0.0 s` nếu sai số không bao giờ vượt `5 cm`) mà $e_p(t) \le 5\text{ cm}$ được duy trì liên tục ít nhất `1.0 s` (`25` mẫu điều khiển).
- **Censoring (kiểm duyệt phải):** Các seed không đạt tiêu chuẩn trên trước khi kết thúc cửa sổ `34.18 s` được đánh dấu right-censored (`NaN`).

| Bộ điều khiển | `Ep_post25` (cm) | `Peak_post25` (cm) | Vượt `5 cm` (`/20`) | Phục hồi (`/20`) | Right-censored (`/20`) | `Rec` với mẫu số nêu rõ (`s`) |
|---|---:|---:|---:|---:|---:|---|
| `BS` | `10.53 ± 0.13` | `12.41 ± 0.28` | `20 / 20` | `0 / 20` | **`20 / 20`** (`> 34.18 s`) | `NaN` (0/20 phục hồi) |
| `SMC` | `9.28 ± 0.22` | `11.06 ± 0.37` | `20 / 20` | `0 / 20` | **`20 / 20`** (`> 34.18 s`) | `NaN` (0/20 phục hồi) |
| `BSMC_Fixed` | `8.53 ± 0.13` | `10.30 ± 0.28` | `20 / 20` | `0 / 20` | **`20 / 20`** (`> 34.18 s`) | `NaN` (0/20 phục hồi) |
| **`ABSMC`** | **`2.92 ± 0.12`** | **`4.97 ± 0.54`** | **`11 / 20`** *(9 seed luôn `<= 5 cm`)* | **`18 / 20`** | **`2 / 20`** (`> 34.18 s`) | **Trên `n = 18/20` seed phục hồi (gồm 9 seed `0.0 s`):** mean `8.29 s`, median `2.58 s`; **trên toàn bộ `n = 20/20` seed (coi 2 seed censored `> 34.18 s`):** median `5.24 s`; **trên `n = 9/11` seed có vượt `5 cm` và phục hồi:** mean `16.58 s`, median `19.80 s` |

---

## 8. Tóm Tắt `Sim-2`, `Sim-4`, `Sim-5` & Các Đánh Đổi Bất Lợi

- **`Sim-2` (320 runs):** `ABSMC` đạt `Ep` thấp nhất ở cả 4 tổ hợp (`Circle ForceTorque: 3.38 cm`, `Circle ParamDrop: 1.35 cm`, `Eight ForceTorque: 1.50 cm`, `Eight ParamDrop: 1.73 cm`), trong khi `SMC` mất ổn định trên `Eight ForceTorque` (`10.46 cm`).
- **`Sim-5` (80 FFT tái sử dụng từ `Sim-1` `Circle E1.5`, `20–55 s`, `HF >= 2 Hz`):** `HF_RMS` = `0.00529` (`BS`), `0.00594` (`BSMC_Fixed`), `0.01185` (`ABSMC`), `0.01320 rad/s` (`SMC`); `HF_Ratio` = `3.50%`, `3.46%`, `2.67%`, `2.87%`.
- **Tóm tắt 4 đánh đổi bất lợi cần nêu rõ trong bài báo:**
  1. `Aw` và `HF_RMS` của `ABSMC` cao hơn `~2.1×` so với `BSMC_Fixed` trên Circle (nhưng thấp hơn `SMC` `7–10%` và thấp hơn `MatchedCap` `14.0%` ở tải `N`).
  2. Phụ phí nhẹ ở tải `N`: `Circle N` (`+0.12 cm` vs `BSMC_Fixed`), `Eight N` (`+0.05 cm`).
  3. Bão hòa lệnh cao hơn trên `Square E1.5` (`12.63%` vs `7.19%`) và `Eight E1.5` (`8.92%` vs `7.55%`), khiến mức giảm `Ep` trên `Square E1.5` chỉ là `22.05%` vs `BSMC_Fixed`.
  4. Chậm phục hồi hơn ở `Sim-4` (`0.15 m` nhảy tư thế ở tải `N`: `8.29 ± 0.30 s` trên `n = 16/20` seed phục hồi, `4/20` quá `10 s` vs `5.60 ± 0.22 s`, `n = 20/20`, `0/20` thất bại của `BSMC_Fixed`); ablation cho thấy hiện tượng này gắn với biên độ `(Kh1, Kh2)` gần `(K1_bar, K2_bar)` (vai trò riêng của `Kh2` so với `Kh1` là giả thuyết cần tách biến độc lập để kiểm chứng).

---

## 9. Danh Mục Toàn Bộ Tệp Giao Nộp (`outputs/`)

- **Dữ liệu số (`CSV` & `MAT`):**
  - `outputs/runtime_summary.csv` *(đã tách `New_Sim_Executions` vs `Reused_Histories`)*
  - `outputs/sim0a_lyapunov_traces.mat`, `outputs/sim0b_circle_seed20260721.csv`
  - `outputs/sim1_raw_20seeds.csv` (`1,680` runs), `outputs/sim1_summary_20seeds.csv`, `outputs/sim1_paired_diffs_20seeds.csv` *(đủ 3 mẫu số + 95% CI giảm tương đối)*, `outputs/sim1_startup_traces.mat`
  - `outputs/sim2_perturbations_raw_20seeds.csv`, `outputs/sim2_summary_20seeds.csv`
  - `outputs/sim3_step_load_raw_20seeds.csv`, `outputs/sim3_summary_20seeds.csv` *(có `Rec_post25_s`, dwell & censoring)*, `outputs/sim3_paired_diffs_20seeds.csv`, `outputs/sim3_step_load_traces.mat` *(có `ep_all`, `Kh1_all`, `Kh2_all` theo từng seed)*
  - `outputs/sim4_pose_recovery_raw_20seeds.csv`, `outputs/sim4_summary_20seeds.csv`
  - `outputs/sim5_fft_E1p5_20seeds.csv`, `outputs/sim5_fft_traces.mat`
  - `outputs/ablation_matched_nominal_raw_20seeds.csv`, `outputs/ablation_matched_nominal_summary_20seeds.csv`, `outputs/ablation_sim3_sim4_summary_20seeds.csv`
- **5 hình vẽ xuất bản độc lập (`PDF` vector + `PNG` 300 dpi, đã kiểm tra trực quan):**
  - `outputs/fig_sim0a_lyapunov.{pdf,png}`
  - `outputs/fig_sim1_payload_rmse.{pdf,png}`
  - `outputs/fig_sim1_startup_10s.{pdf,png}` *(mới bổ sung)*
  - `outputs/fig_sim3_step_load_adaptive.{pdf,png}`
  - `outputs/fig_sim5_fft_chattering.{pdf,png}`
