"""Compare the preregistered 0.049 buffer with the nominal 0.05 calculation."""
import json

from envelope import ROOT, select

base = json.loads((ROOT / "result.json").read_text())["results"]
comparison = {}
for count in (499, 1000, 2000):
    for margin in (.01, .02):
        score, cutoff, _, proof, _ = select(count, margin, .05)
        original = base[str(count)][str(margin)]
        original_power = next(row["unconditional"] for row in original["scenarios"] if row["q"] == .05 and row["delta"] == 0.)
        comparison[f"{count}:{margin}"] = {"buffered_cutoff": original["cutoff"],
            "nominal_cutoff": cutoff, "nominal_calibration": proof,
            "buffered_power": original_power, "nominal_power": score.power(.05, 0.)}
print(json.dumps(comparison, indent=2, allow_nan=False))
