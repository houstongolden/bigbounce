import base64, hashlib, json, math, re, struct, sys, zlib
from pathlib import Path
import numpy as np
from evolve import run, k

def samples(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="f782b38599406872f904d41e7b45dcb17747c262a877cc1f8739fa0a6a9809f5"
    text=raw.decode().split('RowBox[{"plotKPivotPSpsiPSphiPSRPSS", "="',1)[1]
    lines=re.finditer(r'LineBox\[CompressedData\["\s*1:([^"]+)"',text)
    selected=[]
    for label in ("psi","phi","curvature","entropy"):
        data=zlib.decompress(base64.b64decode(next(lines)[1]))
        assert data[:5]==b"!boRe"
        rank,n,cols=struct.unpack_from("<III",data,5)
        assert (rank,cols)==(2,2) and len(data)==17+n*16
        coords=list(struct.iter_unpack("<dd",data[17:]))
        for target in [-12,-11,-10,-9,-8,-7,-6,-3,-2,-1,-.3,-.03,.03,.3,1,2,3,4,5,6,7,8,9,12]:
            x,y=min(coords,key=lambda pair:abs(pair[0]-target))
            selected.append(dict(field=label,t=math.copysign(10**abs(x)-1,x),saved=math.exp(y)))
    return selected

if __name__=="__main__":
    pts=samples(sys.argv[1])
    ans=run(3e-11,samples=pts)
    tilt=[run(3e-11,k=scale*k) for scale in (.5,2)]
    prep=[run(3e-11,ti=t) for t in (-1e11,-1e13)]
    super_mode=run(3e-11,k=1e-10)
    print(json.dumps(dict(preparation=prep, super_mode=super_mode,pivot=ans,checkpoints=pts,neighbors=tilt,
        tilt_including_one={name:1+math.log(tilt[1][name]/tilt[0][name])/math.log(4)
                            for name in ("independent","simultaneous")}),indent=2))
