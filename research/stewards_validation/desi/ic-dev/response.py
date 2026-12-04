"""Run ../pilot/.venv/bin/python response.py. No FITS writes."""
import hashlib
import json
from pathlib import Path
import time

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

here = Path(__file__).resolve().parent
source = here.parent/'observed-modes'
manifest = json.loads((source/'results.json').read_text())['sha256']
start = time.monotonic()
grid = np.linspace(0,2.101,21011)
inv_e = 2997.92458/np.sqrt(.315*(1+grid)**3+.685)
chi = np.r_[0.,np.cumsum((inv_e[:-1]+inv_e[1:])*np.diff(grid)/2)]
edges = np.array([.8,1.1,1.4,1.7,2.1])
eps = .001
axes = ('x','y','z')
names = ('constant','shell_step','smooth_radial','x_wave')
# mask, shell, injection, axis, moment
acc = np.zeros((2,4,len(names),3,8),complex)
digests = {}
for cap in ('NGC','SGC'):
    path = source/f'QSO_{cap}_0_clustering.ran.fits'
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream,'sha256').hexdigest()
    assert digest == manifest[path.name]
    digests[path.name] = digest
    with fits.open(path,memmap=True) as hdus:
        rows = hdus[1].data
        for off in range(0,len(rows),50000):
            chunk = rows[off:off+50000]
            z = chunk['Z'].astype(float)
            sel = (.8<z)&(z<2.1)
            z = z[sel]
            ra,dec = (chunk[key][sel].astype(float) for key in ('RA','DEC'))
            high = abs(SkyCoord(ra,dec,unit='deg',frame='icrs').galactic.b.deg)>40
            ra,dec = np.deg2rad(ra), np.deg2rad(dec)
            w = chunk['WEIGHT'][sel].astype(float)*chunk['WEIGHT_FKP'][sel].astype(float)
            r = np.interp(z,grid,chi)
            angles = (.002*r*np.cos(dec)*np.cos(ra),.002*r*np.cos(dec)*np.sin(ra),.002*r*np.sin(dec))
            shell = np.searchsorted(edges[1:-1],z,side='right')
            waves = np.exp(1j*np.stack(angles,axis=1))
            shapes = (np.ones_like(z), np.where(z<1.4,-1.,1.),(z-1.45)/.65,np.cos(angles[0]))
            for side,mask in enumerate((~high,high)):
                for b in range(4):
                    take = mask & (shell==b)
                    base,phase = w[take],waves[take]
                    for j,shape in enumerate(shapes):
                        g = shape[take]
                        pert = base*g
                        plus,minus = base*(1+eps*g),base*(1-eps*g)
                        for idx,v in enumerate((base,pert,plus,minus)):
                            acc[side,b,j,:,2*idx] += v.sum()
                            acc[side,b,j,:,2*idx+1] += np.einsum('i,ia->a',v,phase)

def response(m):
    w,wp,wg,wgp,plus,plusp,minus,minusp = np.moveaxis(m,-1,0)
    exact = wgp/w - (wg/w)*(wp/w)
    fd = (plusp/plus-minusp/minus)/(2*eps)
    corrected = fd*(1-(eps*wg/w)**2)
    return exact,fd,corrected

results = {}
for side,mask in enumerate(('low','high')):
    sample = acc[side]
    fraction = sample[...,0] / sample[...,0].sum(axis=0)
    global_values = response(sample.sum(axis=0))
    shell_values = [(fraction*v).sum(axis=0) for v in response(sample)]
    results[mask]={}
    for j,name in enumerate(names):
        results[mask][name]={}
        for label,values in (('global',global_values),('shell',shell_values)):
            v,fd,corrected = (a[j] for a in values)
            err = max(abs(corrected-v))
            assert err<2e-10
            if name=='constant' or (name=='shell_step' and label=='shell'):
                assert max(abs(v))<1e-12
            results[mask][name][label]=dict(components={a:[p.real,p.imag] for a,p in zip(axes,v)},
                rms=float(np.sqrt(np.mean(abs(v)**2))),max_raw_fd_error=max(abs(v-fd)),max_corrected_error=err)
out=dict(seconds=time.monotonic()-start,sha256=digests,edges=edges.tolist(),epsilon=eps,results=results)
(here/'results.json').write_text(json.dumps(out,indent=2)+'\n')
for side in results:
    for name,pair in results[side].items():
        print(side,name,*[v['rms'] for v in pair.values()])
print(out['seconds'])
