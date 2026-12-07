"""Plot the massive axial and vector Hessians in the same cutoff scheme."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

r=np.geomspace(.003,5,400)
t=r*r
vector=1/(1+t)
difference=-4*t*(np.log1p(1/t)-1/(1+t))
fig,ax=plt.subplots(figsize=(8.8,4.5),layout="constrained")
ax.plot(r,vector,label="Common vector shift",color="#23617f",lw=2.5)
ax.plot(r,vector+difference,label="Opposite axial shifts",color="#a54d28",lw=2.5)
ax.plot(r,difference,label="Axial minus vector",color="#317868",lw=2,ls="--")
ax.axhline(0,color="#4a4a50",lw=1)
ax.spines[["top","right"]].set_visible(False)
ax.set(xscale="log",xlabel=r"Mass relative to the cutoff $m/\Lambda$",
       ylabel=r"Hessian in units of $\Lambda^2/(8\pi^2)$")
ax.set_title("A Dirac mass leaves an axial response after vector subtraction",
             loc="left",fontsize=15,pad=12)
ax.legend(frameon=False)
fig.savefig(Path(__file__).resolve().parent/"massive-response.png",dpi=155)
