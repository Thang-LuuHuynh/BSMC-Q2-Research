"""Audit supplied records and regenerate publication figures/tables. No simulation rerun."""
from pathlib import Path
import sys, json, hashlib, shutil
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/pydeps'))
import numpy as np
import pandas as pd
import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

PAPER=ROOT/'paper'; FIG=PAPER/'figures'; TAB=PAPER/'tables'; AUDIT=ROOT/'audit'
WORK=ROOT.parent
CASES=['nominal','centered_0p5kg','centered_1p0kg','centered_1p5kg','offset_0p5kg','offset_1p0kg','offset_1p5kg']
EXP_CASES=['nominal','m0p5_center','m1p0_center','m1p5_center','m0p5_offset_5cm','m1p0_offset_5cm','m1p5_offset_5cm']
IDS=['N','C0.5','C1.0','C1.5','E0.5','E1.0','E1.5']
CT=['Backstepping','SMC','BSMC']
COL={'Backstepping':'#0072B2','SMC':'#D55E00','BSMC':'#009E73'}
STYLE={'Backstepping':'--','SMC':':','BSMC':'-'}
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman'], 'font.size':9,
 'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'pdf.fonttype':42,
 'ps.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,
 'lines.linewidth':1.0,'savefig.dpi':200})

def save(fig,name):
    fig.savefig(FIG/(name+'.pdf'),bbox_inches='tight',pad_inches=.035)
    fig.savefig(FIG/(name+'.png'),bbox_inches='tight',pad_inches=.035)
    plt.close(fig)
def grid(ax): ax.grid(True,alpha=.20,lw=.5)
def val(g,k): return np.asarray(g[k]).squeeze()
def txt(ds): return ''.join(chr(int(c)) for c in np.asarray(ds).flatten())
def wrap(x): return np.arctan2(np.sin(x),np.cos(x))

sim=pd.read_csv(WORK/'matlab_sim/payload_results/metrics.csv')
params=pd.read_csv(WORK/'matlab_sim/payload_results/scenario_parameters.csv')
simruns={}; simchecks=[]; commandchecks=[]
with h5py.File(WORK/'matlab_sim/payload_results/robustness_results.mat','r') as f:
    refg=f[f['references'][0,0]]
    ref={k:val(refg,k) for k in ['t','x','y','theta','v','w']}
    cfg=f[f['configs'][0,0]]
    config={k:float(val(cfg,k)) for k in ['dt','controllerTs','actuatorTs','sensorTs','metricTransient','kv','kw','commandGainV','commandGainW']}
    gains={ct:{k:float(val(cfg['circle'][key],k)) for k in cfg['circle'][key]} for ct,key in zip(CT,['gainsBS','gainsSMC','gainsBSMC'])}
    for si,case in enumerate(CASES):
        for ci,ct in enumerate(CT):
            g=f[f['runs'][ci,si,0]]
            assert txt(g['controller'])==ct
            r={k:val(g,k) for k in ['t','x','y','theta','ex','ey','etheta','ep','vcmd','wcmd','estimate']}
            simruns[(case,ct)]=r
            mask=r['t']>=config['metricTransient']; t=r['t'][mask]
            result={'RMSE_cm':100*np.sqrt(np.mean(r['ep'][mask]**2)),
              'MaxError_cm':100*np.max(r['ep'][mask]), 'HeadingRMSE_deg':np.rad2deg(np.sqrt(np.mean(r['etheta'][mask]**2))),
              'TVw_per_s':np.abs(np.diff(r['wcmd'][mask])).sum()/(t[-1]-t[0])}
            row=sim[(sim.Case==case)&(sim.Controller==ct)].iloc[0]
            for k,v in result.items(): assert np.isclose(v,row[k],rtol=1e-10,atol=1e-10),(case,ct,k)
            simchecks.append({'case':case,'controller':ct,'maximum_metric_difference':max(abs(result[k]-row[k]) for k in result)})
            if ct=='SMC':
                # Determine the formula that generated the archived commands.
                idx=np.arange(0,len(r['t'])-1,round(config['controllerTs']/config['dt']))
                est=r['estimate']; dx=ref['x'][idx]-est[0,idx];dy=ref['y'][idx]-est[1,idx];th=est[2,idx]
                ex=np.cos(th)*dx+np.sin(th)*dy;ey=-np.sin(th)*dx+np.cos(th)*dy;eth=wrap(ref['theta'][idx]-th)
                gg=gains[ct];sw1=gg['Ks1_smc']*np.clip(ex/gg['phi1_smc'],-1,1)
                sw2=gg['Ks2_smc']*np.clip(wrap(eth+gg['lambda2']*ey)/gg['phi2_smc'],-1,1)
                den=1+gg['lambda2']*ex;den=np.where(np.abs(den)<.25,np.where(den<0,-.25,.25),den)
                w=(ref['w'][idx]+gg['lambda2']*ref['v'][idx]*np.sin(eth)+sw2)/den
                v=ref['v'][idx]*np.cos(eth)+w*ey+gg['lambda1']*ex+sw1
                err=max(np.max(np.abs(np.clip(w,-.85,.85)-r['wcmd'][idx])),np.max(np.abs(np.clip(v,0,.18)-r['vcmd'][idx])))
                commandchecks.append({'case':case,'max_abs_command_difference':float(err)})

exp_root=ROOT/'inputs/payload/set01'
expruns={}; rows=[]; auditrows=[]
for si,case in enumerate(EXP_CASES):
    summaries=list((exp_root/case).glob('*_summary.json')); assert len(summaries)==3
    for sp in summaries:
        s=json.loads(sp.read_text()); ct=s['controller']; cp=sp.with_name(sp.name.replace('_summary.json','.csv'))
        df=pd.read_csv(cp);t=df.t.to_numpy();v=df.cmd_v.to_numpy()
        moving=np.isfinite(v)&(np.abs(v)>.005); start=t[np.flatnonzero(moving)[0]]
        mask=moving&(t>=start+5)&np.isfinite(df[['camera_error_ex','camera_error_ey','camera_error_etheta']]).all(axis=1).to_numpy()
        ep=np.hypot(df.camera_error_ex,df.camera_error_ey).to_numpy()
        rmse=np.sqrt(np.mean(ep[mask]**2)); heading=np.rad2deg(np.sqrt(np.mean(df.camera_error_etheta.to_numpy()[mask]**2)))
        assert int(mask.sum())==s['n_metric']; assert abs(rmse-s['camera_rmse_position_m'])<1e-12
        assert abs(heading-s['camera_rmse_heading_deg'])<1e-10
        assert df.loc[mask,'camera_age_s'].max()<=.3+1e-9
        assert (df.payload_mass_kg==s['load_condition']['payload_mass_kg']).all()
        assert df.base_jz_kg_m2.isna().all() and df.total_jz_kg_m2.isna().all()
        finite=np.isfinite(df[['desired_x','desired_y','desired_yaw']]).all(axis=1).to_numpy()
        first=np.flatnonzero(finite)[0];x0=df.desired_x.iloc[first];y0=df.desired_y.iloc[first];th0=df.desired_yaw.iloc[first]
        def aligned(x,y):
            dx=x-x0;dy=y-y0
            return np.cos(th0)*dx+np.sin(th0)*dy,-np.sin(th0)*dx+np.cos(th0)*dy
        x,y=aligned(df.camera_x.to_numpy(),df.camera_y.to_numpy());xd,yd=aligned(df.desired_x.to_numpy(),df.desired_y.to_numpy())
        fresh=df.camera_age_s.to_numpy()<=.3; x[~fresh]=np.nan;y[~fresh]=np.nan
        r={'df':df,'t':t-start,'ep':ep,'mask':mask,'start':start,'x':x,'y':y,'xd':xd,'yd':yd,'summary':s}
        expruns[(CASES[si],ct)]=r
        commandmask=moving&(t>=start+5)&np.isfinite(df.cmd_w.to_numpy())
        pairs=commandmask[:-1]&commandmask[1:];duration=(np.diff(t)*pairs).sum()
        tv=np.sum(np.abs(np.diff(df.cmd_w.to_numpy()))[pairs])/duration
        rows.append({'Case':CASES[si],'ID':IDS[si],'Controller':ct,'RunID':s['run_id'],'N':int(mask.sum()),
          'RMSE_cm':100*rmse,'MaxError_cm':100*np.nanmax(ep[mask]),'HeadingRMSE_deg':heading,'TVw_per_s':tv,
          'RadialRMSE_cm':100*np.sqrt(np.nanmean((np.hypot(x[mask],y[mask]-1)-1)**2)),
          'MetricStart_s':float(t[mask][0]-start),'MetricEnd_s':float(t[mask][-1]-start)})
        auditrows.append({'case':case,'controller':ct,'csv':str(cp.relative_to(ROOT)),
          'sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),'rows':len(df),'n_metric':int(mask.sum()),
          'camera_max_age_s':float(df.loc[mask,'camera_age_s'].max()),'summary_rmse_abs_difference':abs(rmse-s['camera_rmse_position_m']),
          'logged_parameters':s['parameters'],'requested_laps':s['requested_laps']})
exp=pd.DataFrame(rows)
exp.to_csv(TAB/'hardware_metrics.csv',index=False);sim.to_csv(TAB/'simulation_metrics.csv',index=False);params.to_csv(TAB/'scenario_parameters.csv',index=False)
audit={'simulation_metrics':simchecks,'simulation_smc_command_check':commandchecks,'hardware':auditrows,'simulation_config':config,'simulation_gains':gains,
 'simulation_duration_s':float(ref['t'][-1]),'hardware_note':'One run of three requested laps per case/controller; laps are not independent repeats.'}
(AUDIT/'data_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')

def write_comparison(frame,metric1,metric2,filename):
    lines=[]
    for case,ident in zip(CASES,IDS):
        vals=[]
        for m in [metric1,metric2]:
            vv=[float(frame[(frame.Case==case)&(frame.Controller==ct)].iloc[0][m]) for ct in CT]
            for v in vv:
                s=f'{v:.2f}' if m!='TVw_per_s' else f'{v:.3f}'
                vals.append(r'\textbf{'+s+'}' if np.isclose(v,min(vv),rtol=0,atol=1e-10) else s)
        lines.append(ident+' & '+' & '.join(vals)+r' \\')
    (TAB/filename).write_text('\n'.join(lines)+'\n',encoding='utf-8')
write_comparison(sim,'RMSE_cm','TVw_per_s','simulation_rows.tex')
write_comparison(exp,'RMSE_cm','HeadingRMSE_deg','hardware_rows.tex')

fig,axes=plt.subplots(2,2,figsize=(7.0,3.65),layout='constrained')
for row,(frame,label) in enumerate([(sim,'Simulation'),(exp,'Hardware')]):
    for col,(indices,placement) in enumerate([([0,1,2,3],'Centered'),([0,4,5,6],'Offset 5 cm')]):
        ax=axes[row,col]
        for ct in CT:
            values=[frame[(frame.Case==CASES[i])&(frame.Controller==ct)].iloc[0].RMSE_cm for i in indices]
            ax.plot([0,.5,1,1.5],values,STYLE[ct],color=COL[ct],marker='o',ms=3.5,label=ct)
        ax.set_title(f'({"abcd"[2*row+col]}) {label}: {placement}')
        ax.set_xticks([0,.5,1,1.5]);ax.set_xlabel('Added mass (kg)');ax.set_ylabel('Position RMSE (cm)');grid(ax)
        ax.set_ylim(0,9 if row==0 else 25)
axes[0,0].legend(loc='upper left',framealpha=.95)
save(fig,'payload_rmse')

fig,axes=plt.subplots(2,3,figsize=(7,3.9),layout='constrained')
for col,si in enumerate([0,3,6]):
    case=CASES[si];ax=axes[0,col]
    for ct in CT:
        r=expruns[(case,ct)];m=(r['t']>=0)&(r['t']<=176)
        ax.plot(r['x'][m],r['y'][m],STYLE[ct],color=COL[ct],lw=.8,label=ct)
    rr=expruns[(case,'BSMC')];ax.plot(rr['xd'],rr['yd'],'k--',lw=.7,label='Reference')
    ax.set_aspect('equal');ax.set_xlim(-1.3,1.3);ax.set_ylim(-.25,2.3);ax.set_xlabel('Local x (m)');ax.set_ylabel('Local y (m)');grid(ax);ax.set_title(f'({"abc"[col]}) {IDS[si]}: measured path')
    ax=axes[1,col]
    for ct in CT:
        r=expruns[(case,ct)];m=r['t']>=0
        ax.plot(r['t'][m],100*r['ep'][m],STYLE[ct],color=COL[ct],lw=.7)
    ax.set_xlim(0,176);ax.set_ylim(0,45);ax.set_xticks([0,60,120,175]);ax.set_xlabel('Time from motion onset (s)');ax.set_ylabel('Position error (cm)');grid(ax);ax.set_title(f'({"def"[col]}) {IDS[si]}: error history')
handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,ncol=4,loc='outside upper center',frameon=False)
save(fig,'hardware_examples')

fig,axes=plt.subplots(2,2,figsize=(7,3.65),layout='constrained')
for col,case in enumerate(['nominal','offset_1p5kg']):
    for ct in CT:
        r=simruns[(case,ct)]
        axes[0,col].plot(r['t'],100*r['ep'],STYLE[ct],color=COL[ct],lw=.8,label=ct)
        m=(r['t']>=20)&(r['t']<=25)
        axes[1,col].plot(r['t'][m],r['wcmd'][m],STYLE[ct],color=COL[ct],lw=.85)
    axes[0,col].set_title(f'({"ab"[col]}) {"N" if col==0 else "E1.5"}: position error')
    axes[0,col].set_ylim(0,12);axes[0,col].set_xlim(0,60);axes[0,col].set_xlabel('Time (s)');axes[0,col].set_ylabel('Position error (cm)')
    axes[1,col].set_title(f'({"cd"[col]}) {"N" if col==0 else "E1.5"}: angular command')
    axes[1,col].set_xlim(20,25);axes[1,col].set_ylim(-.22,.46);axes[1,col].set_xlabel('Time (s)');axes[1,col].set_ylabel(r'$\omega_{cmd}$ (rad/s)')
    for ax in axes[:,col]:grid(ax)
axes[0,0].legend(loc='upper right',ncol=1)
save(fig,'simulation_examples')

# Schematic drawing: symbolic geometry only; not a measured CAD view.
fig,axes=plt.subplots(1,2,figsize=(6.6,2.25),layout='constrained')
for ax,off,title in zip(axes,[0,.7],['(a) Centered payload','(b) Forward eccentric payload']):
    ax.add_patch(Rectangle((-1,-.8),2,1.6,facecolor='#f4f4f4',edgecolor='#555555'))
    for y in [-.94,.79]:ax.add_patch(Rectangle((-.28,y),.56,.15,color='#333333'))
    ax.plot([0,0],[-.8,.8],ls='--',color='#777777',lw=.8)
    ax.add_patch(Rectangle((off-.31,-.28),.62,.56,facecolor='#bbded4',edgecolor=COL['BSMC']))
    ax.plot(off,0,'o',ms=3,color=COL['BSMC']);ax.text(off,.38,r'$\Delta m$',ha='center')
    ax.plot(0,0,'k+',ms=7);ax.text(-.1,-.14,'O',ha='right')
    ax.annotate('',xy=(1.4,0),xytext=(.95,0),arrowprops={'arrowstyle':'->','lw':.8});ax.text(1.4,.08,'x')
    ax.annotate('',xy=(0,1.15),xytext=(0,.85),arrowprops={'arrowstyle':'->','lw':.8});ax.text(.1,1.08,'y')
    if off:
        ax.annotate('',xy=(off,-.56),xytext=(0,-.56),arrowprops={'arrowstyle':'<->','lw':.7});ax.text(off/2,-.76,'d = 5 cm',ha='center',fontsize=8)
        ax.plot(.3,0,'x',ms=5,color='#8b3c66');ax.text(.3,.1,'G',color='#8b3c66',ha='center')
    else:ax.text(.12,-.15,'G = O',fontsize=8)
    ax.set_aspect('equal');ax.set_xlim(-1.2,1.6);ax.set_ylim(-1.05,1.35);ax.set_title(title);ax.axis('off')
save(fig,'payload_schematic')

# Reuse the supervisor-aligned two-level architecture.
from build_architecture import build_architecture
build_architecture(FIG)

# All seven case histories for the companion supplement.
for si,case in enumerate(CASES):
    fig,axes=plt.subplots(3,2,figsize=(7.0,6.0),layout='constrained')
    for col,(runs,label) in enumerate([(simruns,'Simulation'),(expruns,'Hardware')]):
        for ct in CT:
            r=runs[(case,ct)]
            if col==0:
                t=r['t'];x=r['x'];y=r['y'];ep=r['ep'];w=r['wcmd']
            else:
                t=r['t'];x=r['x'];y=r['y'];ep=r['ep'];w=r['df'].cmd_w.to_numpy()
            m=t>=0
            axes[0,col].plot(x[m],y[m],STYLE[ct],color=COL[ct],lw=.7,label=ct)
            axes[1,col].plot(t[m],100*ep[m],STYLE[ct],color=COL[ct],lw=.7)
            axes[2,col].plot(t[m],w[m],STYLE[ct],color=COL[ct],lw=.7)
        if col==0:axes[0,col].plot(ref['x'],ref['y'],'k--',lw=.7,label='Reference')
        else:
            rr=expruns[(case,'BSMC')];axes[0,col].plot(rr['xd'],rr['yd'],'k--',lw=.7,label='Reference')
        axes[0,col].set_aspect('equal');axes[0,col].set_xlabel('Local x (m)');axes[0,col].set_ylabel('Local y (m)');axes[0,col].set_title(label)
        axes[1,col].set_ylabel('Position error (cm)');axes[2,col].set_ylabel(r'$\omega_{cmd}$ (rad/s)')
        for row in [1,2]:axes[row,col].set_xlabel('Time (s)' if col==0 else 'Time from motion onset (s)')
        for ax in axes[:,col]:grid(ax)
    handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,ncol=4,loc='outside upper center',frameon=False)
    save(fig,'detail_'+IDS[si].replace('.','p'))

print('Audited 21 simulation histories and 21 hardware CSVs; RMSE matches all supplied summaries.')
print('SMC formula residuals:',commandchecks)
print(exp[['ID','Controller','RMSE_cm','HeadingRMSE_deg','TVw_per_s']].to_string(index=False))
print('Simulation gains',gains)
