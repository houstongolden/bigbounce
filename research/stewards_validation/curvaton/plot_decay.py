"""Render the archived rate scan; requires Matplotlib."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FormatStrFormatter

root=Path(__file__).parent
with (root/'decay-scan.csv').open() as f:
    rows=list(csv.DictReader(f))
rates=[float(r['gamma_over_reference']) for r in rows]
limits=json.loads((root/'decay-roots.json').read_text())
fig,ax=plt.subplots(figsize=(7.3,4.6),layout='constrained',dpi=180)
for k,name,color,style in [('continuous_fnl','Continuous decay','#14695c','-'),('sudden_fnl','Sudden decay','#815020','--')]:
    ax.plot(rates,[float(r[k]) for r in rows],label=name,color=color,ls=style,lw=2.5)
ax.axhline(0,color='#495056',lw=.8)
lo,hi=sorted([limits['continuous_roots']['4800'],limits['sudden_root']])
ax.axvspan(lo,hi,color='#ddae41',alpha=.22,label='Opposite predicted signs')
ax.set(xlabel=r'Decay rate  $\Gamma/\Gamma_{\rm ref}$',ylabel=r'Conversion  $f_{\rm NL}$',xscale='log',
       title='When does the predicted bispectrum change sign?')
ax.xaxis.set_major_locator(FixedLocator([.5,.75,1,1.5,2,3]))
ax.xaxis.set_major_formatter(FormatStrFormatter('%g'))
ax.tick_params(axis='x',which='minor',labelbottom=False)
ax.spines[['top','right']].set_visible(False)
ax.legend(frameon=False)
fig.savefig(root/'decay-scan.png')
