"""Independently replay finite-mode deletions against the parent tile result."""
import argparse
import json
import math
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for key in ("result", "summary", "archived", "receipt"):
    parser.add_argument(key, type=Path)
args = parser.parse_args()
result, summary, archive = [json.loads(path.read_text())
                            for path in (args.result, args.summary, args.archived)]
closure = deleted_count = subset_count = 0
for name, region in result["regions"].items():
    frozen = archive["regions"][name]
    shell = region["shell_index"]
    assert region["k"] == frozen["k"]
    keys = [tuple(key) for key in region["pairs"]]
    assert len(keys) * 2 == region["mode_count"] and len(set(keys)) == len(keys)
    assert all(next(component for component in key if component) > 0 for key in keys)
    means = {key: [] for key in keys}
    for draw, expected in zip(region["draws"], frozen["draws"], strict=True):
        assert draw["quantile_sha256"] == expected["quantile_sha256"]
        by_target = {}
        for target, reference in zip(draw["responses"], expected["responses"], strict=True):
            assert target["target"] == reference["target"]
            for samples, tiles in zip(target["pairs"], reference["terms"][0], strict=True):
                assert len(samples) == len(keys)
                assert math.isclose(math.fsum(samples), tiles[shell], abs_tol=1e-10, rel_tol=0)
                closure += 1
            by_target[target["target"]] = [math.fsum(tile) for tile in zip(*target["pairs"], strict=True)]
        for key, dr1, mock in zip(keys, by_target["dr1_fkp"], by_target["mock"], strict=True):
            means[key].append(100 * (dr1 - mock))
    contributions = {key: math.fsum(draws) / len(draws) for key, draws in means.items()}
    full = math.fsum(contributions.values())
    documented = summary[name]
    assert math.isclose(full, documented["full_response_pp"], abs_tol=1e-11, rel_tol=0)
    checked = {}
    for row in documented["pairs_ranked_by_absolute_contribution"]:
        key = tuple(row["k_index"])
        assert key not in checked
        assert math.isclose(row["signed_pp"], contributions[key], abs_tol=1e-11, rel_tol=0)
        deletion = len(keys) * math.fsum(value for other, value in contributions.items() if other != key) / (len(keys) - 1)
        assert math.isclose(deletion, row["deleted_pp"], abs_tol=1e-11, rel_tol=0)
        checked[key] = deletion
        deleted_count += 1
    assert checked.keys() == contributions.keys()
    assert documented["sign_preserved_after_all_deletions"] == all(value * full > 0 for value in checked.values())
    assert documented["half_amplitude_preserved_after_all_deletions"] == all(
        abs(value) >= abs(full) / 2 for value in checked.values()
    )
    total_abs = math.fsum(abs(value) for value in contributions.values())
    top_abs = math.fsum(sorted(map(abs, contributions.values()))[-3:])
    assert math.isclose(top_abs / total_abs, documented["top_3_absolute_share"], abs_tol=1e-14)
    ladder = documented["exploratory_multi_pair_envelope"]
    ordering = sorted(contributions.values(), reverse=full > 0)
    worst = ladder["worst_signed_retained_fraction_by_removed_count"]
    assert len(worst) == len(keys)
    for count, expected in enumerate(worst):
        remaining = math.fsum(ordering[count:]) / (len(keys) - count)
        assert math.isclose(remaining / (full / len(keys)), expected, abs_tol=2e-12)
        subset_count += 1
    assert ladder["first_below_half"] == next((index for index, value in enumerate(worst) if value < .5), None)
    assert ladder["first_nonpositive"] == next((index for index, value in enumerate(worst) if value <= 0), None)
args.receipt.write_text(json.dumps({"passed": True, "archived_tile_checks": closure,
                                    "individual_deletions": deleted_count,
                                    "fixed_count_extrema": subset_count}, indent=2) + "\n")
