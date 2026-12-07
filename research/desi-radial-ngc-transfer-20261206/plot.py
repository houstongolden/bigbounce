"""Visualize shell-wise transfer of the frozen radial allocation."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

summary = json.loads(Path(sys.argv[1]).read_text())
fig, ax = plt.subplots(figsize=(9.1, 5.4), layout='constrained')
fig.suptitle('A fixed radial-draw allocation across two DESI footprints',
             x=.08, ha='left', fontsize=17, fontweight='bold', color='#172b3b')
for key, label, color in [('north', 'North Galactic Cap', '#af4e26'),
                          ('south', 'South Galactic Cap', '#235b89')]:
    panel = summary[key]
    ax.plot(panel['k_h_mpc'], panel['ratios'], 'o-', linewidth=2,
            markersize=5, color=color, label=label)
first_k = summary['north']['k_h_mpc'][0]
ax.scatter(first_k, .95, marker='D', facecolor='white', edgecolor='#43515b',
           zorder=4, label='First-shell threshold')
ax.axhline(1.05, color='#777f86', linestyle=':', label='Threshold across all shells')
ax.axhline(1.0, color='#777f86', linestyle='--', label='Equal standard errors')
ax.set(xlabel=r'Shell center $k$ [$h$ Mpc$^{-1}$]',
       ylabel='Standard error ratio (39/25 ÷ 32/32)',
       )
ax.set_title('Public EZmock 1 · High Galactic latitude · Conditional Monte Carlo error',
             loc='left', color='#566674', fontsize=11, pad=12)
ax.spines[['top', 'right']].set_visible(False)
ax.spines[['left', 'bottom']].set_color('#b7c1c5')
ax.legend(frameon=False, loc='center left', bbox_to_anchor=(1.01, .5), fontsize=9)
fig.savefig(sys.argv[2], dpi=180, facecolor='white', metadata={'Software': 'BigBounce research'})
