#!/usr/bin/env python3
"""Read-only raw-log analysis with a fixed 360–700 degree reference window."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path

import numpy as np


def tracking_reference_angle(yaw, diagnostic_stamp):
    """Anchor at the first controller tracking tick, after EKF settling.

    The adapter publishes changing odometry as desired pose during settling;
    its first desired yaw therefore does not define the Circle phase origin.
    """
    valid = np.isfinite(yaw)
    tracking = valid & np.isfinite(diagnostic_stamp)
    angle = np.full(len(yaw), np.nan)
    if tracking.any():
        indices = np.flatnonzero(valid)
        unwrapped = np.unwrap(yaw[valid])
        first = int(np.flatnonzero(tracking)[0])
        origin = unwrapped[np.searchsorted(indices, first)]
        angle[valid] = np.degrees(unwrapped-origin)
    return angle


def analyze(root, output):
    manifest = json.loads((root / 'session_manifest.json').read_text())
    files = list((root / 'circle').glob('*/*.csv'))
    if len(files) != 1:
        raise ValueError('Expected exactly one trajectory CSV')
    rows = list(csv.DictReader(files[0].open()))
    excluded = {'controller', 'trajectory', 'run_id'}
    a = {k: np.array([float(r[k]) if r[k] else np.nan for r in rows])
         for k in rows[0] if k not in excluded}
    angle = tracking_reference_angle(a['desired_yaw'], a['absmc_diag_stamp'])
    active = np.isfinite(a['absmc_diag_stamp']) & (a['cmd_v'] > 0.005)

    def metrics(window):
        sel = window & active
        if not sel.any():
            return {'samples': 0}
        ex, ey, eth = (a[k][sel] for k in ['error_ex', 'error_ey', 'error_etheta'])
        ep = np.hypot(ex, ey)
        camera = np.hypot(a['camera_x'][sel] - a['desired_x'][sel],
                          a['camera_y'][sel] - a['desired_y'][sel])
        return dict(samples=int(sel.sum()),
            reference_angle_range_deg=[float(np.min(angle[sel])), float(np.max(angle[sel]))],
            camera_rmse_cm=float(100*np.sqrt(np.mean(camera**2))),
            ekf_rmse_cm=float(100*np.sqrt(np.mean(ep**2))),
            camera_max_cm=float(100*camera.max()), ekf_max_cm=float(100*ep.max()),
            mean_ex_cm=float(100*ex.mean()), mean_ey_cm=float(100*ey.mean()),
            std_ey_cm=float(100*ey.std()), theta_rmse_deg=float(np.degrees(np.sqrt(np.mean(eth**2)))),
            theta_std_deg=float(np.degrees(eth.std())),
            w_peak_to_peak_rad_s=float(np.ptp(a['cmd_w'][sel])),
            saturation_pct=float(100*np.mean(a['absmc_controller_saturated'][sel] > .5)),
            Kh1_at_cap_pct=float(100*np.mean(a['absmc_Kh1_used'][sel] >= .025-1e-9)),
            Kh2_at_cap_pct=float(100*np.mean(a['absmc_Kh2_used'][sel] >= .08-1e-9)),
            negative_left_samples=int(np.sum(a['rpm_l_x10'][sel] < 0)),
            negative_right_samples=int(np.sum(a['rpm_r_x10'][sel] < 0)),
            camera_age_max_s=float(np.nanmax(a['camera_age_s'][sel])),
            robot_state_age_max_s=float(np.nanmax(a['robot_state_age_s'][sel])))

    entries = (root / 'SHA256SUMS_ALL.txt').read_text().splitlines()
    checksum_ok = all(hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
                      for digest, name in (line.split('  ', 1) for line in entries))
    report = dict(run_dir=str(root), profile=manifest['motion_spec']['profile'],
        status=manifest['status'], final_stop_check=manifest['final_stop_check'],
        sha256_all_valid=checksum_ok,
        phase_origin='first finite controller diagnostic after settling',
        steady_360_700_complete=bool(np.any(active & (angle <= 360))
                                    and np.any(active & (angle >= 700))),
        steady_360_700=metrics((angle >= 360) & (angle <= 700)),
        first_lap_0_360=metrics((angle >= 0) & (angle < 360)),
        active_all=metrics(np.ones(len(rows), dtype=bool)),
        notes=['Camera feeds EKF; it is not independent ground truth.',
               'A few boundary samples do not constitute the full 360–700 degree steady window.',
               'Camera error pairs cached camera and reference samples at logger times.',
               'Cap percentages here refer to the unchanged V4 profile.'])
    output.mkdir(parents=True, exist_ok=True)
    (output/'metrics.json').write_text(json.dumps(report, indent=2)+'\n')
    os.environ.setdefault('MPLCONFIGDIR', '/tmp/hoang_circle_matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for label, x, y, style in [('Reference','desired_x','desired_y','k--'),
                              ('Camera','camera_x','camera_y','-'), ('EKF','odom_x','odom_y','-')]:
        axes[0,0].plot(a[x][active], a[y][active], style, label=label)
    axes[0,0].axis('equal'); axes[0,0].legend(); axes[0,0].set(xlabel='x (m)', ylabel='y (m)')
    for key, label in [('error_ex','e_x'), ('error_ey','e_y')]:
        axes[0,1].plot(angle[active], 100*a[key][active], label=label)
    axes[0,1].legend(); axes[0,1].set(ylabel='Position error (cm)')
    axes[1,0].plot(angle[active], np.degrees(a['error_etheta'][active]))
    axes[1,0].set(ylabel='Heading error (deg)')
    for key, label in [('absmc_Kh1_used','Kh1'),('absmc_Kh2_used','Kh2')]:
        axes[1,1].plot(angle[active], a[key][active], label=label)
    axes[1,1].legend(); axes[1,1].set(ylabel='Adaptive gain')
    for ax in [axes[0,1], axes[1,0], axes[1,1]]:
        ax.set(xlabel='Reference angle (deg)')
    for ax in axes.flat:
        ax.grid(alpha=.3)
    fig.suptitle(root.name)
    fig.tight_layout(); fig.savefig(output/'circle.png', dpi=160)
    fig.savefig(output/'circle.pdf'); plt.close(fig)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw_run', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.raw_run, args.output), indent=2))
