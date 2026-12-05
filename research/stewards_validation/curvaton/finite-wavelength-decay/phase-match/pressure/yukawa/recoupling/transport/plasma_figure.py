"""Plot deterministic damping and the isolated thermal-noise diagnostic."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
r = json.loads((HERE/"plasma-results.json").read_text())
q = np.array([row["q"] for row in r["rows"]])
ratios = np.array(r["ratios_to_ideal"])
fig,(amp,noise) = plt.subplots(2,1,sharex=True,figsize=(8.4,6.6))
fig.subplots_adjust(left=.18,right=.95,top=.79,bottom=.13,hspace=.25)
fig.text(.18,.93,"Acoustic survival with estimated SM shear",fontsize=19,weight="bold",color="#172536")
fig.text(.18,.88,"Coherent transfer and a separate isolated visible-noise diagnostic",
         fontsize=10.5,color="#48586d")
amp.loglog(q,100*ratios[:,0],"o-",color="#176b6c",label="Total radiation",ms=4)
amp.loglog(q,100*ratios[:,1],"s--",color="#aa4b35",label="Visible radiation",ms=4)
amp.set_ylabel("Ideal amplitude retained (%)")
amp.legend(frameon=False,loc="lower left")
signal = r["phase_averaged_deterministic_visible_X_rms"]
estimate = [x["late_isolated_visible_noise_X_rms"] for x in r["rates"]["transport_gates"]]
noise.loglog(q,signal,"o-",color="#176b6c",label="Coherent visible signal",ms=4)
noise.loglog(q,estimate,"s--",color="#aa4b35",label="Isolated thermal estimate",ms=4)
noise.set_ylabel(r"Visible density rms in $X$")
noise.legend(frameon=False,loc="lower left")
noise.set_xlabel("Dimensionless wave number q")
noise.set_xticks(q,["0.0003","0.00949","0.03"])
for ax in (amp,noise):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.17)
fig.savefig(HERE/"plasma-transport.png",dpi=190,facecolor="white")
