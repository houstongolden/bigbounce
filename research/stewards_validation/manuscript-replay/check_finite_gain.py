"""Regenerate the even-mode sweep with the canonical inverse and solver controls."""
from finite_gain import transfer, np
if not __debug__:
    raise RuntimeError('Enable assertions')
raw = np.loadtxt('finite-gain.txt',skiprows=1)
assert raw.shape==(15,7)
rows = []
for deg,ratio,*reference in raw:
    gains,defect,M = transfer(deg,ratio,structured=True,rtol=2e-11)
    err = np.max(abs(gains/np.array(reference[:4])-1))
    assert defect<1e-9 and err<1e-7
    rows.append(err)
print("15-case maximum relative difference from rounded raw reference %.5g"%max(rows),flush=True)
print("deg ratio metric mu1e-6 mu1e-5 mu1e-4 symplectic_defect reverse_defect RK45_relative",flush=True)
for r in (.01,.05,.5,5.,50.,500.,5000.):
    for deg in (0,45,90):
        g,d,M = transfer(deg,r,structured=True,rtol=2e-13 if r==5000 else 2e-11)
        _,_,back = transfer(deg,r,structured=True,rtol=2e-13 if r==5000 else 1e-10,reverse=True)
        check,_,_ = transfer(deg,r,structured=True,rtol=1e-10,method="RK45")
        inv = np.linalg.norm(back@M-np.eye(4),np.inf)
        diff = np.max(abs(check/g-1))
        print(deg,r,*("%.9g"%v for v in g),*("%.4g"%v for v in (d,inv,diff)),flush=True)
        assert inv<1e-5 and diff<1e-6 and d<1e-7
