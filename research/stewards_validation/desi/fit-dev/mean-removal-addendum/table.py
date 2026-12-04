"""Print the four first-shell rows directly from the frozen window receipt."""
import json
from pathlib import Path

receipt = Path(__file__).resolve().parents[2] / "discrete-global-ic/results.json"
data = json.loads(receipt.read_text())["estimates"]
for cap, name in [("NGC", "North"), ("SGC", "South")]:
    for side in ["low", "high"]:
        r = data[f"{cap}-{side}-box1"]
        assert r["shell_counts"][0] == 658
        case = next(c for c in r["cases"] if c["input_fnl"] == 100)
        mono, quad = case["subtraction_0_2"]
        print(f"{name}, {side} & {case['unconstrained_zero']:,.0f} & {mono[0]:,.0f} & {quad[0]:+,.0f} "+r"\\")
