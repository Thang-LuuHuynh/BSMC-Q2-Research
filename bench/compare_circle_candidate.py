#!/usr/bin/env python3
"""Compare a finished Circle candidate with named baseline runs, read-only raw."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from analyze_hoang_circle import analyze, tracking_reference_angle


def extra_metrics(root):
    path, = root.glob('circle/*/*.csv')
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    keys=['desired_yaw','absmc_diag_stamp','cmd_v','cmd_w','error_ex','error_ey',
          'error_etheta','camera_x','camera_y','desired_x','desired_y']
    a={k:np.array([float(r[k] or 'nan') for r in rows]) for k in keys}
    phase=tracking_reference_angle(a['desired_yaw'],a['absmc_diag_stamp'])
    active=np.isfinite(a['absmc_diag_stamp']) & (a['cmd_v']>.005)
    early=active & (phase<30)
    late=active & (phase>=90) & (phase<340)
    out=dict(reference_last_deg=float(np.nanmax(phase)),
             tracking_peak_before30_cm=float(100*np.hypot(a['error_ex'][early],a['error_ey'][early]).max()),
             late_90_340=dict(mean_ey_cm=float(100*a['error_ey'][late].mean()),
                             std_ey_cm=float(100*a['error_ey'][late].std()),
                             ekf_rmse_cm=float(100*np.sqrt(np.mean(
                                 a['error_ex'][late]**2+a['error_ey'][late]**2))),
                             camera_rmse_cm=float(100*np.sqrt(np.mean(
                                 (a['camera_x'][late]-a['desired_x'][late])**2+
                                 (a['camera_y'][late]-a['desired_y'][late])**2))),
                             heading_rmse_deg=float(np.degrees(np.sqrt(np.mean(
                                 a['error_etheta'][late]**2))))))
    valid=np.isfinite(a['desired_yaw'])
    first_tracking=np.flatnonzero(valid & np.isfinite(a['absmc_diag_stamp']))[0]
    out['old_phase_settling_origin_bias_deg']=float(np.degrees(np.arctan2(
        np.sin(a['desired_yaw'][first_tracking]-a['desired_yaw'][valid][0]),
        np.cos(a['desired_yaw'][first_tracking]-a['desired_yaw'][valid][0]))))
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',required=True,type=Path)
    parser.add_argument('--baseline',required=True,nargs='+',type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
    baselines=[]
    for i,root in enumerate(args.baseline,1):
        metrics=analyze(root,out/'baseline_recomputed'/f'N{i}')
        assert metrics['status']=='finished' and metrics['sha256_all_valid']
        baselines.append(dict(metrics=metrics,extra=extra_metrics(root)))
    c=analyze(args.candidate,out)
    assert c['status']=='finished' and c['sha256_all_valid']
    candidate=dict(metrics=c,extra=extra_metrics(args.candidate))
    before={k:float(np.mean([b['metrics']['first_lap_0_360'][k] for b in baselines]))
            for k in ['camera_rmse_cm','ekf_rmse_cm','theta_rmse_deg','theta_std_deg',
                      'w_peak_to_peak_rad_s']}
    late={k:float(np.mean([b['extra']['late_90_340'][k] for b in baselines]))
          for k in candidate['extra']['late_90_340']}
    changes={k:100*(c['first_lap_0_360'][k]/before[k]-1) for k in before}
    result=dict(baselines=baselines,candidate=candidate,baseline_first_lap_mean=before,
                baseline_late_90_340_mean=late,candidate_relative_change_pct=changes,
                limitations=['One candidate run versus three earlier baselines, different Home and time.',
                             'Candidate retry uses local-only ROS after a no-arm multicast/camera failure.',
                             'Angle normalized at first finite controller diagnostic after settling for all runs.',
                             'No complete candidate 360–700-degree window; late 90–340 is exploratory.',
                             'Camera feeds EKF; no independent ground truth or statistical superiority claim.'])
    (out/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(baseline_first_lap_mean=before,candidate_first_lap=c['first_lap_0_360'],
                          baseline_late_mean=late,candidate_extra=candidate['extra'],
                          relative_change_pct=changes),indent=2))


if __name__=='__main__':
    main()
