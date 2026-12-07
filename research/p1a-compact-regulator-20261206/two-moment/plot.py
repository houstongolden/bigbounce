"""Render the sign argument and kernel residual for the Paper 1A comparison."""
from decimal import Decimal as D, localcontext
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from check import GAMMA, kernel_pt, kernel_pv, kernel_sharp

controls = json.loads(Path("result.json").read_text())
crossing = float(controls["second_density_crossing"])
with localcontext() as ctx:
    ctx.prec = 60
    a = 1 / (2 * D(2).ln())
    log_ratio = (2 / a).ln()
    q = (log_ratio - 1) / (log_ratio - GAMMA)
    masses_squared = np.geomspace(1e-5, 3, 160)
    difference = []
    for number in masses_squared:
        y = D(str(number))
        mixture = q * kernel_pt(y) + (1 - q) * kernel_pv(y, a)
        difference.append(float((kernel_sharp(y) - mixture) / y**2))

af, qf = float(a), float(q)
fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
blue, orange = "#1f6378", "#af482c"
for low, high in ((0, 1), (1, 7)):
    s = np.linspace(low, high, 500)
    numerator = (1-qf)*np.expm1(-af*s)**2 + (1+s)*np.exp(-s) - 1 + (qf if low else 0)
    left.plot(s, numerator, color=blue, linewidth=2)
    left.fill_between(s, numerator, 0, where=(numerator > 0), color=blue, alpha=0.22)
    left.fill_between(s, numerator, 0, where=(numerator < 0), color=orange, alpha=0.24)
left.axhline(0, color="#757b7f", linewidth=0.8)
left.set_xticks([0, 1, crossing, 4, 6], ["0", "1", "2.405", "4", "6"])
left.set(xlabel="Dimensionless proper time  s", ylabel=r"$s^2\Delta(s)$", title="Signed density difference")
right.semilogx(masses_squared, difference, color=orange, linewidth=2)
right.axhline(float(controls["sharp_minus_mixture_y_squared_coefficient"]), color="#757b7f",
              linestyle="--", linewidth=0.9, label="Limit at zero mass")
right.set(xlabel=r"Squared mass  $y=M^2/\Lambda_0^2$", ylabel=r"$(H(y)-B(y))/y^2$",
          title="Sharp kernel minus the matched blend", ylim=(0, max(difference) * 1.12))
right.legend(frameon=False, loc="lower left")
for axes in (left, right):
    axes.spines[["top", "right"]].set_visible(False)
fig.savefig("twice-matched-kernels.png", dpi=180)
