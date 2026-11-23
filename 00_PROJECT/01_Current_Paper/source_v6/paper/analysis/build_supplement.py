from pathlib import Path
import sys, json, shutil
ROOT=Path(__file__).resolve().parents[2];P=ROOT/'paper'
sys.path.insert(0,str(ROOT/'tools/pydeps'))
import pandas as pd
import numpy as np
import h5py
CT=['Backstepping','SMC','BSMC'];IDS=['N','C0.5','C1.0','C1.5','E0.5','E1.0','E1.5']
CASES=['nominal','centered_0p5kg','centered_1p0kg','centered_1p5kg','offset_0p5kg','offset_1p0kg','offset_1p5kg']
source=ROOT/'inputs/bsmc';oldexp=source/'paper_experimental_20260726_overleaf/paper_experimental_20260726'
sim=pd.read_csv(P/'tables/simulation_metrics.csv'); exp=pd.read_csv(P/'tables/hardware_metrics.csv')
legacy=pd.read_csv(source/'simulation_results/tables/table_tracking_accuracy_single_seed.csv')
activity=pd.read_csv(source/'simulation_results/tables/table_control_effort_single_seed.csv')
legacy=legacy.merge(activity,on=['Trajectory','Controller','Seed'])
robust=pd.read_csv(ROOT.parent/'matlab_sim/robustness_results/metrics.csv')

# Independently check archived auxiliary simulation values from their MAT histories.
checks=[]
with h5py.File(ROOT.parent/'matlab_sim/robustness_results/robustness_results.mat','r') as f:
    for rf in f['runs'][()].flatten():
        g=f[rf];t=np.asarray(g['t']).flatten();ep=np.asarray(g['ep']).flatten()
        ct=''.join(chr(int(x)) for x in np.asarray(g['controller']).flatten())
        scenario=''.join(chr(int(x)) for x in np.asarray(g['scenario']).flatten())
        path,case=scenario.split('_',1)
        rmse=100*np.sqrt(np.mean(ep[t>=5]**2))
        row=robust[(robust.Trajectory==path)&(robust.Case==case)&(robust.Controller==ct)]
        assert len(row)==1
        delta=abs(rmse-row.iloc[0].RMSE_cm);assert delta<1e-9
        checks.append({'scenario':scenario,'controller':ct,'rmse_abs_difference_cm':delta})
(ROOT/'audit/auxiliary_simulation_audit.json').write_text(json.dumps(checks,indent=2))

parts=[r'''\documentclass[10pt,a4paper]{article}
\usepackage[margin=18mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,booktabs,array,longtable,url,float}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}\lhead{DDWMR payload study}\rhead{Supplementary material}\cfoot{\thepage}
\setlength{\headheight}{13pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\graphicspath{{figures/}}
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\thefigure}{S\arabic{figure}}
\newcommand{\smch}{SMC\textsubscript{H}}
\begin{document}
\begin{center}
{\Large\bfseries Supplementary Material}\\[4pt]
{\large Research on Trajectory Tracking of a Differential-Drive Wheeled Mobile Robot\\
Using Backstepping Control with Sliding-Mode-Inspired Compensation}
\end{center}
\section*{S1. Data scope and audit}
The primary payload study contains seven conditions and three controllers in each of two domains: 21 saved numerical histories and 21 physical CSV runs. The numerical seed is 20260721. Each physical run requests three consecutive circular laps; there is one run per condition and controller. The run sequence is recorded in the supplied experiment manifest. Consecutive laps are not treated as independent repetitions.

All main-paper numerical metrics were recomputed from the saved MAT histories, and all physical RMSE values were recomputed from the raw CSVs using the original logger mask. The simulated SMC commands were also reconstructed from the stored estimated states and gains, with a maximum difference below $2\times10^{-16}$ in the command channels. These checks verify the saved outputs; they do not constitute a new simulation campaign or a rerun on hardware.

Simulation metrics use the true simulated pose at $t\ge5$\,s. Physical metrics retain finite camera-derived errors with camera age at most 0.30\,s, commanded speed magnitude above 0.005\,m/s, and time at least 5\,s after the first moving sample. No smoothing, phase optimization, or geometric scaling is used. The physical camera is also part of feedback and is not an independent ground-truth system.

The SMC-labelled hardware profile is denoted \smch\ in the main paper. Its logged nominal gains are zero, whereas the numerical SMC uses the reaching-law benchmark documented in the main paper. The label SMC in the physical figure legends follows the original logs and means \smch. Exact deployed \texttt{smc\_circle} source and some auxiliary parameters are absent from the supplied archive, so no full implementation-equivalence claim is made.

\section*{S2. Complete primary metrics}
Maximum position errors are evaluated with the same mask as RMSE. Angular-command activity is total variation per elapsed second. For physical data, activity uses adjacent moving command samples after startup, without bridging excluded intervals. These activity values depend on sampling and implementation and should not be compared directly with numerical values as a common mechanical effort measure.
\begin{table}[h]\centering\small
\caption{Complete numerical payload metrics. One seed; no repeat statistics.}
\begin{tabular}{llrrrr}\toprule
Case&Controller&Position RMSE&Maximum error&Heading RMSE&$A_\omega$\\
&&cm&cm&deg&rad/s$^2$\\\midrule
''']
for case,ident in zip(CASES,IDS):
    for ct in CT:
        r=sim[(sim.Case==case)&(sim.Controller==ct)].iloc[0]
        parts.append(f'{ident} & {ct} & {r.RMSE_cm:.3f} & {r.MaxError_cm:.3f} & {r.HeadingRMSE_deg:.3f} & {r.TVw_per_s:.3f}'+r'\\'+'\n')
    parts.append(r'\addlinespace[2pt]'+'\n')
parts.append(r'''\bottomrule\end{tabular}\end{table}
\clearpage
\begin{table}[h]\centering\small
\caption{Complete physical payload metrics. One three-lap run per cell.}
\begin{tabular}{llrrrrr}\toprule
Case&Controller&Retained samples&Position RMSE&Maximum error&Heading RMSE&$A_\omega$\\
&&&cm&cm&deg&rad/s$^2$\\\midrule
''')
for case,ident in zip(CASES,IDS):
    for ct in CT:
        r=exp[(exp.Case==case)&(exp.Controller==ct)].iloc[0];label=r'\smch' if ct=='SMC' else ct
        parts.append(f'{ident} & {label} & {int(r.N)} & {r.RMSE_cm:.3f} & {r.MaxError_cm:.3f} & {r.HeadingRMSE_deg:.3f} & {r.TVw_per_s:.4f}'+r'\\'+'\n')
    parts.append(r'\addlinespace[2pt]'+'\n')
parts.append(r'''\bottomrule\end{tabular}\end{table}
\subsection*{Inertia interpretation}
The numerical rectangle assumptions give a nonzero payload centroidal inertia even for centered loading. Physical metadata instead record a point-mass offset contribution and leave absolute robot inertia unknown. The additional $\Delta m d^2$ terms are 0.00125, 0.00250, and 0.00375\,kg\,m$^2$ for the three 5-cm offset loads. They must not be interpreted as measured total inertia. The combined center-of-mass offset is smaller than 5\,cm. The 3D robot rendering is structural illustration only; its estimated dimensions are not a calibrated mass-property model.

\subsection*{Evidence needed for a stronger hardware comparison}
Archive the exact deployed code and all auxiliary settings, identify real payload geometry and robot inertia, and collect independent repeated runs with randomized controller order and recorded battery and contact conditions. The observed unfavorable BSMC cases C1.0 and E1.0 remain part of the reported dataset. No run was discarded on the basis of controller ranking.
\clearpage
\section*{S3. Earlier numerical scenarios}
The following single-seed results are retained from the earlier simulation archive. They are separate from the seven-case payload design. The square has 2-m sides and a nominal straight speed of 0.10\,m/s, reduced near corners. The figure-eight is a rotated Lissajous curve with amplitudes 1.0 and 0.5\,m, rotation $-45^\circ$, and nominal arc-length speed 0.10\,m/s. Unlike a constant phase-rate parameterization, its speed is scheduled by path distance. Controller gains are trajectory-specific.
\begin{table}[h]\centering\small
\caption{Earlier nominal trajectory results, seed 20260721.}
\begin{tabular}{llrrrr}\toprule
Path&Controller&Position RMSE&Maximum error&Heading RMSE&$A_\omega$\\
&&cm&cm&deg&rad/s$^2$\\\midrule
''')
for path in ['circle','square','eight']:
    for ct in CT:
        r=legacy[(legacy.Trajectory==path)&(legacy.Controller==ct)].iloc[0]
        parts.append(f'{path.title()} & {ct} & {r.RMSE_cm:.3f} & {r.MaxError_cm:.3f} & {r.HeadingRMSE_deg:.3f} & {r.TVw_per_s:.3f}'+r'\\'+'\n')
    parts.append(r'\addlinespace'+'\n')
parts.append(r'''\bottomrule\end{tabular}\end{table}
BSMC has the lowest square and figure-eight position RMSE in this archive, but the highest figure-eight angular-command activity. This contradicts a universal claim that BSMC always minimizes command variation and is retained explicitly.
\begin{table}[h]\centering\small
\caption{Additional force/torque and parameter-uncertainty simulations. Position RMSE in cm.}
\begin{tabular}{llrrr}\toprule
Path&Scenario&Backstepping&SMC&BSMC\\\midrule
''')
for path in ['circle','eight']:
    for case,label in [('disturbance','Force/torque'),('uncertainty','Parameter uncertainty')]:
        values=[robust[(robust.Trajectory==path)&(robust.Case==case)&(robust.Controller==ct)].iloc[0].RMSE_cm for ct in CT]
        parts.append(path.title()+' & '+label+' & '+' & '.join(f'{v:.3f}' for v in values)+r'\\'+'\n')
parts.append(r'''\bottomrule\end{tabular}\end{table}
The force/torque scenario applies $-0.12$\,N longitudinally and $+0.003$\,N\,m in yaw over 20--30\,s. The uncertainty scenario reduces both servo bandwidths by 30\% and both command gains by 10\% relative to baseline. These archived results were checked against their saved MAT histories. The old single-load scenario is superseded by the explicit seven-case payload study and is not counted as an additional independent validation.

The earlier prescribed 0.15-m inward pose jump is a recovery test, not a matched contact-force experiment. For the nominal-yaw case, the Backstepping/SMC/BSMC peak position errors are 13.702/13.821/13.606\,cm, 10-s integrated errors are 0.629/0.787/0.608\,m\,s, and position recovery times are 5.125/6.480/5.025\,s. The criterion is $e_p\le5$\,cm for 1\,s. Position recovery does not imply simultaneous heading recovery. Dataset names containing yaw labels should not be read as measured contact conditions.
\clearpage
\section*{S4. Earlier physical pilots}
The earlier physical archive uses different run selections and protocols from the new payload campaign. These values are retained as context from the supplied exported metric tables; they are not pooled with the new nominal case, and no shared tuning or repeatability claim is made. The nominal circle contains five selected laps in each run. Figure-eight data are selected pilots. The square has unequal lap counts (Backstepping 2, BSMC 3, SMC 1), and the SMC square trace is a tuning pilot.
\begin{table}[h]\centering\small
\caption{Earlier selected physical trajectory runs.}
\begin{tabular}{llrr}\toprule
Path&Controller&Position RMSE (cm)&Heading RMSE (deg)\\\midrule
''')
for path,file in [('Circle','circle_nominal_metrics.csv'),('Figure-eight','eight_nominal_metrics.csv'),('Square','square_selected_metrics.csv')]:
    data=pd.read_csv(oldexp/'data'/file)
    for ct in CT:
        r=data[data.controller==ct].iloc[0];ctlabel=ct+(r'$^\dagger$' if path=='Square' and ct=='SMC' else '')
        parts.append(f'{path} & {ctlabel} & {100*r.position_rmse_m:.2f} & {r.heading_rmse_deg:.2f}'+r'\\'+'\n')
    parts.append(r'\addlinespace'+'\n')
parts.append(r'''\bottomrule\end{tabular}\\[2pt]
{\footnotesize $^\dagger$Tuning pilot; not a final ranking baseline.}
\end{table}
\begin{table}[h]\centering\small
\caption{Earlier manually applied pose-disturbance pilots.}
\begin{tabular}{llrrr}\toprule
Yaw condition&Controller&Peak increment (cm)&IAE$_{10}$ (m\,s)&Recovery (s)\\\midrule
''')
for yaw,file in [('Nominal yaw','disturbance_yaw0_metrics.csv'),('Approx. 90 deg','disturbance_yaw90_metrics.csv')]:
    data=pd.read_csv(oldexp/'data'/file)
    for ct in CT:
        r=data[data.controller==ct].iloc[0];rec='NR' if pd.isna(r.disturbance_recovery_s) else f'{r.disturbance_recovery_s:.2f}'
        parts.append(f'{yaw} & {ct} & {100*r.disturbance_peak_incremental_m:.2f} & {r.disturbance_iae10_m_s:.3f} & {rec}'+r'\\'+'\n')
parts.append(r'''\bottomrule\end{tabular}\end{table}
NR means the stated recovery criterion was not reached. Manual perturbations were not force matched; magnitudes differ. The approximately 90-degree SMC run was safety-censored. These pilots illustrate relocalization difficulty and are not evidence for a controlled disturbance-rejection ranking.

The earlier manuscript also reported median ESP-NOW inter-arrival intervals near 50\,ms, jitter of 22.7--36.6\,ms, and loss estimates of 2.36--5.88\%. Inter-arrival regularity is not one-way network latency. These legacy communication summaries are not used to explain controller differences in the payload campaign, which lacks a matched network experiment and complete sequence-based loss records.
''')

for ident,case in zip(IDS,CASES):
    desc='Unloaded nominal case' if ident=='N' else (f'Added mass {ident[1:]} kg, '+('centered' if ident[0]=='C' else '5 cm forward offset'))
    parts.append(r'\clearpage'+'\n'+r'\section*{S5.'+str(IDS.index(ident)+1)+'. '+ident+' --- '+desc+'}\n')
    parts.append('Left: one simulated lap. Right: one physical run with three requested laps. Simulation and hardware use different gains and pose sources; the physical SMC label means '+r'\smch. Full time histories include startup. No smoothing or phase correction is applied.'+'\n')
    parts.append(r'\begin{figure}[h]\centering\includegraphics[width=.98\textwidth]{detail_'+ident.replace('.','p')+r'.pdf}\caption{'+desc+r'. Top: path. Middle: position error. Bottom: angular command. Axis limits follow each dataset; numerical and physical time horizons differ.}\end{figure}'+'\n')
parts.append(r'\end{document}')
(P/'supplement.tex').write_text(''.join(parts).replace('[h]','[H]'),encoding='utf-8')
print('Supplement generated; auxiliary MAT checks:',len(checks))
