"""Map a finite-past scalar hierarchy to the common reference amplitudes."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from cubic_common_free_modes import ANCHOR, reference_columns
from cubic_dressed_free_modes import propagate_columns
from cubic_incoming_cutoff import wave_configuration


CHECKPOINTS = (ANCHOR, -7., -8., -8.25)


def probe(analysis, subspaces):
    factor = analysis["factor"]
    assert factor == subspaces["factor"]
    phase = analysis["transport"][-1]["phase"]
    material, wave, _, k, unit = wave_configuration(phase, beginning=CHECKPOINTS[-1], factor=factor)
    columns = reference_columns(material, wave, k, unit)
    scalar_critical_norm = min(result["scalar"]["norm"] for result in subspaces["results"])
    previous = ANCHOR
    anchor_volume_k = None
    slices = []
    for clock in CHECKPOINTS:
        if clock != previous:
            columns = propagate_columns(material, wave, k, unit, columns, previous, clock, 3e-11)
        previous = clock
        _, _, volume, terms, _, _ = material(clock)
        d, c, b, delta, _, _, inverse_axis_sq, _ = terms
        ell = b - d
        physical_k = k * math.sqrt(inverse_axis_sq)
        momentum_scale = d*d*unit/(volume*c)
        amplitude, momentum = wave(clock)
        wave_envelope_sq = (amplitude**2 + (unit*momentum/(volume*physical_k))**2)/4
        to_quadratures = np.array([[1., 0.], [delta/(2*physical_k), momentum_scale/(2*physical_k)]])
        normalized = to_quadratures @ columns[:2, :2] / wave_envelope_sq
        singular_values = np.linalg.svd(normalized, compute_uv=False)
        if anchor_volume_k is None:
            anchor_volume_k = volume*physical_k
        kinetic_scaling = math.sqrt(volume*physical_k/anchor_volume_k)
        # At this witness phase all allowed constant scalar coefficient vectors
        # must satisfy the past cap. The smallest singular value bounds them.
        slices.append({
            "clock": clock,
            "kinetic_constraint_fractional_defect": abs(c/(d*(d + 2*ell)) - 1.),
            "kinetic_growth_estimate": kinetic_scaling,
            "local_scalar_transfer": normalized.tolist(),
            "singular_values": singular_values.tolist(),
            "sufficient_strict_upper_limit_on_relative_past_cap": float(singular_values[-1]*scalar_critical_norm),
        })
    return {
        "factor": factor,
        "witness_phase": phase,
        "reference_clock": ANCHOR,
        "minimum_scalar_critical_norm_over_two_starts": scalar_critical_norm,
        "slices": slices,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("subspaces", type=Path)
    args = parser.parse_args()
    print(json.dumps(probe(json.loads(args.analysis.read_text()), json.loads(args.subspaces.read_text())),
                     indent=2, allow_nan=False))
