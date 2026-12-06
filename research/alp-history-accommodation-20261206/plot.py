"""Plot broad-coupling prior frequencies under two spectator cuts."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

report = json.loads(Path("result.json").read_text())
fig, ax = plt.subplots(figsize=(8.6, 5.45), facecolor="#f8fafc")
ax.set_facecolor(fig.get_facecolor())
styles = [("historical", "WMAP + Planck", "#48658b"), ("joint", "Joint ACT–Planck", "#256e62")]
heights = []
for j, (key, name, color) in enumerate(styles):
    for x, cut in enumerate(("today", "history")):
        row = report["results"][cut]["broad_sampled_C"]
        value = 100 * row[key+"_fraction"]
        at = x + (-.16 if j == 0 else .16)
        low, high = [100*t for t in row[key+"_wilson95"]]
        heights.append(high)
        ax.bar(at, value, width=.28, color=color, label=name if x == 0 else None)
        ax.errorbar(at, value, yerr=[[max(0,value-low)], [high-value]],
                    color="#23364c", capsize=4, linewidth=1)
        ax.text(at, high+.08, f'{row[key+"_hits"]:,}', ha="center", fontsize=11)
ax.set_ylim(0, max(heights)*1.14)
ax.set_xticks([0,1], [f"Below 1% today\n{report['counts']['today']:,} draws",
                      f"Below 1% throughout\n{report['counts']['history']:,} draws"])
ax.set_ylabel("Prior draws inside the signed rotation band (%)")
ax.spines[["top","right"]].set_visible(False)
ax.grid(axis="y", alpha=.17)
ax.legend(frameon=False, fontsize=10)
fig.text(.10,.925,"What survives the full-history ALP cut?", fontsize=19, weight="bold", color="#17304a")
fig.text(.10,.865,"Broad photon-coupling prior (uniform from 4 to 60). Labels show hits.", fontsize=10, color="#304759")
fig.text(.10,.035,"Fixed coupling C = 8 yielded zero hits in both bands under either cut.\nWhiskers show 95% Wilson Monte Carlo intervals.", fontsize=9, color="#304759")
fig.subplots_adjust(left=.10,right=.965,top=.79,bottom=.23)
fig.savefig("alp-history.png",dpi=180,facecolor=fig.get_facecolor())
