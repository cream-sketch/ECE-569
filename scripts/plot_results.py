"""Render report figures from the archived study and committed primitive JSON.

Usage: python scripts/plot_results.py --source /path/to/Pauli-based-QEC-Simulation
Audited source commit: 302b378e6663e54a71bacdd37a74bb46e495ebee.
The source repository contains 'ECE-569-main ' (with a trailing space);
passing that project directory itself is also supported.
No factory simulations are rerun. Error bars are Wilson 95% intervals for
acceptance or the exact, scaled binomial intervals stored for primitives.
Factory fidelity uncertainty is not reconstructed from mean-only records.
"""
from pathlib import Path
import argparse, json, zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
from scipy.stats import binomtest

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True, help='Simulation repository root, or its ECE-569-main directory (whose name ends with a space).')
parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'figures', help='Output directory; defaults to this report repository/figures.')
args=parser.parse_args()
source=args.source.expanduser().resolve()
project=source if (source / 'code/kingston_review_data.zip').is_file() else source / 'ECE-569-main '
if not (project / 'code/kingston_review_data.zip').is_file():
    parser.error('No code/kingston_review_data.zip found; pass the simulation repository root or quoted project directory.')
with zipfile.ZipFile(project / 'code/kingston_review_data.zip') as z:
    study=json.loads(z.read('study.json'))
primitives=json.loads((project / 'result/logical_gates.json').read_text())
full=json.loads((project / 'result/factory_channels_full.json').read_text())
for r in study['runs']:
    if r['probe']=='bell':
        fresh=full[r['level']+'_'+r['design']]
        assert fresh['shots']==r['shots'] and fresh['accepted']==r['accepted']
        np.testing.assert_allclose(fresh['accept_ptm'],r['accept_ptm'],rtol=0,atol=1e-12)
        np.testing.assert_allclose(fresh['reject_ptm'],r['reject_ptm'],rtol=0,atol=1e-12)
rows={(r['level'],r['design']):r for r in study['runs'] if r['probe']=='plus'}
args.output.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,
    'axes.titlesize':10,'xtick.labelsize':8.5,'ytick.labelsize':8.5,'legend.fontsize':8,
    'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
blue='#1D5B8F'; orange='#D7782A'; gray='#53606A'
colors=[blue,orange]

def style(ax,axis='y'):
    ax.grid(axis=axis,alpha=.22,linewidth=.6)
    ax.set_axisbelow(True)

def save(fig,name):
    fig.savefig(args.output/(name+'.pdf'),bbox_inches='tight',pad_inches=.035)
    plt.close(fig)

# 1. Only plus-state probes: keep acceptance and state fidelity distinct.
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(7.05,2.55),gridspec_kw={'wspace':.30})
x=np.arange(2); width=.31
for j,design in enumerate(['before','after']):
    vals=[]; err=[]; fidel=[]
    for model in ['physical','encoded']:
        r=rows[model,design]; p=r['accepted']/r['shots']; ci=binomtest(r['accepted'],r['shots']).proportion_ci(method='wilson')
        vals.append(100*p); err.append([100*(p-ci.low),100*(ci.high-p)]); fidel.append(100*r['fidelity'])
    offset=(j-.5)*width
    label='Original (15 wires)' if design=='before' else 'Compressed (5 wires)'
    ax1.bar(x+offset,vals,width,color=colors[j],label=label,edgecolor='white',linewidth=.7)
    ax1.errorbar(x+offset,vals,yerr=np.array(err).T,fmt='none',ecolor='#222222',capsize=2.5,linewidth=.85)
    for xx,v in zip(x+offset,vals): ax1.text(xx,v*1.22,f'{v:.3f}%',ha='center',fontsize=8)
    ax2.bar(x+offset,fidel,width,color=colors[j],edgecolor='white',linewidth=.7)
    for i,(xx,v) in enumerate(zip(x+offset,fidel)):
        ax2.text(xx,v+(7.5 if i==1 and j==1 else 2.3),f'{v:.2f}%',ha='center',fontsize=7.8)
ax1.set_yscale('log'); ax1.set_ylim(.3,100); ax1.set_yticks([.5,1,5,10,50]); ax1.set_yticklabels(['0.5','1','5','10','50'])
ax1.set_ylabel('Acceptance probability (%)')
ax1.set_title('(a) Factory yield',loc='left',fontweight='bold')
ax2.set_ylabel(r'Accepted-state fidelity, $F_+$ (%)')
ax2.set_ylim(0,106); ax2.set_yticks([0,25,50,75,100])
ax2.set_title('(b) Output resource quality',loc='left',fontweight='bold')
raw=100*study['raw_logical_resource']['fidelity']
ax2.plot([.62,1.38],[raw,raw],color=gray,linestyle=(0,(3,2)),linewidth=1.1)
ax2.text(1.0,raw+3.0,'Raw encoded resource\n74.72%',ha='center',va='bottom',color=gray,fontsize=7.7,linespacing=1.08)
for ax in [ax1,ax2]:
    ax.set_xticks(x,['Physical model','Encoded model']); style(ax)
fig.legend(*ax1.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.51,1.12),ncol=2,frameon=False)
save(fig,'fig_factory_performance')

# 2. Primitive channels: average gate infidelity differs from SPAM error.
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(7.05,2.6),gridspec_kw={'wspace':.43})
for ax,names,kind in [(ax1,['H','S','CNOT','idle'],'gate'),(ax2,['prepZ','prepX','measZ','measX'],'spam')]:
    y=np.arange(len(names))[::-1]
    values=np.array([primitives[n]['infidelity'] for n in names])
    ci=np.array([primitives[n]['ci95'] for n in names])
    ax.errorbar(values,y,xerr=np.array([values-ci[:,0],ci[:,1]-values]),fmt='o',color=blue if kind=='gate' else orange,
      markeredgecolor='white',markeredgewidth=.65,markersize=6,capsize=3,elinewidth=1.2)
    ax.set_yticks(y,[{'idle':r'idle ($2.18\,\mu$s)','prepZ':r'prep$_Z$','prepX':r'prep$_X$','measZ':r'meas$_Z$','measX':r'meas$_X$'}.get(n,n) for n in names])
    ax.set_xscale('log'); ax.set_ylim(-.55,3.7); style(ax,'x')
    ax.xaxis.set_minor_formatter(NullFormatter())
    if kind=='gate':
        ax.set_xlim(4e-7,.8); ax.set_xticks([1e-6,1e-4,1e-2]); ax.set_xticklabels([r'$10^{-6}$',r'$10^{-4}$',r'$10^{-2}$'])
        ax.set_xlabel('Average gate infidelity'); ax.set_title('(a) Decoded logical gates',loc='left',fontweight='bold')
        for value,yy,n in zip(values,y,names): ax.text(max(value*1.6,ci[list(names).index(n),1]*1.45),yy,f'{100*value:.3g}%',va='center',fontsize=8)
    else:
        ax.set_xlim(.002,.19); ax.set_xticks([.003,.01,.03,.1]); ax.set_xticklabels(['0.003','0.01','0.03','0.1'])
        ax.set_xlabel('SPAM error probability'); ax.set_title('(b) Logical SPAM',loc='left',fontweight='bold')
        for value,yy in zip(values,y): ax.text(value*1.18,yy,f'{100*value:.3f}%',va='center',fontsize=8)
save(fig,'fig_logical_primitives')

print('Created fig_factory_performance.pdf and fig_logical_primitives.pdf')
