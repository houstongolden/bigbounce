"""Distance to equal norms in the joint space of two preparations."""
import numpy as np
from scipy.special import roots_legendre

def distances(x):
    eig,U=np.linalg.eigh([[0.,-1.],[-1.,1.]])
    y=U.T@x
    lengths=np.linalg.norm(y,axis=1)
    normal=np.array([-np.sqrt(-eig[0]),np.sqrt(eig[1])])
    normal/=np.linalg.norm(normal)
    signed=normal@lengths
    target=lengths-signed*normal
    assert min(target)>0
    boundary=U@(y*(target/lengths)[:,None])
    norm=np.linalg.norm
    np.testing.assert_allclose(norm(boundary[1]-boundary[0]),norm(boundary[0]),rtol=1e-12)
    np.testing.assert_allclose(norm(x-boundary),abs(signed),rtol=1e-11)
    # Cross the boundary along the shortest segment.
    for step in (.99,1.01):
        trial=x+step*(boundary-x)
        assert (norm(trial[1]-trial[0])-norm(trial[0]))*signed*(1-step)>0
    return signed

def check(trace,fixed,end,sol,freq,flow,signal):
    def measure(paths,t):
        rows=[]
        y=sol(t)[1]
        for path in paths:
            x=path(t)
            dx=flow(t,x)
            a=x[8]+x[10]
            da=dx[8]+dx[10]
            g=2*x[6]*a
            dg=2*(dx[6]*a+x[6]*da)
            rows.append(np.r_[signal(t,x)*[1.,y/freq(t)],g,dg*y/freq(t)])
        return np.array(rows)

    def compute(method,count):
        paths=trace(fixed,method)
        nodes,weights=roots_legendre(count)
        print(method,count,'width Q margin relative_margin partial_norm partial_over_margin',flush=True)
        results=[]
        for width in (0.,.0001,.0005,.001,.005,.01):
            if width:
                panels=max(1,int(np.ceil(width/.001)))
                times=end+width*((2*np.arange(panels)[:,None]+1+nodes)/panels-1)
                times=times.ravel()
                wt=np.tile(weights,panels)/np.array([sol(t)[1] for t in times])
                wt/=wt.sum()
            else:
                times,wt=[end],[1.]
            data=np.array([measure(paths,t)*np.sqrt(w) for t,w in zip(times,wt,strict=True)])
            x,g=[a.transpose(1,0,2).reshape(2,-1) for a in np.split(data,2,axis=2)]
            norm=np.linalg.norm
            def ratio(z):
                return norm(z[1]-z[0])/norm(z[0])
            margin=distances(x)
            row=[width,ratio(x),margin,margin/norm(x),norm(g),norm(g)/abs(margin)]
            print(*('%.11g'%a for a in row),flush=True)
            results.append(row)
        return np.array(results)
    a=compute('DOP853',32)
    b=compute('Radau',64)
    np.testing.assert_allclose(a,b,rtol=1e-6,atol=0)
    np.testing.assert_allclose(b[:,1],[2.08439509,1.97879932,1.24396264,.979801834,.836071831,.798831185],rtol=1e-7)
