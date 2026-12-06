"""Show the unconditional-on-angle estimate and its conditional pair uncertainty."""
import argparse
import json
from pathlib import Path
import matplotlib.pyplot as plt


def main(first, repeat, image):
    runs = [json.loads(file.read_text()) for file in (first, repeat)]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
    figure,ax = plt.subplots(figsize=(10.8,4.5))
    figure.subplots_adjust(left=.205,right=.95,bottom=.24,top=.70)
    figure.text(.078,.915,'Exact angular weighting keeps both DESI quadrupoles negative',
                fontsize=19,fontweight='bold',color='#13253a')
    figure.text(.078,.854,r'Released mock‑1 QSO–LRG mask · 96³ grid · $k_{out}$ = 0.011056 h/Mpc',
                fontsize=10.5,color='#42566e')
    ax.axvline(0,color='#8c9aa7',linewidth=1)
    for j,label,color in [(0,'Registered draw','#125481'),(1,'Independent draw','#a54b29')]:
        data=runs[j]
        for i,panel in enumerate(('QSO first','LRG first')):
            position=1-i+(.09 if j==0 else -.09)
            value=data['estimated_normalized_exact_sphere'][i+1]
            low,high=data['approximate_simultaneous_quadrupole_intervals'][i]
            ax.errorbar(value,position,xerr=[[value-low],[high-value]],fmt='o',
                        markersize=5,capsize=4,color=color,label=label if i==0 else None)
            caption = f'{value:.3f}  [{low:.3f}, {high:.3f}]'.replace('-', '−')
            ax.text(value+.018,position,caption,color=color,va='center',fontsize=9.5)
    ax.set_yticks([1,0],['QSO first','LRG first'])
    ax.set_ylim(-.36,1.37)
    ax.set_xlim(-.65,.035)
    ax.set_xlabel('Quadrupole response / absolute peak of the order‑17 curve',labelpad=12)
    ax.grid(axis='x',alpha=.18)
    figure.legend(loc='upper left',bbox_to_anchor=(.065,.798),ncol=2,frameon=False)
    figure.text(.078,.035,'Intervals describe catalogue-pair Monte Carlo error on one mask.',
                fontsize=9.7,color='#42566e')
    figure.savefig(image,facecolor='white')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=Path)
    parser.add_argument('repeat',type=Path)
    parser.add_argument('image',type=Path)
    args=parser.parse_args()
    main(args.first,args.repeat,args.image)
