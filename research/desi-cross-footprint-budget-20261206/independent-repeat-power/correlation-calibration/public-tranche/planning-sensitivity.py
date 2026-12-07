"""Scenario-sized comparison after DESI's fixed public South calibration."""
import argparse
import json
from pathlib import Path
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("tranche", type=Path)
parser.add_argument("--sizing-source", type=Path, default=Path(__file__).resolve().parents[2])
args = parser.parse_args()
sys.path.insert(0, str(args.sizing_source))
from calculate import scenario

archive = json.loads((args.sizing_source/"result.json").read_text())
public = json.loads(args.tranche.read_text())
assert (public["status"], public["completed_banks"]) == ("verified_complete",40)
assert archive["pilot_joint_80_bound_pairs"] == 615
north = [row for row in archive["pilot"] if row["footprint"] == "NGC"]
assert [row["shell"] for row in north] == list(range(1,10))
updated = []
for row in public["shells"]:
    shell = row["shell"]
    ceiling = .95 if shell == 1 else 1.05
    updated.append({"footprint":"SGC", "shell":shell, **scenario(
        row["challenger_to_reference_sd_ratio"], ceiling, row["prefix_correlation"])})
assert [row["shell"] for row in updated] == list(range(1,10))
rows = north + updated
assert all(row["joint_80_bound_pairs"] is not None for row in rows)
bottleneck = max(rows, key=lambda row:row["joint_80_bound_pairs"])
duration = archive["median_serial_paint_seconds_per_pair"]
ninth = public["shells"][8]
assert ninth["shell"] == 9
stress = scenario(
    ninth["sd_ratio_bootstrap_percentile_95"]["interval"][1], 1.05,
    ninth["prefix_correlation"])
assert stress["unreachable_reason"] == "at_or_above_ceiling"
print(json.dumps(dict(
    label="Conditional Gaussian planning sensitivity on fixed public mock",
    preserved_north="Earlier crossed-moment planning inputs",
    new_south="Forty-bank empirical point estimates",
    earlier_joint_bound_pairs=615, new_joint_bound_pairs=bottleneck["joint_80_bound_pairs"],
    bottleneck=bottleneck, assumed_seconds_per_north_south_pair=duration,
    new_serial_paint_hours=bottleneck["joint_80_bound_pairs"]*duration/3600,
    south_shell_9_point_scenario=updated[8],
    south_shell_9_upper_ratio_stress=stress, all_gates=rows), indent=2, allow_nan=False))
