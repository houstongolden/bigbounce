"""Independent mock1 NGC low-latitude shell calculation; no pypower/pmesh imports."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys

import finufft
import numpy as np

HERE=Path(__file__).resolve().parent
FIT=HERE.parent
sys.path.insert(0,str(FIT))
from catalog_reduction import load_catalog

BINS=np.array([.002,.004,.006])
MODES=np.stack(np.meshgrid(*([np.arange(-8,9)]*3),indexing="ij"),axis=-1)
K=np.linalg.norm(MODES,axis=-1)*2*np.pi/9000.
KH=np.divide(MODES,np.linalg.norm(MODES,axis=-1)[...,None],
             out=np.zeros(MODES.shape),where=K[...,None]>0)
BAND=[(K>=a)&(K<b) for a,b in zip(BINS[:-1],BINS[1:])]


def native(n,xyz,w,lib):
    axis=np.fft.fftfreq(n)
    # pmesh represents the Nyquist frequency as negative on every axis.
    k=np.meshgrid(axis,axis,axis[:n//2+1],indexing="ij",sparse=True)
    fk=0.
    for shift in (0.,.5):
        grid=np.zeros((n,n,n))
        lib.paint(n,len(w),xyz,w,shift,grid)
        fk+=np.fft.rfftn(grid)*np.exp(2j*np.pi*shift*sum(k))/2
    density=np.fft.irfftn(fk,s=grid.shape,axes=(0,1,2))
    mode=tuple(np.moveaxis(MODES,-1,0))
    def fft(a):
        return np.fft.fftn(a)[mode]
    scalar=fft(density)
    r=np.meshgrid(*([(np.arange(n)-n/2)*9000/n]*3),indexing="ij",sparse=True)
    rn=np.sqrt(sum(x*x for x in r))
    rn[rn==0]=1
    tensor=0.
    for i in range(3):
        for j in range(i+1):
            tensor+= (1 if i==j else 2)*KH[...,i]*KH[...,j]*fft(density*(r[i]/rn)*(r[j]/rn))
    quad=(3*tensor-scalar)/2
    # pypower Cartesian Y20 uses 3*z²-1 also when rhat=(0,0,0).
    origin_index=(n//2,)*3
    origin_phase=(-1.)**np.sum(MODES,axis=-1)
    quad+=.75*density[origin_index]*origin_phase*(1-KH[...,2]**2)
    win=np.prod(np.sinc(MODES/n)**3,axis=-1)
    return 5*(np.conj(quad)*scalar).real/win**2


def particles(xyz,w):
    plan=finufft.Plan(1,(17,17,17),eps=1e-10,isign=-1,nthreads=1)
    plan.setpts(*[np.ascontiguousarray(xyz[:,i]*(2*np.pi/9000.)) for i in range(3)])
    def fft(c):
        return plan.execute(c.astype(complex))
    scalar=fft(w)
    r=xyz/np.linalg.norm(xyz,axis=1)[:,None]
    tensor=0.
    for i in range(3):
        for j in range(i+1):
            tensor+=(1 if i==j else 2)*KH[...,i]*KH[...,j]*fft(w*r[:,i]*r[:,j])
    quad=(3*tensor-scalar)/2
    err=[]
    for mode in ([4,0,0],[6,3,0]):
        m=np.array(mode)
        phase=np.exp(-2j*np.pi/9000*(xyz@m))
        leg=(3*(r@(m/np.linalg.norm(m)))**2-1)/2
        idx=tuple(m+8)
        err.append([float(abs((phase@w)-scalar[idx])),float(abs(phase@(w*leg)-quad[idx]))])
    return 5*(quad.conj()*scalar).real,err


def run(root,lib):
    manifest=json.loads((FIT.parent/"manifest-estimator/mock1.manifest.json").read_text())["caps"]["NGC"]
    row=json.loads((FIT/"fft-full.json").read_text())["splits"]["NGC_low"]
    data=[]
    for kind in ("tracer","random"):
        info=manifest[kind]; path=root/info["path"]
        with path.open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==info["sha256"]
        data.extend(load_catalog(path,"low"))
    d,dw,r,rw=data
    alpha=dw.sum()/rw.sum()
    lo=np.minimum(d.min(axis=0),r.min(axis=0));hi=np.maximum(d.max(axis=0),r.max(axis=0))
    n=int(np.ceil(1.1*max(hi-lo)/10)); n+=n%2
    wnorm=alpha*lib.norm(n,(lo+hi)/2-5*n,len(d),len(r),d,r,dw,rw)
    np.testing.assert_allclose(wnorm,row["wnorm"],rtol=1e-9)
    xyz=np.concatenate([d,r]); weights=np.concatenate([dw,-alpha*rw])
    report=dict(inputs=manifest,counts=[len(d),len(r)],alpha=alpha,wnorm=wnorm,
                native_reference_wnorm=row["wnorm"],nmodes=[int(m.sum()) for m in BAND],
                k=[float(K[m].mean()) for m in BAND],reference=row["P2"][:2])
    np.testing.assert_array_equal(report["nmodes"],row["nmodes"][:2])
    np.testing.assert_allclose(report["k"],row["k"][:2],atol=1e-14)
    for size in (96,144):
        power=native(size,xyz,weights,lib)
        report["cartesian_mesh_"+str(size)]=[float(power[m].mean()/wnorm) for m in BAND]
    power,errors=particles(xyz,weights)
    report.update(particle_los=[float(power[m].mean()/wnorm) for m in BAND],direct_mode_abs_errors=errors)
    # Regression tolerances established from the verified independent development replay.
    np.testing.assert_allclose(report["cartesian_mesh_96"],report["reference"],atol=.01,rtol=0)
    assert np.max(errors)<1e-6
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog_root",type=Path);p.add_argument("library",type=Path)
    args=p.parse_args();lib=C.CDLL(str(args.library.resolve()))
    array=np.ctypeslib.ndpointer(np.float64,flags="C_CONTIGUOUS")
    lib.paint.argtypes=[C.c_int,C.c_long,array,array,C.c_double,array];lib.paint.restype=None
    lib.norm.argtypes=[C.c_int,array,C.c_long,C.c_long,array,array,array,array];lib.norm.restype=C.c_double
    print(json.dumps(run(args.catalog_root,lib),indent=2))
