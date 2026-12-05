"""Reweight the verified lower-edge amplitude depth over only 2 TeV to 1 TeV."""
import json, math
from pathlib import Path
data=json.loads(Path(__file__).with_name('results.json').read_text())
r=data['rows'][0]
coefficient=r['coefficient']*(1/1000-1/2000)/(1/data['end_GeV']-1/data['start_GeV'])
entropy=2*math.pi**2*106.75/45
rows=[]
for eta_T3 in (100,400):
    eta_s=eta_T3/entropy
    depth=coefficient*eta_s
    rows.append(dict(eta_T3=eta_T3,eta_s=eta_s,depth=depth,
                     log10_amplitude=-depth/math.log(10),
                     gradient=r['k_phys_over_T']*eta_s))
print(json.dumps(dict(coefficient=coefficient,one_efold_eta_T3=entropy/coefficient,
                      half_eta_T3=math.log(2)*entropy/coefficient,rows=rows),indent=2))
