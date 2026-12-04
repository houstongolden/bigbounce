"""Full-random plane-wave response and independent finite-weight perturbations."""
from pathlib import Path
import json
import time

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

start = time.monotonic()
pilot = Path(__file__).resolve().parents[1] / 'pilot'
files = json.loads((pilot/'results.json').read_text())['files']
zgrid = np.linspace(0,2.101,21011)
inv_e = 2997.92458 / np.sqrt(.315*(1+zgrid)**3+.685)
rgrid = np.r_[0.,np.cumsum((inv_e[1:]+inv_e[:-1])*np.diff(zgrid)/2)]
eps = .001
names = ['x002','y002','x005']
acc = np.zeros((2,3,8),complex)
for name,record in files.items():
    if '.ran.' not in name:
        continue
    seen = [0,0]
    with fits.open(pilot/name,memmap=True) as hdus:
        rows = hdus[1].data
        for offset in range(0,len(rows),100000):
            chunk = rows[offset:offset+100000]
            z = chunk['Z'].astype(float)
            keep = (.8<z)&(z<2.1)
            w = chunk['WEIGHT'][keep].astype(float)*chunk['WEIGHT_FKP'][keep].astype(float)
            ra,dec = (chunk[key][keep].astype(float) for key in ('RA','DEC'))
            high = abs(SkyCoord(ra,dec,unit='deg',frame='icrs').galactic.b.deg)>40
            ra,dec = np.deg2rad(ra),np.deg2rad(dec)
            radius = np.interp(z[keep],zgrid,rgrid)
            x = radius*np.cos(dec)*np.cos(ra)
            y = radius*np.cos(dec)*np.sin(ra)
            c = np.cos(.002*x)
            for side,sel in enumerate((~high,high)):
                seen[side] += int(sel.sum())
                wt,cosine = w[sel],c[sel]
                plus,minus = wt*(1+eps*cosine),wt*(1-eps*cosine)
                for j,angle in enumerate((.002*x[sel],.002*y[sel],.005*x[sel])):
                    phase = np.exp(1j*angle)
                    acc[side,j] += [wt.sum(),(wt*cosine).sum(),(wt*phase).sum(),
                                    (wt*cosine*phase).sum(),plus.sum(),(plus*phase).sum(),
                                    minus.sum(),(minus*phase).sum()]
    assert seen == [record['splits']['2.1'][side]['n'] for side in ('low','high')]
out = {}
for side,totals in zip(('low','high','full'),[*acc,acc.sum(axis=0)]):
    out[side] = {}
    for mode,(w,c,p,cp,wp,pp,wm,pm) in zip(names,totals):
        t = cp/w-c*p/w**2
        direct = (pp/wp-pm/wm)/(2*eps)
        # Exact finite-epsilon normalization correction for symmetric differences.
        corrected = direct*(1-(eps*c/w)**2)
        assert abs(t-corrected)<1e-10
        out[side][mode] = dict(real=t.real,imag=t.imag,amplitude=abs(t),
                               raw_fd_error=abs(t-direct),corrected_error=abs(t-corrected))
out['seconds']=time.monotonic()-start
print(json.dumps(out,indent=2))
Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n')
