"""Plot the two start surfaces on a common coefficient scale."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

data_path, output = map(Path,sys.argv[1:])
data = json.loads(data_path.read_text())
samples = np.linspace(0,np.pi,501)
cos,sin = np.cos(samples),np.sin(samples)
coordinates = np.stack([cos**3,cos*cos*sin,cos*sin*sin,sin**3])
curves = {(row["ramp_width"],row["clock"]):np.asarray(row["basis"])@coordinates for row in data["maps"]}
scale = max(np.max(np.abs(row)) for row in curves.values())
fig, axs = plt.subplots(3,1,figsize=(7.5,7.2),sharex=True,sharey=True,layout="constrained")
for result,ax in zip(data["summary"],axs,strict=True):
    width = result["width"]
    for clock,color in ((-7.5,"#315a91"),(-8.,"#9a3b57")):
        ax.plot(np.rad2deg(samples),curves[(width,clock)]/scale,color=color,label=f"Start {clock:.2f}")
    ax.axhline(0,color="#707685",lw=.8)
    label = "Abrupt onset" if width==0 else f"Ramp width {width:.2f} clock units"
    ax.set(title=label, xlim=(0,180))
    ax.spines[["top","right"]].set_visible(False)
axs[0].legend(frameon=False, loc="upper right", ncols=2)
axs[-1].set_xlabel("Matched phase (degrees)")
fig.supylabel("Cubic coefficient / common peak")
fig.savefig(output,dpi=180)
