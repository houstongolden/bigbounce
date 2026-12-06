"""Show signed additive leakage into the output monopole at the two cutoffs."""
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


def plot(summary, output):
    rows=json.loads(summary.read_text())['rows']
    fig, ax=plt.subplots(figsize=(8.0,3.3))
    fig.subplots_adjust(left=.15,right=.96,top=.77,bottom=.23)
    fig.text(.15,.91,'Input anisotropy leaks into the cross-monopole',fontsize=14,
             fontweight='bold',color='#142538')
    ax.axhline(0,color='#a6b5c1',lw=.8)
    for key, color, shift, label in (
        ('through 0.020','#576ec4',-.00007,'Input through 0.020 h/Mpc'),
        ('through 0.080','#ae5836',+.00007,'Input through 0.080 h/Mpc'),
    ):
        points=sorted((r for r in rows if r['mesh']==256 and r['input']==key),key=lambda r:r['output_k'])
        x=np.array([r['output_k'] for r in points])+shift
        y=np.array([r['leakage']['mean'] for r in points])
        ci=np.array([r['leakage']['interval'] for r in points])
        ax.errorbar(1000*x,y,yerr=[y-ci[:,0],ci[:,1]-y],marker='o',ms=3.5,color=color,
                    capsize=3,label=label,lw=1.2)
    ax.spines[['top','right']].set_visible(False)
    ax.set_ylabel('Added output P0\n(fixed peak units)',fontsize=9)
    ax.set_xlabel('Output k (10⁻³ h/Mpc)',fontsize=9)
    ax.set_xticks([9.081,11.056,13.053])
    ax.legend(frameon=False,fontsize=7.8,loc='lower left')
    fig.text(.15,.058,'256³ grid · simultaneous 95% pair Monte Carlo intervals',fontsize=8.5,color='#45566a')
    fig.savefig(output,dpi=180,facecolor='white')


if __name__=='__main__':
    plot(*map(Path,sys.argv[1:]))
