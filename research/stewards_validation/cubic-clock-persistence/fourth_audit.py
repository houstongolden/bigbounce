"""Cross-check the variational sources by perturbing the original Lagrangian."""
from fourth_flow import stage,initial,augmented,d,solve_ivp,project,response,np
from fourth_sources import angles


def lagrange(args,mode,kind,npoints=24):
    P,L,X,g,V,b,q,w,E,a0,a2,xi,Z,zd,wd,ed,v,p1,p3,A,t1,t3 = args
    # Extract linear test variation and sigma^0,1,2 by two complex contours.
    x = np.arange(31)*2*np.pi/31
    co,si = np.cos(mode*x),np.sin(mode*x)
    roots = np.exp(2j*np.pi*np.arange(npoints)/npoints)
    r = .12*roots[:,None,None]
    amp = .025*roots[None,:,None]
    c2 = np.cos(2*x)
    alpha = a0+a2*c2
    S0 = r*xi*np.sin(2*x)/2
    W0 = r*(w+2*Z*c2)
    tn = v*np.cos(x)+r*(p1*np.cos(x)+p3*np.cos(3*x))
    tx = -A*np.sin(x)-r*(t1*np.sin(x)+3*t3*np.sin(3*x))
    # Tensor velocity held fixed during the metric variation.
    td = (1+r*alpha)*np.exp(-W0)*tn+S0*tx
    N = 1+r*alpha+(kind==0)*amp*co
    S = S0+(kind==1)*amp*si/mode
    Sx = r*xi*c2+(kind==1)*amp*co
    W = W0+(kind==3)*2*amp*co
    zx = -2*r*Z*np.sin(2*x)-(kind==3)*amp*mode*si
    zxx = -4*r*Z*c2-(kind==3)*amp*mode**2*co
    zt = r*((wd-ed)/2+zd*c2)+(kind==2)*amp*co
    transverse = P+zt-S*zx
    axial = L+r*ed-Sx
    R3 = -q*np.exp(-2*r*E)*(4*zxx+6*zx*zx+2*r*tx*tx)
    kinetic = (-transverse**2-2*transverse*axial+r*(td-S*tx)**2)/N
    matter = (1-g)*X/N+5*X**2/N**3-V*N
    braiding = b*(2*transverse+axial)/(3*N**3)
    density = np.exp(W)*(kinetic+braiding+matter+N*(1+2000000*(X/N**2)**3)*R3/2)
    return np.array([np.mean(density/(amp*r**j)).real for j in (1,2)])


def verify(args):
    cols = np.array([[lagrange(args,n,k) for k in range(4)] for n in (2,4)])
    symbolic = project(args)
    fine = project(args,mesh=angles(37))
    np.testing.assert_allclose(symbolic,fine,atol=1e-16,rtol=1e-11)
    np.testing.assert_allclose(symbolic,cols[:,:,1],atol=1e-15,rtol=1e-8)
    return abs(symbolic-cols[:,:,1]).max()


if __name__ == '__main__':
    # The order-sigma tensor source in isolation has an analytic check.
    trace = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),initial,method='DOP853',
                      rtol=1e-11,atol=1e-17,t_eval=[-.16,-.04,-.02039,0,.05,d['exit_phi']])
    assert trace.success
    for t,state in zip(trace.t,trace.y.T,strict=True):
        args,params = stage(t,state)
        error = verify(args)
        D,B,C,delta,F,G,q,unit,y = params
        v,A = args[16],args[19]
        only = list(args)
        only[7:16] = [0]*9
        ref = [(-v*v+G*q*A*A)/4,v*A/4,0,(v*v+F*q*A*A)/2]
        first = [lagrange(only,2,k)[0] for k in range(4)]
        np.testing.assert_allclose(first,ref,atol=1e-16,rtol=1e-8)
        source = np.array([ref,[0.]*4])
        rates = response([state[6],state[7],0,0],source,params)
        np.testing.assert_allclose(rates[[0,1]],augmented(t,state)[6:8]*y,atol=1e-14,rtol=1e-9)
        print('phi',t,'absolute source difference',error)

    # Stress mixed products at much larger amplitudes than the paper data.
    rng = np.random.default_rng(7198)
    worst = 0
    for _ in range(8):
        args = rng.uniform(-.15,.15,22)
        args[2] = .004
        args[6] = .07
        worst = max(worst,verify(args))
    print('eight mixed probes',worst)
