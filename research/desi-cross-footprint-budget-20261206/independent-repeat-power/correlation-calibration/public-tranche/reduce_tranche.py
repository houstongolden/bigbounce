"""Verify and reduce the frozen forty-bank public South repeat tranche offline."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from run_tranche import SEEDS, include_bank, initial_lineage

BOOTSTRAP_DRAWS = 65_536
BOOTSTRAP_SEED = 2026121241
BOOTSTRAP_CHUNK = 1024
CEILING = 1.05
BANK_AXES = (48, 32)


def ordered_folders(source):
    expected = [str(seed) for seed in SEEDS]
    completed = []
    for path in source.iterdir():
        name = path.name
        if name == ".writer.lock":
            continue
        parts = name.split("-", 2)
        if len(parts) == 3 and parts[0] == "attempt" and parts[1] in expected and path.is_dir():
            continue
        if name not in expected or not path.is_dir() or path.is_symlink():
            raise ValueError(f"Unexpected tranche entry: {name}")
        completed.append(name)
    if sorted(completed) != expected:
        missing = [name for name in expected if name not in completed]
        raise ValueError(f"Expected all 40 completed banks. Missing: {', '.join(missing)}")
    return [source / name for name in expected]


def finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def load_bank(folder, seed, seen, *, synthetic_fixture):
    receipt_bytes = (folder / "receipt.json").read_bytes()
    raw_bytes = (folder / "raw.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    raw_digest = hashlib.sha256(raw_bytes).hexdigest()
    if (type(receipt["seed"]) is not int or receipt["seed"] != seed or
            receipt["sha256"] != raw_digest):
        raise ValueError(f"Invalid receipt seed or raw hash for bank {seed}")

    raw = json.loads(raw_bytes)
    if ("fixture_kind" in raw) != synthetic_fixture:
        raise ValueError(f"Synthetic fixture mode does not match bank {seed}")
    if raw["allocations"] != {"balanced": [32, 32], "matched_budget": [48, 24]}:
        raise ValueError(f"Unexpected prefix allocations for bank {seed}")
    for field in ("native_error", "closure_error"):
        value = raw[field]
        if (not finite_number(value) or not 0 <= value < 1e-9 or
                not finite_number(receipt[field]) or receipt[field] != value):
            raise ValueError(f"Invalid {field} or receipt mismatch for bank {seed}")

    fingerprints = raw["fingerprints"]
    timings = raw["per_draw_seconds"]
    if (tuple(map(len, fingerprints)) != BANK_AXES or
            any(type(value) is not str or len(value) != 64 or
                any(c not in "0123456789abcdef" for c in value)
                for axis in fingerprints for value in axis)):
        raise ValueError(f"Malformed fingerprints for bank {seed}")
    if (tuple(map(len, timings)) != BANK_AXES or
            any(not finite_number(value) or value < 0 for axis in timings for value in axis)):
        raise ValueError(f"Invalid per-draw timings for bank {seed}")
    paint = sum(sum(axis) for axis in timings)
    wall = receipt["wall_seconds"]
    if (not finite_number(wall) or not finite_number(receipt["paint_loop_seconds"]) or
            receipt["paint_loop_seconds"] != paint or not 0 < paint < wall):
        raise ValueError(f"Invalid wall or paint timing for bank {seed}")

    if type(raw["seed"]) is not int:
        raise ValueError(f"Invalid raw seed type for bank {seed}")
    include_bank(raw, seen, seed)
    if type(receipt["lineage_count"]) is not int or receipt["lineage_count"] != len(seen):
        raise ValueError(f"Unexpected lineage count for bank {seed}")

    cells = np.asarray(raw["counts_minus_fkp_points"], dtype=np.float64)
    means = np.stack((cells[:, :24].mean(axis=(0, 1)), cells[:32, :].mean(axis=(0, 1))))
    if not np.isfinite(means).all():
        raise ValueError(f"Nonfinite prefix means for bank {seed}")
    return means, {
        "seed": seed,
        "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
        "raw_sha256": raw_digest,
        "lineage_count": len(seen),
        "wall_seconds": wall,
        "paint_loop_seconds": paint,
        "native_error": raw["native_error"],
        "closure_error": raw["closure_error"],
        "prefix_means": {"challenger_48_24": means[0].tolist(), "reference_32_32": means[1].tolist()},
    }


def centered(values):
    # Subtract a sample value first to keep identical resamples exactly constant.
    offsets = values - values[..., :1, :]
    return offsets - offsets.mean(axis=-2, keepdims=True)


def estimate(x, y):
    x, y = centered(x), centered(y)
    xx = (x * x).sum(axis=-2)
    yy = (y * y).sum(axis=-2)
    xy = (x * y).sum(axis=-2)
    if not np.isfinite(xx).all() or not np.isfinite(yy).all():
        raise ValueError("Nonfinite centered sum of squares")
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.sqrt(xx) / np.sqrt(yy)
        correlation = np.clip((xy / np.sqrt(xx)) / np.sqrt(yy), -1, 1)
    return correlation, ratio


def summarize_interval(values, *, percentile):
    defined = np.isfinite(values)
    interval = None
    if defined.all():
        interval = (np.percentile(values, [2.5, 97.5], method="linear").tolist()
                    if percentile else [float(values.min()), float(values.max())])
    return {"interval": interval, "undefined_count": int((~defined).sum())}


def bootstrap(x, y):
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    n, shells = x.shape
    draws = np.empty((2, BOOTSTRAP_DRAWS, shells))
    for start in range(0, BOOTSTRAP_DRAWS, BOOTSTRAP_CHUNK):
        stop = min(start + BOOTSTRAP_CHUNK, BOOTSTRAP_DRAWS)
        indices = rng.integers(0, n, size=(stop - start, n))
        draws[:, start:stop, :] = estimate(x[indices], y[indices])
    return draws


def finite_or_none(value):
    return float(value) if math.isfinite(value) else None


def shell_results(x, y):
    correlations, ratios = estimate(x, y)
    indices = np.arange(len(x))
    keep = indices[:, None] != indices[None, :]
    subset = np.broadcast_to(indices, keep.shape)[keep].reshape(len(x), len(x) - 1)
    leave_one_out = estimate(x[subset], y[subset])
    resamples = bootstrap(x, y)
    output = []
    for i, (correlation, ratio) in enumerate(zip(correlations, ratios)):
        fisher = None
        shape = None
        a, b = centered(x[:, i:i+1])[:, 0], centered(y[:, i:i+1])[:, 0]
        if math.isfinite(correlation) and abs(correlation) < 1:
            fisher = np.tanh(np.arctanh(correlation) +
                             np.array([-1, 1]) * 1.959963984540054 / math.sqrt(len(x) - 3)).tolist()
            a, b = a / a.std(), b / b.std()
            influence = a * b - correlation * (a*a + b*b) / 2
            weights = np.abs(influence - influence.mean())
            if weights.sum() > 0:
                top = int(weights.argmax())
                shape = {"share": float(weights[top] / weights.sum()), "seed": SEEDS[top]}
        output.append({
            "shell": i + 1,
            "prefix_correlation": finite_or_none(correlation),
            "challenger_to_reference_sd_ratio": finite_or_none(ratio),
            "correlation_leave_one_out_range": summarize_interval(leave_one_out[0][:, i], percentile=False),
            "sd_ratio_leave_one_out_range": summarize_interval(leave_one_out[1][:, i], percentile=False),
            "correlation_bootstrap_percentile_95": summarize_interval(resamples[0, :, i], percentile=True),
            "sd_ratio_bootstrap_percentile_95": summarize_interval(resamples[1, :, i], percentile=True),
            "correlation_normal_model_fisher_95": fisher,
            "top_absolute_centered_correlation_influence": shape,
        })
    return output


def covariance_diagnostics(x, y):
    a = centered(x[:, -1:])[:, 0]
    b = centered(y[:, -1:])[:, 0]
    u, v = a + CEILING*b, CEILING*b - a
    products = u * v
    rho = estimate(u[:, None], v[:, None])[0][0]
    gaussian = None
    if abs(rho) < 1:
        gaussian = float(rho * math.sqrt((len(a) - 2) / (1 - rho*rho)))
    product_sd = centered(products[:, None]).std(ddof=1)
    studentized = None
    if product_sd > 0:
        studentized = float(math.sqrt(len(a)) * products.mean() / product_sd)
    return {"ceiling": CEILING, "gaussian_correlation_statistic": gaussian,
            "studentized_covariance_statistic": studentized}


def reduce(source, history, pilot, archive, *, synthetic_fixture=False):
    folders = ordered_folders(source)
    seen = initial_lineage(history, pilot, archive)
    pairs, banks = zip(*(load_bank(folder, seed, seen, synthetic_fixture=synthetic_fixture)
                         for folder, seed in zip(folders, SEEDS)))
    x, y = np.stack(pairs).transpose(1, 0, 2)
    return {
        "status": "verified_complete",
        "completed_banks": len(banks),
        "scope": "Fixed public EZmock 1 high latitude South under the frozen painter and allocations",
        "interpretation": "Descriptive calibration on one mock. Bootstrap coverage and transfer remain open. "
                          "The stopped 32/32 decision stands.",
        "primary_shell": 9,
        "bootstrap": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED, "generator": "PCG64"},
        "banks": banks,
        "total_bank_wall_seconds": math.fsum(bank["wall_seconds"] for bank in banks),
        "total_paint_loop_seconds": math.fsum(bank["paint_loop_seconds"] for bank in banks),
        "max_normalized_closure_residual": max(max(bank["native_error"], bank["closure_error"])
                                               for bank in banks),
        "shells": shell_results(x, y),
        "shell_9_covariance": covariance_diagnostics(x, y),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "history", "pilot", "archive"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--synthetic-fixture", action="store_true",
                        help="Label an offline synthetic smoke test as synthetic in its result")
    args = parser.parse_args()
    try:
        result = reduce(args.source, args.history, args.pilot, args.archive,
                        synthetic_fixture=args.synthetic_fixture)
        if args.synthetic_fixture:
            result["status"] = "synthetic_fixture_verified"
            result["scope"] = "Synthetic transformations of public pilot banks"
            result["interpretation"] = "Software verification only. No scientific endpoint was measured."
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        parser.exit(1, f"Tranche reduction failed: {error}\n")


if __name__ == "__main__":
    main()
