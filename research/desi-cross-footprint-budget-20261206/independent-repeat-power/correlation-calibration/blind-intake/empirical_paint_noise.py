"""Stress Gaussian paint-noise planning with released EZmock 1 pairs."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import runpy
import tarfile

import numpy as np

from verify_banks import read_json, verify_raw

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = {
    "north": ("north-tranche/reduction.json", "banks",
              "b3a23d36cc1a725ee95f0c780caaded8876536b440d704afd8aa205cab90554a"),
    "south": ("public-tranche/public-tranche-reduction.json", "public-tranche-banks",
              "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370"),
}
GAUSSIAN_SHA = "ed8ba5f73f7adf60c078f691bfae8d31d3af33875dcdba1f763f0f166eaae5c0"
SEED = 2026120907
DRAWS = 200_000


def pinned_json(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected published reference digest: {path.name}")
    return read_json(raw)


def archive_pairs(path, cap, seen):
    ledger_path, member_root, ledger_sha = REFERENCES[cap]
    banks = pinned_json(ROOT / ledger_path, ledger_sha)["banks"]
    if len(banks) != 40 or len({bank["seed"] for bank in banks}) != 40:
        raise ValueError(f"Unexpected number of distinct published banks for {cap}")
    pairs = []
    with tarfile.open(path, "r:gz") as archive:
        for bank in banks:
            seed = bank["seed"]
            member = archive.getmember(f"{member_root}/{seed}/raw.json")
            if not member.isfile():
                raise ValueError("Expected a regular archive member")
            with archive.extractfile(member) as stream:
                means, _ = verify_raw(stream.read(), bank["raw_sha256"], seed, cap, seen)
            pairs.append(means)
    return np.asarray(pairs)


def log_ratio(rows):
    sd = rows.std(axis=-2, ddof=1)
    if np.any(sd == 0):
        raise ValueError("Degenerate resampled standard deviation")
    return np.log(sd[..., 0] / sd[..., 1])


def sample_log_ratios(rows, size, count, rng):
    indices = rng.integers(len(rows), size=(count, size))
    return log_ratio(rows[indices])


def summarize(rows, exact, size, rng, gaussian_variance):
    draws = sample_log_ratios(rows, size, DRAWS, rng)
    mean = draws.mean()
    variance = draws.var(ddof=1)
    # Reuse each index matrix so deletion comparisons share Monte Carlo noise.
    indices = rng.integers(len(rows) - 1, size=(10_000, size))
    deleted_variances, recalibrated_ratios = [], []
    for index in range(len(rows)):
        retained = np.delete(rows, index, axis=0)
        estimate = float(log_ratio(retained[indices]).var(ddof=1))
        rho = float(np.corrcoef(retained.T)[0, 1])
        deleted_variances.append(estimate)
        recalibrated_ratios.append(estimate / gaussian_variance(size, rho))
    return {
        "banks_per_batch": size,
        "bias_relative_to_empirical_log_sd_ratio": float(mean - log_ratio(rows)),
        "mean_mc_se": math.sqrt(variance / DRAWS),
        "variance": float(variance),
        "variance_mc_se": float(np.std((draws - mean)**2, ddof=1) / math.sqrt(DRAWS)),
        "exact_gaussian_variance": exact,
        "variance_over_gaussian": float(variance / exact),
        "leave_one_bank_out_variance_range": [min(deleted_variances), max(deleted_variances)],
        "leave_one_bank_out_recalibrated_ratio_range": [min(recalibrated_ratios), max(recalibrated_ratios)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("north", type=Path)
    parser.add_argument("south", type=Path)
    args = parser.parse_args()
    reference = pinned_json(ROOT / "finite-paint-variance/result.json", GAUSSIAN_SHA)
    gaussian_variance = runpy.run_path(str(ROOT / "finite-paint-variance/finite-paint-variance.py"))["series_variance"]
    rng = np.random.default_rng(SEED)
    seen = set()
    caps = {}
    for prediction in reference["caps"]:
        cap = prediction["cap"]
        rows = archive_pairs(getattr(args, cap), cap, seen)
        rho = float(np.corrcoef(rows.T)[0, 1])
        if not math.isclose(rho, prediction["correlation"], rel_tol=1e-12):
            raise ValueError("Empirical and Gaussian reference correlations disagree")
        caps[cap] = {
            "released_banks": len(rows),
            "empirical_log_sd_ratio": float(log_ratio(rows)),
            "correlation": rho,
            "batches": [summarize(rows, batch["exact_variance"], batch["banks"], rng, gaussian_variance)
                        for batch in prediction["batches"] if batch["banks"] in (10, 20)],
        }
    if len(seen) != 80 * 80:
        raise ValueError("Unexpected number of distinct draw fingerprints")
    print(json.dumps({
        "scope": "IID resampling of paired shell-9 means from one released EZmock realization",
        "seed": SEED,
        "replicates_per_batch_size": DRAWS,
        "replicates_per_deletion": 10_000,
        "caps": caps,
    }, indent=2))


if __name__ == "__main__":
    main()
