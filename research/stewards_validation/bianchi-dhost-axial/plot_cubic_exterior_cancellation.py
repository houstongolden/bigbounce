"""Plot the inherited signal and its cancellation ratio at the matched phase."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

source,destination=map(Path,sys.argv[1:])
data=json.loads(source.read_text())["split"]
fig,(left,right)=plt.subplots(1,2,figsize=(9,3.9),layout="constrained")
for clock,color,marker in [(-6.5,"#315a91","o"),(-8.,"#9a3b57","D")]:
    row=[sample for sample in data if sample["clock"]==clock]
    x=[sample["factor"] for sample in row]
    left.scatter(x,[sample["joint_inherited"] for sample in row],c=color,marker=marker,label=f"Start {clock:.2f}")
    right.scatter(x,[sample["cancellation_ratio"] for sample in row],c=color,marker=marker)
left.axhline(0,color="#747783",linewidth=.8)
left.set(ylabel="Inherited cubic coefficient", title="Joint response")
right.set(yscale="log",ylabel="Larger contribution / absolute sum", title="Cancellation ratio")
left.legend(frameon=False)
for ax in (left,right):
    ax.set(xlabel="Wavenumber ratio",xticks=[.78,.8,.82])
    ax.spines[["top","right"]].set_visible(False)
fig.savefig(destination,dpi=180)
