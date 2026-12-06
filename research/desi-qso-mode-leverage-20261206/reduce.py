"""Summarize mode-pair leverage for the two fixed southern shells."""
import argparse
import json
from pathlib import Path

import numpy as np


def summarize(result):
    report = {}
    for name, region in result["regions"].items():
        arrays = []
        for draw in region["draws"]:
            targets = {row["target"]: np.asarray(row["pairs"]) for row in draw["responses"]}
            arrays.append(100 * (targets["dr1_fkp"] - targets["mock"]))
        means = np.mean(arrays, axis=0)
        signed = means.sum(axis=0)
        full = float(signed.sum())
        pairs = len(signed)
        assert 2 * pairs == region["mode_count"] and pairs > 1 and full != 0
        deleted = (full - signed) * pairs / (pairs - 1)
        high_tiles = means[1:].sum(axis=0)
        remaining = full - signed
        nonzero = remaining != 0
        retained_high = (high_tiles.sum() - high_tiles[nonzero]) / remaining[nonzero]
        order = np.argsort(-np.abs(signed), kind="stable")
        # Exploratory. For a fixed removal count, removing the largest
        # same-direction terms gives the smallest signed retained fraction.
        counts = np.arange(pairs)
        aligned = np.sort(signed * np.sign(full))[::-1]
        removed = np.concatenate(([0.], np.cumsum(aligned[:-1])))
        worst = (abs(full) - removed) / abs(full) * pairs / (pairs - counts)
        half = np.flatnonzero(worst < .5)
        zero = np.flatnonzero(worst <= 0.)
        report[name] = {
            "k": region["k"][region["shell_index"]], "mode_pairs": pairs,
            "full_response_pp": full,
            "draw_response_pp": np.asarray(arrays).sum(axis=(1, 2)).tolist(),
            "deletion_range_pp": [float(deleted.min()), float(deleted.max())],
            "min_absolute_fraction_after_deletion": float(np.min(np.abs(deleted / full))),
            "sign_preserved_after_all_deletions": bool(np.all(deleted * full > 0)),
            "half_amplitude_preserved_after_all_deletions": bool(np.all(abs(deleted) >= abs(full) / 2)),
            "top_3_absolute_share": float(np.abs(signed[order[:3]]).sum() / np.abs(signed).sum()),
            "two_or_more_tile_fraction_after_deletion": (
                [float(retained_high.min()), float(retained_high.max())] if retained_high.size else None
            ),
            "undefined_tile_fractions": int((~nonzero).sum()),
            "exploratory_multi_pair_envelope": {
                "first_below_half": int(half[0]) if half.size else None,
                "first_nonpositive": int(zero[0]) if zero.size else None,
                "worst_signed_retained_fraction_by_removed_count": worst.tolist(),
            },
            "pairs_ranked_by_absolute_contribution": [
                {"k_index": region["pairs"][i], "signed_pp": float(signed[i]), "deleted_pp": float(deleted[i])}
                for i in order
            ],
        }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    args.summary.write_text(json.dumps(summarize(json.loads(args.result.read_text())),
                                       indent=2, allow_nan=False) + "\n")
