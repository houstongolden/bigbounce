"""Stream and hash the single approved FITS, depositing sufficient fields in memory."""
import hashlib
import io
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

HERE=Path(__file__).resolve().parent
META=json.loads((HERE.parent/'provenance.json').read_text())
TOTAL=int(META['header']['range'].split('/')[1])
SHAPES=[(n,o) for n in (48,96) for o in (0.,.5)]
PAIRS=[(0,0),(1,1),(2,2),(0,1),(0,2),(1,2)]
Q=.001
BOX=9000.


class Archive:
    def __init__(self):
        self.pos=0; self.handle=None; self.digest=hashlib.sha256(); self.requests=0

    def read(self,n):
        chunks=[]; remain=n; failures=0
        while remain:
            try:
                if self.handle is None:
                    request=Request(META['url'],headers={'Range':f'bytes={self.pos}-{TOTAL-1}','Accept-Encoding':'identity'})
                    self.handle=urlopen(request, timeout=90)
                    assert self.handle.status==206
                    assert self.handle.headers['Content-Range']==f'bytes {self.pos}-{TOTAL-1}/{TOTAL}'
                    self.requests+=1
                data=self.handle.read(min(remain,2**20))
                if not data: raise OSError('Premature end of FITS')
            except (OSError,EOFError) as err:
                if self.handle is not None:self.handle.close()
                self.handle=None
                failures+=1
                if failures>4:raise
                print('Resume from checked byte offset',self.pos,type(err).__name__,flush=True)
                continue
            self.digest.update(data); self.pos+=len(data); remain-=len(data); chunks.append(data)
        return b''.join(chunks)


def assign(pos,n,offset):
    return np.floor(pos*n/BOX-offset+.5).astype(np.int64)


class Mask:
    def __init__(self,shapes):
        self.mesh={(n,o):np.zeros((3,7,n**3)) for n,o in shapes}
        self.weight=np.zeros(3);self.squared=np.zeros(3);self.count=0

    def add(self,pos,los,w):
        self.count+=len(w)
        if not len(w):return
        assert np.all(w>0) and np.abs(pos).max()<BOX/2
        x=Q*pos[:,0]
        marks=np.array([w,w*np.cos(x),w*np.sin(x)])
        self.weight+=marks.sum(axis=1)
        self.squared+=(marks*w).sum(axis=1)
        for (n,o),mesh in self.mesh.items():
            idx=np.ravel_multi_index((assign(pos,n,o)%n).T,(n,n,n))
            cells,inv=np.unique(idx,return_inverse=True)
            for a,mark in enumerate(marks):
                mesh[a,0,cells]+=np.bincount(inv,weights=mark)
                for j,(v,u) in enumerate(PAIRS,1):
                    mesh[a,j,cells]+=np.bincount(inv,weights=mark*los[:,v]*los[:,u])


def read_mask():
    src=Archive()
    head=src.read(28800)
    assert hashlib.sha256(head).hexdigest()==META['header']['sha256']
    stream=io.BytesIO(head)
    primary=fits.Header.fromfile(stream);h=fits.Header.fromfile(stream)
    assert primary['NAXIS']==0 and h['PCOUNT']==0 and h['NAXIS2']==META['table_rows']
    width=h['NAXIS1'];nrow=h['NAXIS2']; prefix=head[stream.tell():]
    mask=Mask(SHAPES)
    zg=np.linspace(0,2.1,21001);inv=2997.92458/np.sqrt(.315*(1+zg)**3+.685)
    chi=np.r_[0,np.cumsum((inv[1:]+inv[:-1])*np.diff(zg)/2)]
    for start in range(0,nrow,65536):
        n=min(65536,nrow-start)
        payload=prefix+src.read(n*width-len(prefix));prefix=b''
        sub=h.copy();sub['NAXIS2']=n
        table=fits.BinTableHDU.fromstring(sub.tostring().encode('ascii')+payload).data
        z=table['Z'].astype(float)
        ok=(z>.8)&(z<2.1)
        sky=SkyCoord(table['RA'][ok],table['DEC'][ok],unit='deg')
        keep=abs(sky.galactic.b.degree)<=40
        los=sky[keep].cartesian.xyz.value.T
        pos=los*np.interp(z[ok][keep],zg,chi)[:,None]
        w=table['WEIGHT'][ok][keep].astype(float)*table['WEIGHT_FKP'][ok][keep].astype(float)
        mask.add(pos,los,w)
        if start%(65536*32)==0:print('Rows processed',start+n,'of',nrow,flush=True)
    src.read(TOTAL-src.pos);src.handle.close()
    digest=src.digest.hexdigest()
    assert digest==META['archived_full_sha256']
    ref=json.loads((HERE.parents[1]/'pilot/results.json').read_text())['files'][META['url'].split('/')[-1]]['splits']['2.1']['low']
    assert mask.count==ref['n']
    np.testing.assert_allclose(mask.weight[0],ref['sum_weight_fkp'],rtol=1e-12)
    return mask,dict(url=META['url'],sha256=digest,bytes=src.pos,rows=nrow,selected=mask.count,sum_weight=mask.weight[0],http_requests=src.requests)
