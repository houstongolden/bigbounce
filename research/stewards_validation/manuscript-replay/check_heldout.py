"""Check exported test results and cross-solver agreement."""
import sys
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError('Assertions required')
root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent


def load(name, method, indices, n):
    path = root/('heldout-'+name+'.txt')
    assert all(row.split()[0]==method for row in path.read_text().splitlines())
    a = np.loadtxt(path,usecols=range(1,n+1)).reshape(len(indices),5,n)
    for i,block in zip(indices,a,strict=True):
        assert np.all(block[:,0]==i)
        np.testing.assert_allclose(block[:,1],(i+.5)*np.pi/16)
        np.testing.assert_array_equal(block[:,2],[0,.1,1,10,np.inf])
        assert np.all(np.diff(block[:,3:5],axis=0)<=1e-13)
        assert np.all(block[:,3:5]>0)
    return a


a = load('data','DOP853',range(16),8)
b = load('radau','Radau',[0,8,2],8)
triple = load('triple','DOP853',range(16),9)
check = load('triple-radau','Radau',[2,8,13],9)
prior = np.loadtxt(root/'forward-data.txt',usecols=[1])
assert min(abs(t-prior).min() for t in a[:,0,1])>0.005
np.testing.assert_allclose(a[:,:,5],a[:,:,4]/a[:,:,3])
np.testing.assert_allclose(a[:,:,6],np.abs(a[:,:,4]-a[:,:,3])/2,atol=0)
np.testing.assert_allclose(b[:,:,:7],a[[0,8,2],:,:7],rtol=1e-5,atol=1e-15)
np.testing.assert_allclose(triple[:,:,:5],a[:,:,:5],rtol=1e-7,atol=1e-15)
np.testing.assert_allclose(check[:,:,:8],triple[[2,8,13],:,:8],rtol=1e-5,atol=1e-15)
assert np.array_equal(b[:,:,5]>1,a[[0,8,2],:,5]>1)
for values in (triple,check):
    assert np.all(values[:,:,5]>=values[:,:,3:5].max(axis=2)-1e-13)
    np.testing.assert_allclose(values[:,:,6:8],np.sqrt(2/3)*values[:,:,5:6]/values[:,:,3:5])
    assert np.max(values[:,-1,-1])<1e-11
assert b[:,:,-1].max()<1e-11
for j in range(5):
    gain = a[:,j,5]
    ratio = triple[:,j,6:8].min(axis=1)
    print('cap',a[0,j,2],'losses',np.flatnonzero(gain<1),'median',np.median(gain),
          'triple wins',np.sum(ratio>1),'median',np.median(ratio),'range',min(ratio),max(ratio))
print('Largest direct check discrepancy',max(v[:,:,-1].max() for v in (b,triple,check)))
