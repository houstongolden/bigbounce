"""Render the development and noiseless window checks from their saved fit tables."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(__file__).parent
sim=json.loads((root/"matched-response.json").read_text())["results"]
dev=json.loads((root/"mock1-development-fit.json").read_text())["results"]
fig,(top,bottom)=plt.subplots(2,1,figsize=(6.35,6.3),layout="constrained")
plt.rcParams.update({"font.size":11})
locations=[("NGC","low"),("NGC","high"),("SGC","low"),("SGC","high")]
for window,label,color,marker in [("matched","Matched latitude window","#176453","o"),
                                  ("full_cap","Whole-cap window","#a04b29","D")]:
    vals=[next(r["fnl"] for r in sim if r["cap"]==cap and r["side"]==side and
               r["window"]==window and r["input_fnl"]==0 and r["excluded_low_bins"]==0)
          for cap,side in locations]
    top.scatter(range(4),vals,color=color,marker=marker,label=label,zorder=3)
top.set_xticks(range(4),["North low","North high","South low","South high"])
top.set(ylabel=r"Recovered $f_{\rm NL}$",title="Noiseless prediction with input $f_{\\rm NL}=0$")
top.axhline(0,color="#919995",lw=.8)
top.legend(frameon=False,loc="upper left")
for j,(kind,color,label) in enumerate([("matched","#176453","Matched latitude window"),("whole","#a04b29","Whole-cap window")]):
    diffs=[]
    for skip in [0,1]:
        def pick(side):
            return next(r["fnl"] for r in dev if r["latitude"]==side and r["excluded_low_bins"]==skip and r["window"]==(side if kind=="matched" else "full"))
        diffs.append(pick("high")-pick("low"))
    bottom.bar([i+(j-.5)*.32 for i in [0,1]],diffs,width=.30,color=color,label=label)
bottom.axhline(0,color="#444",lw=.8)
bottom.set_xticks([0,1],["Nine bins","First bin removed"])
bottom.set(ylabel=r"High minus low $f_{\rm NL}$",title="One measured development mock, equal-weight fits")
for ax in (top,bottom):
    ax.spines[["top","right"]].set_visible(False)
fig.savefig(root/"matched-mock.png",dpi=175)
