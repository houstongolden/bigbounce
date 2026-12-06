"""Compare the original and narrower Fourier output shells."""
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


def plot(summary, output):
    rows=json.loads(summary.read_text())['rows']
    fig,axes=plt.subplots(1,2,figsize=(11.1,4.8),sharey=True)
    fig.subplots_adjust(left=.12,right=.98,top=.76,bottom=.21,wspace=.16)
    fig.text(.12,.93,'Cross-monopole leakage under the published grid geometry',
             fontsize=16,fontweight='bold',color='#142538')
    fig.text(.12,.855,'Same development mask and input template · three output-shell comparisons',
             fontsize=9.5,color='#45566a')
    for axis, cutoff in zip(axes,(.020,.080),strict=True):
        points=[r for r in rows if r['cutoff']==cutoff]
        axis.axhline(0,color='#a6b5c1',lw=.8)
        axis.spines[['top','right']].set_visible(False)
        axis.set_title(f'Input through {cutoff:.3f} h/Mpc',loc='left',fontsize=10.5,fontweight='bold')
        for new,color,label in (
            (False,'#576ec4','Original grid and bins'),(True,'#ae5836','Published grid and bin width'),
        ):
            x=np.array([r['new_k' if new else 'old_k'] for r in points])
            y=np.array([r['new']['mean'] if new else r['old_mean'] for r in points])
            ci=np.array([r['new']['interval'] if new else r['old_interval'] for r in points])
            axis.errorbar(1000*x,y,yerr=[y-ci[:,0],ci[:,1]-y],marker='o',ms=3.5,color=color,
                          capsize=3,label=label,lw=1.25)
        axis.set_xlabel('Output k centroid (10⁻³ h/Mpc)')
    axes[0].set_ylabel('Added output P0 / fixed peak')
    axes[0].legend(frameon=False,fontsize=8,loc='lower left')
    fig.text(.12,.073,'The new bins are half as wide. Intervals quantify pair sampling on one mask.',fontsize=8.5,color='#45566a')
    fig.savefig(output,dpi=175,facecolor='white')


if __name__=='__main__':
    plot(*map(Path,sys.argv[1:]))
