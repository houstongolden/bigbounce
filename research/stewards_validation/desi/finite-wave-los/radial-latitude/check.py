"""Verify the paired table and controls against nodal and pinned low readback."""
import csv,json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text())
lo=json.loads((p.parent/'radial-response/results.json').read_text())
reference='4xdegree17'
m=r['selection']
assert m['archive_sha256']=='f62122ab87425e3b2e73523410710e5818ea6515d47afebbfe143898838c8969'
assert sum(m['low_high_count'])==m['matched_z'] and m['low_high_count'][0]==lo['rows']
assert r['band']==lo['band'] and r['white_power']==lo['white_power']
diff={area:{} for area in ('low','high','high_minus_low')}
for name,h in r['high_rules'].items():
    nodes=[n for n in r['high_nodes'] if n['rule']==name]
    w=np.array([n['weight'] for n in nodes])
    assert abs(w.sum()-1)<2e-15 and np.all(w>0)
    np.testing.assert_allclose(np.einsum('n,nspk->spk',w,[n['power'] for n in nodes]),h,atol=1e-16,rtol=0)
    lv=lo['rules'][name]
    diff['low'][name]=np.array(lv['rank'])-lv['exact']
    diff['high'][name]=np.array(h[1])-h[0]
    diff['high_minus_low'][name]=diff['high'][name]-diff['low'][name]
for key,v in diff.items():
    x=np.array(list(v.values()));ref=v[reference];spread=np.max(abs(x-ref),axis=0)
    np.testing.assert_allclose(spread,r['gates'][key]['max_abs_shift'],atol=1e-16,rtol=0)
    np.testing.assert_array_equal(np.all(np.sign(x)==np.sign(ref),axis=0)&(spread<=.1*abs(ref)),r['gates'][key]['passes'])
rows=list(csv.DictReader((p/'paired.csv').open()))
assert len(rows)==90
for row in rows:
    pole=['P0','P2'].index(row['pole']);shell=int(row['shell'])-1
    for key,v in diff.items():assert abs(float(row[key])-v[row['rule']][pole,shell])<1e-16
assert r['oracle']['n']==128 and r['oracle']['max_absolute']["(4, 'degree17')"]<4e-13
print('Verified both footprint partitions, 90 paired records, five weighted controls, high direct-pair oracle, and all three gates.')
