"""Recompute archived averages, gates, and the x control without streaming FITS."""
import csv
import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
r = json.loads((here/'results.json').read_text())
ref = json.loads((here.parent/'full-mask/results.json').read_text())
d = np.load(here/'directions.npz', allow_pickle=False)
assert d['response'].shape == (146,2,2,9)
np.testing.assert_allclose(d['weight'].sum(axis=1), 1, atol=2e-14, rtol=0)
kw = d['weight']
means = np.einsum('rd,dspl->rspl', kw, d['response'])
direction_diff = d['response'][:,1] - d['response'][:,0]
delta = means[:,1] - means[:,0]
for i,name in enumerate(d['rules']):
    result = r['rules'][name]
    np.testing.assert_allclose(means[i], [result['exact'],result['rank']], atol=1e-16,rtol=0)
    rms = np.sqrt(np.einsum('d,dpl->pl',kw[i],(direction_diff-delta[i])**2))
    np.testing.assert_allclose(rms,result['orientation_rms'],atol=1e-16,rtol=0)
for control,subset,key in [(1,slice(0,3),'resolved_10pct'),(3,slice(1,None),'refined_resolved_10pct')]:
    scaled = delta[subset] / delta[control]
    np.testing.assert_array_equal(np.max(abs(scaled-1),axis=0)<=.1, r[key])
x, = np.flatnonzero((d['direction']==[1,0,0]).all(axis=1))
prior = ref['meshes'][2]['poles']
for i,stat in enumerate(('exact','rank_one')):
    np.testing.assert_allclose(d['response'][x,i], [prior[p][stat] for p in ('P0','P2')], atol=2e-12,rtol=0)
for name in ('degree17','degree17_rotated'):
    assert np.max(r['j0_oracle']['max_abs_errors_stat_by_pole'][name]) < 8e-10
with (here/'response.csv').open() as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 90 and r['archive']['sha256'] == ref['provenance']['sha256']
for row in rows:
    i = list(d['rules']).index(row['rule'])
    p = r['pole_order'].index(row['pole'])
    j = int(row['shell']) - 1
    np.testing.assert_allclose(float(row['comparator_minus_exact']),delta[i,p,j],atol=1e-16,rtol=0)
print('Verified 146 orientations, five weighted rules, 90 tabular rows, both gates, j0 controls and x replay.')
