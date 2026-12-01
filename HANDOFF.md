# HANDOFF.md — Ubuntu 22.04 + Orca Setup & Q2 ABSMC Research State

- **Canonical Repository:** `Thang-LuuHuynh/BSMC-Q2-Research` (Private GitHub)
- **Prior Baseline Commit (before handoff):** `14f147b` (`init` on `main`)
- **Target Immediate Environment:** Ubuntu 22.04 LTS (native `ext4`) with Orca + ROS2 Humble for environment/code setup prior to hardware testing, followed by two-way Git sync back to Windows.
- **Safety Policy:** Read `AGENTS.md` before any action. **No robot motion, no STM32/ESP32 flashing, and no gain/safety-bound edits without explicit user approval.**

## Bàn giao hiện hành · 01/12/2026

**Antigravity tiếp quản toàn bộ điều phối Q2**, quản lý Claude Code và DeepSeek, nhận báo cáo trực tiếp và ra quyết định trong phạm vi [AGENTS.md](AGENTS.md). [CONTEXT_CHECKPOINT.md](CONTEXT_CHECKPOINT.md#1-trạng-thái-hiện-hành-và-bàn-giao-điều-phối) là mô tả hiện trạng. Các mục setup bên dưới lưu để tham khảo lịch sử.

- Mục tiêu chính là so ABSMC/BSMC-Fixed/Backstepping theo tải cố định trên cùng PID STM32. Exp-1 Circle 60 lượt là kế hoạch, chưa bắt đầu thu chính thức. Các lượt N/E1.5 và tốc độ là pilot.
- c205 gốc E1.5 đạt 5,22 cm camera. Phiên bản chỉ đổi phi2=0,08 giảm xuống 3,38 cm trên cùng 360–685°, một lượt hoàn tất. Lượt lặp mới nhất dừng ở 54,13 s do phải −2,5 RPM và đã về 0. Chưa có profile chính thức.
- MATLAB Circle E1.5 20 seed cho ABSMC 2,17 cm, BS 8,07 cm và BSMC-Fixed 6,44 cm. Kết quả thực nghiệm chưa tái hiện mức lợi thế này. Sai lệch ngang ra ngoài vòng, dao động yaw và bất thường RPM cần theo dõi riêng.
- Việc tiếp theo là xác minh trạng thái xe rồi, khi có phê duyệt, lặp lại phi2=0,08 ở E1.5 và xác nhận N cùng profile. Giữ các lượt hủy trong audit. Ưu tiên định danh servo và phân tích bù Paper1 trước khi đổi luật/gain. Go Home để sau.
- [Luật ABSMC](4gio.md), [checkpoint, gain và đường dẫn log](CONTEXT_CHECKPOINT.md), [biên bản bàn giao servo E1.5](BAN_GIAO_E1P5_ANTIGRAVITY_CLAUDE.md), [kế hoạch](KE_HOACH_THU_AGV.md).

---

## 1. Quick Start on Ubuntu 22.04 (Clone, Open in Orca, Offline Verification)

> **Dual-Boot NTFS Warning:** If dual-booting on the same PC, disable Windows Fast Startup (`powercfg /h off` in elevated Windows PowerShell) before accessing the Windows NTFS drive from Ubuntu. **Never run `colcon build` or keep active Git/ROS2 build directories on `/mnt/...` (NTFS).** Always work on native Ubuntu `ext4`.

```bash
# 1. Configure Git for LF line endings
git config --global core.autocrlf input

# 2. Clone onto native ext4
mkdir -p ~/research && cd ~/research
gh repo clone Thang-LuuHuynh/BSMC-Q2-Research
cd BSMC-Q2-Research

# 3. Create a dedicated Ubuntu working branch for clean two-way sync
git checkout -b ubuntu-hw-setup

# 4. Run the offline 25 Hz ABSMC unit test suite (12/12 tests vs MATLAB R2023a vectors)
python3 -m unittest discover -s 00_PROJECT/02_Q2_Development/absmc_hw_integration -p "test_*.py" -v
```

- **Open in Orca:** Open `~/research/BSMC-Q2-Research` as the workspace root.
- **ROS2 Workspace Setup (`ext4` only):** Keep your ROS2 colcon workspace separate on `ext4` (e.g., `~/amr_ws/src/`), symlinking or copying the ROS2 package sources from:
  - `00_PROJECT/02_Q2_Development/absmc_hw_integration/` (new 25 Hz ABSMC controller + `ros2_legacy_adapter.py`)
  - `info/Paper1-main/Paper1-main/src/` and `info/Paper1-main/src/` (legacy ROS2 nodes)
- **Path Portability:** `00_PROJECT/02_Q2_Development/absmc_hw_integration/reconcile_csv_and_certificates.py` and `coupled_sublevel_and_commissioning.py` resolve `INFO_ROOT` relative to the repo root (`HERE.parents[2] / "info"`) with optional `AMR_INFO_ROOT` environment variable override.

---

## 2. Repository Structure (Repo-Relative)

| Path | Purpose |
|---|---|
| `00_PROJECT/01_Current_Paper/` | Current LaTeX v6 manuscript (`source_v6/paper/`), figures, tables, revised PDF |
| `00_PROJECT/02_Q2_Development/` | **Primary Q2 work:** `matlab_absmc_q2/` (20-seed simulation suite + outputs), `absmc_hw_integration/` (25 Hz Python controller, adapter, unit tests, interval certificates, sanitized templates), `ABSMC_Q2_Lyapunov.md`, `ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md`, `BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx`, `Tom_tat_ABSMC_va_mo_phong_MATLAB.docx`, `Thong_so_paper_va_cap_nhat_xe_moi.docx` |
| `00_PROJECT/03_Reviews_and_Plans/` | Planning docs (`18thang11.docx`, `ThuatToanDKver1.docx`) + `workspace_reviews/` (gathered review/audit/plan `.md` files from coordinator workspace) |
| `01_REFERENCES/` | Reference PDF library (included for paper writing on Ubuntu) |
| `02_REFERENCE_NOTES/` | Structured literature notes |
| `info/bsmc_load_set01/` | Canonical BSMC raw payload CSV logs (`m0p5`..`m1p5`, center & 5 cm offset) |
| `info/load/set01/` | Complete multi-controller raw payload CSV logs (`BSMC`, `SMC`, `PID`, plus `nominal/`) |
| `info/Paper1-main/Test_hinh_tron/` & `Final_hinh_so_8/` | Legacy Circle & Figure-8 raw experimental CSVs |
| `info/Paper1-main/src/` & `info/Paper1-main/Paper1-main/src/` | Legacy ROS2 source packages (excluding credentialed camera files) |
| `info/codeSTM/`, `info/main.c`, `info/odom_compare.csv`, `info/simulink_bsmc/`, `info/code/` | STM32 firmware, Simulink models, PID tuning & odometry comparison logs |

---

## 3. Latest Confirmed Vehicle & Physical Parameters vs. Pending Measurements

### Confirmed by User (Measured / Verified)
- **Payload Block Dimensions & Exact Centroidal Yaw Inertia** ($J_p = \frac{1}{12}\Delta m (L_p^2 + W_p^2)$):
  - **`0.5 kg` block** (`7.4 × 7.1 × 5.5 cm`): $J_p(0.5) = \mathbf{0.000438208\text{ kg}\cdot\text{m}^2}$ (`-73.7%` vs old `config_sim.m` `16 × 12 cm` assumption `0.0016667 kg·m²`).
  - **`1.0 kg` block** (`14.5 × 7.3 × 6.7 cm`): $J_p(1.0) = \mathbf{0.002196167\text{ kg}\cdot\text{m}^2}$ (`-34.1%` vs old `0.0033333 kg·m²`).
  - **`1.5 kg` stacked** (`1.0 kg + 0.5 kg` coaxially stacked): $J_p(1.5) = \mathbf{0.002634375\text{ kg}\cdot\text{m}^2}$ (`-47.3%` vs old `0.0050000 kg·m²`; matches `payload_jz_com_kg_m2 = 0.002634375` in `info/bsmc_load_set01/m1p5_offset_5cm/*.csv` to 9 decimal places).
- **Left-wheel calibration factor:** Confirmed `1.22` (unchanged).
- **Reference bounds (`R5`) for Circle trajectory (`v_r = 0.108 m/s`, `w_r = 0.108 rad/s`):** Checked **conditionally** (valid under the verified coupled sublevel set `Omega_W(h)` with `CIRCLE_COMMISSIONING_GAINS`; `MATLAB_Circle` published gains fail `A3v` on an explicit feasible witness `W <= h`).
- **STM32 serial / safety behavior:** Preserve `"STOP\r\n"` zero-command stop path and wheel-reversal mitigation in `absmc_hw_integration/ros2_legacy_adapter.py`.

### Still Unknown (Must Be Measured on Upgraded Cargo-Deck Robot Before Final Paper Tables)
1. **Unloaded base mass of upgraded robot with cargo deck:** $m_0^{\text{new}}$ (measure on scale; old baseline was `5.20 kg`).
2. **Unloaded servo time constants on upgraded robot:** $(T_v^{\text{new}}, T_w^{\text{new}})$ (extract from unloaded 25 Hz step-response tests per wheel / $(v, \omega)$ after hardware readiness).

### Pending Simulations & Ablations (NOT YET RUN)
- **Noisy 20-seed MATLAB simulation of `Circle_Commissioning` (`k1=1.2, k2=0.8, k3=1.8, c1=1.5, c2=1.5`) has NOT been run yet** — only a 20 s zero-noise Python smoke test (`coupled_sublevel_and_commissioning.py`) has been executed.
- **Pending ablations / re-runs after measuring $(m_0^{\text{new}}, T_v^{\text{new}}, T_w^{\text{new}})$:**
  - Update `00_PROJECT/02_Q2_Development/matlab_absmc_q2/config_sim.m` and `plant/payload_params.m` with exact block $J_p$ (`0.000438208 / 0.002196167 / 0.002634375 kg·m²`) and measured $(m_0^{\text{new}}, T_v^{\text{new}}, T_w^{\text{new}})$.
  - Re-run full 20-seed noisy MATLAB Q2 suite (`run_all_experiments.m` + `run_revision_addenda.m`) including `Circle_Commissioning` and matched-nominal / `Sim3` / `Sim4` ablations.

---

## 4. Excluded Local-Only Files, Raw-Data Completeness & Credential Setup

### Raw-Data Completeness
- **Tracked in Git (complete for Q2 & Paper 1 comparison):**
  - `info/bsmc_load_set01/` (BSMC payload runs)
  - `info/load/set01/` (BSMC + SMC + PID + nominal payload runs)
  - `info/Paper1-main/Test_hinh_tron/` and `info/Paper1-main/Final_hinh_so_8/`
  - `info/odom_compare.csv`, `info/main.c`, `info/codeSTM/`, `info/simulink_bsmc/`
  - `00_PROJECT/02_Q2_Development/matlab_absmc_q2/outputs/` & `outputs_pilot/`
- **Local-only on Windows (`D:/AA1-phanmeM/orca/test1`, NOT deleted — back up to external USB/NAS):**
  - **Redundant archives & videos:** `info/Paper1-main (1).zip` (`618.8 MB`), `info/BSMC_ver2.zip` (`93.5 MB`), `info/load/set01-20261024T042229Z-1-001.zip` (`70.4 MB`), `info/30thang10/revision_20261024.rar` (`66.3 MB`), `03_ARCHIVE/` (`42.6 MB`), `info/15thang6/` (`187.9 MB`, includes `81.3 MB` `.mp4` video and `86.4 MB` `.pptx`), `info/output/` (`56.5 MB` `.pptx`).
  - **Caches, build outputs & third-party tool repos:** `info/codex_work/` (`441.8 MB`), `info/.codex_deps/` (`114.3 MB`), `info/tmp/` (`89.9 MB`), `info/slprj/`, `00_PROJECT/01_Current_Paper/source_v6/build/`, `90_TOOLS/` (`18.4 MB`), `academic-research-skills/` (`36.7 MB`).
  - **Duplicate/older datasets & nested `.git`:** `info/Thamkhao/` (`186.0 MB`, duplicates `01_REFERENCES/`), `info/BSMC_ver2_extracted/` (`101.6 MB`), `info/Paper1-main/Paper1-cu/` (`404.8 MB` legacy duplicate), `info/Paper1-main/paper_runs/` (`142.9 MB` legacy tuning runs), `info/PWM/` (`37.5 MB` Qt MinGW debug builds/logs), `info/code/AGV_demo_1/` (`0.03 MB`, 4 legacy `.m` files excluded to avoid nested `.git` gitlink), `00_PROJECT/04_Old_Versions/` (`7.6 MB`).

### Excluded Credential Files & Ubuntu Setup Instructions
The following 7 original camera/Wi-Fi files remain **local-only on Windows** (excluded via `.gitignore`; **zero secrets in Git history**):
1. `info/camera.py`
2. `info/Paper1-main/src/amr_control/amr_control/camera.py`
3. `info/Paper1-main/src/camera_test/camera_test/test_camera.py`
4. `info/Paper1-main/Paper1-main/src/amr_control/amr_control/camera.py`
5. `info/Paper1-main/Paper1-main/src/camera_test/camera_test/test_camera.py`
6. `info/Paper1-main/Paper1-cu/src/camera_test/camera_test/test_camera.py`
7. `info/huhu/huhu/esp32_wifi_bridge/esp32_wifi_bridge.ino`

**To configure camera or ESP32 Wi-Fi on Ubuntu 22.04:**
- Use the sanitized templates in `00_PROJECT/02_Q2_Development/absmc_hw_integration/templates/`:
  - `camera_rtsp_template.py`: export `CAMERA_USER`, `CAMERA_PASS`, `CAMERA_IP` (or `CAMERA_RTSP_URL`) in your shell or an untracked `.env` file.
  - `esp32_wifi_bridge.example.ino`: define `WIFI_SSID` and `WIFI_PASSWORD` in an untracked local `wifi_secrets.h`.

---

## 5. Two-Way Sync (Ubuntu -> Windows) & New Hardware Log Protocol

1. **While working on Ubuntu:**
   - Write raw experimental CSV logs to `~/exp_logs/YYYYMMDD_HHMMSS_<run_id>/` on `ext4`.
   - Record per-run metadata: `git_commit_sha`, `gains_profile_name` (`Circle_Commissioning` vs `MATLAB_Circle`), `m0_new_kg`, `payload_case`, `wheel_calib_l=1.22`, and raw `rpm_l_x10, rpm_r_x10, gyro_z_x1000`.
   - Immediately mirror immutable raw logs (`tar.gz` + `sha256sum`) to offline USB / NTFS backup folder.
   - Commit code/config/summary changes to your Ubuntu branch and push:
     ```bash
     git add <changed_files>
     git commit -m "ubuntu: <concise description>"
     git push -u origin ubuntu-hw-setup
     ```
2. **When returning to Windows (`D:/AA1-phanmeM/orca/test1`):**
   ```powershell
   git fetch origin
   git checkout main
   git merge --ff-only origin/ubuntu-hw-setup   # or review diff before merging
   ```
   - Never force-push `main`.
