"""Visualize both fine-grid signs and paired grid changes at the registered bin."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

TRACERS = [(1,'QSO first','#185b80','o'),(2,'LRG first','#b2512d','s')]


def plot(result, output):
    data = json.loads(result.read_text())
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'savefig.dpi':170})
    figure,axes = plt.subplots(1,2,figsize=(11.8,5.7))
    figure.subplots_adjust(top=.73,bottom=.22,left=.09,right=.97,wspace=.36)
    figure.text(.09,.93,'The finite-band sign test on two DESI grids',
                fontsize=20,color='#142538',fontweight='bold')
    figure.text(.09,.865,'Released southern QSO–LRG mock · identical catalogue pairs on both grids',
                fontsize=10,color='#45566a')
    k = data['output_k'][1]
    labels = ['–'.join(f'{1000*edge:.2f}' for edge in band) for band in data['bands'][2:]]
    for axis,title in zip(axes,('Quadrupole response','Mesh change · 128³ minus 96³'),strict=True):
        axis.set_title(title,loc='left',fontweight='bold')
        axis.axhline(0,color='#a8b3bf',linewidth=.9,zorder=0)
        axis.set_xticks([0,1],labels)
        axis.set_xlim(-.45,1.45)
        axis.set_xlabel('Input k band (10⁻³ h/Mpc)')
        axis.spines[['right','top']].set_visible(False)
    for row in range(2):
        for c,name,color,marker in TRACERS:
            z = row + (-.14 if c==1 else .14)
            for j,mesh in enumerate(('coarse','fine')):
                block = data[mesh]
                mean = block['means'][2+row][c][1]
                lo,hi = block['primary_95_percent_intervals'][row][c-1]
                axes[0].errorbar(z+(-.041 if j==0 else .041),mean,yerr=[[mean-lo],[hi-mean]],
                                 color=color,marker=marker,markerfacecolor='white' if j==0 else color,
                                 markersize=5,capsize=2,linestyle='none',
                                 label=f'{name} · {96 if j==0 else 128}³' if row==0 else None)
            block = data['fine_minus_coarse']
            mean = 100*block['means'][2+row][c][1]
            lo,hi = (100*x for x in block['quadrupole_95_percent_intervals'][2+row][c-1][1])
            axes[1].errorbar(z,mean,yerr=[[mean-lo],[hi-mean]],color=color,marker=marker,
                             markersize=5,capsize=3,linestyle='none')
    axes[0].set_ylabel('Response / fixed peak')
    axes[1].set_ylabel('Difference (% of fixed peak)')
    axes[0].legend(frameon=False,fontsize=8,loc='best',ncol=2)
    figure.text(.09,.083,f'Output k = {k:.6f} h/Mpc. Intervals are approximate simultaneous pair-sampling intervals.',
                color='#45566a',fontsize=9)
    figure.savefig(output,facecolor='white')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    plot(args.result,args.output)
