"""Compare the response to opposite injected contrasts under identical synthetic noise."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import median, quantiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repeated_data_receipt", type=Path)
    args = parser.parse_args()
    payload = args.repeated_data_receipt.read_bytes()
    data = json.loads(payload)
    by_injection = {
        case["injected"]: {row["trial"]: row["fitted_contrast"] for row in case["rows"]}
        for case in data["results"]
    }
    minus, zero, plus = (by_injection[key] for key in (-40, 0, 40))
    common = sorted(set(minus) & set(zero) & set(plus))
    shifts = [plus[trial] - minus[trial] for trial in common]
    q1, med, q3 = quantiles(shifts, n=4)
    if med != median(shifts):
        raise ValueError("Unexpected quantile convention")
    print(json.dumps({
        "receipt_sha256": hashlib.sha256(payload).hexdigest(),
        "planned_reused_noise_draws": data["trials_per_case"],
        "complete_triplets": len(common),
        "excluded_draw_ids": sorted(set(range(data["trials_per_case"])) - set(common)),
        "injected_endpoint_change": 80,
        "fitted_endpoint_change_median": med,
        "fitted_endpoint_change_interquartile_interval": [q1, q3],
        "positive_endpoint_change": sum(shift > 0 for shift in shifts),
        "same_sign_endpoint_fits": sum(minus[trial] * plus[trial] > 0 for trial in common),
        "both_injected_signs_recovered": sum(minus[trial] < 0 < plus[trial] for trial in common),
        "all_three_fits_in_injection_order": sum(minus[trial] < zero[trial] < plus[trial] for trial in common),
    }, indent=2))


if __name__ == "__main__":
    main()
