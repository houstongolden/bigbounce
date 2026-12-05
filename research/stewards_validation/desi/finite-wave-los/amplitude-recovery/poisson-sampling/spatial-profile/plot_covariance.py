"""Plot correlation changes in the saved shot-only monopole covariance."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
cells = json.loads((here / "covariance-results.json").read_text())["cells"]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.55), layout="constrained", sharey=True)
for ax, latitude in zip(axes, ("low", "high")):
    correlations = []
    for model in ("native", "support"):
        cov = np.asarray(cells[latitude][model])
        sd = np.sqrt(np.diag(cov))
        correlations.append(cov / np.outer(sd, sd))
    im = ax.imshow(correlations[0]-correlations[1], origin="lower", cmap="RdBu_r",
                   vmin=-.02, vmax=.02, extent=(.5,9.5,.5,9.5))
    ax.set(title=f"{latitude.capitalize()} latitude", xlabel="Monopole shell", xticks=[1,3,5,7,9],
           yticks=[1,3,5,7,9])
axes[0].set_ylabel("Monopole shell")
fig.colorbar(im,ax=axes,orientation="horizontal",shrink=.78,label="Correlation difference (native minus support)")
fig.savefig(here / "covariance-correlation.png", dpi=180)
