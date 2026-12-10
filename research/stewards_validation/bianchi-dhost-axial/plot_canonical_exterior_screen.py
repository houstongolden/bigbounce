"""Show the tuned canonical exterior's approach to a stiff, sheared past."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
receipt = json.loads((root / "canonical-exterior-screen.json").read_text())
samples = receipt["results"]["DOP853"]["rescaled_exterior"]["snapshots"]
efolds = [row["contraction_efolds_to_interface"] for row in samples]
epsilon = [row["epsilon"] for row in samples]
shear = [100 * row["shear_fraction"] for row in samples]

fig, (expansion, anisotropy) = plt.subplots(1, 2, figsize=(9.4, 3.3), layout="constrained", sharex=True)
expansion.plot(efolds, epsilon, "o-", color="#256485", label="Tuned canonical exterior")
expansion.axhline(10, linestyle="--", color="#935334", label="Case 1 isotropic ekpyrotic scaling")
expansion.axhline(3, linestyle=":", color="#53626a", label="Kinetic and shear limit")
expansion.set_ylabel("Slow-roll parameter ε")
expansion.set_ylim(2.2, 11.2)
expansion.legend(loc="center right", frameon=False, fontsize=8)
anisotropy.plot(efolds, shear, "s-", color="#935334")
anisotropy.set_ylabel("Normalized shear (%)")
anisotropy.set_ylim(0, 13)
for axes in (expansion, anisotropy):
    axes.set_xlabel("Contraction remaining to the interface (e-folds)")
    axes.spines[["top", "right"]].set_visible(False)
    axes.tick_params(labelsize=9)
fig.savefig(root / "canonical-exterior-screen.png", dpi=180)
