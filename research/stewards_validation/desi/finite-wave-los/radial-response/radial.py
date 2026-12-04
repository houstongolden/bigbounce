"""Unit-variance band-limited white spectrum on the retained NGC-low selection."""
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
from unittest.mock import patch

import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import spherical_jn

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'angular-response'
sys.path.insert(0,str(SOURCE))
import angular

LO, HI = .0008, .0012
CONTROL = [(2,'degree11'), (2,'degree17'), (4,'degree11'), (4,'degree17'), (4,'degree17_rotated')]
def radial_rule(order):
    node, weight = np.polynomial.legendre.leggauss(order)
    q = (HI+LO)/2 + (HI-LO)/2*node
    weight *= (HI-LO)/2 * 3*q**2 / (HI**3-LO**3)
    assert abs(weight.sum()-1)<2e-15 and np.all(weight>0)
    return q, weight

def subset(directions, angular_rules):
    sys.path.insert(0,str(HERE.parent))
    from response import geometry
    pos, los, w, _ = geometry(np.load(HERE.parent/'random-strata.npy'))
    pos,los,w = pos[:128],los[:128],w[:128]
    w = w/w.sum()
    dist=cdist(pos,pos)
    def primitive(q):
        x=q*dist
        ratio=np.full_like(x,1/3)
        np.divide(spherical_jn(1,x),x,out=ratio,where=x!=0)
        return q**3*ratio
    kernel=3*(primitive(HI)-primitive(LO))/(HI**3-LO**3)
    np.testing.assert_allclose(np.diag(kernel),1,atol=2e-15)
    single=kernel@w
    mean=w@single
    kernels=[kernel-single[:,None]-single[None,:]+mean,kernel-mean]
    modes=[np.flatnonzero(angular.SHELL==j)[len(np.flatnonzero(angular.SHELL==j))//2] for j in range(9)]
    posg=angular.assign(pos,96,0)*angular.BOX/96
    ref=[]
    numerical={str(c):[] for c in CONTROL}
    for m in modes:
        phase=np.exp(-1j*(posg@angular.KV[m]))
        f=np.stack([w,w*2.5*(3*(los@angular.NHAT[m])**2-1)])*phase
        pair=(f[:,:,None]*f[0].conj()).real
        ref.append([np.sum(pair*k,axis=(1,2)) for k in kernels])
        for order,name in CONTROL:
            total=np.zeros((2,2))
            q,weights=radial_rule(order)
            for qq,qw in zip(q,weights):
                for key,aw in angular_rules[name].items():
                    a=pos@(qq*directions[key])
                    marks=np.stack([np.cos(a),np.sin(a)])
                    A=f@marks.T
                    B=f.sum(axis=1)[:,None]*(marks@w)
                    residual=A-B
                    total+=qw*aw*np.stack([(residual*residual[:1].conj()).real.sum(axis=1),
                                         (A*A[:1].conj()-B*B[:1].conj()).real.sum(axis=1)])
            numerical[str((order,name))].append(total)
    ref=np.array(ref)
    return dict(n=len(w),vectors=angular.IV[modes].tolist(),analytic=ref.tolist(),
                max_absolute={name:float(abs(np.array(x)-ref).max()) for name,x in numerical.items()})

def main():
    t=time.monotonic()
    meta=json.loads((SOURCE/'selection.json').read_text())
    path=SOURCE/'selected.f64'
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['selection_sha256']
    geo=np.memmap(path,dtype='<f8',mode='r',shape=(meta['selected'],4))
    mesh=angular.Mesh(geo)
    dirs,rules=angular.quadratures()
    fixed,_=mesh.response(np.array([1,0,0]))
    basis=json.loads((HERE.parent/'full-mask/results.json').read_text())['meshes'][2]['poles']
    xerr=float(abs(fixed-[[basis[p][s] for p in ['P0','P2']] for s in ['exact','rank_one']]).max())
    assert xerr<2e-12
    shells={}
    node_table=[]
    for order in (2,4):
        q_values,rad_weights=radial_rule(order)
        names=[name for n,name in CONTROL if n==order]
        keys=sorted(set().union(*(rules[name] for name in names)))
        for q,wq in zip(q_values,rad_weights):
            with patch.object(angular,'Q',float(q)):
                estimates={key:mesh.response(dirs[key]) for key in keys}
            for name in names:
                weights=rules[name]
                nodal=sum(w*estimates[key][0] for key,w in weights.items())
                diag=sum(w*np.array(estimates[key][1]) for key,w in weights.items())
                node_table.append(dict(order=order,q=float(q),radial_weight=float(wq),angular=name,
                                       exact=nodal[0].tolist(),rank=nodal[1].tolist(),p0_diagonal=diag.tolist()))
                label=f'{order}x{name}'
                shells[label]=shells.get(label,0)+wq*nodal
            print(order,q,len(keys),'orientations',round(time.monotonic()-t),'s',flush=True)
    delta={k:v[1]-v[0] for k,v in shells.items()}
    ref=delta['4xdegree17']
    scale=np.max([abs(v-ref) for v in delta.values()],axis=0)
    gate=np.all([np.sign(v)==np.sign(ref) for v in delta.values()],axis=0)&(scale<=.1*abs(ref))
    exact=subset(dirs,rules)
    result=dict(selection=meta['selection_sha256'],rows=meta['selected'],band=[LO,HI],
                white_power=6*np.pi**2/(HI**3-LO**3),nmodes=angular.COUNTS.tolist(),fixed_x_error=xerr,
                rules={k:dict(exact=v[0].tolist(),rank=v[1].tolist(),difference=delta[k].tolist()) for k,v in shells.items()},
                max_abs_shift=scale.tolist(),passes=gate.tolist(),nodes=node_table,oracle=exact,
                wall_seconds=time.monotonic()-t,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':main()
