"""Read the one permitted archive forward and independently verify the full partition."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import time

import numpy as np
from astropy.io import fits
from astropy.coordinates import SkyCoord

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'full-mask'))
from stream import Archive, META, TOTAL

def geometry(ra,dec,z,w):
    sky=SkyCoord(ra,dec,unit='deg')
    high=abs(sky.galactic.b.degree)>40
    los=sky[high].cartesian.xyz.value.T
    zg=np.linspace(0,2.1,21001)
    inv=2997.92458/np.sqrt(.315*(1+zg)**3+.685)
    chi=np.r_[0,np.cumsum((inv[1:]+inv[:-1])*np.diff(zg)/2)]
    return los*np.interp(z[high],zg,chi)[:,None],los,w[high],high

def main():
    start=time.monotonic()
    assert shutil.disk_usage(HERE).free>5*2**30
    src=Archive()
    head=src.read(28800)
    assert hashlib.sha256(head).hexdigest()==META['header']['sha256']
    stream=io.BytesIO(head)
    primary=fits.Header.fromfile(stream);h=fits.Header.fromfile(stream)
    assert primary['NAXIS']==0 and h['PCOUNT']==0 and h['NAXIS2']==META['table_rows']
    width=h['NAXIS1'];rows=h['NAXIS2'];prefix=head[stream.tell():]
    tmp=HERE/'selected.partial'
    counts=np.zeros(2,dtype=int);weights=np.zeros(2);allz=0
    with tmp.open('wb') as sink:
        for first in range(0,rows,65536):
            if shutil.disk_usage(HERE).free<5*2**30:raise OSError('Disk pressure')
            n=min(65536,rows-first)
            data=prefix+src.read(n*width-len(prefix));prefix=b''
            header=h.copy();header['NAXIS2']=n
            tab=fits.BinTableHDU.fromstring(header.tostring().encode('ascii')+data).data
            z=tab['Z'].astype(float)
            cut=(z>.8)&(z<2.1)
            w=tab['WEIGHT'][cut].astype(float)*tab['WEIGHT_FKP'][cut].astype(float)
            pos,_,wh,high=geometry(tab['RA'][cut],tab['DEC'][cut],z[cut],w)
            allz+=int(cut.sum())
            counts+=[(~high).sum(),high.sum()]
            weights+=[w[~high].sum(),wh.sum()]
            np.column_stack((pos,wh)).astype('<f8',copy=False).tofile(sink)
            if first%(65536*32)==0: print('Archive rows',first+n,'/',rows,flush=True)
    src.read(TOTAL-src.pos);src.handle.close()
    assert src.digest.hexdigest()==META['archived_full_sha256']
    ref=json.loads((HERE.parents[1]/'pilot/results.json').read_text())['files'][META['url'].split('/')[-1]]['splits']['2.1']
    assert counts.sum()==allz and (counts==[ref[k]['n'] for k in ('low','high')]).all()
    np.testing.assert_allclose(weights,[ref[k]['sum_weight_fkp'] for k in ('low','high')],rtol=1e-12)
    assert tmp.stat().st_size==32*counts[1]
    with tmp.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    tmp.replace(HERE/'selected.f64')
    out=dict(archive_url=META['url'],archive_sha256=src.digest.hexdigest(),archive_bytes=src.pos,
             http_requests=src.requests,archive_rows=rows,matched_z=allz,low_high_count=counts.tolist(),
             low_high_weight=weights.tolist(),high_selection_sha256=digest,wall_seconds=time.monotonic()-start)
    (HERE/'selection.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
