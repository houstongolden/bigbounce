"""Render the terminal gate decision from raw and gate JSON receipts."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
CAPS = ("NGC", "SGC")
SOURCES = {
    1: ("01", "01"), 2: ("01", "01"), 3: ("01", "02"), 4: ("03", "03"),
    5: ("04", "04"), 6: ("05", "05"), 7: ("05", "05"),
}

def read(path):
    return json.loads(path.read_text())

def trial_path(trial, cap):
    checkpoint = SOURCES[trial][CAPS.index(cap)]
    return BASE / f"checkpoint-{checkpoint}" / f"trial-{trial:02d}"

trials = {
    cap: [read(trial_path(index, cap) / f"{cap}-gates.json") for index in SOURCES]
    for cap in CAPS
}
stop = trials["SGC"][-1]
failed_shell = max(range(9), key=stop["all_se_ratios"].__getitem__)
shell_grid = read(trial_path(7, "SGC") / "raw-SGC.json")["k_h_mpc"]
assert all(row["all_pass"] for row in trials["NGC"] + trials["SGC"][:-1])
assert stop["gates"] == {"first_shell": True, "all_shells": False, "paint_budget": True}
assert [i for i, ratio in enumerate(stop["all_se_ratios"]) if ratio > 1.05] == [failed_shell]
ranges = {
    cap: sorted(100 * (1 - row["first_shell_se_ratio"]) for row in trials[cap])[::len(SOURCES)-1]
    for cap in CAPS
}
summary = {
    "mock": "public DESI EZmock 1",
    "completed_pairs": 7,
    "passing_pairs": 6,
    "required_passing_pairs": 59,
    "new_distinct_draws": 1120,
    "certified": False,
    "reference_qso_lrg": [32, 32],
    "challenger_qso_lrg": [48, 24],
    "first_shell_limit": .95,
    "all_shell_limit": 1.05,
    "first_shell_improvement_pct": ranges,
    "stop": {
        "trial": 7, "footprint": "SGC", "shell": failed_shell + 1,
        "shell_center_h_mpc": shell_grid[failed_shell],
        **{key: stop[key] for key in ("first_shell_se_ratio", "greatest_se_ratio",
                                     "paint_seconds_balanced", "paint_seconds_challenger")},
    },
    "footprints": trials,
}
(ROOT / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")

figure, (repeat, shells) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
for cap, title, color, marker in zip(CAPS, ("North", "South"), ("#305f83", "#a54d2e"), ("o", "s")):
    repeat.plot(list(SOURCES), [row["greatest_se_ratio"] for row in trials[cap]],
                color=color, marker=marker, linewidth=1.7, label=title)
repeat.scatter(7, stop["greatest_se_ratio"], s=110, facecolors="none", edgecolors="#a54d2e")
repeat.set(title="Worst shell across fresh draw pairs", xlabel="Trial pair", ylabel="Standard-error ratio", xticks=list(SOURCES))
repeat.legend(loc="lower left", frameon=False)
shells.plot(range(1, 10), stop["all_se_ratios"], color="#a54d2e", marker="s", linewidth=1.7)
shells.scatter(failed_shell + 1, stop["greatest_se_ratio"], s=110, facecolors="none", edgecolors="#a54d2e")
shells.set(title="Southern footprint at the stopping trial", xlabel="Shell number", xticks=range(1, 10))
shells.annotate("1.07978", (failed_shell + 1, stop["greatest_se_ratio"]), xytext=(0, 9),
                textcoords="offset points", ha="center", color="#863d24", weight="bold")
for axis in (repeat, shells):
    axis.axhline(1.05, color="#555d64", linestyle="--", linewidth=1)
    axis.spines[["top", "right"]].set_visible(False)
    axis.set_ylim(.70, 1.14)
shells.text(1.05, 1.055, "Ceiling 1.05", size=8, color="#555d64", va="bottom")
figure.savefig(ROOT / "paired-prefix-stop.png", dpi=175)
