"""Plot the analytic free-field operator spectrum for the referee note."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

angle = np.linspace(0, 90, 181)
split = 4.5 * np.sin(2 * np.deg2rad(angle))
figure, plot = plt.subplots(figsize=(6.5, 2.05), layout="constrained")
plot.plot(angle, 1 + split, color="#315fa4", label="Printed upper mode")
plot.plot(angle, 1 - split, color="#a14331", label="Printed lower mode")
plot.axhline(1, color="#232b36", ls="--", label="Eq. 63, both modes")
plot.set(xlim=(0, 90), xticks=[0, 15, 30, 45, 60, 75, 90], yticks=[-3.5, 1, 5.5],
         xlabel="Field-coordinate rotation (degrees)", ylabel=r"Eigenvalue / $H^2$")
plot.spines[["top", "right"]].set_visible(False)
plot.legend(frameon=False, fontsize=8, loc="center left", bbox_to_anchor=(1, 0.5))
figure.savefig(Path(__file__).with_name("field_rotation.pdf"),
               metadata={"CreationDate": None, "ModDate": None})
