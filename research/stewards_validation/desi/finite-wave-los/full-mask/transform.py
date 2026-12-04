"""Project gridded scalar and first-point LOS moments on every archived signed vector."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.fft import fftn
from stream import BOX,HERE,Mask,PAIRS,Q,assign

REF=json.loads((HERE.parents[1]/'fit-dev/fft-full.json').read_text())
EDGES=np.array(REF['edges'])
IV=np.stack(np.meshgrid(*([np.arange(-29,30)]*3),indexing='ij'),axis=-1).reshape(-1,3)
KV=2*np.pi/BOX*IV
SHELL=np.searchsorted(EDGES,np.linalg.norm(KV,axis=1),side='right')-1
KEEP=(SHELL>=0)&(SHELL<9)
IV,KV,SHELL=IV[KEEP],KV[KEEP],SHELL[KEEP]
NHAT=KV/np.linalg.norm(KV,axis=1)[:,None]
COUNTS=np.bincount(SHELL)
assert list(COUNTS)==REF['splits']['NGC_low']['nmodes']


def fields(mesh,n):
    # rint/NGP index origins add a common phase, which cancels in all power products.
    ix=tuple((IV%n).T)
    def fft(i):return fftn(mesh[i].reshape(n,n,n),workers=1)[ix]
    mono=fft(0)
    tensor=np.zeros_like(mono)
    for j,(u,v) in enumerate(PAIRS,1):
        tensor+=(1 if u==v else 2)*NHAT[:,u]*NHAT[:,v]*fft(j)
    return np.array([mono,2.5*(3*tensor-mono)])


def shell_mean(x):
    return np.bincount(SHELL,weights=x)/COUNTS


def measure(mask,n,shift):
    grids=mask.mesh[n,shift]
    total=mask.weight[0]
    mu=mask.weight[1:]/total
    mass_error=np.max(np.abs(grids[:,0].sum(axis=1)-mask.weight))/total
    trace_error=max(np.max(abs(g[1]+g[2]+g[3]-g[0])) for g in grids)/total
    assert mass_error<2e-12 and trace_error<2e-13
    W=fields(grids[0],n)/total
    A=np.array([fields(g,n)/total for g in grids[1:]])
    B=mu[:,None,None]*W
    def quadratic(a,b):return (a*b[:,0:1].conj()).real.sum(axis=0)
    raw=quadratic(A,A); template=quadratic(B,B); cross=quadratic(B,A)+quadratic(A,B)
    exact=quadratic(A-B,A-B); rank=raw-template
    np.testing.assert_allclose(exact,raw-cross+template,atol=2e-15)
    # Independently perturb the deposited catalog, recompute alpha from its mass,
    # and FFT the actual residual for each sign and real input phase.
    quadrature=np.zeros_like(raw);max_sign=0
    for c,s in [(1,0),(0,1),(-1,0),(0,-1)]:
        for sign in [-1,1]:
            injected=grids[0]+sign*.02*(c*grids[1]-s*grids[2])
            alpha=injected[0].sum()/total
            injected-=alpha*grids[0]
            L=fields(injected,n)/total
            current=(L*L[:1].conj()).real/(.02**2/2)
            quadrature+=current/8
            if sign==-1:first=current
            else:max_sign=max(max_sign,np.max(abs(first-current)))
    quadrature_error=np.max(abs(quadrature-exact))
    assert max_sign<1e-11 and quadrature_error<1e-11
    # For NGP a particle's diagonal phase product is unity. The complete
    # cubic shells sum the traceless LOS quadrupole diagonal exactly to zero.
    w2,w2c,w2s=mask.squared/total**2
    self_exact=w2*(1+mu@mu)-2*mu@np.array([w2c,w2s])
    self_rank=w2*(1-mu@mu)
    out={}
    for i,key in enumerate(['P0','P2']):
        out[key]={k:shell_mean(v[i]).tolist() for k,v in [
            ('exact',exact),('rank_one',rank),('raw',raw),('template',template),('cross',cross)]}
        out[key]['self_exact']=self_exact if i==0 else 0.
        out[key]['self_rank_one']=self_rank if i==0 else 0.
    # Separate constant injection: estimate its mean; undo using same grid.
    const=1.02*grids[0,0];const-=const.sum()/total*grids[0,0]
    const_error=np.sum(abs(const))/total
    assert const_error<2e-12
    return out,exact,dict(relative_mass=mass_error,relative_tensor_trace=trace_error,
        max_sign_power_error=max_sign,max_quadrature_error=quadrature_error,constant_relative_l1=const_error)


def analyze(mask):
    out=[]
    for n,shift in mask.mesh:
        print('Fourier mesh',n,'shift',shift,flush=True)
        poles,_,checks=measure(mask,n,shift)
        out.append(dict(nmesh=n,shift_cell=shift,nmodes=COUNTS.tolist(),
            above_axis_nyquist=np.bincount(SHELL,weights=(abs(IV)>n/2).any(axis=1),minlength=9).astype(int).tolist(),
            poles=poles,checks=checks))
    return out


def oracle():
    sys.path.insert(0,str(HERE.parent))
    from response import geometry
    rows=np.load(HERE.parent/'random-strata.npy',allow_pickle=False)
    pos,los,w,_=geometry(rows)
    n,shift=48,.5
    mask=Mask([(n,shift)])
    mask.add(pos,los,w)
    _,actual,_=measure(mask,n,shift)
    posg=(assign(pos,n,shift)+shift)*BOX/n
    a=np.column_stack([np.cos(Q*pos[:,0]),np.sin(Q*pos[:,0])]);w=w/w.sum();a-=w@a
    expected=0.
    for i in range(9):
        indices=np.nonzero(SHELL==i)[0];j=indices[len(indices)//2]
        phase=posg@KV[j];factor=2.5*(3*(los@NHAT[j])**2-1)
        sums=np.zeros(2)
        for start in range(0,len(w),64):
            ix=np.arange(start,min(start+64,len(w)))
            pair=(a[ix]@a.T)*np.cos(phase[ix,None]-phase)*w[ix,None]*w
            pair[np.arange(len(ix)),ix]=0.
            sums+=[pair.sum(),(pair*factor[ix,None]).sum()]
        diag=w**2*np.sum(a**2,axis=1)
        expected=max(expected,np.max(abs(sums-actual[:,j]+[diag.sum(),diag@factor])))
    assert expected<2e-12
    return dict(n=len(w),nmesh=n,shift_cell=shift,max_distinct_pair_error=expected)
