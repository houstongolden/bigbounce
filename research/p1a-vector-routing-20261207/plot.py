"""Plot the finite-cutoff determinant and its momentum-shift response."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 3, 601)
low = x <= 1
f = np.zeros_like(x)
response = np.zeros_like(x)
f[low] = x[low]**2/2 - x[low]**4/12
response[low] = 1 - x[low]**2/3
y = x[~low]
f[~low] = np.log(y) + .25 + 1/(6*y*y)
response[~low] = 1/(y*y) - 1/(3*y**4)
fig, panels = plt.subplots(1,2,figsize=(10,4.15),layout="constrained")
fig.suptitle("A fixed four-ball cutoff creates a response to a constant shift", x=.065, ha="left", fontsize=17)
for ax, values, ylabel in zip(panels, (f, response),
                              (r"Per-Weyl determinant difference $f(x)$", r"Shift response $f'(x)/x$")):
    ax.plot(x,values,color="#1b607d",lw=2.6,label="Fixed canonical cutoff")
    ax.plot([0,3],[0,0],color="#a44626",lw=2,ls="--",label="Equal kinetic cutoff")
    ax.axvline(1,color="#6b7280",ls=":",lw=1)
    ax.set(xlim=(0,3), xlabel=r"Shift magnitude $x=|a|/\Lambda$", ylabel=ylabel)
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(frameon=False,loc="best")
fig.savefig(Path(__file__).resolve().parent/"vector-routing.png",dpi=155)
