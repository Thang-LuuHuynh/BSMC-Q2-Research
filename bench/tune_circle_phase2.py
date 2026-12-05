#!/usr/bin/env python3
"""Offline follow-up after the Hoang payload pilots. No ROS nodes or serial IO."""
import csv
import hashlib
import importlib.util
import json
import math
import sys
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT/'info/Paper1-main/Paper1-main/src/amr_control'
sys.path.insert(0, str(PKG))
from amr_control.absmc_controller import COMMISSIONING_PROFILES

spec = importlib.util.spec_from_file_location('hoang_screen', ROOT/'bench/v5_gain_screen.py')
screen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = screen
spec.loader.exec_module(screen)
screen.CERT_DIR = ROOT/'00_PROJECT/02_Q2_Development/absmc_hw_integration'
base = COMMISSIONING_PROFILES['circle_v4_servo_matched']
CANDIDATES = {
    'baseline_v4': base,
    'candidate_existing_nominal_v1': replace(base, k1=.30, k2=10., k3=2.8),
    'candidate_nominal_v2': replace(base, k1=.32, k2=10., k3=2.8),
    'retain_k1_lateral10': replace(base, k2=10., k3=2.8),
    'retain_k1_lateral8': replace(base, k2=8., k3=2.4),
}


def recorded_diagnostic(root):
    path, = root.glob('circle/*/*.csv')
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    keys = ['t','desired_yaw','cmd_v','cmd_w','error_ex','error_ey','error_etheta',
            'absmc_diag_stamp','absmc_v_raw','absmc_w_raw','absmc_Kh1_used',
            'absmc_Kh2_used','rpm_l_x10','rpm_r_x10']
    a = {k:np.array([float(r[k] or 'nan') for r in rows]) for k in keys}
    finite = np.isfinite(a['desired_yaw'])
    angle = np.full(len(rows),np.nan)
    angle[finite] = np.degrees(np.unwrap(a['desired_yaw'][finite])
                               - a['desired_yaw'][finite][0])
    active = (a['cmd_v'] > .005) & np.isfinite(a['absmc_diag_stamp'])
    error = np.hypot(a['error_ex'],a['error_ey'])
    early = active & (angle < 30)
    late = active & (angle >= 90) & (angle < 340)
    t0 = float(a['t'][np.flatnonzero(active)[0]])
    moving = active & (np.maximum(np.abs(a['rpm_l_x10']),np.abs(a['rpm_r_x10'])) >= 50)
    motion_time = float(a['t'][np.flatnonzero(moving)[0]]-t0) if moving.any() else None
    out = dict(raw_csv=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               tracking_peak_before_30deg_cm=float(100*error[early].max()),
               apparent_rpm_5rpm_onset_after_positive_command_s=motion_time,
               tracking_rmse_90_340_cm=(float(100*np.sqrt(np.mean(error[late]**2)))
                                        if late.any() else None),
               mean_ey_90_340_cm=float(100*a['error_ey'][late].mean()) if late.any() else None)
    idx = np.flatnonzero(active)
    _, unique = np.unique(a['absmc_diag_stamp'][idx],return_index=True)
    idx = idx[np.sort(unique)]
    ex, ey, eth, kh1, kh2 = (a[k][idx] for k in
                            ['error_ex','error_ey','error_etheta','absmc_Kh1_used','absmc_Kh2_used'])
    sat1 = np.clip(ex/base.phi1,-1,1)
    old_sat2 = np.clip((np.sin(eth)+base.mu*base.k2*ey*np.cos(eth))/base.phi2,-1,1)
    # Infer feedforward from the logged baseline law for an instantaneous
    # frozen-state comparison only. This is not independent system identification.
    inferred_vd = (a['absmc_v_raw'][idx]-base.k1*ex-kh1*sat1)/np.cos(eth)
    vd = np.clip(inferred_vd,0,.108)
    replay = {}
    for name,g in CANDIDATES.items():
        sat2 = np.clip((np.sin(eth)+g.mu*g.k2*ey*np.cos(eth))/g.phi2,-1,1)
        v = a['absmc_v_raw'][idx]+(g.k1-base.k1)*ex
        w = (a['absmc_w_raw'][idx]+vd*((g.k2-base.k2)*ey+(g.k3-base.k3)*np.sin(eth))
             + kh2*(sat2-old_sat2))
        replay[name]=dict(unique_logged_diagnostics=len(idx),
                          raw_v_min_max=[float(v.min()),float(v.max())],
                          raw_w_min_max=[float(w.min()),float(w.max())],
                          raw_clip_requests=int(np.sum((v<0)|(v>.18)|(np.abs(w)>.80))),
                          raw_wheel_reversal_requests=int(np.sum(v-.085*np.abs(w)<-1e-9)),
                          mean_w_change_rad_s=float(np.mean(w-a['absmc_w_raw'][idx])))
    out['frozen_state_counterfactual']=replay
    out['inferred_vd_outside_nominal_range_over_1mmps_samples']=int(np.sum(
        (inferred_vd<-.001)|(inferred_vd>.109)))
    return out


def main():
    # Illustrative C/R1.3 parameters: payload COM inertia interpolated between
    # existing 1.0/1.5 values, not measured; negative d is a model proxy only.
    screen.PAYLOAD_J[1.3] = screen.PAYLOAD_J[1.] + .6*(screen.PAYLOAD_J[1.5]-screen.PAYLOAD_J[1.])
    screen.LOADS['C1.3_proxy'] = dict(dm=1.3,d=0.,Dv=.012,Dw=.062)
    screen.LOADS['R1.3_proxy'] = dict(dm=1.3,d=-.05,Dv=.011,Dw=.067)
    seeds = [11,22,33,44,55]
    models = {}
    for name,g in CANDIDATES.items():
        g.validate()
        values = {}
        for load in ['N','C1.3_proxy','R1.3_proxy']:
            rows=[asdict(screen.simulate(g,load,sd)) for sd in seeds]
            values[load]=dict(
                rmse_state_mean_cm=float(100*np.mean([r['rmse_sim_m'] for r in rows])),
                rmse_state_worst_cm=float(100*max(r['rmse_sim_m'] for r in rows)),
                heading_rmse_mean_deg=float(np.mean([r['rmse_eth_deg'] for r in rows])),
                maximum_clipping_pct=float(max(r['sat_pct'] for r in rows)),
                negative_wheel_samples=sum(r['neg_wheel_samples'] for r in rows),
                mean_ey_cm=float(np.mean([r['mean_ey_cm'] for r in rows])),
                rows=rows)
        models[name]=dict(gains=asdict(g),loads=values)
    ids=['20261205_104702_circle_N_absmc_v4_2lap',
         '20261205_105844_circle_N_v4_repeat_gui_2lap',
         '20261205_110409_circle_N_v4_repeat3_gui_2lap',
         '20261205_115641_circle_C1p3_v4_gui_1lap',
         '20261205_120640_circle_R1p3_v4_gui_1lap']
    result=dict(no_hardware_motion=True,baseline_profile_unchanged=True,
                seeds=seeds, reduced_model=models,
                recorded_diagnostics={name:recorded_diagnostic(Path.home()/'exp_logs'/name)
                                      for name in ids},
                assumptions=dict(base_mass_nominal_kg=screen.M0,
                                 payload_1p3_com_inertia_assumed=screen.PAYLOAD_J[1.3]),
                limitations=[
                    'No measured candidate closed-loop result; no gain deployed.',
                    'Model metrics use 360–700 degrees and cannot establish startup improvement.',
                    'Model lacks slip/caster/deadzone/firmware PI effects and does not reproduce forward-load failures.',
                    'C/R1.3 model inertia and disturbances are assumptions, not identified from these runs.',
                    'Frozen-state replay holds recorded errors and adaptive gains; it predicts neither future adaptation nor tracking.',
                    'RPM onset is a logged threshold crossing, not a measured causal actuator deadtime.',
                    'Conditional nominal certificate from existing candidate is not a hardware guarantee or a payload certificate.'])
    out=ROOT/'reports/hoang_circle_20261205/tuning_phase2';out.mkdir(parents=True,exist_ok=True)
    (out/'offline_followup.json').write_text(json.dumps(result,indent=2)+'\n')
    for name,m in models.items():
        print(name,{load:round(v['rmse_state_mean_cm'],4) for load,v in m['loads'].items()})
    for name,m in result['recorded_diagnostics'].items():
        print(name,'early peak cm',round(m['tracking_peak_before_30deg_cm'],3),
              'RPM onset s',m['apparent_rpm_5rpm_onset_after_positive_command_s'],
              'late ey cm',m['mean_ey_90_340_cm'])


if __name__=='__main__':
    main()
