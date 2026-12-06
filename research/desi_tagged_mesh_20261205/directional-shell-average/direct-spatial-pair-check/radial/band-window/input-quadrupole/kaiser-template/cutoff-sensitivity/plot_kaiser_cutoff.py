"""Show the cumulative output and paired changes under wider spectral support."""

import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


def plot(run_path, base_path, output, nyquist):
    run = json.loads(run_path.read_text())
    base = json.loads(base_path.read_text())
    cutoffs = np.array([.020] + [upper for _,upper in run['tail_bands']])
    colors = ('#087780', '#445fad', '#a55532')
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.4), sharex=True)
    fig.subplots_adjust(left=.105, right=.97, top=.76, bottom=.23, wspace=.28)
    fig.text(.105, .932, 'How added input power changes the DESI window response',
             fontsize=18, color='#142538', fontweight='bold')
    fig.text(.105, .869, 'Fixed linear clustering template through one DESI development mask',
             color='#45566a', fontsize=10)
    a, b = axes
    a.set_title('Cumulative output quadrupole', loc='left', fontweight='bold', fontsize=11)
    b.set_title('Paired change from the 0.020 cutoff', loc='left', fontweight='bold', fontsize=11)
    for axis in axes:
        axis.axhline(0, color='#b2bdc8', linewidth=.9)
        axis.axvspan(nyquist, .084, color='#e3eaf0', alpha=.55, zorder=0)
        axis.axvline(nyquist, color='#a4b3bf', linewidth=.8)
        axis.spines[['top','right']].set_visible(False)
        axis.set_xticks(cutoffs)
        axis.set_xlim(.018, .083)
        axis.set_xlabel('Upper input k (h/Mpc)')
    a.set_ylabel('Output P2 / fixed reference peak')
    b.set_ylabel('Change in normalized output P2')
    for o, color in enumerate(colors):
        for g, linestyle in enumerate(('-', '--')):
            label = f'Output k = {run["output_k"][o]:.4f}' if g == 0 else None
            for axis, key, start in [
                (a, 'totals_original_mass', base['kaiser_broadband']['means'][g][o]),
                (b, 'paired_changes', 0.),
            ]:
                means = np.asarray(run[key]['means'])[:,g,o]
                limits = np.asarray(run[key]['joint_95_intervals'])[:,g,o]
                axis.plot(cutoffs, np.r_[start,means], linestyle=linestyle, color=color,
                          marker='o' if g == 0 else 'D', markersize=3, label=label)
                if g == 0:
                    axis.fill_between(cutoffs[1:], limits[:,0], limits[:,1], color=color,
                                      alpha=.12, linewidth=0)
    a.legend(loc='best', frameon=False, fontsize=8)
    fig.text(.105,.10,'Solid: assignment-cell endpoints. Dashed: midpoint. Ribbons: simultaneous 95% pair sampling intervals for endpoints.',fontsize=8.5,color='#45566a')
    fig.text(.105,.06,'Shading starts at the grid-axis Nyquist wavenumber. All cutoffs use the original input-band mass for normalization.',fontsize=8.5,color='#45566a')
    fig.savefig(output, dpi=170, facecolor='white')


if __name__ == '__main__':
    inputs = list(map(Path,sys.argv[1:4]))
    plot(*inputs, float(sys.argv[4]))
