"""Directly evolve perturbed dressed states on either side of a fitted double zero."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path

import numpy as np

from cubic_common_free_modes import reference_columns
from replay_cubic_dressed_seed import probe
from summarize_cubic_exterior_boundary import values


def check(fraction, *, analysis, baseline):
    estimate = analysis["root_change_estimates"][0]
    phase = estimate["phase"]
    amplitudes = fraction*np.array(estimate["mode_amplitudes"])
    direction = amplitudes @ np.array(analysis["response_basis"])
    expected = float(values(np.array(baseline["maps"][0]["basis"]) + direction, phase))

    def shift(material, wave, k, unit):
        return reference_columns(material, wave, k, unit) @ amplitudes

    result = probe(analysis["reference_clock"], analysis["factor"], phase, 3e-10, shift_at_start=shift)
    np.testing.assert_allclose(result["exit"], expected, atol=2e-4, rtol=0.)
    return {"amplitude_fraction": fraction, "fitted_exit": expected, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--scalar-subspace", type=Path, help="Use the scalar-only minimizer from a subspace receipt.")
    args = parser.parse_args()
    analysis = json.loads(args.analysis.read_text())
    baseline = json.loads(args.baseline.read_text())
    if args.scalar_subspace:
        subspaces = json.loads(args.scalar_subspace.read_text())
        assert subspaces["factor"] == analysis["factor"] == baseline["factor"]
        assert subspaces["results"][0]["start"] == analysis["reference_clock"] == baseline["maps"][0]["clock"]
        estimate = subspaces["results"][0]["scalar"]
        analysis["root_change_estimates"][0] = {**estimate, "mode_amplitudes": [*estimate["mode_amplitudes"], 0., 0.]}
    run = partial(check, analysis=analysis, baseline=baseline)
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(run, (.99, 1.01)))
    assert rows[0]["exit"]*rows[1]["exit"] < 0
    for row in rows:
        print(json.dumps(row, allow_nan=False))
