"""Show the three variance fits and actual repeat-paint means in South shell 9."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
import numpy as np

root = Path(__file__).resolve().parent
result = json.loads((root/"result.json").read_text())
rows = result["fresh_banks"]
fig, (fits, means) = plt.subplots(1,2,figsize=(11,4.55),layout="constrained")
fig.suptitle("Fresh public repeat paints in South shell 9", x=.055, ha="left", fontsize=17)

for label,key,color,marker in (
    ("Separate prefix fits","separate_prefix","#805136","o"),
    ("Shared fit from 32/32","shared_reference_only","#1c5b81","s"),
    ("Shared fit from full bank","shared_full_bank","#25796a","^"),
):
    ratios = [row["estimated_sd_ratios"][key][8] for row in rows]
    fits.plot(range(1,len(rows)+1),ratios,label=label,color=color,marker=marker)
fits.axhline(result["ceiling"],lw=1,ls="--",color="#303238",label="1.05 ceiling")
fits.set(xlabel="Fresh bank", ylabel="Fitted challenger / reference SD", xticks=range(1,len(rows)+1))
fits.legend(frameon=False,fontsize=9)

reference = np.array([row["means"][1][8] for row in rows])
challenger = np.array([row["means"][0][8] for row in rows])
means.scatter(reference-reference.mean(),challenger-challenger.mean(),color="#1c5b81")
for i,(x,y) in enumerate(zip(reference-reference.mean(),challenger-challenger.mean()),1):
    means.annotate(str(i), (x,y), xytext=(6,2), textcoords="offset points")
means.set(xlabel="32/32 mean minus its four-bank average",
          ylabel="48/24 mean minus its four-bank average")
for axis in (means.xaxis,means.yaxis):
    formatter = ScalarFormatter(useMathText=True)
    formatter.set_powerlimits((-2,2))
    axis.set_major_formatter(formatter)
for panel in (fits,means):
    panel.spines[["top","right"]].set_visible(False)
fig.savefig(root/"south-shell-nine-pilot.png",dpi=155)
