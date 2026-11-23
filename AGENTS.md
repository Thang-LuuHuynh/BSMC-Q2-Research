# AGENTS.md — Safety, Hardware, and Repository Rules

This repository contains the ABSMC-Q2 research codebase, MATLAB simulation suite, raw experimental datasets, LaTeX/DOCX manuscripts, and ROS2 hardware integration candidates for the differential-drive AMR.

## 1. Hard Hardware & Safety Rules (NON-NEGOTIABLE)
- **NO robot motion without explicit user approval:** Never publish non-zero `/cmd_vel`, never launch motion-commanding ROS2 nodes, and never run autonomous trajectory or step tests unless the user explicitly authorizes the exact test in the current turn.
- **NO firmware flashing without explicit user approval:** Never flash STM32 or ESP32 microcontrollers without explicit user confirmation and a verified backup of the current firmware.
- **NO gain or safety-bound changes without explicit user approval:** Do NOT alter controller gains (`MATLAB_Circle`, `Circle_Commissioning`, `k1, k2, k3, c1, c2, gamma, sigma, K_bar`), command saturation limits (`v_max = 0.22 m/s`, `w_max = 0.80 rad/s`), wheel calibration (`left_wheel_factor = 1.22`), or STM32 stop/watchdog logic (`"STOP\r\n"`) without explicit user approval and documented verification.
- **Zero-velocity / STOP safety:** Always verify emergency-stop path (`"STOP\r\n"` to STM32) and wheel-reversal handling before any physical run.

## 2. Secrets & Credentials Rules
- **Never commit or print secrets:** Do not print, echo, or commit RTSP passwords, Wi-Fi SSIDs/passwords, API keys, tokens, or private keys.
- **Use environment variables only:** Camera and Wi-Fi scripts must read credentials from environment variables or local untracked `.env` files (see templates in `00_PROJECT/02_Q2_Development/absmc_hw_integration/templates/`).

## 3. Cross-Platform & ROS2 Build Rules (Windows <-> Ubuntu 22.04)
- **Build ROS2 ONLY on Ubuntu native `ext4`:** Never run `colcon build` or keep active ROS2 build/install/log directories on a shared Windows NTFS mount (`/mnt/...`).
- **Keep LF line endings:** `.gitattributes` enforces `eol=lf` on `.py`, `.sh`, `.m`, `.c`, `.h`, `.ino`, `.yaml`, `.json`, `.md`, `.csv`.
- **Never force-push `main`:** Use a dedicated Ubuntu branch (e.g., `ubuntu-hw-setup` or `exp/YYYYMMDD`) or fast-forward pulls (`git pull --ff-only`) when syncing between Ubuntu and Windows.
- **Preserve raw experimental logs:** Write new raw CSV logs to `~/exp_logs/YYYYMMDD_HHMMSS_<run_id>/` on `ext4` and immediately mirror immutable backups + SHA-256 checksums to offline storage (NTFS backup folder and/or USB drive). Do not overwrite or delete legacy raw logs in `info/`.
