import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).parent
energy=json.loads((here/'energy.json').read_text())[-1]
source=json.loads((here.parent/'constant-curvature-source/integrated-results.json').read_text())
rows=sorted([v for v in source['cases'] if v['cs']==1 and v['k_over_kmax']==.3],key=lambda v:v['g'])
fig,axs=plt.subplots(1,2,figsize=(10.6,4.6),layout='constrained')
colors=['#914517','#1a6083','#087059']
for ax in axs:
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.16)
a,b=axs
cs=np.geomspace(.001,.0035)
for v,c,title in zip(energy['unit_sound_speed_total'],colors,['Doubled direct term','Both contractions']):
    a.plot(cs,v/cs**4,color=c,label=title,lw=2.3)
    a.scatter(.002,v/.002**4,color=c,s=32)
a.axhline(1,color='#555',linestyle=':',lw=1.2)
a.set(xscale='log',yscale='log',xlabel='Scalar sound speed',ylabel='Vector energy / background')
a.set_xticks([.001,.0015,.002,.003],['0.001','0.0015','0.002','0.003'])
a.tick_params(axis='x',which='minor',labelbottom=False)
a.legend(frameon=False,fontsize=9)
for key,c,name,style in zip(['printed_direct','printed_both','eq114_both'],colors,
        ['Printed convolution · doubled direct','Printed convolution · both terms','Real-space source · both terms'],['-','--','-']):
    b.plot([v['g'] for v in rows],[v[key] for v in rows],color=c,ls=style,marker='o',lw=2,label=name)
b.set(xscale='log',yscale='log',xlabel='Contraction duration ratio  g',ylabel='Dimensionless vector power')
b.legend(frameon=False,fontsize=8.6)
a.set_title('Uniform-field gauge',loc='left',weight='bold')
b.set_title('Constant-curvature gauge',loc='left',weight='bold')
fig.suptitle('Vector perturbations during matter contraction',fontsize=16,weight='bold')
fig.supxlabel('Left: g = 10,000, integrated over output modes.     Right: sound speed = 1, k = 0.3 kₘₐₓ.',fontsize=10)
fig.savefig(here/'vector-exchange.png',dpi=170,bbox_inches='tight')
