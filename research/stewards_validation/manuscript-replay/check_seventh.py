"""Verify fifth-order matching, compare integrators, and report the next correction."""
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError('Assertions required')
root = Path(__file__).resolve().parent


def records(name,fields,keylen):
    rows = {}
    for line in (root/name).read_text().splitlines():
        tokens = line.split()
        method = tokens[0]
        if name!='cancellation.txt':
            assert tokens.pop(1)=={'Radau':'32','DOP853':'16'}[method]
        key = tuple(tokens[:keylen])
        assert key not in rows
        rows[key] = np.array(tokens[keylen:],float)
        assert rows[key].shape==(fields,) and np.isfinite(rows[key]).all()
    return rows


old = records('cancellation.txt',9,4)
data = records('seventh-results.txt',4,5)
tuned = records('seventh-retune.txt',5,4)
assert len(old)==len(tuned)==16 and len(data)==72
for key,values in data.items():
    np.testing.assert_allclose(values,data[('Radau',*key[1:])],rtol=3e-6,atol=1e-13)
norm = np.linalg.norm
times = ['-0.020392528009241486','0.0931431588607898']
for key,values in tuned.items():
    method,theta,lower,kind = key
    previous = old[key]
    rows = np.array([data[key+(t,)] for t in times])
    base = np.array([data[(method,theta,lower,'base',t)] for t in times])
    np.testing.assert_allclose(norm(base[:,:2]),previous[4],rtol=1e-7)
    np.testing.assert_allclose(norm(rows[:,:2],axis=1),previous[5:7],rtol=1e-6,atol=1e-13)
    np.testing.assert_allclose(values[:3],tuned[('Radau',*key[1:])][:3],rtol=2e-6,atol=1e-12)
    assert values[4]<1e-11
    if kind=='exit':
        np.testing.assert_allclose(norm(rows[1,2:]),values[2],rtol=1e-7)
        assert values[3]<1e-11 and values[2]>1e-7
        continue
    np.testing.assert_allclose(norm(rows[:,2:]),values[2],rtol=1e-7)
    np.testing.assert_allclose(values[3],tuned[('Radau',*key[1:])][3],rtol=1e-5)
    assert values[3]>1e-9
    if method=='DOP853':
        ratio = lambda eps: norm(rows[:,:2]+eps**2*rows[:,2:])/norm(base[:,:2]+eps**2*base[:,2:])
        eps_balance = np.sqrt(norm(rows[:,:2])/norm(rows[:,2:]))
        print(theta,lower,'balance',eps_balance,'ratios',*[ratio(e) for e in [0,.001,.01,.1]])
print('PASS',len(data),'event rows and',len(tuned),'adjustments')
