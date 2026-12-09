"""Independent read-only check of the committed public North reduction."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

LANE = Path(__file__).resolve().parent
ROOT = LANE.parent
SEEDS = tuple(range(2026121301, 2026121341))
BOOTSTRAP = {"draws": 65_536, "seed": 2026121341, "generator": "PCG64"}
PRIOR_COUNT = 4800
CLOSURE_LIMIT = 1e-9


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


def check_shells(pairs, report, seeds, bootstrap):
    count = len(seeds)
    indices = np.random.Generator(np.random.PCG64(bootstrap["seed"])).integers(
        count, size=(bootstrap["draws"], count))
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
                influence = {"seed": seeds[index], "share": magnitudes[index] / total}
        close(row["correlation_normal_model_fisher_95"], fisher, "Fisher sensitivity")
        actual = row["top_absolute_centered_correlation_influence"]
        if influence is None:
            require(actual is None, "undefined influence")
        else:
            require(actual["seed"] == influence["seed"], "leading influence seed")
            close(actual["share"], influence["share"], "influence share")
        jack = np.array([statistics(np.delete(x, i), np.delete(y, i)) for i in range(count)]).T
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
          rho * math.sqrt((count - 2) / (1 - rho*rho)) if abs(rho) < 1 else None, "Gaussian statistic")
    sd = products.std(ddof=1)
    close(diagnostic["studentized_covariance_statistic"],
          math.sqrt(count) * products.mean()/sd if sd else None, "studentized covariance")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def add_bank(raw, seen):
    fingerprints = raw["fingerprints"]
    require(isinstance(fingerprints, list) and all(isinstance(axis, list) for axis in fingerprints),
            "fingerprint containers")
    fingerprints = [value for axis in fingerprints for value in axis]
    require(len(fingerprints) == 80 and all(type(value) is str and len(value) == 64
            and set(value) <= set("0123456789abcdef") for value in fingerprints), "fingerprints")
    ids = set(fingerprints)
    require(len(ids) == 80 and ids.isdisjoint(seen), "duplicate draw")
    seen.update(ids)


def historical_lineage():
    archive = ROOT / "painter-replay/archive"
    history = ROOT / "immutable-replay"
    pilot = ROOT / "public-repeat-banks"
    seen = set()
    for cap in ("NGC", "SGC"):
        add_bank(read(archive / f"result-{cap}.json"), seen)
    for trial in range(1, 8):
        folder = history / f"trial-{trial:02d}"
        for cap in ("NGC", "SGC"):
            raw = (folder / f"raw-{cap}.json").read_bytes()
            gate = read(folder / f"{cap}-gates.json")
            require(gate["trial"] == trial and gate["raw_sha256"] == digest(raw), "historical trial digest")
            add_bank(json.loads(raw), seen)
    for seed in range(2026121121, 2026121125):
        raw = (pilot / f"raw-{seed}.json").read_bytes()
        receipt = read(pilot / f"bank-{seed}.json")
        require(receipt["seed"] == seed and receipt["sha256"] == digest(raw), "pilot digest")
        add_bank(json.loads(raw), seen)
    require(len(seen) == 1600, "starting South lineage")
    published_bytes = (ROOT / "final-public-artifact/public-tranche-reduction.json").read_bytes()
    require(digest(published_bytes) == "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370",
            "published South digest")
    published = json.loads(published_bytes)
    for seed, row in zip(range(2026121201, 2026121241), published["banks"], strict=True):
        folder = ROOT / "public-tranche-banks" / str(seed)
        raw, receipt = (folder / "raw.json").read_bytes(), (folder / "receipt.json").read_bytes()
        require(seed == row["seed"] and digest(raw) == row["raw_sha256"]
                and digest(receipt) == row["receipt_sha256"], "published South bank digests")
        add_bank(json.loads(raw), seen)
        require(len(seen) == row["lineage_count"], "South lineage")
    require(len(seen) == PRIOR_COUNT, "starting North lineage")
    return seen


def finite(value):
    return type(value) in (float, int) and math.isfinite(value)


def verify(source, target, *, synthetic=False):
    require(source.is_dir() and not source.is_symlink() and not target.is_symlink(), "redirected inputs")
    expected = {str(seed) for seed in SEEDS}
    require({path.name for path in source.iterdir() if path.name.isdecimal()} == expected,
            "awaiting exactly 40 committed banks")
    for seed in SEEDS:
        folder = source / str(seed)
        require(folder.is_dir() and not folder.is_symlink(), "awaiting 40 committed bank directories")
        for name in ("raw.json", "receipt.json"):
            path = folder / name
            require(not path.is_symlink() and path.is_file(), "awaiting complete bank files")

    result = read(target)
    status = "synthetic_fixture_verified" if synthetic else "verified_complete"
    require(result["status"] == status and result["completed_banks"] == 40, "awaiting verified primary reduction")
    scope = ("Synthetic North software fixture" if synthetic else
             "Fixed public EZmock 1 high latitude North under the frozen painter and allocations")
    interpretation = ("Software verification only. No scientific endpoint was measured." if synthetic else
                      "Descriptive calibration on one mock. Bootstrap coverage and transfer remain open. "
                      "The stopped 32/32 decision stands.")
    require(result["scope"] == scope and result["primary_shell"] == 9, "scope")
    require(result["interpretation"] == interpretation, "interpretation")
    require(result["bootstrap"] == BOOTSTRAP, "bootstrap")
    require(tuple(bank["seed"] for bank in result["banks"]) == SEEDS, "frozen seed order")

    seen = historical_lineage()
    pairs = []
    for seed, row in zip(SEEDS, result["banks"], strict=True):
        folder = source / str(seed)
        receipt_bytes, raw_bytes = (folder / "receipt.json").read_bytes(), (folder / "raw.json").read_bytes()
        receipt, raw = json.loads(receipt_bytes), json.loads(raw_bytes)
        require(digest(receipt_bytes) == row["receipt_sha256"], f"receipt digest for {seed}")
        require(digest(raw_bytes) == row["raw_sha256"] == receipt["sha256"], f"raw digest for {seed}")
        require(("fixture_kind" in raw) == synthetic and raw["region"] == "NGC_high" and
                seed == receipt["seed"] == raw["seed"], f"source identity for {seed}")
        require(raw["allocations"] == {"balanced": [32, 32], "matched_budget": [48, 24]}, "allocations")
        require(tuple(map(len, raw["fingerprints"])) == (48, 32), "fingerprint axis sizes")
        add_bank(raw, seen)
        require(len(seen) == receipt["lineage_count"] == row["lineage_count"], f"lineage count for {seed}")
        for field in ("wall_seconds", "paint_loop_seconds", "native_error", "closure_error"):
            require(finite(receipt[field]) and receipt[field] == row[field], field)
        for field in ("native_error", "closure_error"):
            require(finite(raw[field]) and 0 <= raw[field] == receipt[field] < CLOSURE_LIMIT, field)
        timings = raw["per_draw_seconds"]
        require(tuple(map(len, timings)) == (48, 32) and
                all(finite(value) and value >= 0 for axis in timings for value in axis), "draw timings")
        require(0 < receipt["paint_loop_seconds"] < receipt["wall_seconds"], "wall timing")
        close(receipt["paint_loop_seconds"], math.fsum(value for axis in timings for value in axis), "paint timing")

        cells = np.asarray(raw["counts_minus_fkp_points"], dtype=float)
        require(cells.shape == (48, 32, 9) and np.isfinite(cells).all(), "cells")
        pair = []
        for key, prefix in (("challenger_48_24", cells[:, :24]), ("reference_32_32", cells[:32])):
            means = [math.fsum(shell.flat) / shell.size for shell in prefix.T]
            close(row["prefix_means"][key], means, f"{key} for {seed}")
            pair.append(means)
        pairs.append(pair)
    require(len(seen) == 8000, "final North lineage")
    check_shells(np.asarray(pairs), result, SEEDS, BOOTSTRAP)
    for header, key in (("total_bank_wall_seconds", "wall_seconds"),
                        ("total_paint_loop_seconds", "paint_loop_seconds")):
        close(result[header], math.fsum(row[key] for row in result["banks"]), header)
    close(result["max_normalized_closure_residual"],
          max(max(row["native_error"], row["closure_error"]) for row in result["banks"]), "closure maximum")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=LANE / "banks")
    parser.add_argument("target", nargs="?", type=Path, default=LANE / "reduction.json")
    args = parser.parse_args()
    try:
        verify(args.source, args.target)
    except (AssertionError, OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        parser.exit(1, f"Independent North verification failed: {error}\n")
    print("Verified 40 North bank pairs, 80 file digests, 8,000 total fingerprints, nine shells, covariance and timings.")


if __name__ == "__main__":
    main()
