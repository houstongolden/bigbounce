"""Compare the metric and intrinsic-curvature cubic waveforms."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

metric = json.loads(Path("tensor-spatial-envelope.json").read_text())["cases"][-1]
curvature = json.loads(Path("tensor-intrinsic-ricci.json").read_text())["cases"][-2:]
u = np.linspace(0, 1, 601)
basis = np.stack((np.cos(np.pi * u), np.cos(3 * np.pi * u)))
fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
for ax, fields, row, title, scale in zip(
    axes,
    (metric["zero_incoming_velocity"], metric["spatial_maximum"]),
    curvature,
    ("Zero incoming velocity", "Phase with the largest metric correction"),
    (10, 6),
    strict=True,
):
    metric_curve = np.array([fields["fundamental"], fields["third_harmonic"]]) @ basis
    ricci_curve = np.asarray(row["ricci_cubic_coefficients_actual_length"]) @ basis
    ax.plot(u, metric_curve * 10**scale, "--", color="#a85e39", linewidth=2, label="Metric field")
    ax.plot(u, ricci_curve * 10**scale, color="#192b48", linewidth=2.4, label="Normalized Ricci difference")
    ax.axhline(0, color="#cbd1dc", linewidth=0.8)
    ax.set(xlabel="Fraction of a half-wavelength", ylabel=rf"Cubic coefficient ($10^{{-{scale}}}$)")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper right" if scale == 10 else "upper left", fontsize=9)
    ax.spines[["right", "top"]].set_visible(False)
fig.savefig("tensor-intrinsic-ricci.png", dpi=180)
