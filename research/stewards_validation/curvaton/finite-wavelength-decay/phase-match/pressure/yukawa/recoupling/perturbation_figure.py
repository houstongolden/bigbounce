"""Render shape and normalization for the three sampled acoustic modes."""
import json

import matplotlib.pyplot as plt
import numpy as np

from perturbations import HERE, PRESSURE

donor = json.loads((HERE/"modes.json").read_text())
drag = json.loads((HERE/"drag-band.json").read_text())
constant = json.loads((PRESSURE/"thermal-rate/results.json").read_text())
baseline = np.array(constant["results"]["constant"]["envelope_per_large_scale_zeta"])
q = np.array(constant["q"])
x = np.log10(q)

fig, (shape, ratio) = plt.subplots(2, 1, sharex=True, figsize=(8.4,6.5))
fig.subplots_adjust(left=.16,right=.96,top=.79,bottom=.13,hspace=.23)
fig.text(.16,.93,"Drag lowers the acoustic amplitude",fontsize=18,weight="bold",color="#172536")
fig.text(.16,.88,"Three matched modes · Each curve uses its own large-scale scalar normalization",
         fontsize=10.5,color="#48586d")

series = [
    (baseline,"Constant decay","#737f8e","o","-"),
    (np.array(donor["normalized"]),"Two baths, donor-frame transfer","#176b6c","o","-"),
    (np.array(drag["acoustic_per_large_scale_zeta"]),"Two baths, added drag","#aa4b35","s","--"),
]
for values,name,color,marker,style in series:
    log_amp = np.log10(values)
    chord = np.interp(x,x[[0,-1]],log_amp[[0,-1]])
    shape.semilogx(q,100*(10**(log_amp-chord)-1),marker=marker,ls=style,label=name,
                   color=color,ms=4,lw=1.6,alpha=.85)
    ratio.semilogx(q,100*(values/baseline-1),marker=marker,ls=style,color=color,ms=4,lw=1.6)
for ax in (shape,ratio):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.17)
shape.set_ylabel("Above endpoint fit (%)")
shape.legend(frameon=False,loc="upper left")
ratio.set_ylabel("Change vs constant (%)")
ratio.set_xlabel("Dimensionless wave number q")
ratio.set_xticks(q,["0.0003","0.00949","0.03"])
fig.savefig(HERE/"perturbation-comparison.png",dpi=190,facecolor="white")
