"""Check incoming strain and normal shear comparisons on both spatial grids."""
from pathlib import Path
import numpy as np


def read(name,n):
    rows = [s.split() for s in Path(__file__).with_name(name).read_text().splitlines()]
    assert len(rows)==2*n
    for r,t in zip(rows[:n],rows[n:],strict=True):
        if name.endswith('phases.txt'):
            assert r[:3]==t[:3]
            x,y = np.array([r[3:],t[3:]],float)
        else:
            assert r[:2]==['DOP853','16'] and t[:2]==['Radau','32']
            index = 5 if name.startswith('shear') else 4
            assert r[2:index]==t[2:index]
            x,y = np.array([r[index:],t[index:]],float)
        assert np.isfinite([x,y]).all()
        np.testing.assert_allclose(x,y,rtol=2e-7,atol=2e-13)
    return rows


shear = read('shear-results.txt',8)
for r in shear:
    assert int(r[9])==2 and float(r[14])<1e-12 and float(r[15])<1e-14
    assert abs(float(r[7]))>1e-5 and abs(float(r[8]))>1e-5
    if r[4]=='AC':
        assert 5e-9<float(r[12])<6e-7

geometry = read('geometric-results.txt',4)
for r in geometry:
    assert float(r[8])<1e-13
    out = np.array(r[11:],float).reshape(3,2)
    np.testing.assert_allclose(float(r[10]),np.linalg.norm(out[[0,2]]),rtol=1e-13,atol=0)
    expected = 3895.35 if r[2]=='2.3' else 250.345
    np.testing.assert_allclose(float(r[10])/float(r[9]),expected,rtol=1e-5)

phases = read('geometric-phases.txt',12)
for name in ('kinetic','expansion'):
    rows = [r for r in phases[:12] if r[2]==name]
    root, = [r for r in rows if r[0]=='singular']
    assert abs(float(root[4]))<1e-13 and abs(float(root[7]))>3e-7
    near = np.array([r[3:] for r in rows if r[0]=='near'],float)
    np.testing.assert_array_equal(near[:,0],[-1e-5,-1e-6,1e-6,1e-5])
    product = near[:,0]*near[:,-1]
    np.testing.assert_allclose(product,product.mean(),rtol=.002,atol=0)
print('PASS 16 shear fits, 8 geometric runs and 24 phase checks')
