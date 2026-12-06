"""Show where the predeclared QSO-heavy allocation improves precision."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(data, output):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":"#17283d",
                         "axes.labelcolor":"#243650","axes.edgecolor":"#bac6d6"})
    x = np.asarray(data["k_h_mpc"])
    y = np.asarray(data["heavy_over_balanced_se"])
    fig, ax = plt.subplots(figsize=(9, 4.65))
    ax.axhline(1,color="#816b63",lw=1.2,label="Equal estimated error")
    ax.fill_between(x,1,y,where=y<=1,interpolate=True,color="#c9e1e8",alpha=.7)
    ax.fill_between(x,1,y,where=y>=1,interpolate=True,color="#f3d8ce",alpha=.78)
    ax.plot(x,y,"o-",color="#246080",lw=1.8,label="56 QSO + 8 LRG relative to 32 + 32")
    ax.scatter(x[0],y[0],s=80,facecolors="#246080",edgecolors="white",zorder=8)
    ax.annotate(f"{(1-y[0])*100:.1f}% lower error at the prespecified shell",
                (x[0],y[0]),xytext=(x[1],.69),arrowprops={"arrowstyle":"-","color":"#4b6881"},
                color="#243650",fontsize=9)
    ax.set(xlabel="Shell k [h Mpc⁻¹]",ylabel="Conditional standard-error ratio",ylim=(.64,1.70))
    ax.set_title("Extra QSO draws improve the low-k estimate",loc="left",fontweight="bold",fontsize=15,pad=16)
    ax.legend(frameon=False,loc="upper left",fontsize=9)
    ax.spines[["top","right"]].set_visible(False)
    fig.text(.12,.055,"SGC high latitude  ·  released DESI mock 1  ·  64 draw vectors per allocation",
             fontsize=8,color="#4b6281")
    fig.subplots_adjust(left=.12,right=.985,top=.85,bottom=.21)
    fig.savefig(output,dpi=180,facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("summary",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    plot(json.loads(args.summary.read_text()),args.output)
