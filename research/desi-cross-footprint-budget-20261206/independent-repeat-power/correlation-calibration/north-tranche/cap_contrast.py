"""Exploratory shell 9 contrast conditional on the public EZmock 1 inputs."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def shell_pairs(path, first_seed, expected_hash):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"Reduction digest mismatch: {path}")
    data = json.loads(raw)
    if [bank["seed"] for bank in data["banks"]] != list(range(first_seed, first_seed + 40)):
        raise ValueError(f"Unexpected bank sequence: {path}")
    return np.asarray([
        [bank["prefix_means"][prefix][8] for prefix in ("challenger_48_24", "reference_32_32")]
        for bank in data["banks"]
    ])


def log_ratio(pairs):
    deviations = pairs.std(axis=-2, ddof=1)
    if not np.all(np.isfinite(deviations) & (deviations > 0)):
        raise ValueError("Every arm must have a positive finite sample SD")
    return np.log(deviations[..., 0]) - np.log(deviations[..., 1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("north", type=Path)
    parser.add_argument("south", type=Path)
    args = parser.parse_args()
    north = shell_pairs(args.north, 2026121301, "b3a23d36cc1a725ee95f0c780caaded8876536b440d704afd8aa205cab90554a")
    south = shell_pairs(args.south, 2026121201, "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370")
    seed, draws = 2026121342, 65_536
    generator = np.random.Generator(np.random.PCG64(seed))
    north_indices = generator.integers(len(north), size=(draws, len(north)))
    south_indices = generator.integers(len(south), size=(draws, len(south)))
    boot = log_ratio(north[north_indices]) - log_ratio(south[south_indices])
    point = log_ratio(north) - log_ratio(south)
    interval = np.quantile(boot, [0.025, 0.975])
    print(json.dumps({
        "scope": "Exploratory shell 9 contrast of independently drawn paint banks on fixed public EZmock 1 North and South catalogues",
        "generator": "PCG64",
        "bootstrap_seed": seed,
        "bootstrap_draws": draws,
        "log_ratio_of_sd_ratios": float(point),
        "log_ratio_percentile_95": interval.tolist(),
        "ratio_of_sd_ratios": float(np.exp(point)),
        "ratio_percentile_95": np.exp(interval).tolist(),
    }, indent=2))


if __name__ == "__main__":
    main()
