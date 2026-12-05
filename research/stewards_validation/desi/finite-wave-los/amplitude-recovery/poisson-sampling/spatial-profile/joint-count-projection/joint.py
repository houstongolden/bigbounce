"""Scalar projection of the full first-point P0,P2 independent-half shot covariance."""
import argparse,gc,json,resource,time
import numpy as np
from scipy.fft import rfftn,irfftn
from inputs import HERE,prepare,support_row,assign
from cross_variance import IV,SHELL,COUNTS
from transform import PAIRS,NHAT
from cross_covariance import estimate

def features(xyz):
    n=xyz/np.linalg.norm(xyz,axis=1)[:,None]
    return np.column_stack([np.ones(len(n))]+[n[:,i]*n[:,j] for i,j in PAIRS])

def moments(cells,b,mass,size,second):
    mass=mass/mass.sum()
    out={}
    ids=np.ravel_multi_index(cells.T,(size,)*3)
    for i in range(b.shape[1] if second else 1):
        for j in range(i,b.shape[1]):
            out[i,j]=np.bincount(ids,weights=mass*b[:,i]*b[:,j],minlength=size**3).reshape((size,)*3)
    return out

def score_kernels(size,iv,nhat,p0,p2):
    """p0,p2 already divide each signed vector by its shell mode count."""
    idx=tuple((iv%size).T)
    rows=[p0-2.5*p2]+[7.5*(1 if i==j else 2)*p2*nhat[:,i]*nhat[:,j] for i,j in PAIRS]
    kernels=[]
    for row in rows:
        freq=np.zeros((size,)*3)
        np.add.at(freq,idx,row)
        real=np.fft.ifftn(freq)
        assert abs(real.imag).max() < 1e-10*max(1.,abs(real.real).max())
        kernels.append(real.real*size**3)
    return kernels

def inv(freq,shape):
    return irfftn(freq,s=shape,axes=(0,1,2))
def dot(a,b):
    return np.einsum('ijk,ijk->',a,b)
def project(T,w,q):
    """All moments are normalized separately; first moments are q[0,i]."""
    m=len(T); shape=T[0].shape
    fq=[rfftn(q[0,i]) for i in range(m)]
    def conditional(mom):
        f0=rfftn(mom[0,0]); coef=[]; const=np.zeros(shape)
        for i,t in enumerate(T):
            ft=rfftn(t)
            coef.append(.5*inv(ft*f0,shape))
            const+=.5*inv(ft*rfftn(mom[0,i]),shape)
        coef[0]+=const
        return coef
    hw=conditional(w);hq=conditional(q)
    c=sum(dot(hw[i],w[0,i]) for i in range(m))
    mw=sum(dot(hw[i],q[0,i]) for i in range(m))
    mq=sum(dot(hq[i],q[0,i]) for i in range(m))
    raw=ww=wq=0.
    for i in range(m):
        for j in range(i,m):
            factor=1 if i==j else 2
            ft=rfftn(T[i]*T[j])
            raw+=.5*factor*(dot(q[i,j],inv(ft*fq[0],shape))+dot(q[0,i],inv(ft*fq[j],shape)))
            ww+=factor*dot(q[i,j],hw[i]*hw[j])
            wq+=dot(q[i,j],hw[i]*hq[j])
            if i!=j:wq+=dot(q[i,j],hw[j]*hq[i])
    return float(raw-4*wq+2*c*mq+2*ww+2*mw**2-4*c*mw+c*c)

def oracle():
    rng=np.random.default_rng(835197); size=5
    cells=rng.integers(size,size=(17,3));cells[1]=cells[0]
    xyz=rng.normal(size=(len(cells),3));b=features(xyz)
    iv=np.array([[1,0,0],[-1,0,0],[1,1,0],[-1,-1,0],[0,1,1],[0,-1,-1]])
    n=iv/np.linalg.norm(iv,axis=1)[:,None]
    p0=np.repeat([.11,-.13,.07],2);p2=np.repeat([-.3,.08,.22],2)
    T=score_kernels(size,iv,n,p0,p2)
    w,q=rng.uniform(.1,1,(2,len(cells)));w/=w.sum();q/=q.sum()
    X=np.exp(-2j*np.pi*cells@iv.T/size)
    # Independent explicit endpoint Fourier sums and sampled half orderings.
    los=xyz/np.linalg.norm(xyz,axis=1)[:,None]
    F=X*(p0+2.5*p2*(3*(los@n.T)**2-1))
    one=(F@X.conj().T).real; sym=(one+one.T)/2
    H=np.eye(len(w))-np.outer(np.ones(len(w)),w)
    K=H@sym@H.T
    x,y=rng.normal(size=(2,len(w)))
    xc,yc=H.T@x,H.T@y
    lr=np.real((xc@F)@(yc@X).conj());rl=np.real((yc@F)@(xc@X).conj())
    dense=q@(K*K)@q
    actual=project(T,moments(cells,b,w,size,False),moments(cells,b,q,size,True))
    assert abs(actual-dense)<1e-10 and abs(x@K@y-(lr+rl)/2)<1e-10
    assert abs(lr-rl)>1e-3 and np.linalg.norm(los[0]-los[1])>.1
    return dict(dense_variance=dense,moment_error=actual-dense,order_a=lr,order_b=rl,ordered_average_error=x@K@y-(lr+rl)/2)

def run(rows):
    metadata=json.loads((HERE.parents[2]/'input.json').read_text())
    assert metadata['pole_order']==['P0','P2'] and metadata['mask_order']==['low','high']
    assert metadata['estimator_order']==['field','comparator']
    with np.load(HERE.parents[2]/'powers.npz') as archive:
        np.testing.assert_array_equal(archive['seed'][:64],np.arange(471000,471064))
        train=archive['coeff'][:64]
    assert train.shape==(64,2,2,3,2,9)
    mono_ref=json.loads((HERE.parent/'covariance-results.json').read_text())['cells']
    totals=json.loads((HERE.parents[1]/'occupancy.json').read_text())
    output={'oracle':oracle(),'regions':{}}
    for idx,key in enumerate(('low','high')):
        c=train[:,idx,0].reshape(64,3,18);x=(-.3,.7)[idx]
        a,l,h=c.mean(axis=0);sd=c[:,0].std(axis=0,ddof=1);slope=l+2*x*h
        g=100*slope/sd**2/sum((slope/sd)**2)
        y=a+x*l+x*x*h;step=1e-4*np.diag(sd)
        np.testing.assert_allclose((estimate(c,y+step)-estimate(c,y-step))/2e-4,g*sd,rtol=1e-7,atol=1e-7)
        support=support_row(key)
        def deposit(row,squared):
            xyz=np.asarray(row[:,:3])
            return moments(assign(xyz,96,0)%96,features(xyz),row[:,3]**(2 if squared else 1),96,squared)
        w=deposit(support,False);model_results={}
        for name,row in [('native',rows[key]),('support',support)]:
            q=deposit(row,True);weight=(2/totals[key]['effective_data'])**2
            vals={}
            for case in ('mono','quad','joint'):
                p0=g[:9][SHELL]/COUNTS[SHELL]*(case!='quad')
                p2=g[9:][SHELL]/COUNTS[SHELL]*(case!='mono')
                T=score_kernels(96,IV,NHAT,p0,p2)
                vals[case]=weight*project(T[:1] if case=='mono' else T,w,q)
                del T
            vals['twice_cross']=vals['joint']-vals['mono']-vals['quad']
            np.testing.assert_allclose(vals['mono'],mono_ref[key]['projected_variance'][name],rtol=1e-9)
            assert vals['joint']>=0 and vals['quad']>=0
            assert abs(vals['twice_cross'])<=2*np.sqrt(vals['mono']*vals['quad'])*(1+1e-9)
            model_results[name]=vals
            del q
            gc.collect()
        output['regions'][key]=model_results
        del w,support
    output['contrast']={model:{case:sum(r[model][case] for r in output['regions'].values()) for case in vals} for model in model_results}
    return output

if __name__=='__main__':
    start=time.monotonic()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracer",help="Optional local copy of the hash-verified development FITS")
    out=run(prepare(parser.parse_args().tracer))
    out['wall_seconds']=time.monotonic()-start
    out['peak_rss_bytes_macos']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    assert out['peak_rss_bytes_macos']<2_000_000_000
    print(json.dumps(out,indent=2))
