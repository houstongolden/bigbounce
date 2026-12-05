"""Render the fitted-scale summaries from the two numerical receipts."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
auto = json.loads((here/'bandpower-results.json').read_text())
cross = json.loads((here/'cross-variance-results.json').read_text())
assert auto['nmodes'] == cross['nmodes'] and sum(auto['nmodes']) == 98292
edges = np.asarray(auto['edges'])
k = 1000*(edges[:-1] + edges[1:])/2
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.spines.left': False, 'axes.edgecolor': '#9aa4ad'})
fig, axes = plt.subplots(2, 1, sharex=True, figsize=(7.1, 6.5))
fig.subplots_adjust(left=.13, right=.97, bottom=.15, top=.76, hspace=.42)
fig.text(.10, .94, 'What survives Fourier-bin averaging?', fontsize=19, weight='bold')
fig.text(.10, .89, 'DESI development mock 1  ·  Northern quasars  ·  Matched total shot noise',
         fontsize=10, color='#47535d')
for key, region, color, marker in [('low','Low latitude','#176b82','o'),
                                    ('high','High latitude','#ad5025','s')]:
    mean = np.asarray(auto['cells'][key]['monopole_fractional_difference'])
    var = np.array([r['ratio']-1 for r in cross['normalized_variances'][key]])
    for ax, values in zip(axes, [mean, var], strict=True):
        ax.plot(k, 100*values, label=region, color=color, marker=marker, markersize=5, lw=2)
for ax, title in zip(axes, ['Mean monopole auto-shot term', 'Cross-monopole variance at zero signal'], strict=True):
    ax.set_title(title, loc='left', fontsize=13, weight='bold', pad=8)
    ax.set_ylabel('Difference (%)')
    ax.grid(axis='y', color='#dce2e6', lw=.65)
    ax.tick_params(axis='both', length=0, pad=5)
axes[0].set_ylim(-.008,.247)
axes[0].set_yticks([0,.05,.10,.15,.20])
axes[1].set_ylim(-5.15,-2.6)
axes[1].set_yticks([-5,-4.5,-4,-3.5,-3])
axes[1].set_xticks(k)
axes[1].set_xlabel('Fourier-bin midpoint  (10⁻³ h/Mpc)')
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc='upper left', bbox_to_anchor=(.085,.875), ncol=2, frameon=False)
fig.text(.1,.038,'Difference = 100 × (native catalogue / synthetic support − 1).',fontsize=9,color='#47535d')
fig.savefig(here/'fitted-shot-noise.png',dpi=180,facecolor='white')
