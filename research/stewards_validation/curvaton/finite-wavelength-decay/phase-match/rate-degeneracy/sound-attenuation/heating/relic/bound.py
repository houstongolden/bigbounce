"""Differential response to an explicitly free-redshifting residual wave energy."""
import json, math
from pathlib import Path
here=Path(__file__).resolve().parent
heat=json.loads((here.parent/'results.json').read_text())
alpha=7/8*(4/11)**(4/3)
N=3.044
g=106.75
gs0=2+7/8*6*(4/11)
# Ratio of a^4 rho_total at 1 TeV to a^4 rho_gamma after e+e- annihilation.
ratio=g/2*(gs0/g)**(4/3)
rows=[]
for row in heat['rows']:
    outputs={}
    for key in ('remaining','acoustic_energy_per_log_k'):
        x=ratio*row[key]
        outputs[key]=dict(energy_per_lnk_over_photons=x,
                          photon_only_dNeff_per_lnk=-N*x,
                          neutrino_only_dNeff_per_lnk=x/alpha)
        # Independent exact finite-increment dilution, in cancellation-safe form.
        assert math.isclose(-N*x/(1+x),-N*x,rel_tol=1e-12)
    rows.append(dict(model=row['model'],bounds=outputs))
print(json.dumps(dict(thermal_weight=ratio,baseline_Neff=N,rows=rows),indent=2))
