"""Run sh fetch.sh first, then ../pilot/.venv/bin/python measure.py."""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

start = time.monotonic()
here = Path(__file__).resolve().parent
pilot = here.parent / 'pilot'
official = {name: digest for digest,name in (line.split() for line in (here/'official.sha256').read_text().splitlines())}
grid = np.linspace(0.,3.101,31011)
inverse = 2997.92458 / np.sqrt(.315*(1+grid)**3+.685)
chi = np.r_[0.,np.cumsum((inverse[1:]+inverse[:-1])*np.diff(grid)/2)]
modes = [(k,i) for k in (0.,.002,.005,.010) for i in (range(3) if k else (0,))]
# disjoint redshift bins then accumulate to obtain each upper cut
acc = np.zeros((2,2,2,len(modes)),complex)
counts = {}
hashes = {}
for kind in (0,1):
    for cap in ('NGC','SGC'):
        path = (here/f'QSO_{cap}_0_clustering.ran.fits' if kind else pilot/f'QSO_{cap}_clustering.dat.fits')
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream,'sha256').hexdigest()
        assert official[path.name] == digest
        hashes[path.name] = digest
        n = np.zeros((2,2), int)
        with fits.open(path,memmap=True) as hdus:
            table = hdus[1].data
            for off in range(0,len(table),100000):
                rows = table[off:off+100000]
                z = rows['Z'].astype(float)
                keep = (z>.8)&(z<3.1)
                z = z[keep]
                ra,dec = (rows[col][keep].astype(float) for col in ('RA','DEC'))
                high = abs(SkyCoord(ra,dec,unit='deg',frame='icrs').galactic.b.deg)>40
                ra,dec = np.deg2rad(ra),np.deg2rad(dec)
                w = rows['WEIGHT'][keep].astype(float)*rows['WEIGHT_FKP'][keep].astype(float)
                r = np.interp(z,grid,chi)
                xyz = (r*np.cos(dec)*np.cos(ra),r*np.cos(dec)*np.sin(ra),r*np.sin(dec))
                for side,smask in enumerate((~high,high)):
                    for bin_id,zmask in enumerate((z<2.1,z>=2.1)):
                        take = smask & zmask
                        wt = w[take]
                        n[side,bin_id] += wt.size
                        for j,(k,axis) in enumerate(modes):
                            acc[kind,side,bin_id,j] += (wt*np.exp(1j*k*xyz[axis][take])).sum()
        counts[path.name] = n.cumsum(axis=1).tolist()
acc = acc.cumsum(axis=2)
mean = acc/acc[...,0,None]
est = mean[0]-mean[1]
diff = est[:,1]-est[:,0]
def pair(v):
    return [float(v.real),float(v.imag)]
values = {}
for side,label in enumerate(('low','high')):
    values[label] = [dict(k=k,axis='xyz'[axis],narrow=pair(est[side,0,j]),broad=pair(est[side,1,j]),
                          broad_minus_narrow=pair(diff[side,j])) for j,(k,axis) in enumerate(modes)]
rms = {str(k):np.sqrt(np.mean(abs(diff[:,j:j+3])**2,axis=1)).tolist()
       for k,j in ((.002,1),(.005,4),(.01,7))}
out = dict(seconds=time.monotonic()-start,sha256=hashes,counts_low_high_by_upper_cut=counts,
           rms_complex_shift_low_high=rms,modes=values)
(here/'results.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['seconds'],rms)
