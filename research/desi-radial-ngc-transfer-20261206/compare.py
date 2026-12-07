"""Reduce the fixed paired allocation separately in each Galactic cap."""
import argparse
from itertools import combinations
import json
from pathlib import Path

import numpy as np

ALLOCATIONS = {'balanced': [32, 32], 'minimax': [39, 25]}


def check_and_reduce(payload, region):
    bank = np.asarray(payload['counts_minus_fkp_points'])
    if (bank.shape != (39, 32, 9) or not np.isfinite(bank).all()
            or payload['region'] != region or payload['allocations'] != ALLOCATIONS):
        raise ValueError('Allocation, region, or crossed bank differs from the frozen protocol')
    if not (payload['native_error'] < 1e-9 and payload['closure_error'] < 1e-9):
        raise ValueError('Native or bilinear closure failed')
    observed = {}
    for rule, (n, m) in ALLOCATIONS.items():
        cells = bank[:n, :m]
        row = cells.mean(axis=1)
        column = cells.mean(axis=0)
        grand = cells.mean(axis=(0, 1))
        residual = cells - row[:, None, :] - column[None, :, :] + grand
        interaction = np.sum(residual**2, axis=(0, 1)) / ((n - 1) * (m - 1))
        # A disjoint identity averages squared 2×2 pair contrasts; it does not
        # reuse the residual matrix or its centering.
        q_left, q_right = np.asarray(list(combinations(range(n), 2))).T
        l_left, l_right = np.asarray(list(combinations(range(m), 2))).T
        q_differences = cells[q_left] - cells[q_right]
        squared = (q_differences[:, l_left, :] - q_differences[:, l_right, :])**2
        np.testing.assert_allclose(squared.mean(axis=(0, 1)) / 4, interaction,
                                   rtol=2e-11, atol=1e-12)
        var_q = row.var(axis=0, ddof=1) - interaction / m
        var_l = column.var(axis=0, ddof=1) - interaction / n
        variance = var_q / n + var_l / m + interaction / (n * m)
        if not np.all(np.isfinite(variance) & (variance > 0)):
            raise ValueError('Nonpositive variance estimate')
        observed[rule] = {
            'mean_native_peak_points': grand.tolist(),
            'se': np.sqrt(variance).tolist(),
            'signed_variance_components': [var_q.tolist(), var_l.tolist(), interaction.tolist()],
            'paint_seconds': sum(payload['per_draw_seconds'][0][:n]) + sum(payload['per_draw_seconds'][1][:m]),
        }
    ratio = np.asarray(observed['minimax']['se']) / observed['balanced']['se']
    return {'region': region, 'k_h_mpc': payload['k_h_mpc'], 'observed': observed,
            'ratios': ratio.tolist(), 'first_shell_pass': bool(ratio[0] <= .95),
            'all_shells_pass': bool(ratio.max() <= 1.05),
            'limiting_shell': int(ratio.argmax()), 'pair_contrast_checks': 18}


def fingerprints(payload):
    return {digest for axis in payload['fingerprints'] for digest in axis}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('north', 'south', 'pilot', 'design', 'reference', 'output'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    north, south, pilot, design, reference = (json.loads(getattr(args, field).read_text())
                                              for field in ('north', 'south', 'pilot', 'design', 'reference'))
    if north['seed'] != 2026120677 or north['k_h_mpc'] != south['k_h_mpc']:
        raise ValueError('Seed or Fourier shells differ from the protocol')
    historical = set().union(*(fingerprints(p) for p in (south, pilot, design)))
    historical.update(digest for r in reference['regions'].values() for draw in r['draws']
                      for digest in draw['uniform_sha256'])
    if len(fingerprints(north)) != 71 or fingerprints(north) & historical:
        raise ValueError('Northern draw fingerprints overlap a previous development bank')
    out = {'northern_disjoint_draw_count': 71,
           'north': check_and_reduce(north, 'NGC_high'), 'south': check_and_reduce(south, 'SGC_high')}
    args.output.write_text(json.dumps(out, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
