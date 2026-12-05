"""Show the radial fraction, thermal threshold and relative leakage rate."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from radial import Radial
from symmetry import ThermalPhase
from vector_portal import TARGET_H

HERE = Path(__file__).resolve().parent
report = json.loads((HERE/"radial-results.json").read_text())
data = report["central_history"]
temperature = np.array([row["visible_temperature_GeV"] for row in data])
hub = np.array([row["H_over_reference"] for row in data])*TARGET_H/.02
model = Radial(ThermalPhase(3e8,1e10),.4)
rates = []
for temp, hubble in zip(temperature,hub,strict=True):
    mass_squared, _ = model.mass_squared(temp)
    visible, hidden, _ = model.rates(temp,mass_squared)
    rates.append(np.array([visible-hidden,2*hidden])/(np.sqrt(mass_squared)*hubble))
rates = np.array(rates)
fig, (energy, width) = plt.subplots(1,2,figsize=(9.7,4),layout="constrained")
for field,color,label in [
    ("mediator_fraction","#26756d","Massive vector"),
    ("radial_fraction","#a14369","Radial scalar"),
]:
    fraction = np.array([row[field] for row in data])
    energy.loglog(temperature,np.where(fraction>0,fraction,np.nan),lw=2,color=color,label=label)
width.loglog(temperature,np.where(rates[:,0]>0,rates[:,0],np.nan),lw=2,color="#246b9c",
             label="Two-Higgs channel")
width.loglog(temperature,np.where(rates[:,1]>0,rates[:,1],np.nan),lw=2,color="#a14369",
             label="All virtual-vector channels")
width.axhline(1,color="#758196",linestyle=":",linewidth=1)
energy.set(title="Energy carried by the portal particles",ylabel="Fraction of total energy",
           ylim=(1e-7,.035))
width.set(title="Radial decay channels",ylabel=r"Rest-frame width / $H$",ylim=(1e-8,1e8))
for panel in (energy,width):
    panel.axvline(model.threshold_temperature(),color="#758196",alpha=.55,
                  linewidth=1,linestyle="--")
    panel.set_xlabel("Visible temperature (GeV)")
    panel.invert_xaxis()
    panel.spines[["right","top"]].set_visible(False)
    panel.grid(axis="y",which="major",alpha=.15)
energy.legend(loc="lower left",frameon=False)
width.legend(loc="upper left",frameon=False,fontsize=8)
fig.savefig(HERE/"radial-thermodynamics.png",dpi=200,facecolor="white")
