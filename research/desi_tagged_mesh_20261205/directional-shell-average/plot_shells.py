"""Compare exhaustive-direction and single-direction transfer curves."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main(record, output):
    data = json.loads(record.read_text())
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titleweight': 'bold',
        'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 180,
    })
    figure, panels = plt.subplots(2, 3, figsize=(13.2, 6.7), sharex=True, sharey=True)
    figure.subplots_adjust(left=.095, right=.975, top=.79, bottom=.16, wspace=.15, hspace=.46)
    figure.text(.096, .954, 'Directional averaging changes the DESI mask response',
                fontsize=21, fontweight='bold', color='#132437')
    figure.text(.096, .902, 'Released mock‑1 QSO–LRG random masks · southern low-latitude region · '
                f'{data["mesh"]}³ grid', fontsize=11, color='#415369')
    for row, shell in enumerate(data['shells']):
        for col, title in enumerate((r'$P_0$ monopole', r'$P_2$ · QSO first', r'$P_2$ · LRG first')):
            ax = panels[row, col]
            mean = np.array(shell['mean_template'][col])
            single = np.array(shell['single_direction_template'][col])
            peak = np.max(abs(mean))
            ax.axhline(0, color='#ced6df', linewidth=.8, zorder=0)
            ax.plot(data['output_k'], mean/peak, 'o-', markersize=3.2,
                    color='#12538a', label='All lattice directions')
            ax.plot(data['output_k'], single/peak, '--', linewidth=1.55,
                    color='#b7511d', label='One direction')
            ax.set_title(title if not row else '', loc='left', pad=9, color='#26394c')
            ax.set_xticks([.004, .008, .012, .016], ['.004', '.008', '.012', '.016'])
            if col == 0:
                count = shell['mode_count_including_conjugates']//2
                ax.set_ylabel(f'Input $k$ = {shell["input_k"]:.4f}\n{count} antipodal pairs', labelpad=12)
    figure.supxlabel(r'Output wavenumber $k$ [$h\,\mathrm{Mpc}^{-1}$]', x=.535, y=.084)
    figure.text(.096, .024, 'Each channel is scaled to the peak absolute response of its all-direction curve.',
                fontsize=9.5, color='#415369')
    handles, names = panels[0, 0].get_legend_handles_labels()
    figure.legend(handles, names, frameon=False, loc='upper right', bbox_to_anchor=(.985, .885), ncol=2)
    figure.savefig(output, facecolor='white')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    main(args.record, args.output)
