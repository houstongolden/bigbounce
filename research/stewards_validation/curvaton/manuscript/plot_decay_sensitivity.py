"""Plot the nine computed decay scenarios and the tensor reference used by A3M."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root/'decay-sensitivity.csv').open() as source:
    data = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(source)]
fig, axes = plt.subplots(2, 1, figsize=(7.4, 6), sharex=True, layout='constrained')
colors = ['#3369a5', '#00796e', '#a34225']
axes[0].axhspan(.036, .046, color='#f4e9e5')
axes[0].axhline(.036, color='#69372a', ls='--', lw=1)
axes[0].text(.51, .0368, 'Above BK18 reference limit', color='#69372a', va='bottom', fontsize=9)
axes[1].axhline(0, color='#707577', lw=.8)
for background, color, marker in zip(sorted({x['s_background'] for x in data}), colors, ['o', 's', '^']):
    series = sorted((x for x in data if x['s_background'] == background), key=lambda x: x['gamma_over_reference'])
    for ax, field in zip(axes, ['tensor_ratio_single_source', 'fNL_conversion']):
        ax.plot([x['gamma_over_reference'] for x in series], [x[field] for x in series],
                marker=marker, color=color, label=f'{background:g}', linewidth=1.6)
axes[0].set(ylim=(.01,.046),ylabel='Tensor-to-scalar ratio $r$',title='Sensitivity to the curvaton background and decay rate')
axes[1].set(ylabel='Local conversion $f_{\\mathrm{NL}}$', xlabel='Decay rate relative to the reference value',ylim=(-1.6,4.2))
axes[1].set_xscale('log', base=2)
axes[1].set_xticks([.5,1,2], labels=['½','1','2'])
axes[1].legend(title='Initial field in reduced Planck units', loc='upper left', ncols=3,frameon=False,fontsize=9,title_fontsize=9)
for ax in axes:
    ax.spines[['top','right']].set_visible(False)
fig.savefig(root/'decay-sensitivity.png',dpi=180)
