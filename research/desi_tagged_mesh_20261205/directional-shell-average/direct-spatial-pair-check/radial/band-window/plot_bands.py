"""Render sign-resolved broad bands and the predeclared adjacent-band test."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm
import numpy as np


def render(result, output):
    r = json.loads(result.read_text())
    matrix = np.array(r['estimates'])
    bounds = np.array(r['joint_95_percent_quadrupole_intervals'])
    inside = np.array(r['primary']['joint_95_percent_intervals'])
    bands = np.array(r['bands'])
    max_abs = float(np.max(abs(matrix[:9,1:])))
    scale = SymLogNorm(linthresh=.15, vmin=-max_abs, vmax=max_abs)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'savefig.dpi':180})
    fig = plt.figure(figsize=(12.4, 6.6))
    grid = fig.add_gridspec(2, 3, height_ratios=[1,4], width_ratios=[1,1,.8])
    fig.subplots_adjust(top=.92,bottom=.235,left=.10,right=.97,wspace=.35,hspace=.19)
    ax_title = fig.add_subplot(grid[0,:])
    ax_title.axis('off')
    ax_title.text(0,.83,'DESI response to finite input bands',transform=ax_title.transAxes,
                  fontsize=22,fontweight='bold',color='#142538')
    ax_title.text(0,.33,'Released southern QSO–LRG mock · volume-weighted input bands · 96³ grid',
                  transform=ax_title.transAxes,fontsize=11,color='#45566a')
    for ch, name in enumerate(('QSO first', 'LRG first')):
        axis = fig.add_subplot(grid[1,ch])
        values = matrix[:9,ch+1]
        img = axis.imshow(values,cmap='RdBu_r',norm=scale)
        axis.set_title(name,loc='left',fontweight='bold')
        axis.set_xticks(range(9),[f'{1000*k:.1f}' for k in r['output_k']],rotation=50,ha='right')
        axis.set_yticks(range(9),[f'{1000*low:.0f}–{1000*high:.0f}' for low,high in bands[:9]])
        axis.set_xlabel('Output k (10⁻³ h/Mpc)')
        if ch == 0:
            axis.set_ylabel('Input k band (10⁻³ h/Mpc)')
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0)
        for iy,(row, intervals) in enumerate(zip(values,bounds[:9,ch],strict=True)):
            for ix,(value,(lo,hi)) in enumerate(zip(row,intervals,strict=True)):
                if lo <= 0 <= hi:
                    marker = '·'
                else:
                    marker = '+' if value > 0 else '−'
                color = 'white' if abs(float(scale(value))-.5) > .31 else '#172231'
                axis.text(ix,iy,marker,color=color,ha='center',va='center',fontsize=10)
    colorbar = fig.add_axes([.12,.105,.50,.018])
    fig.colorbar(img,cax=colorbar,orientation='horizontal',label='Response / fixed peak (symlog)')
    panel = fig.add_subplot(grid[1,2])
    panel.set_title('Adjacent-band test',loc='left',fontweight='bold')
    panel.axhline(0,color='#a8b3bf',linewidth=.9,zorder=0)
    i = r['primary']['bin_index']
    labels = []
    for row, band in enumerate(r['primary']['band_indices']):
        labels.append('–'.join(f'{1000*edge:.2f}' for edge in bands[band]))
        for ch,(shift,color,marker) in enumerate([(-.10,'#185b80','o'),(.10,'#b2512d','s')]):
            value = matrix[band,ch+1,i]
            li, hi = inside[row,ch]
            panel.errorbar(row+shift,value,yerr=[[value-li],[hi-value]],capsize=3,color=color,
                           marker=marker,markersize=4,linestyle='none',label=('QSO first','LRG first')[ch] if row==0 else None)
    panel.set_xticks([0,1],labels)
    panel.set_xlim(-.45,1.45)
    panel.set_xlabel('Input k band (10⁻³ h/Mpc)')
    panel.set_ylabel('Response / fixed peak')
    panel.legend(frameon=False,loc='best')
    panel.spines[['right','top']].set_visible(False)
    fig.text(.74,.106,f'Output k = {r["output_k"][i]:.6f} h/Mpc',color='#45566a')
    fig.text(.10,.025,'Dot marks a cell whose interval crosses zero. The adjacent-band test used its own four-cell interval family.',
             color='#45566a')
    fig.savefig(output,facecolor='white')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    render(args.result,args.output)
