"""Plot two independently calculated finite-band responses and their residual."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def render(result, image):
    d=json.loads(result.read_text())
    k=np.array(d['output_k'])*1000
    pair=np.array(d['exact_pair_estimate'])[:,1:]
    forward=np.array(d['normalized_forward_three_node'])[:,1:]
    residual=100*(forward-pair)
    figure,axes=plt.subplots(2,2,sharex=True,figsize=(11.4,6.3),height_ratios=[1.8,1])
    figure.subplots_adjust(top=.75,bottom=.14,left=.11,right=.96,wspace=.25,hspace=.25)
    figure.text(.11,.94,'Full-mask forward injection checks the DESI sign reversal',
                fontsize=19,fontweight='bold',color='#142538')
    figure.text(.11,.887,'Cosine and sine field repaints compared with the exact-kernel pair estimate',
                color='#45566a',fontsize=10)
    titles=['Lower input band','Upper input band']
    colors=['#145b82','#ad4d2a']
    for band in range(2):
        lo,hi=np.array(d['input_bands'][band])*1000
        ax,bottom=axes[:,band]
        ax.set_title(f'{titles[band]} · {lo:.2f}–{hi:.2f}',loc='left',fontweight='bold')
        for panel in (ax,bottom):
            panel.axhline(0,color='#b1bdc8',linewidth=.8,zorder=0)
            panel.axvline(k[d['primary_output_index']],color='#ced7df',linewidth=.9,zorder=0)
            panel.spines[['right','top']].set_visible(False)
        for j,(color,name) in enumerate(zip(colors,('QSO first','LRG first'),strict=True)):
            ax.plot(k,pair[band,j],color=color,label=f'{name} · pair',linewidth=1.5)
            ax.plot(k,forward[band,j],color=color,label=f'{name} · forward',marker='o',
                    markerfacecolor='white',markersize=4,linestyle='none')
            bottom.plot(k,residual[band,j],color=color,linewidth=1.2,marker='o',markersize=3)
    axes[0,0].set_ylabel('Response / fixed peak')
    axes[1,0].set_ylabel('Forward − pair (% of peak)')
    figure.supxlabel(r'Output wavenumber $k$ [$10^{-3}\;h\,\mathrm{Mpc}^{-1}$]',y=.063)
    handles,labels=axes[0,0].get_legend_handles_labels()
    figure.legend(handles,labels,loc='upper left',bbox_to_anchor=(.105,.858),ncol=4,frameon=False,fontsize=8)
    figure.text(.11,.014,'Input bands are in the same units. Vertical marker denotes the registered output bin.',
                color='#45566a',fontsize=8.5)
    figure.savefig(image,dpi=170,facecolor='white')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('result',type=Path)
    p.add_argument('figure',type=Path)
    args=p.parse_args()
    render(args.result,args.figure)
