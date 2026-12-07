"""Verify and reduce the complete forty-bank public EZmock 1 North tranche."""
import argparse
import json
import math

from run_north import BOOTSTRAP_SEED, LANE, NORTH, SEEDS, initial_lineage
from pathlib import Path

import numpy as np


def reduce(source, *, synthetic_fixture=False):
    folders = NORTH.ordered_folders(source)
    seen = initial_lineage()
    pairs, banks = zip(*(NORTH.load_bank(folder, seed, seen, synthetic_fixture=synthetic_fixture)
                         for folder, seed in zip(folders, SEEDS, strict=True)))
    x, y = np.stack(pairs).transpose(1, 0, 2)
    return {
        "status": "synthetic_fixture_verified" if synthetic_fixture else "verified_complete",
        "completed_banks": len(banks),
        "scope": ("Synthetic North software fixture" if synthetic_fixture else
                  "Fixed public EZmock 1 high latitude North under the frozen painter and allocations"),
        "interpretation": ("Software verification only. No scientific endpoint was measured."
                           if synthetic_fixture else
                           "Descriptive calibration on one mock. Bootstrap coverage and transfer remain open. "
                           "The stopped 32/32 decision stands."),
        "primary_shell": 9,
        "bootstrap": {"draws": NORTH.BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED, "generator": "PCG64"},
        "banks": banks,
        "total_bank_wall_seconds": math.fsum(bank["wall_seconds"] for bank in banks),
        "total_paint_loop_seconds": math.fsum(bank["paint_loop_seconds"] for bank in banks),
        "max_normalized_closure_residual": max(max(bank["native_error"], bank["closure_error"])
                                               for bank in banks),
        "shells": NORTH.shell_results(x, y),
        "shell_9_covariance": NORTH.covariance_diagnostics(x, y),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=LANE / "banks")
    args = parser.parse_args()
    try:
        print(json.dumps(reduce(args.source), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        parser.exit(1, f"North tranche reduction failed: {error}\n")


if __name__ == "__main__":
    main()
