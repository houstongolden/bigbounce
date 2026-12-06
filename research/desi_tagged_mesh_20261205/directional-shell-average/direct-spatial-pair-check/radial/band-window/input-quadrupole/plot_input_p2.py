"""Show the distinct responses to isotropic and quadrupolar inputs."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(result, earlier, checks, output):
    r=json.loads(result.read_text())
    p0=json.loads(earlier.read_text())
    summary=json.loads(checks.read_text())
    k=np.array(r['output_k'])*1000
    w0=np.array(p0['estimates'])[r['input_band_ids'],1:,:]
    w2=np.array(r['symmetric_normalized_means'])[:,1:,:]
    labels=[('QSO first','#135981'),('LRG first','#a84e2b')]
    figure, axes=plt.subplots(2,2,sharex='row',figsize=(11.6,6.8),height_ratios=[1.7,1.2])
    figure.subplots_adjust(top=.74,bottom=.145,left=.10,right=.97,wspace=.28,hspace=.50)
    figure.text(.10,.939,'How the DESI mask mixes two input multipoles',
                fontsize=21,fontweight='bold',color='#142538')
    figure.text(.10,.88,'One released mock · symmetric endpoint input · two neighboring input bands',
                color='#45566a',fontsize=10)
    for i,axis in enumerate(axes[0]):
        lo,hi=np.array(r['input_bands'][i])*1000
        axis.set_title(f'Input band {lo:.2f}–{hi:.2f}',loc='left',fontweight='bold')
        axis.axhline(0,color='#adbbca',lw=.8)
        axis.axvline(k[r['primary_output_index']],color='#c7d0d9',lw=.9)
        for j,(name,color) in enumerate(labels):
            axis.plot(k,w0[i,j],color=color,linewidth=1.5,label=f'{name} · P0 input')
            axis.plot(k,w2[i,j],color=color,linewidth=1.5,ls='--',label=f'{name} · P2 input')
        axis.set_xlabel('Output k (10⁻³ h/Mpc)')
    axes[0,0].set_ylabel('Output P2 / fixed peak')
    for i,axis in enumerate(axes[1]):
        axis.set_title('Combined output at registered bin',loc='left',fontweight='bold',fontsize=9.5)
        axis.axhline(0,color='#adbbca',lw=.8)
        axis.axvline(0,color='#c7d0d9',lw=.8)
        domain=np.linspace(-.15,.35,100)
        for j,(name,color) in enumerate(labels):
            cell=summary['primary'][i*2+j]
            base,slope=cell['monopole_input'],cell['quadrupole_input']
            axis.plot(domain,base+slope*domain,color=color,lw=1.6)
            root=cell['cancellation_ratio']
            if root is not None and domain[0] <= root <= domain[-1]:
                axis.scatter(root,0,c=color,s=16,zorder=3)
                axis.annotate(f'{root:+.3f}',(root,0),xytext=(0,8 if j==0 else -14),
                              textcoords='offset points',ha='center',color=color,fontsize=8.5)
        axis.set_xlabel('Input P2/P0')
    axes[1,0].set_ylabel('Output P2 / fixed peak')
    for axis in axes.flat:
        axis.spines[['top','right']].set_visible(False)
    handles,names=axes[0,0].get_legend_handles_labels()
    figure.legend(handles,names,loc='upper left',bbox_to_anchor=(.092,.852),ncol=4,frameon=False,fontsize=8.5)
    output_k=r['output_k'][r['primary_output_index']]
    figure.text(.10,.022,f'Registered output k = {output_k:.6f} h/Mpc. The mixture axis varies a model coefficient.',
                color='#45566a',fontsize=9)
    figure.savefig(output,dpi=170,facecolor='white')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for option in ('result','earlier','checks','output'):
        p.add_argument(option,type=Path)
    a=p.parse_args()
    plot(a.result,a.earlier,a.checks,a.output)
