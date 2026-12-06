"""Show measurable sign changes across input radius on one fixed mask."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm
import numpy as np


def render(result, output):
    record = json.loads(result.read_text())
    values = np.array(record['estimates'])[:, 1:]
    intervals = np.array(record['joint_95_percent_quadrupole_intervals'])
    limit = float(np.max(abs(values)))
    colors = SymLogNorm(linthresh=.2, vmin=-limit, vmax=limit)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'savefig.dpi': 160})
    figure, axes = plt.subplots(2, 1, sharex=True, figsize=(10.4, 7.1))
    figure.subplots_adjust(left=.16, right=.88, top=.78, bottom=.13, hspace=.30)
    figure.text(.16, .943, 'Where the DESI quadrupole changes sign', fontsize=21,
                color='#142538', fontweight='bold')
    figure.text(.16, .901, 'Four input radii · one released southern QSO–LRG mock mask · 96³ grid',
                color='#45566a')
    for channel, (axis, name) in enumerate(zip(axes, ('QSO first', 'LRG first'), strict=True)):
        heatmap = axis.imshow(values[:, channel], cmap='RdBu_r', norm=colors, aspect='auto')
        axis.set_title(name, loc='left', fontweight='bold', color='#263849')
        axis.set_yticks(range(4), [f'{k:.5f}' for k in record['input_k']])
        axis.tick_params(length=0)
        axis.spines[:].set_visible(False)
        for idx, row in enumerate(values[:, channel]):
            for col, value in enumerate(row):
                lo, hi = intervals[idx, channel, col]
                precision = '.2f' if abs(value) >= .01 else '.5f'
                label = format(value, '+' + precision) if lo > 0 or hi < 0 else '·'
                axis.text(col, idx, label, ha='center', va='center',
                          color='white' if abs(float(colors(value))-.5) > .30 else '#172231')
    axes[-1].set_xticks(range(9), [f'{k:.4f}' for k in record['output_k']])
    figure.supxlabel(r'Output wavenumber $k$ [$h\,\mathrm{Mpc}^{-1}$]', x=.52, y=.075)
    figure.supylabel(r'Input wavenumber $k$ [$h\,\mathrm{Mpc}^{-1}$]', x=.043, y=.45)
    bar = figure.add_axes([.91, .26, .018, .43])
    figure.colorbar(heatmap, cax=bar, ticks=[-10, -1, -.1, 0, .1, 1, 10],
                    label='Response / fixed peak (symlog)')
    figure.text(.16, .024, 'Dot marks an interval that crosses zero. Joint coverage across 72 cells is approximate.',
                color='#45566a', fontsize=9)
    figure.savefig(output, facecolor='white')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    render(args.result, args.output)
