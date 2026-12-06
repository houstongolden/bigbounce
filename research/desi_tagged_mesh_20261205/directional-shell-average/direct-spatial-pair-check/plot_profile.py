"""Show the full nine-bin exact-kernel profile and its residuals."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main(receipt, output):
    record = json.loads(receipt.read_text())
    k = record['output_k']
    exact = np.array(record['estimates'])
    approximate = np.array(record['order_17_reference'])
    intervals = np.array(record['joint_95_percent_quadrupole_intervals'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.spines.top':False,
                         'axes.spines.right':False,'savefig.dpi':180})
    figure,panels = plt.subplots(2,3,figsize=(12.8,6.4),sharex=True,
                               gridspec_kw={'height_ratios':[1.7,1]})
    figure.subplots_adjust(left=.075,right=.975,bottom=.155,top=.74,wspace=.27,hspace=.32)
    figure.text(.075,.932,'Exact spherical response across nine DESI output bins',
                color='#142538',fontweight='bold',fontsize=21)
    figure.text(.075,.881,'One input wavelength · released southern QSO–LRG mask · 96³ grid',
                fontsize=10.7,color='#45566a')
    for channel,label in enumerate(('Monopole','Quadrupole · QSO first','Quadrupole · LRG first')):
        top,bottom = panels[:,channel]
        top.set_title(label,loc='left',fontweight='bold',color='#263849')
        top.axhline(0,color='#b9c4cf',linewidth=.8,zorder=0)
        top.plot(k,exact[channel],color='#155783',linewidth=1.8,marker='o',markersize=3.5,
                 zorder=3,label='Direct pair estimate')
        top.plot(k,approximate[channel],color='#9c4d29',linestyle='--',linewidth=1.5,
                 zorder=2,label='Order-17 angular rule')
        bottom.axhline(0,color='#b9c4cf',linewidth=.8,zorder=0)
        bottom.plot(k,100*(exact[channel]-approximate[channel]),color='#155783',
                    linewidth=1.8,marker='o',markersize=3.5)
        if channel > 0:
            interval = intervals[channel-1]
            top.fill_between(k,interval[:,0],interval[:,1],color='#155783',alpha=.20)
            bottom.fill_between(k,100*(interval[:,0]-approximate[channel]),
                                   100*(interval[:,1]-approximate[channel]),
                                   color='#155783',alpha=.20)
        bottom.set_xticks([.004,.008,.012,.016],['.004','.008','.012','.016'])
    panels[0,0].set_ylabel('Response / order-17 peak',labelpad=12)
    panels[1,0].set_ylabel('Difference (% of peak)',labelpad=12)
    figure.supxlabel(r'Output wavenumber $k$ [$h\,\mathrm{Mpc}^{-1}$]',y=.071)
    handles,labels = panels[0,0].get_legend_handles_labels()
    figure.legend(handles,labels,loc='upper left',frameon=False,bbox_to_anchor=(.068,.84),ncol=2)
    figure.text(.075,.007,'Shaded quadrupole intervals reflect approximately 95% joint pair-sampling coverage across 18 cells.',
                fontsize=9.4,color='#45566a')
    figure.savefig(output,facecolor='white')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('receipt',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    main(args.receipt,args.output)
