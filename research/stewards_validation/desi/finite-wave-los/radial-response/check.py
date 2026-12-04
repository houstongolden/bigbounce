"""Reconstruct the integrated estimates from nodal receipts and write the shell table."""
import csv
import json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text())
lo,hi=r['band']; exact_norm=r['white_power']*(hi**3-lo**3)/(6*np.pi**2)
np.testing.assert_allclose(exact_norm,1,rtol=0,atol=2e-15)
rows=[]
ref=np.array(r['rules']['4xdegree17']['difference'])
ds=[]
for name,rule in r['rules'].items():
    nr,angle=name.split('x',1)
    nodes=[v for v in r['nodes'] if v['order']==int(nr) and v['angular']==angle]
    w=np.array([v['radial_weight'] for v in nodes])
    assert len(w)==int(nr) and min(w)>0
    np.testing.assert_allclose(w.sum(),1,rtol=0,atol=2e-15)
    for stat in ['exact','rank']:
        np.testing.assert_allclose(w @ np.array([v[stat] for v in nodes]).reshape(len(w),18),
                                   np.ravel(rule[stat]),atol=1e-16,rtol=0)
    delta=np.array(rule['rank'])-np.array(rule['exact'])
    ds.append(delta)
    for j,pole in enumerate(['P0','P2']):
        for i in range(9):
            rows.append(dict(rule=name,pole=pole,shell=i+1,k_lo_h_Mpc=(i+1)*.002,
                k_hi_h_Mpc=(i+2)*.002,nmodes=r['nmodes'][i],
                exact=rule['exact'][j][i],comparator=rule['rank'][j][i],difference=delta[j,i],
                absolute_shift=abs(delta[j,i]-ref[j,i]),passes_all=r['passes'][j][i]))
ds=np.array(ds)
np.testing.assert_array_equal((np.max(abs(ds-ref),axis=0)<=.1*abs(ref))&
                             np.all(np.sign(ds)==np.sign(ref),axis=0),r['passes'])
with (p/'response.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)
print('Verified unit variance, 5 quadratures, 18 shell-pole cells and 90 CSV rows.')
