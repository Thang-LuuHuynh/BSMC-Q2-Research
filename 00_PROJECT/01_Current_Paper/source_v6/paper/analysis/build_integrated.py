"""Recompute archived data; never synthesize trials or change the source logs."""
from pathlib import Path
import sys,json,shutil,hashlib
P=Path(__file__).resolve().parents[1]; R=P.parent; W=R.parent
OLD=W/'revision_20261019'; SRC=OLD/'inputs/bsmc'
sys.path.insert(0,str(OLD/'tools/pydeps'))
import numpy as np
import pandas as pd
import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
F=P/'figures';T=P/'tables';A=R/'audit'
CT=['Backstepping','SMC','BSMC']; PATHS=['circle','square','eight']
CASES=['nominal','centered_0p5kg','centered_1p0kg','centered_1p5kg','offset_0p5kg','offset_1p0kg','offset_1p5kg']
EC=['nominal','m0p5_center','m1p0_center','m1p5_center','m0p5_offset_5cm','m1p0_offset_5cm','m1p5_offset_5cm']
IDS=['N','C0.5','C1.0','C1.5','E0.5','E1.0','E1.5']
COL={'Backstepping':'#0072B2','SMC':'#D55E00','BSMC':'#009E73'}
ST={'Backstepping':'--','SMC':':','BSMC':'-'}
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman'],'font.size':9,'axes.titlesize':10,'legend.fontsize':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'lines.linewidth':.85})
def save(fig,name):
 fig.savefig(F/(name+'.pdf'),bbox_inches='tight',pad_inches=.04)
 fig.savefig(F/(name+'.png'),bbox_inches='tight',pad_inches=.04,dpi=180);plt.close(fig)
def val(g,k):return np.asarray(g[k]).squeeze()
def txt(g,k):return ''.join(chr(int(c)) for c in val(g,k).flatten())
def grid(ax):ax.grid(alpha=.2,lw=.5)
def loadrun(g):return {k:val(g,k) for k in ['t','x','y','ex','ey','etheta','ep','vcmd','wcmd']}
legacy={};refs={};checks=[]
acc=pd.read_csv(SRC/'simulation_results/tables/table_tracking_accuracy_single_seed.csv')
eff=pd.read_csv(SRC/'simulation_results/tables/table_control_effort_single_seed.csv')
with h5py.File(SRC/'single_seed_results/raw/single_seed_simulation_results.mat','r') as f:
 for rf in f['rawData/runs'][()].flatten():
  g=f[rf];scenario=txt(g,'scenario');ct=txt(g,'controller');r=loadrun(g);legacy[scenario,ct]=r
  mask=r['t']>=5;row=acc[(acc.Trajectory==scenario)&(acc.Controller==ct)].iloc[0]
  delta=abs(100*np.sqrt(np.mean(r['ep'][mask]**2))-row.RMSE_cm);assert delta<1e-9
  checks.append({'scenario':scenario,'controller':ct,'rmse_difference_cm':float(delta)})
 for rf in f['rawData/references'][()].flatten():
  g=f[rf];refs[txt(g,'kind')]={k:val(g,k) for k in ['t','x','y','theta','v','w']}
 # Export all nested settings for reproducibility.
 def serial(g):
  return {k:serial(g[k]) if isinstance(g[k],h5py.Group) else np.asarray(g[k]).tolist() for k in g if k not in ['controllerNames','scenarioNames','trajectoryNames']}
 (A/'legacy_config.json').write_text(json.dumps(serial(f['cfg']),indent=2))

fig,axes=plt.subplots(4,3,figsize=(7.05,7.0),layout='constrained')
for j,path in enumerate(PATHS):
 ax=axes[0,j];ref=refs[path]
 ax.plot(ref['x'],ref['y'],'k--',lw=.7,label='Reference')
 for ct in CT:
  r=legacy[path,ct];ax.plot(r['x'],r['y'],ST[ct],color=COL[ct],label=ct)
  for i,k in enumerate(['ex','ey','etheta'],1):
   aa=axes[i,j];aa.plot(r['t'],r[k]*(180/np.pi if k=='etheta' else 100),ST[ct],color=COL[ct]);grid(aa)
   aa.set_xlabel('Time (s)');aa.set_ylabel(['','$e_x$ (cm)','$e_y$ (cm)',r'$e_\theta$ (deg)'][i]);aa.set_xlim(0,r['t'][-1])
 ax.set_aspect('equal');grid(ax);ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.set_title(['(a) Circle','(b) Square','(c) Figure-eight'][j])
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='outside upper center',ncol=4,frameon=False)
save(fig,'legacy_sim_tracking')
fig,axes=plt.subplots(2,3,figsize=(7.05,3.6),layout='constrained')
for j,path in enumerate(PATHS):
 for ct in CT:
  r=legacy[path,ct]
  for i,k in enumerate(['vcmd','wcmd']):axes[i,j].plot(r['t'],r[k],ST[ct],color=COL[ct],label=ct)
 for i in range(2):
  ax=axes[i,j];grid(ax);ax.set_xlabel('Time (s)');ax.set_ylabel(['$v_{cmd}$ (m/s)',r'$\omega_{cmd}$ (rad/s)'][i]);ax.set_xlim(0,r['t'][-1])
 axes[0,j].set_title(['Circle','Square','Figure-eight'][j])
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='outside upper center',ncol=3,frameon=False);save(fig,'legacy_sim_commands')
merged=acc.merge(eff,on=['Trajectory','Controller','Seed']);merged.to_csv(T/'legacy_simulation_metrics.csv',index=False)
lines=[]
for path in PATHS:
 for ct in CT:
  rr=merged[(merged.Trajectory==path)&(merged.Controller==ct)].iloc[0]
  values=[rr.RMSE_cm,rr.MaxError_cm,rr.HeadingRMSE_deg,rr.IAE_m_s,rr.ISE_m2_s,rr.TVw_per_s]
  lines.append(path.title()+' & '+ct+' & '+' & '.join(f'{v:.4f}' if k==4 else f'{v:.3f}' for k,v in enumerate(values))+r' \\')
 lines.append(r'\addlinespace')
(T/'legacy_simulation_rows.tex').write_text('\n'.join(lines))
oldexp=SRC/'paper_experimental_20260726_overleaf/paper_experimental_20260726'
(F/'legacy').mkdir(exist_ok=True)
for path in PATHS:
 for kind in ['trajectory','errors','commands']:
  src=oldexp/f'figures/experimental/{path}_nominal/{path}_three_controller_{kind}.pdf'
  shutil.copy2(src,F/f'legacy/{path}_{kind}.pdf')
for yaw in ['yaw0','yaw90']:
 for kind in ['disturbance_recovery','disturbance_trajectory']:
  shutil.copy2(oldexp/f'figures/experimental/disturbance_{yaw}/circle_three_controller_{kind}.pdf',F/f'legacy/{yaw}_{kind}.pdf')
rows=[]
for path,file in zip(PATHS,['circle_nominal_metrics.csv','square_selected_metrics.csv','eight_nominal_metrics.csv']):
 df=pd.read_csv(oldexp/'data'/file);df.to_csv(T/('legacy_'+file),index=False)
 for ct in CT:
  rr=df[df.controller==ct].iloc[0];label=ct+(r'$^\dagger$' if path=='square' and ct=='SMC' else '')
  rows.append(f'{path.title()} & {label} & {100*rr.position_rmse_m:.2f} & {rr.heading_rmse_deg:.2f}'+r' \\')
 rows.append(r'\addlinespace')
(T/'legacy_hardware_rows.tex').write_text('\n'.join(rows))

# Startup metrics use a common 0--10 s horizon, with endpoints interpolated
# only across adjacent valid samples. No excluded interval is bridged.
runs={};sources=[]
with h5py.File(W/'matlab_sim/payload_results/robustness_results.mat','r') as f:
 for ci,ct in enumerate(CT):
  for si,case in enumerate(CASES):
   r=loadrun(f[f['runs'][ci,si,0]]);r['valid']=np.ones(len(r['t']),bool);runs['Simulation',case,ct]=r
for si,case in enumerate(EC):
 for sp in (OLD/'inputs/payload/set01'/case).glob('*_summary.json'):
  s=json.loads(sp.read_text());cp=sp.with_name(sp.name.replace('_summary.json','.csv'));df=pd.read_csv(cp)
  moving=np.isfinite(df.cmd_v)&(np.abs(df.cmd_v)>.005);t0=float(df.t[moving].iloc[0])
  valid=np.isfinite(df[['camera_error_ex','camera_error_ey','camera_error_etheta','camera_age_s']]).all(axis=1)&(df.camera_age_s<=.30)
  runs['Hardware',CASES[si],s['controller']]={'t':df.t.to_numpy()-t0,'ep':np.hypot(df.camera_error_ex,df.camera_error_ey).to_numpy(),'etheta':df.camera_error_etheta.to_numpy(),'valid':valid.to_numpy()}
  sources.append({'source':str(cp.relative_to(W)),'sha256':hashlib.sha256(cp.read_bytes()).hexdigest()})
def startup(r):
 t=r['t'];ep=r['ep'];valid=r['valid'];keep=(t>=0)&(t<=10)&valid
 integ=0.;ise=0.;cover=0.;within=0.
 for i in np.flatnonzero(valid[:-1]&valid[1:]&(np.diff(t)>0)&(np.diff(t)<=.1)&(t[:-1]<10)&(t[1:]>0)):
  a=max(t[i],0);b=min(t[i+1],10);dt=b-a
  ea,eb=np.interp([a,b],t[i:i+2],ep[i:i+2]);integ+=dt*(ea+eb)/2;ise+=dt*(ea*ea+eb*eb)/2;cover+=dt
  # Time fraction below the 5-cm band under linear interpolation.
  if max(ea,eb)<=.05: within+=dt
  elif min(ea,eb)<.05: within+=dt*(.05-min(ea,eb))/abs(eb-ea)
 assert cover>=9.5,cover
 ts=np.nan
 for i in np.flatnonzero(keep&(t>=2)&(t<=9)):
  tail=(t>=t[i])&(t<=10)
  if valid[tail].all() and ep[tail].max()<=.05 and np.diff(t[tail]).max()<=.1:
   ts=t[i];break
 if cover<9.95:ts=np.nan
 return {'Initial_cm':100*ep[np.flatnonzero(keep)[0]],'Peak10_cm':100*ep[keep].max(),'IAE10_m_s':integ,'ISE10_m2_s':ise,'P5_pct':100*within/cover,'T5_s':ts,'Coverage_s':cover}
records=[]
for (domain,case,ct),r in runs.items():records.append({'Domain':domain,'Case':case,'ID':IDS[CASES.index(case)],'Controller':ct,**startup(r)})
startupdf=pd.DataFrame(records);startupdf.to_csv(T/'startup_metrics.csv',index=False)
for domain in ['Simulation','Hardware']:
 lines=[]
 for case,ident in zip(CASES,IDS):
  for ct in CT:
   rr=startupdf[(startupdf.Domain==domain)&(startupdf.Case==case)&(startupdf.Controller==ct)].iloc[0]
   ts=('ND' if rr.Coverage_s<9.95 else 'NR') if pd.isna(rr.T5_s) else f'{rr.T5_s+1e-9:.2f}'
   label=r'\smch' if domain=='Hardware' and ct=='SMC' else ct
   lines.append(f'{ident} & {label} & {rr.Initial_cm:.2f} & {rr.Peak10_cm:.2f} & {rr.IAE10_m_s:.3f} & {rr.P5_pct:.1f} & {ts}'+r' \\')
  lines.append(r'\addlinespace[1pt]')
 (T/('startup_'+domain.lower()+'_rows.tex')).write_text('\n'.join(lines))
fig,axes=plt.subplots(2,4,figsize=(7.05,4.0),layout='constrained')
for i,domain in enumerate(['Simulation','Hardware']):
 for j,si in enumerate([0,2,3,6]):
  ax=axes[i,j]
  for ct in CT:
   r=runs[domain,CASES[si],ct];m=(r['t']>=0)&(r['t']<=10)&r['valid'];ax.plot(r['t'][m],100*r['ep'][m],ST[ct],color=COL[ct],label=ct)
  ax.axhline(5,color='#777',lw=.65,ls='--');ax.axvspan(0,2,color='#ddd',alpha=.35)
  ax.set_title(f'{domain}: {IDS[si]}',fontsize=9);ax.set_xlim(0,10);ax.set_xticks([0,5,10]);ax.set_xlabel('Time (s)');ax.set_ylabel('Error (cm)');grid(ax)
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='outside upper center',ncol=3,frameon=False);save(fig,'startup_comparison')
(A/'integrated_data_audit.json').write_text(json.dumps({'legacy_checks':checks,'payload_sources':sources,'startup_rows':len(records),'startup_minimum_coverage_s':float(startupdf.Coverage_s.min()),'load_protocol':'Fixed payload before each run; no within-run load step.'},indent=2))
lines=[]
for case,ident in zip(CASES,IDS):
 for ct in CT:
  values=[]
  for domain in ['Simulation','Hardware']:
   rr=startupdf[(startupdf.Domain==domain)&(startupdf.Case==case)&(startupdf.Controller==ct)].iloc[0]
   ts=('ND' if rr.Coverage_s<9.95 else 'NR') if pd.isna(rr.T5_s) else f'{rr.T5_s+1e-9:.2f}'
   values.extend([f'{rr.Peak10_cm:.2f}',f'{rr.IAE10_m_s:.3f}',ts])
  lines.append(ident+' & '+ct+' & '+' & '.join(values)+r' \\')
 lines.append(r'\addlinespace[2pt]')
(T/'startup_combined_rows.tex').write_text('\n'.join(lines))
print(startupdf.round(3).to_string(index=False))
print('Saved 42 startup metric rows, 15 legacy checks, and integrated figures.')
