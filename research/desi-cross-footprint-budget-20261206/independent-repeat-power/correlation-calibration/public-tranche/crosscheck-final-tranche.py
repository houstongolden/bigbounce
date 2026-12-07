"""Independent read-only check of the committed public South reduction."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SEEDS = list(range(2026121201, 2026121241))


def require(test, label):
    if not test:
        raise ValueError(label)


def close(actual, expected, label):
    if expected is None or not np.all(np.isfinite(expected)):
        require(actual is None, label)
    else:
        require(actual is not None, label)
        np.testing.assert_allclose(actual, expected, atol=2e-12, rtol=2e-11, err_msg=label)


def statistics(x, y):
    # Work shell by shell with observations on the last axis.
    x = x - x[..., :1]
    y = y - y[..., :1]
    dx = x - x.mean(axis=-1, keepdims=True)
    dy = y - y.mean(axis=-1, keepdims=True)
    sx = np.linalg.norm(dx, axis=-1)
    sy = np.linalg.norm(dy, axis=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.sum(dx * dy, axis=-1) / (sx * sy)
        return np.clip(corr, -1, 1), sx / sy


def interval(record, samples, bootstrap, label):
    missing = np.count_nonzero(~np.isfinite(samples))
    require(record["undefined_count"] == missing, label)
    bounds = None if missing else (np.quantile(samples, [.025, .975], method="linear")
                                   if bootstrap else [samples.min(), samples.max()])
    close(record["interval"], bounds, label)


def check_shells(pairs, report):
    indices = np.random.Generator(np.random.PCG64(2026121241)).integers(40, size=(65536, 40))
    require(len(report["shells"]) == 9, "shell count")
    for number, row in enumerate(report["shells"], 1):
        x, y = pairs[:, :, number - 1].T
        require(row["shell"] == number, "shell order")
        corr, ratio = statistics(x, y)
        close(row["prefix_correlation"], corr, "correlation")
        close(row["challenger_to_reference_sd_ratio"], ratio, "SD ratio")
        fisher, influence = None, None
        if np.isfinite(corr) and abs(corr) < 1:
            z = np.arctanh(corr)
            width = 1.959963984540054 / math.sqrt(len(x) - 3)
            fisher = np.tanh([z - width, z + width])
            a, b = (x - x.mean()) / x.std(), (y - y.mean()) / y.std()
            term = a*b - corr*(np.square(a) + np.square(b))/2
            magnitudes = abs(term - term.mean())
            total = math.fsum(magnitudes)
            if total:
                index = int(magnitudes.argmax())
                influence = {"seed": SEEDS[index], "share": magnitudes[index] / total}
        close(row["correlation_normal_model_fisher_95"], fisher, "Fisher sensitivity")
        actual = row["top_absolute_centered_correlation_influence"]
        if influence is None:
            require(actual is None, "undefined influence")
        else:
            require(actual["seed"] == influence["seed"], "leading influence seed")
            close(actual["share"], influence["share"], "influence share")
        jack = np.array([statistics(np.delete(x, i), np.delete(y, i)) for i in range(40)]).T
        boot = np.concatenate([np.asarray(statistics(x[idx], y[idx]))
                               for idx in np.array_split(indices, 32)], axis=1)
        for k, name in enumerate(("correlation", "sd_ratio")):
            interval(row[name + "_leave_one_out_range"], jack[k], False, name)
            interval(row[name + "_bootstrap_percentile_95"], boot[k], True, name)
    a, b = pairs[:, :, -1].T
    a, b = a - a.mean(), b - b.mean()
    plus, minus = a + 1.05*b, 1.05*b - a
    products = plus * minus
    rho, _ = statistics(plus, minus)
    diagnostic = report["shell_9_covariance"]
    require(diagnostic["ceiling"] == 1.05, "ceiling")
    close(diagnostic["gaussian_correlation_statistic"],
          rho * math.sqrt(38 / (1 - rho*rho)) if abs(rho) < 1 else None, "Gaussian statistic")
    sd = products.std(ddof=1)
    close(diagnostic["studentized_covariance_statistic"],
          math.sqrt(40) * products.mean()/sd if sd else None, "studentized covariance")


def main():
    source = ROOT / "public-tranche-banks"
    target = ROOT / "public-tranche-reduction.json"
    require(not source.is_symlink() and not target.is_symlink(), "redirected inputs")
    for seed in SEEDS:
        folder = source / str(seed)
        require(folder.is_dir() and not folder.is_symlink(), "awaiting 40 committed banks")
        for name in ("raw.json", "receipt.json"):
            path = folder / name
            require(not path.is_symlink() and path.is_file(), "awaiting complete bank files")
    result = json.loads(target.read_bytes())
    require(result["status"] == "verified_complete" and result["completed_banks"] == 40,
            "awaiting verified primary reduction")
    require(result["scope"] == "Fixed public EZmock 1 high latitude South under the frozen painter and allocations"
            and result["primary_shell"] == 9, "scope")
    require(result["interpretation"] == "Descriptive calibration on one mock. Bootstrap coverage and transfer remain open. The stopped 32/32 decision stands.", "interpretation")
    require(result["bootstrap"] == {"draws": 65536, "seed": 2026121241, "generator": "PCG64"}, "bootstrap")
    require([bank["seed"] for bank in result["banks"]] == SEEDS, "frozen seed order")
    seen = set()
    pairs = []
    for seed, row in zip(SEEDS, result["banks"]):
        folder = source / str(seed)
        receipt_bytes = (folder / "receipt.json").read_bytes()
        raw_bytes = (folder / "raw.json").read_bytes()
        receipt = json.loads(receipt_bytes)
        require(hashlib.sha256(receipt_bytes).hexdigest() == row["receipt_sha256"], "receipt digest")
        require(hashlib.sha256(raw_bytes).hexdigest() == row["raw_sha256"] == receipt["sha256"], "raw digest")
        raw = json.loads(raw_bytes)
        require("fixture_kind" not in raw and raw["region"] == "SGC_high" and
                seed == receipt["seed"] == raw["seed"], "source identity")
        require(raw["allocations"] == {"balanced": [32, 32], "matched_budget": [48, 24]}, "allocations")
        ids = set(raw["fingerprints"][0] + raw["fingerprints"][1])
        require(len(ids) == 80 and not seen.intersection(ids), "duplicate draw")
        seen.update(ids)
        require(receipt["lineage_count"] == 1600 + len(seen) == row["lineage_count"], "lineage count")
        for field in ("wall_seconds", "paint_loop_seconds", "native_error", "closure_error"):
            require(receipt[field] == row[field], field)
        close(receipt["paint_loop_seconds"],
              math.fsum(value for axis in raw["per_draw_seconds"] for value in axis), "paint timings")
        cells = np.asarray(raw["counts_minus_fkp_points"], dtype=float)
        require(cells.shape == (48, 32, 9) and np.isfinite(cells).all(), "cells")
        # Sum each shell independently with compensated accumulation.
        pair = []
        for key, prefix in (("challenger_48_24", cells[:, :24]), ("reference_32_32", cells[:32])):
            means = [math.fsum(shell.flat)/shell.size for shell in prefix.T]
            close(row["prefix_means"][key], means, "prefix")
            pair.append(means)
        pairs.append(pair)
    check_shells(np.asarray(pairs), result)
    for key in ("wall_seconds", "paint_loop_seconds"):
        close(result["total_bank_wall_seconds" if key == "wall_seconds" else "total_paint_loop_seconds"],
              math.fsum(row[key] for row in result["banks"]), "total timing")
    close(result["max_normalized_closure_residual"],
          max(max(row["native_error"], row["closure_error"]) for row in result["banks"]), "closure maximum")
    print("Verified 40 bank pairs, 80 file digests, nine shells, and shell 9 covariance.")


if __name__ == "__main__":
    main()
