"""Independently sum multinomial probabilities for frozen planning rules."""
import json
import math
import sys
from pathlib import Path


def direct(n, margin_percent, cutoff_percent, q, delta):
    if cutoff_percent >= 0 or not abs(delta) < q < 1:
        raise ValueError("Direct replay expects a negative cutoff and an interior planning scenario")
    log_factorials = [math.lgamma(count + 1) for count in range(n + 1)]
    log_new = math.log((q + delta) / 2)
    log_reference = math.log((q - delta) / 2)
    log_agreement = math.log1p(-q)
    terms = []
    for disagreements in range(n + 1):
        # Integer score inequality, with square root rounded upward exactly.
        squared = cutoff_percent**2 * max(disagreements, 1)
        ceiling = math.isqrt(squared - 1) + 1
        upper = min(disagreements, (100 * disagreements + n * margin_percent - ceiling) // 200)
        lower = max(0, disagreements - upper)
        if lower > upper:
            continue
        agreement = n - disagreements
        base = log_factorials[n] - log_factorials[agreement] + agreement * log_agreement
        for new in range(lower, upper + 1):
            reference = disagreements - new
            terms.append(math.exp(
                base - log_factorials[new] - log_factorials[reference]
                + new * log_new + reference * log_reference
            ))
    return math.fsum(terms)


source = json.loads(Path(sys.argv[1]).read_text())
measurements = []
for n, margins in source["results"].items():
    for margin, rule in margins.items():
        for row in rule["scenarios"]:
            independent = direct(int(n), round(100 * float(margin)),
                                 round(100 * rule["cutoff"]), row["q"], row["delta"])
            archived = row["unconditional"]
            measurements.append({
                "n": int(n), "margin": float(margin), "q": row["q"], "delta": row["delta"],
                "archive": archived, "direct": independent,
                "absolute_error": abs(independent - archived),
            })

print(json.dumps({
    "scenario_count": len(measurements),
    "max_absolute_error": max(row["absolute_error"] for row in measurements),
    "max_relative_error": max(row["absolute_error"] / row["direct"] for row in measurements if row["direct"] > 0),
    "measurements": measurements,
}, indent=2, allow_nan=False))
