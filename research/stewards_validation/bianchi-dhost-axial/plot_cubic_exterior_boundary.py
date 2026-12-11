"""Plot changes with preparation clock and the signed boundary contributions."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

src,destination=map(Path,sys.argv[1:])
data=json.loads(src.read_text())
fig,(left,right)=plt.subplots(1,2,figsize=(10.5,4.4),layout="constrained")
model_colors={.8:"#315a91",.82:"#9a3b57"}
names=("abrupt","ramp","prepared","resonant")
for factor,color in model_colors.items():
    lookup={row["name"]:row["start_difference_peak"] for row in data["summary"] if row["factor"]==factor}
    x=np.arange(len(names))+(factor-.81)*19
    left.scatter(x,[lookup[name] for name in names],c=color,s=55,label=f"k/k₀ = {factor:.2f}")
left.set_xticks(np.arange(4),["Abrupt","Gradual","Leading\nseed","Scalar\ncorrection"])
left.set(yscale="log",ylabel="Largest change in cubic phase map",title="Moving the start from −6.5 to −8")
left.legend(frameon=False)
seeds=["scalar_amplitude","scalar_momentum","tensor_amplitude","tensor_momentum"]
for factor,color in model_colors.items():
    near,far=(row for row in data["rows"] if row["theta"]==1.88 and row["factor"]==factor)
    shift=np.arange(4)+(factor-.81)*19
    right.bar(shift,[(far["components"][name]-near["components"][name])/1e6 for name in seeds],
              color=color,width=.34)
right.axhline(0,color="#707685",linewidth=.8)
right.set_xticks(np.arange(4),["Scalar\namplitude","Scalar\nmomentum","Tensor\namplitude","Tensor\nmomentum"])
right.set(ylabel="Signed change (millions of coefficient units)",title="Leading seed at matched phase 1.88")
for ax in (left,right):
    ax.spines[["top","right"]].set_visible(False)
fig.savefig(destination,dpi=180)
