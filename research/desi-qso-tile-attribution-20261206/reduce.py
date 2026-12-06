"""Reconstruct and summarize the archived tile and LRG reference projections."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

PRIMARY = {"SGC_low": 0.007090285099937927, "SGC_high": 0.00508}


def summary(draws):
    return {"mean": np.mean(draws, axis=0).tolist(),
            "paired_se": (np.std(draws, axis=0, ddof=1) / len(draws)**.5).tolist()}


def reduce(raw, parent):
    assert raw["groups"] == ["one tile", "two tiles", "three or more tiles"]
    assert raw["terms"] == ["fixed LRG", "native LRG", "LRG random offset"]
    assert set(raw["regions"]) == set(PRIMARY)
    output = {}
    for region, item in raw["regions"].items():
        archive = parent["regions"][region]
        draws = item["draws"]
        assert len(draws) == len(archive["draws"]) == 8
        values = []
        max_replay_error = 0.
        for result, expected in zip(draws, archive["draws"], strict=True):
            assert result["quantile_sha256"] == expected["quantile_sha256"]
            fields = {}
            for entry in result["responses"]:
                target = entry["target"]
                assert target not in fields
                rows = np.asarray(entry["terms"])
                assert rows.shape == (3, 3, 9) and np.isfinite(rows).all()
                assert entry["field_error"] < 1e-10 and entry["shell_error"] < 1e-10
                archived = (np.array(expected["cells"][target]["10"]) -
                            expected["cells"][target]["00"]) / archive["baseline_peak"]
                np.testing.assert_allclose(entry["archived"], archived, rtol=0, atol=1e-10)
                max_replay_error = max(max_replay_error, float(np.max(abs(rows[0].sum(axis=0) - archived))))
                np.testing.assert_allclose(rows[0].sum(axis=0), archived, rtol=0, atol=1e-10)
                np.testing.assert_allclose(rows[0], rows[1] + rows[2], rtol=0, atol=1e-10)
                fields[target] = rows
            assert set(fields) == {"mock", "dr1_fkp"}
            values.append((fields["dr1_fkp"] - fields["mock"]) * 100)
        values = np.array(values)
        np.testing.assert_allclose(sum(item["weight_fraction"]), 1, rtol=0, atol=1e-14)
        np.testing.assert_array_equal(item["k"], archive["k"])
        shell = int(np.argmin(abs(np.array(item["k"]) - PRIMARY[region])))
        primary = values[:, 0, :, shell]
        total = primary.sum(axis=1)
        ratio = float(primary[:, 0].mean() / total.mean())
        output[region] = {
            "k": item["k"], "focus_bin": shell, "focus_k": item["k"][shell],
            "weight_fraction": item["weight_fraction"], "row_counts": item["row_counts"],
            "terms_pp": summary(values), "totals_pp": summary(values.sum(axis=2)),
            "focus_fixed_pp": summary(primary), "focus_total_pp": summary(total),
            "one_tile_signed_share": ratio,
            "one_tile_retains_75_percent": ratio >= .75,
            "one_tile_excess_above_threshold_pp": summary(np.sign(total.mean()) * (primary[:, 0] - .75 * total)),
            "max_archive_replay_error": max_replay_error,
        }
    return {"groups": raw["groups"], "terms": raw["terms"], "regions": output}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("result", "parent", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    data = json.loads(args.result.read_text())
    parent = args.parent.read_bytes()
    assert data["parent_sha256"] == hashlib.sha256(parent).hexdigest()
    args.output.write_text(json.dumps(reduce(data, json.loads(parent)), indent=2, allow_nan=False) + "\n")
