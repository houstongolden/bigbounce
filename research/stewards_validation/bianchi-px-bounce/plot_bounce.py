"""Plot the reconstructed sound-speed interval and angular instability exponent."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

root = Path(__file__).parent
data = json.loads((root / "result.json").read_text())
with_shear = data["with_shear"]
isotropic = data["isotropic"]
time_curve = data["time_curve"]
optimum = with_shear["maximum_over_directions"]
curve = optimum["grid_uniform_in_cos_squared"]
figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.7), facecolor="#101318")
ink, muted = "#eef2f8", "#abb8ca"
accent, quiet = "#77d3c0", "#96a7c4"
for axis in (left, right):
    axis.set_facecolor("#101318")
    axis.tick_params(colors=muted)
    axis.grid(axis="y", alpha=.18)
    for spine in axis.spines.values():
        spine.set_visible(False)

for key, color, name in (("isotropic_c_s_squared", quiet, "Isotropic"),
                         ("anisotropic_c_s_squared", accent, "Incoming shear 1%")):
    left.plot(time_curve["t_over_T"], time_curve[key], color=color,
              linewidth=2.3, label=name)
left.axhline(0, color=muted, alpha=.56, linewidth=.8)
left.axvspan(*with_shear["unstable_interval"], facecolor=accent, alpha=.08)
left.set_xlabel(r"Time / bounce time $t/T$", color=muted, labelpad=10)
left.set_title(r"Scalar sound speed squared $c_s^2$", color=ink, loc="left", pad=12)

angles = [math.degrees(math.acos(math.sqrt(i/(len(curve)-1)))) for i in range(len(curve))]
right.plot(angles, curve, color=accent, linewidth=2.3)
base = isotropic["leading_short_wavelength_exponent_per_K_b_T"]["axial"]
right.plot([0, 90], [base, base], color=quiet, linewidth=2.1)
theta = optimum["angle_from_axis_degrees"]
peak = optimum["leading_exponent_per_K_b_T"]
right.scatter([theta], [peak], s=55, color="#ffb98b", zorder=3)
right.annotate(f"{theta:.2f}°", (theta, peak), xytext=(17, -16),
               textcoords="offset points", color=ink, fontsize=12)
right.set_xticks([0, 30, 60, 90])
right.set_xlim(0, 90)
right.set_ylim(1.55, 4.78)
right.set_xlabel("Angle from shear axis at the bounce (degrees)", color=muted, labelpad=10)
right.set_title(r"Leading growth exponent / $(K_bT)$", color=ink, loc="left", pad=12)

figure.text(.085, .92, "Shear widens the unstable phase. Growth peaks off-axis.",
            color=ink, fontsize=18, weight="bold")
handles, labels = left.get_legend_handles_labels()
figure.legend(handles, labels, loc="upper left", bbox_to_anchor=(.077,.86),
              frameon=False, labelcolor=muted, ncol=2)
figure.subplots_adjust(left=.10, right=.96, top=.71, bottom=.16, wspace=.29)
figure.savefig(root / "px-gradient-bounce.png", dpi=160, facecolor=figure.get_facecolor())
