"""Compute exact finite-sample Fourier sums at all modes in the archived output bins."""
import hashlib
import json
from pathlib import Path
import time

from astropy.coordinates import SkyCoord
import numpy as np

HERE=Path(__file__).resolve().parent
Q=.001
AMP=.02


def direct_pairs(k,pos,los,w,ell):
    phase=Q*pos[:,0]
    # Real sine and cosine outer products implement the uniform phase average.
    coef=np.column_stack([np.cos(phase),np.sin(phase)])
    coef-=w@coef
    left=np.ones(len(w)) if ell==0 else 5*(3*(los@(k/np.linalg.norm(k)))**2-1)/2
    proj=pos@k
    total=0.
    for first in range(0,len(w),64):
        ix=np.arange(first,min(first+64,len(w)))
        pairs=(coef[ix]@coef.T)*np.cos(proj[ix,None]-proj)*w[ix,None]*w*left[ix,None]
        pairs[np.arange(len(ix)),ix]=0
        total+=pairs.sum()
    return total


def geometry(rows):
    ra,dec,z,weight,fkp,block=rows.T
    sky=SkyCoord(ra,dec,unit='deg')
    keep=(abs(sky.galactic.b.degree)<=40)&(z>.8)&(z<2.1)
    los=sky[keep].cartesian.xyz.value.T
    zg=np.linspace(0,2.1,21001)
    inv=2997.92458/np.sqrt(.315*(1+zg)**3+.685)
    chi=np.r_[0.,np.cumsum((inv[1:]+inv[:-1])*np.diff(zg)/2)]
    return np.interp(z[keep],zg,chi)[:,None]*los,los,(weight*fkp)[keep],block[keep]


def run(pos,los,weights,modes,bin_ids,native):
    w=weights/weights.sum()
    phase=Q*pos[:,0]
    incident=np.exp(1j*phase[:,None]*np.array([1,-1]))
    mu=w@incident
    phases=np.arange(4)*np.pi/2
    injected=np.concatenate([1+sign*AMP*np.cos(phase[:,None]+phases) for sign in [1,-1]],axis=1)
    fitted=w@injected
    # As with D-alpha R, estimate the scalar from each perturbed weighted catalog.
    injected=w[:,None]*(injected-fitted)
    columns=np.column_stack([w,w[:,None]*incident,injected])
    controls={'quadrature':0.,'amplitude_pair':0.,'distinct_pair':0.,'constant':0.}
    names=['raw','mean_square','cross','exact','rank_one','self_exact','self_rank_one','injected']
    out=[]
    for ib in range(9):
        kk=modes[bin_ids==ib]
        assert len(kk)==native[ib]
        # Lattice is lexicographic and has exact inversion symmetry.
        representative=len(kk)//2
        summed=np.zeros((2,len(names)))
        for start in range(0,len(kk),96):
            ks=kk[start:start+96]
            angles=ks@pos.T
            ex=np.exp(-1j*angles)
            kh=ks/np.linalg.norm(ks,axis=1)[:,None]
            leg=2.5*(3*(kh@los.T)**2-1)
            f0=ex@columns
            for il,fl in enumerate([f0,(leg*ex)@columns]):
                legw=1 if il==0 else leg
                al,a0=fl[:,1:3],f0[:,1:3]
                bl,b0=fl[:,0,None]*mu,f0[:,0,None]*mu
                def prod(a,b):return (a*b.conj()).real.mean(axis=1)
                raw=prod(al,a0); mean=prod(bl,b0)
                cross=prod(al,b0)+prod(bl,a0)
                exact=prod(al-bl,a0-b0)
                rank=raw-mean
                sx=np.broadcast_to(np.sum(legw*w**2*np.abs(incident[:,0]-mu[0])**2,axis=-1),len(ks))
                sr=np.broadcast_to(np.sum(legw*w**2*(1-abs(mu[0])**2),axis=-1),len(ks))
                real=(fl[:,3:]*f0[:,3:].conj()).real/(AMP**2/2)
                injection=real.mean(axis=1)
                controls['quadrature']=max(controls['quadrature'],float(np.max(abs(injection-exact))))
                controls['amplitude_pair']=max(controls['amplitude_pair'],float(np.max(abs(real[:,:4]-real[:,4:]))))
                constant=fl[:,0]-fl[:,0]*w.sum()
                controls['constant']=max(controls['constant'],float(np.max(abs(constant))))
                np.testing.assert_allclose(exact,raw-cross+mean,atol=1e-13)
                if start<=representative<start+len(ks):
                    # Exact sum over i != j for the lexicographically first positive vector.
                    # The negative partner has identical real even-multipole response.
                    controls['distinct_pair']=max(controls['distinct_pair'],
                        abs(direct_pairs(kk[representative],pos,los,w,2*il)
                            -(exact[representative-start]-sx[representative-start])))
                summed[il]+=np.array([raw,mean,cross,exact,rank,sx,sr,injection]).sum(axis=1)
        out.append(dict(nmodes=len(kk),**{f'P{2*il}':dict(zip(names,summed[il]/len(kk))) for il in [0,1]}))
    assert max(controls.values())<2e-12,controls
    return dict(n=len(w),sum_weights=weights.sum(),effective_rows=1/(w@w),mean_wave_power=abs(mu[0])**2,checks=controls,bins=out)


def main():
    start=time.monotonic()
    path=HERE/'random-strata.npy'
    meta=json.loads((HERE/'provenance.json').read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sample_sha256']
    ref=json.loads((HERE.parent/'fit-dev/fft-full.json').read_text())
    edges=np.array(ref['edges'])
    integer=np.arange(-29,30)
    vectors=np.stack(np.meshgrid(integer,integer,integer,indexing='ij'),axis=-1).reshape(-1,3)
    k=vectors*(2*np.pi/ref['boxsize'])
    bins=np.searchsorted(edges,np.linalg.norm(k,axis=1),side='right')-1
    pos,los,weights,blocks=geometry(np.load(path,allow_pickle=False))
    out=dict(protocol='290941ef1752589d27b4efe0ed6cc3bf9413f47d',edges=edges.tolist(),incident_x_h_Mpc=Q,
             amplitude=AMP,sample_sha256=meta['sample_sha256'])
    for name,keep in [('all',blocks>=0),('even',blocks%2==0),('odd',blocks%2==1)]:
        out[name]=run(pos[keep],los[keep],weights[keep],k,bins,ref['splits']['NGC_low']['nmodes'])
    out['elapsed_seconds']=time.monotonic()-start
    (HERE/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
