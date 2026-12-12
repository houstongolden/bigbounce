"""Illustration only. Use the pinned solver directory verified by angle_bounds.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from oblique_dhost import principal,integrate,matter,COEFFICIENTS

sol = integrate(1.7725099365127051e-6,rtol=5e-13)
start,stop = [brentq(lambda p:matter(p)[0]-1,a,b) for a,b in [(-.1,0),(0,.15)]]
axes = [np.array(n) for n in [(0.,0.,1.),(1.,0.,0.)]]


def values(p,n):
    return principal(p,sol(p),n,COEFFICIENTS['x3'])


grid = np.linspace(start,stop,2401)
speeds = np.array([[values(p,n)[2] for n in axes] for p in grid])
low,high = speeds.min(axis=(1,2)),speeds.max(axis=(1,2))
assert low.min()>.35 and high.max()<13
roots = sorted(brentq(lambda p:values(p,n)[0],start,stop) for n in axes)
print("Sampled envelope",low.min(),high.max(),"D roots",roots)
fig,(ax,bx) = plt.subplots(2,1,figsize=(10,6),height_ratios=[1.7,1],layout="constrained")
ink,green,rust = '#132F45','#00786D','#A23F22'
fig.suptitle("Cubic correction   /   1% incoming shear",fontsize=18,color=ink,fontweight="bold")
ax.set_title("Range of squared speeds across directions and polarizations",loc="left",color=ink)
ax.fill_between(grid,low,high,color="#CDE7E1")
ax.plot(grid,high,color=ink,label="Maximum")
ax.plot(grid,low,color=green,label="Minimum")
ax.set_ylim(-.2,14)
ax.set_xlabel("Scalar field φ")
ax.set_ylabel("Squared speed")
ax.legend(loc="upper right",frameon=False,ncol=2)
bx.set_title("Entry detail   ·   lowest squared speed",loc="left",color=ink)
bx.plot(grid,low,color=green,lw=2)
bx.axhline(.35,color=rust,ls="--",lw=1.2)
bx.text(-.0006,.39,"Certified floor   0.35",color=rust,ha="right")
bx.set_ylim(.25,1.2)
bx.set_xlabel("Scalar field φ  (reduced Planck units)")
bx.set_ylabel("Squared speed")
for axis in (ax,bx):
    axis.set_xlim(start,stop if axis is ax else 0.)
    axis.spines[['top','right']].set_visible(False)
    axis.tick_params(colors=ink)
fig.savefig(sys.argv[2],dpi=155)
