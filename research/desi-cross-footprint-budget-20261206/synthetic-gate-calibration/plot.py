"""Plot the fresh-seed data-footprint control with invalids counted as failures."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

root = Path(__file__).resolve().parent
data = json.loads((root/"footprint-control/result.json").read_text())["cases"]
labels = []
for case in data:
    kind = "Gaussian" if case["family"] == "gaussian" else "Student t₅"
    if case["case"] in ("qso-only","lrg-only"):
        labels.append(case["case"].replace("-", " ").upper())
    else:
        label = f"{kind} · true {case['true_ratio']:.2f}"
        if case["case"].endswith("0.60"):
            label += " · high interaction"
        labels.append(label)
series = (
    ("nested","Separate prefix fits","#9d472f","s",-.24),
    ("reference-only","Shared reference fit","#275e88","o",-.08),
    ("challenger-only","Shared challenger fit","#74558f","^",.08),
    ("complete-bank","Shared complete-bank fit","#397b59","D",.24),
)
fig, axes = plt.subplots(1,2,sharey=True,figsize=(10.8,6),layout="constrained")
for i,ax in enumerate(axes):
    points = [case["gates"][i] for case in data]
    for arm,label,color,marker,offset in series:
        x = [row["counts"][arm]["operational_failure_rate"] for row in points]
        ax.scatter(x,[j+offset for j in range(len(labels))],s=32,c=color,marker=marker,label=label)
    ax.set(title=f"SE ratio ceiling {points[0]['cutoff']:.2f}",xlabel="Wrong or invalid decisions",xlim=(-.005,.62))
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1,decimals=0))
    ax.set_yticks(range(len(labels)),labels=labels)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(axis="y",length=0)
    ax.grid(axis="x",alpha=.20)
axes[0].invert_yaxis()
axes[1].legend(frameon=False,loc="upper right")
fig.suptitle("Synthetic calibration favored a shared reference-bank fit", fontsize=15)
fig.savefig(root/"synthetic-gate-calibration.png",dpi=170)
