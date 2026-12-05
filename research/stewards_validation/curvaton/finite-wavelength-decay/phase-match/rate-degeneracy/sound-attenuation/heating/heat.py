"""Mechanical wave energy per d ln k of one specified radiation oscillator."""
import json,math
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
read=lambda f:json.loads(f.read_text())
comparison=read(here.parent.parent/"results.json")
transport=read(here.parent/"results.json")["rows"][0]
horizon=read(here.parents[4]/"phase-resolved-decay/horizon.json")
power=(1/(6*horizon["MtB"]))**2
assert math.isclose(power,horizon["As"]/horizon["plateau_derivative"]**2)

# Spatial plane with rms-normalized +/-k pair. X and Y carry independent complex phases.
x=np.arange(128)*2*np.pi/128
a,b=.81+.34j,-.27+.62j
means=[]
for theta in x:
    X=a*np.cos(theta)-b*np.sin(theta)
    Y=a*np.sin(theta)+b*np.cos(theta)
    delta=4*np.sqrt(2)*np.real(X*np.exp(1j*x))
    vel=np.sqrt(6)*np.real(-1j*Y*np.exp(1j*x))
    means.append(np.mean(delta**2/8+2*vel**2/3))
np.testing.assert_allclose(means,2*(abs(a)**2+abs(b)**2),rtol=2e-15)
rows=[]
for name,E,extra in zip(("resolved","fitted dust"),(comparison["resolved_envelope"],
       comparison["rows"][0]["fixed_physical_k"]["envelope"]),transport["extra_depth_before_common_start"]):
    wave=2*power*E**2
    depth=transport["example_optical_depth"]+extra
    rows.append(dict(model=name,envelope=E,acoustic_energy_per_log_k=wave,
        deposited_per_log_k_to_1TeV=wave*(-math.expm1(-2*depth)),remaining=wave*math.exp(-2*depth)))
print(json.dumps(dict(frequency_label_Hz=comparison["physical_frequency_Hz"],plateau_rms=math.sqrt(power),
    power=power,plane_cycle_mean=float(np.mean(means)),plane_analytic=2*(abs(a)**2+abs(b)**2),
    dust_resolved_energy_ratio=rows[1]["acoustic_energy_per_log_k"]/rows[0]["acoustic_energy_per_log_k"],rows=rows),indent=2))
