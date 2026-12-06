"""Render the fixed-radius DESI angular response on its native output bins."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main(result_path, lattice_path, output):
    result = json.loads(result_path.read_text())
    old = json.loads(lattice_path.read_text())
    shell = next(item for item in old['shells'] if item['radius_squared'] == result['radius_squared'])
    directions = np.array([item['curve'] for item in result['quadratures']])
    lattice = np.array(shell['mean_template'])
    single = np.array(shell['single_direction_template'])
    x = result['output_k']
    i = result['primary']['bin_index']
    scales = result['primary']['reference_peaks']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
    fig, plots = plt.subplots(1,3,figsize=(12.8,4.35),sharex=True)
    fig.subplots_adjust(left=.064,right=.98,bottom=.22,top=.70,wspace=.24)
    fig.text(.064,.944,'The DESI response at one fixed input wavelength',
             fontsize=21,fontweight='bold',color='#142538')
    fig.text(.064,.885,'Southern QSO–LRG development mask · input k = 0.010213 h/Mpc · 96³ grid',
             fontsize=10.8,color='#45586b')
    for col,(ax,label) in enumerate(zip(plots,('Monopole','Quadrupole · QSO first','Quadrupole · LRG first'))):
        peak = scales[col]
        ax.axhline(0,color='#bac5cf',linewidth=.8,zorder=0)
        ax.axvline(x[i],color='#768492',alpha=.45,linewidth=1,linestyle=':',zorder=0)
        box = directions[:,col,:]/peak
        ax.fill_between(x,box.min(axis=0),box.max(axis=0),color='#0a6b83',alpha=.20,
                        label='Range of three spherical rules')
        ax.plot(x,box[1],color='#136082',label='Spherical average, order 17',linewidth=2,marker='o',markersize=3)
        ax.plot(x,lattice[col]/peak,color='#635a82',label='36 antipodal lattice pairs',linestyle='--',linewidth=1.5)
        ax.plot(x,single[col]/peak,color='#aa4f21',label='One direction',linestyle='-.',linewidth=1.5)
        ax.set_title(label,loc='left',fontweight='bold',pad=9,color='#23354a')
        ax.set_xticks([.004,.008,.012,.016],['.004','.008','.012','.016'])
    fig.supxlabel(r'Output wavenumber $k$ [$h\,\mathrm{Mpc}^{-1}$]',y=.097)
    fig.text(.064,.018,'Each channel is scaled by its order-17 absolute peak. Dotted line marks the registered bin.',
             color='#45586b',fontsize=9.2)
    handles, labels = plots[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='upper left',bbox_to_anchor=(.056,.838),ncol=4,frameon=False,fontsize=9.5)
    fig.savefig(output,facecolor='white')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result',type=Path)
    parser.add_argument('lattice',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    main(args.result,args.lattice,args.output)
