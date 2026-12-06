"""Plot the paired mesh-transfer measurements without collapsing their uncertainty."""

import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


def plot(run, summary, output):
    record=json.loads(run.read_text())
    verified=json.loads(summary.read_text())
    fig, (a,b)=plt.subplots(1,2,figsize=(12.0,5.6))
    fig.subplots_adjust(left=.105,right=.97,top=.75,bottom=.19,wspace=.32)
    fig.text(.105,.925,'Does the wider-input DESI result survive a finer grid?',
             color='#142538',fontsize=18,fontweight='bold')
    fig.text(.105,.866,'Fixed linear clustering model, survey mask, volume and sampled pairs',
             color='#45566a',fontsize=10)
    colors=('#167885','#455fb2','#af5f34')
    for axis in (a,b):
        axis.spines[['top','right']].set_visible(False)
        axis.axhline(0,color='#aab8c5',linewidth=.8)
        axis.set_xlabel('Grid size')
        axis.set_xticks([96,128,256],['96³','128³','256³'])
    a.set_title('Output quadrupole through 0.080 h/Mpc',loc='left',fontweight='bold',fontsize=10.5)
    b.set_title('Change from adding input above 0.020 h/Mpc',loc='left',fontweight='bold',fontsize=10.5)
    for axis,target in ((a,'through 0.080'),(b,'0.080 minus 0.020')):
        for geometry_index, geometry in enumerate(record['output_geometry']):
            for k,color in zip(record['output_k'],colors,strict=True):
                rows=sorted((r for r in verified['broadband'] if r['target']==target and
                            r['geometry']==geometry and r['output_k']==k),key=lambda r:r['mesh'])
                expected=[r['mesh'] for r in rows]
                assert expected==[96,128,256]
                y=np.array([r['mean'] for r in rows])
                ci=np.asarray([r['interval'] for r in rows])
                axis.errorbar(expected,y,yerr=[y-ci[:,0],ci[:,1]-y],color=color,
                              marker='o' if geometry_index==0 else 'D',markersize=3,
                              linestyle='-' if geometry_index==0 else '--',capsize=3,
                              label=f'Output k = {k:.4f}' if axis==b and geometry_index==0 else None)
    a.set_ylabel('Output P2 / fixed reference peak')
    b.set_ylabel('Paired change in normalized output P2')
    b.legend(frameon=False,fontsize=8)
    fig.text(.105,.075,'Solid: assignment-cell endpoints. Dashed: midpoint. Error bars: simultaneous 95% pair Monte Carlo intervals.',
             color='#45566a',fontsize=8.5)
    fig.savefig(output,dpi=170,facecolor='white')


if __name__=='__main__':
    plot(*map(Path,sys.argv[1:]))
