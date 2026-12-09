"""Conditional power for detecting cross-mock dispersion in a cap contrast."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from scipy.stats import chi2

NORTH_DIGEST = "b3a23d36cc1a725ee95f0c780caaded8876536b440d704afd8aa205cab90554a"
SOUTH_DIGEST = "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370"


def read_calibration(path, expected_digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ValueError(f"Unexpected calibration digest for {path}")
    record = json.loads(raw)
    shell9 = next(row for row in record["shells"] if row["shell"] == 9)
    return {
        "correlation": shell9["prefix_correlation"],
        "seconds_per_bank": record["total_bank_wall_seconds"] / record["completed_banks"],
    }


def scenario(mocks, cap_banks, correlations):
    degrees = mocks - 1
    variance = sum(1 - rho**2 for rho in correlations) / (cap_banks - 1)
    cutoff = float(chi2.ppf(0.95, degrees))
    effects = (0.10, 0.15, 0.20)
    return {
        "mocks": mocks,
        "banks_per_cap_per_mock": cap_banks,
        "within_mock_contrast_sd": math.sqrt(variance),
        "power": {
            str(tau): float(chi2.sf(cutoff * variance / (variance + tau**2), degrees))
            for tau in effects
        },
        "tau_at_80_percent_power": math.sqrt(variance * (cutoff / chi2.ppf(0.20, degrees) - 1)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("north", type=Path)
    parser.add_argument("south", type=Path)
    args = parser.parse_args()
    caps = [read_calibration(args.north, NORTH_DIGEST), read_calibration(args.south, SOUTH_DIGEST)]
    cases = [(4, 40), (5, 32), (8, 20), (10, 16), (16, 10)]
    print(json.dumps({
        "scope": "Model-based planning only, no independent mock data",
        "caps": caps,
        "total_banks": 320,
        "serial_bank_hours": 160 * sum(cap["seconds_per_bank"] for cap in caps) / 3600,
        "designs": [scenario(k, m, [cap["correlation"] for cap in caps]) for k, m in cases],
    }, indent=2))


if __name__ == "__main__":
    main()
