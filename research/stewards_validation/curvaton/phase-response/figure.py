"""Render the nonlinear transfer coefficients from measured rate samples."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

here = Path(__file__).resolve().parent
rows = json.loads((here/'abundance.json').read_text())['samples']
xs = [r['rate'] for r in rows]
fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.3), layout='constrained')
for ax, field, ylabel in zip(axes, ['f_local', 'g_local'], [r'$f_{\rm NL}$', r'$g_{\rm NL}$']):
    for key, title, color, style, marker in [
        ('uncalibrated', 'Dust from H = m', '#95572b', '--', 's'),
        ('resolved', 'Resolved oscillations', '#172d46', '-', 'o'),
        ('predicted', 'Dust with abundance correction', '#188675', ':', 'x'),
    ]:
        ax.plot(xs, [v[key][field] for v in rows], label=title, color=color,
                linestyle=style, marker=marker, markersize=6, linewidth=1.7)
    ax.axhline(0, color='#adb6bf', lw=.8, zorder=0)
    ax.set(xscale='log', xlabel=r'Decay rate $\Gamma/\Gamma_{\rm ref}$', ylabel=ylabel, xticks=xs)
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.minorticks_off()
    ax.spines[['top', 'right']].set_visible(False)
axes[0].legend(loc='upper left', fontsize=8, frameon=False)
fig.suptitle('Early oscillations shift the rate needed for the same nonlinear transfer', fontsize=13)
fig.savefig(here/'transfer.png', dpi=190)
