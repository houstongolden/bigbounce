"""Plot only sampled crossing transitions and endpoint counts."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT/"cubic-wavelength-map.json").read_text())
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
teal, amber = "#8bcbbf", "#ffd09d"
colors = {(3,1): amber, (1,3): teal}
factors = [row["wavenumber_factor"] for row in rows]

fig, (events, endpoints) = plt.subplots(2, 1, figsize=(10.7, 6.15), sharex=True, facecolor=ground,
                                         gridspec_kw={"height_ratios": [1.9,1]})
fig.subplots_adjust(left=.125, right=.96, top=.76, bottom=.18, hspace=.37)
for axis in (events,endpoints):
    axis.set_facecolor(ground)
    axis.tick_params(axis="both", length=0, colors=muted, labelsize=10)
    axis.grid(color="#304159", linewidth=.7)
    for spine in axis.spines.values():
        spine.set_visible(False)

for row in rows:
    factor = row["wavenumber_factor"]
    for event in row["interior_events"]:
        before, after = event["roots_before"], event["roots_after"]
        events.scatter(factor,100*event["weight"],s=44,color=colors.get((before,after),ink),
                       edgecolors=ground,linewidths=.6,zorder=3)
    for mode, offset, color in (("fresh",.10,teal),("history",-.10,amber)):
        root_count = len(row["results"][mode]["roots"])
        endpoints.scatter(factor,root_count+offset,s=37,color=color,linewidths=0,zorder=3)

events.set_ylim(-4,104)
events.set_yticks([0,25,50,75,100])
events.set_ylabel("Inherited-state fraction (%)", color=muted, fontsize=11)
endpoints.set_yticks([1,3])
endpoints.set_ylim(.65,3.35)
endpoints.set_xticks(factors, [f"{factor:.2f}" for factor in factors], rotation=35)
endpoints.set_ylabel("Endpoint zeros", color=muted, fontsize=11)
endpoints.set_xlabel("Wavenumber relative to reference", color=muted, fontsize=11)
fig.text(.075,.93,"Where the phase-root count changes",color=ink,fontsize=22,weight="bold")
fig.text(.075,.86,"Each point is one sampled wavelength or one transition at that wavelength.",color=muted,fontsize=11)
fig.text(.16,.047,"●  3 → 1 crossings / carried endpoint", color=amber, fontsize=10)
fig.text(.57,.047,"●  1 → 3 crossings / fresh endpoint", color=teal, fontsize=10)
fig.savefig(ROOT/"cubic-wavelength-map.png",dpi=170,facecolor=ground)
