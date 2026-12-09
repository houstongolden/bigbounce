"""Plot the outgoing standing wave and its phase envelopes."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

cases = json.loads(Path("tensor-spatial-envelope.json").read_text())["cases"]
peak = cases[-1]["spatial_maximum"]
u = np.linspace(0, 1, 501)
fundamental = peak["fundamental"] * np.cos(np.pi * u) / 1e-7
third = peak["third_harmonic"] * np.cos(3 * np.pi * u) / 1e-7
field = fundamental + third
position = peak["outgoing_position_over_pi"]
ratio = [row["entry_ratio"] for row in cases]
overall = [row["spatial_maximum"]["peak"] for row in cases]
antinode = [row["spatial_maximum"]["peak"] / row["phase_envelope_ratio_to_antinode"] for row in cases]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, (wave, envelope) = plt.subplots(1, 2, figsize=(10.2, 4.1), layout="constrained")
wave.set_title("Outgoing field at the peak phase", loc="left", fontweight="bold")
wave.plot(u, fundamental, "--", color="#51738e", label="Fundamental")
wave.plot(u, third, ":", color="#a95a37", label="Third harmonic")
wave.plot(u, field, color="#192b48", linewidth=2.4, label="Sum")
for mark in (position, 1 - position):
    wave.scatter(mark, np.interp(mark, u, field), color="#192b48", s=27, zorder=3)
wave.axhline(0, color="#cbd1dc", linewidth=0.8)
wave.set(xlabel=r"Spatial phase $kz/\pi$", ylabel=r"Cubic field coefficient ($10^{-7}$)")
wave.legend(frameon=False, loc="upper left")

envelope.set_title("Maximum absolute coefficient", loc="left", fontweight="bold")
envelope.loglog(ratio, overall, "o-", color="#192b48", linewidth=2.4, label="Entire wave")
envelope.loglog(ratio, antinode, "s--", color="#a95a37", label="Antinode only")
envelope.set_xticks(ratio, [f"{r:.2f}" for r in ratio])
envelope.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
envelope.set(xlabel=r"Incoming $K/|H|$", ylabel="Coefficient per cubed reference amplitude")
envelope.legend(frameon=False, loc="lower right")
envelope.grid(axis="y", which="major", alpha=.22)
for ax in (wave, envelope):
    ax.spines[["right", "top"]].set_visible(False)
fig.savefig("tensor-spatial-envelope.png", dpi=180)
