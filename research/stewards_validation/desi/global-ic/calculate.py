"""Observed NGC-low monopole global integral constraint. Execute in pilot venv."""
from pathlib import Path
import json
import hashlib
import time
import numpy as np
from astropy.io import fits
from astropy.coordinates import SkyCoord

root=Path(__file__).resolve().parent
fit=root.parent/'fit-dev'
start=time.monotonic()
stem='window-observed-NGC-low'
meta=json.loads((fit/(stem+'.json')).read_text())
with np.load(fit/(stem+'-portable.npz')) as m:
    q=m['kin'][0]
    k=m['kout'][0]
assert min(k)>0 and min(q)>0
cat=root.parent/'observed-modes/QSO_NGC_0_clustering.ran.fits'
with cat.open('rb') as stream:
    assert hashlib.file_digest(stream,'sha256').hexdigest()==meta['source_sha256'][cat.name]
n=meta['n_random']
x=np.empty((n,3))
w=np.empty(n)
grid=np.linspace(0,2.1,21001)
ie=2997.92458/np.sqrt(.315*(1+grid)**3+.685)
rgrid=np.r_[0.,np.cumsum((ie[1:]+ie[:-1])*np.diff(grid)/2)]
offset=0
with fits.open(cat,memmap=True) as hdus:
    for i in range(0,len(hdus[1].data),80000):
        a=hdus[1].data[i:i+80000]
        sky=SkyCoord(a['RA'],a['DEC'],unit='deg')
        z=a['Z']
        keep=(abs(sky.galactic.b.deg)<=40)&(z>.8)&(z<2.1)
        end=offset+keep.sum()
        x[offset:end]=np.interp(z[keep],grid,rgrid)[:,None]*sky[keep].cartesian.xyz.value.T
        w[offset:end]=a['WEIGHT'][keep]*a['WEIGHT_FKP'][keep]
        offset=end
assert offset==n and np.isclose(w.sum(),meta['sum_random'],rtol=1e-12)
ws=w.sum()
off_pair=1-np.dot(w,w)/ws**2
vol=meta['sum_data']**2/meta['reference_wnorm']*off_pair
assert np.isclose(vol,(ws**2-w@w)/meta['actual_window_wnorm'][0],rtol=1e-11)
cdf=np.cumsum(w); cdf/=cdf[-1]
rng=np.random.default_rng(92377)
hist=np.zeros(9000,dtype=int)
kout=np.r_[0.,k]
ns=0
samples=[]
# Independent weighted pairs with replacement, removing self-pairs (random shot).
for batch in range(48):
    a,b=rng.random((2,65536))
    a=np.searchsorted(cdf,a); b=np.searchsorted(cdf,b)
    keep=a!=b
    d=np.linalg.norm(x[a[keep]]-x[b[keep]],axis=1)
    v=np.sinc(np.outer(d,kout)/np.pi)
    # Two analytic positive Gaussian spectra: different correlation lengths.
    xi=np.stack([1.e-4*np.exp(-.5*(d/L)**2) for L in (150.,450.)],axis=1)
    samples.append(np.r_[v.sum(axis=0),xi.sum(axis=0)])
    hist+=np.bincount(d.astype(int),minlength=len(hist))
    ns+=len(d)
assert hist.sum()==ns
mean=np.sum(samples,axis=0)/ns
u=mean[:len(kout)]
p0=vol*mean[len(kout):]
assert u[0]==1
correction=p0[:,None]*u
assert np.max(abs(p0-correction[:,0]))==0
# Configuration-space kernel represented on the archived input k grid.
# Use 1 Mpc/h pair-distance bins, with separate exact-pair evaluations above.
s=np.arange(len(hist))+.5
sel=hist>0
j0avg=np.array([np.dot(hist[sel]/ns,np.sinc(s[sel]*v/np.pi)) for v in q])
dq=np.gradient(q); dq[[0,-1]]/=2
row=vol*q**2*dq*j0avg/(2*np.pi**2)
p0row=[]; ranges=[]
# Simultaneous, distribution-free MC intervals for all bounded sample means.
M=len(kout)+len(p0)
tail=np.sqrt(np.log(2*M/.05)/(2*ns))
lo=np.maximum(-1,u-2*tail); hi=np.minimum(1,u+2*tail)
lo[0]=hi[0]=1.
for i,L in enumerate((150.,450.)):
    spec=(2*np.pi)**1.5*1.e-4*L**3*np.exp(-.5*(q*L)**2)
    p0row.append(float(row@spec))
    a=max(0,p0[i]-vol*1.e-4*tail); b=p0[i]+vol*1.e-4*tail
    endpoints=np.stack([lo*a,lo*b,hi*a,hi*b],axis=0)
    ranges.append(np.stack([endpoints.min(axis=0),endpoints.max(axis=0)],axis=1).tolist())
np.savez_compressed(root/'monopole-zero-row.npz',q=q,zero_row=row,k=kout,output_ratio=u)
out=dict(seconds=time.monotonic()-start,seed=92377,pairs=ns,off_diagonal_fraction=off_pair,
         volume_Mpch_cubed=vol,source_sha256=meta['source_sha256'],k=kout.tolist(),ratio=u.tolist(),
         analytic_L_Mpch=[150,450],zero_output_direct=p0.tolist(),zero_output_row=p0row,
         correction=correction.tolist(),simultaneous_95pct_MC_bounds=ranges,
         archive_min_kin=float(q.min()),archive_min_kout=float(k.min()))
(root/'results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('seconds','pairs','volume_Mpch_cubed','zero_output_direct','zero_output_row','archive_min_kout')}))
print('first',correction[:,1],np.array(ranges)[:,1])
