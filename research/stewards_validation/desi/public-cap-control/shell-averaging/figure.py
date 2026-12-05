"""Render the measured response curves and noiseless fit errors."""
import json
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
geometry = json.loads((root / "result.json").read_text())
physics = json.loads((root / "physical.json").read_text())["development"]
k = [r["development"]["mean_k"] for r in geometry["bins"]]
fig, (left, right) = plt.subplots(1, 2, figsize=(9.2, 3.7), layout="constrained")
left.plot(k, [-100*b["development"]["mean_k_fractional_bias"] for b in geometry["bins"]],
          "o-", color="#6c559e", label="Pure inverse-square response")
left.plot(k, [-100*b["center_fractional_bias_P0_P2"][0] for b in physics["shells"]],
          "s-", color="#116656", label="CAMB power response")
left.set(xlabel="Mean wave number [h/Mpc]", ylabel="Underestimate at shell mean [%]",
         title="What the bin center misses")
left.legend(frameon=False, fontsize=8)
for cut, marker, color in [(0, "o", "#116656"), (1, "s", "#bb6439")]:
    rows = [r for r in physics["recoveries"] if r["dropped_low_bins"] == cut]
    right.plot([r["input_fnl"] for r in rows],
               [r["mean_k"]["fnl"]-r["input_fnl"] for r in rows], marker+"-", color=color,
               label="Nine bins" if not cut else "Lowest bin removed")
right.axhline(0, color="#888", linewidth=.7)
right.set(xlabel="Injected $f_{\\rm NL}$", ylabel="Recovered minus injected $f_{\\rm NL}$",
          title="Mean-k fit on the development grid", xticks=[-10,0,10])
right.legend(frameon=False, fontsize=8)
for ax in (left,right): ax.spines[["top","right"]].set_visible(False)
fig.savefig(root / "shell-response.png", dpi=170)
