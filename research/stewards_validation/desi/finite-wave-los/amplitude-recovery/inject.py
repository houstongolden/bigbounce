"""Generate complete single-sided bandpower polynomials on the two matched masks."""
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
import numpy as np
from scipy.ndimage import map_coordinates

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'angular-response'))
import angular
sys.path.insert(0,str(HERE.parents[1]/'fit-dev'))
import matched_response as model

N=96
BOX=9000.
KMAX=.024
SCALE=100.
BPHI=2*1.686*(model.B-model.P)

def masks():
    result=[]
    inputs=[]
    for name,dirname,sha_key in [('low','angular-response','selection_sha256'),('high','radial-latitude','high_selection_sha256')]:
        directory=HERE.parent/dirname
        meta=json.loads((directory/'selection.json').read_text())
        path=directory/'selected.f64'
        with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        assert digest==meta[sha_key]
        data=np.memmap(path,dtype='<f8',mode='r').reshape(-1,4)
        mesh=angular.Mesh(data[7::16])
        result.append(mesh)
        inputs.append(dict(latitude=name,sha256=digest,full_rows=len(data),selected=len(mesh.w),
                           pre_normalized_weight=float(np.sum(data[7::16,3]))))
    return result,inputs

def power(a,b):
    return (a*b[:1].conj()).real

def measure(mesh,mark):
    f=mesh.deposit(mark)
    mean=mesh.mask*(mesh.w@mark)
    return f,mean

def poly(a,b):
    return np.stack([power(a,a),power(a,b)+power(b,a),power(b,b)])

def shell(values):
    return np.apply_along_axis(angular.shell_mean,-1,values)

def run():
    start=time.monotonic()
    axis=2*np.pi*np.fft.fftfreq(N,d=BOX/N)
    k=np.sqrt(axis[:,None,None]**2+axis[None,:,None]**2+axis[None,None,:N//2+1]**2)
    use=(k>0)&(k<=KMAX)
    ks,inv=np.unique(k[use],return_inverse=True)
    pk,m=model.physical_transfer(ks,model.Z)
    sm=np.zeros_like(k);sp=np.zeros_like(k)
    sm[use]=np.sqrt(pk[inv]/(BOX/N)**3)*model.B
    sp[use]=np.sqrt(pk[inv]/(BOX/N)**3)/m[inv]*BPHI*SCALE
    geom,inputs=masks()
    coords=[((mesh.pos/BOX+.5)*N).T for mesh in geom]
    seeds=np.r_[471000:471064,472000:472096]
    result=[]
    closure=[]
    for j,seed in enumerate(seeds):
        modes=np.fft.rfftn(np.random.default_rng(seed).normal(size=(N,N,N)))
        grids=[np.fft.irfftn(modes*s,s=(N,N,N),axes=(0,1,2)) for s in (sm,sp)]
        case=[]
        for mesh,coord in zip(geom,coords):
            m,h=[map_coordinates(g,coord,order=3,mode='grid-wrap') for g in grids]
            fm,bm=measure(mesh,m);fh,bh=measure(mesh,h)
            exact=poly(fm-bm,fh-bh)
            rank=poly(fm,fh)-poly(bm,bh)
            co=shell(np.stack([exact,rank]))
            case.append(co)
            if j==0:
                v,b=measure(mesh,m+.37*h)
                direct=shell(np.stack([power(v-b,v-b),power(v,v)-power(b,b)]))
                pred=np.einsum('p,epbk->ebk',[1,.37,.37**2],co)
                error=np.max(abs(direct-pred))/np.max(abs(direct))
                assert error<2e-12
                closure.append(float(error))
        result.append(case)
        if (j+1)%32==0:print('Completed',j+1,'fields in',round(time.monotonic()-start),'s',flush=True)
    np.savez_compressed(HERE/'powers.npz',coeff=np.asarray(result),seed=seeds)
    (HERE/'input.json').write_text(json.dumps(dict(inputs=inputs,b=model.B,bphi=BPHI,z=model.Z,
        coeff_order=['constant','linear in f/100','quadratic in f/100'],mask_order=['low','high'],
        estimator_order=['field','comparator'],pole_order=['P0','P2'],native_modes=angular.COUNTS.tolist(),
        closure_relative_max=closure,wall_seconds=time.monotonic()-start,
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),indent=2)+'\n')

if __name__=='__main__':run()
