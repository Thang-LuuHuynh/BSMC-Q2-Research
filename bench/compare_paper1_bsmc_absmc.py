#!/usr/bin/env python3
"""Read historical Paper1 BSMC and current ABSMC logs; never start ROS/hardware."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
PAPER1 = Path('/home/hoang/Paper1/Paper1-main')
OUT = ROOT/'reports/hoang_circle_20261205/absmc_vs_bsmc'


def analyze(path, controller, condition, status, parameters=None):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    keys = ['t', 'desired_x', 'desired_y', 'desired_yaw', 'camera_x', 'camera_y',
            'camera_yaw', 'camera_age_s', 'odom_x', 'odom_y', 'odom_yaw', 'cmd_v', 'cmd_w']
    a = {k: np.array([float(r.get(k) or 'nan') for r in rows]) for k in keys}
    valid = np.isfinite(a['desired_yaw'])
    angle = np.full(len(rows), np.nan)
    angle[valid] = np.degrees(np.unwrap(a['desired_yaw'][valid])
                              - a['desired_yaw'][valid][0])
    active = (a['cmd_v'] > .005) & (a['camera_age_s'] >= 0) & (a['camera_age_s'] <= .3)
    for k in keys:
        active &= np.isfinite(a[k])
    cam_error = np.hypot(a['camera_x']-a['desired_x'], a['camera_y']-a['desired_y'])
    ekf_error = np.hypot(a['odom_x']-a['desired_x'], a['odom_y']-a['desired_y'])
    heading = np.arctan2(np.sin(a['desired_yaw']-a['camera_yaw']),
                         np.cos(a['desired_yaw']-a['camera_yaw']))

    def metrics(lo, hi):
        s = active & (angle >= lo) & (angle < hi)
        if not s.any():
            return dict(samples=0, window_complete=False)
        # Allow one 25 Hz phase step at each boundary, but never call an
        # aborted trajectory a completed lap even if it approaches the end.
        complete = (status == 'finished' and angle[s].min() <= lo+.5
                    and angle[s].max() >= hi-.5)
        return dict(samples=int(s.sum()), window_complete=bool(complete),
                    angle_range_deg=[float(angle[s].min()), float(angle[s].max())],
                    camera_rmse_cm=float(100*np.sqrt(np.mean(cam_error[s]**2))),
                    ekf_rmse_cm=float(100*np.sqrt(np.mean(ekf_error[s]**2))),
                    camera_max_cm=float(100*cam_error[s].max()),
                    ekf_max_cm=float(100*ekf_error[s].max()),
                    camera_heading_rmse_deg=float(np.degrees(np.sqrt(np.mean(heading[s]**2)))),
                    cmd_w_peak_to_peak_rad_s=float(np.ptp(a['cmd_w'][s])))

    report = dict(controller=controller, condition=condition, status=status,
                  csv=str(path), csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  historical_parameters=parameters,
                  first_lap_0_360=metrics(0, 360), steady_360_700=metrics(360, 700),
                  max_reference_angle_deg=float(np.nanmax(angle)))
    return report, (angle, cam_error, active)


def main():
    reports, curves = [], []
    base = PAPER1/'paper_runs/payload_circle/set01'
    manifest_path = base/'payload_experiment_manifest.json'
    manifest = json.loads(manifest_path.read_text())
    for run in manifest['runs']:
        if run['controller'] != 'bsmc':
            continue
        case = run['condition']['case_id']
        paths = list((base/case).glob('*_BSMC_*.csv'))
        if len(paths) != 1:
            raise ValueError(f'Expected exactly one BSMC CSV in {case}')
        path = paths[0]
        summary = json.loads(path.with_name(path.stem+'_summary.json').read_text())
        report, curve = analyze(path, 'BSMC', run['condition'],
                                'finished' if run['return_code'] == 0 and summary['valid'] else 'invalid',
                                summary['parameters'])
        report['historical_summary_camera_rmse_cm'] = 100*summary['camera_rmse_position_m']
        reports.append(report)
        if case == 'nominal':
            curves.append(('BSMC historical N', curve))
    ids = ['20261205_104702_circle_N_absmc_v4_2lap',
           '20261205_105844_circle_N_v4_repeat_gui_2lap',
           '20261205_110409_circle_N_v4_repeat3_gui_2lap',
           '20261205_115641_circle_C1p3_v4_gui_1lap',
           '20261205_120346_circle_E1p3_v4_gui_1lap',
           '20261205_120640_circle_R1p3_v4_gui_1lap']
    for name in ids:
        root = Path.home()/'exp_logs'/name
        m = json.loads((root/'session_manifest.json').read_text())
        paths = list(root.glob('circle/*/*.csv'))
        if len(paths) != 1:
            raise ValueError('Expected one ABSMC CSV')
        is_n = '_circle_N_' in name
        condition = dict(case_id='N' if is_n else m['configuration'],
                         payload_mass_kg=0 if is_n else m['payload_mass_kg_nominal'],
                         payload_offset_x_m=0 if is_n else m['payload_offset_x_m'],
                         base_mass_kg=None, independently_weighed=False)
        report, curve = analyze(paths[0], 'ABSMC', condition, m['status'])
        report['run_dir'] = str(root)
        reports.append(report)
        if is_n:
            curves.append((f'ABSMC N {len(curves)}', curve))
    OUT.mkdir(parents=True, exist_ok=True)
    result = dict(method='Same cached-pose Euclidean errors, positive cmd_v > .005, '
                         'camera publication age 0–.3 s, finite pose/command samples; '
                         'reference angle unwrapped from first finite desired yaw.',
                  selection='All seven BSMC runs in Oct10 payload manifest, three current '
                            'ABSMC N repeats, and latest 1.3kg center/forward/rear tests.',
                  historical_manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                  runs=reports,
                  limitations=['Historical and current campaigns are not matched experiments.',
                               'Historical base mass metadata is 1.55kg; current base mass was not weighed.',
                               'No historical 1.3kg or rear-offset run in selected payload campaign.',
                               'BSMC historical max_w=.85 versus current ABSMC .80; gains/compensators differ.',
                               'Historical calibration/firmware identity with current session is unverified.',
                               'Camera feeds EKF; it is not independent ground truth.',
                               'Historical full-run summary metrics use different windows; do not mix them.',
                               'Aborted first-lap metrics are partial and must not be ranked against full laps.'])
    (OUT/'historical_comparison.json').write_text(json.dumps(result, indent=2)+'\n')
    with (OUT/'historical_comparison.csv').open('w', newline='') as stream:
        fields = ['controller','case','window','complete','camera_rmse_cm','ekf_rmse_cm',
                  'camera_heading_rmse_deg','csv']
        writer = csv.DictWriter(stream, fields); writer.writeheader()
        for r in reports:
            for window in ['first_lap_0_360','steady_360_700']:
                m = r[window]
                writer.writerow(dict(controller=r['controller'], case=r['condition']['case_id'],
                                     window=window,complete=m['window_complete'],csv=r['csv'],
                                     **{k:m.get(k) for k in fields[4:7]}))
    import os
    os.environ.setdefault('MPLCONFIGDIR','/tmp/hoang_circle_matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10,4.5))
    for label, (angle, error, active) in curves:
        s = active & (angle >= 0) & (angle < 360)
        ax.plot(angle[s],100*error[s],label=label,linewidth=1.1)
    ax.set(xlabel='Reference angle (deg)',ylabel='Camera position error (cm)',
           title='Historical BSMC vs current ABSMC, nominal first lap (unmatched campaigns)')
    ax.legend(); ax.grid(alpha=.3);fig.tight_layout()
    fig.savefig(OUT/'nominal_first_lap.png',dpi=160);fig.savefig(OUT/'nominal_first_lap.pdf')
    plt.close(fig)
    for r in reports:
        print(r['controller'],r['condition']['case_id'],
              {w:{k:r[w].get(k) for k in ['window_complete','camera_rmse_cm','ekf_rmse_cm']}
               for w in ['first_lap_0_360','steady_360_700']})


if __name__ == '__main__':
    main()
