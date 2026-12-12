"""Select entry data by measured harmonics on the fixed field slice."""
from fourth_flow import stage, project, response, initial, d, np, solve_ivp, evolve
from fourth_controls import coefficients, replay

if not __debug__:
    raise RuntimeError("Assertions required")
args, params = stage(d['early_phi'], initial)
P,L,X,g,V,b,q,w,E,a0,a2,xi,Z,zd,wd,ed,*_ = args
D,B,C,delta,F,G,_,unit,y = params
sources = project(args)


def fields(z,p):
    _,_,dz,_,_,beta = response([0.,0.,z,p],sources,params)
    div = unit*p+dz-B*beta-sources[1,2]
    transverse = dz-P*beta-xi*Z/2-a2*(zd-P*a2)/2
    axial = -div-L*beta+a2*(xi+L*a2)/2
    return np.array([dz,beta,div]), np.array([-2*beta+1.5*a2**2,
                                             2*transverse+axial,transverse])


def contour(z,p):
    # Extract σ² cos(4x) from the local fields without product identities.
    dz,beta,div = fields(z,p)[0]
    x = 2*np.pi*np.arange(41)/41
    r = .02*np.exp(2j*np.pi*np.arange(24)[:,None]/24)
    c,h = np.cos(2*x),np.cos(4*x)
    N = 1+r*(a0+a2*c)+r*r*beta*h
    warp = r*((w-E)/2+Z*c)+r*r*z*h
    dt = r*((wd-ed)/2+zd*c)+r*r*dz*h
    dx = -2*r*Z*np.sin(2*x)-4*r*r*z*np.sin(4*x)
    S = r*xi*np.sin(2*x)/2+r*r*div*np.sin(4*x)/4
    trans = (P+dt-S*dx)/N
    axial = (L+r*(ed-xi*c)-r*r*div*h)/N
    def extract(f):
        return (2*h*(f-f.mean(axis=1,keepdims=True))/r**2).mean()
    return np.array([extract(f) for f in (np.exp(2*warp),N**-2,2*trans+axial,trans)])


def direct(z,p):
    sol = solve_ivp(evolve,(d['early_phi'],d['exit_phi']),initial+[0.,0.,z,p,0.,0.],
                    method='DOP853',rtol=1e-11,atol=1e-18,t_eval=[0,d['exit_phi']])
    assert sol.success
    left,right = sol.y.T
    a,par = stage(d['exit_phi'],right)
    beta = response(right[17:21],project(a),par)[-2:]
    partial,weights = coefficients('DOP853')
    return partial+weights@np.r_[left[-2:],right[-2:]-left[-2:],beta]


if __name__ == '__main__':
    z = -Z**2/2
    base = fields(z,0)[1]
    slopes = fields(z,1)[1]-base
    dbeta = D*unit/C
    exact = np.array([-2*dbeta,-unit-1.5*b*dbeta,-.5*b*dbeta])
    np.testing.assert_allclose(slopes,exact,rtol=1e-12,atol=1e-21)
    print('Z4 for zero area harmonic %.12g'%z)
    print('slopes wrt P4',*(format(x,'.12g') for x in slopes))
    for p in [0.,.1]:
        assert np.allclose(contour(z,p),np.r_[0,fields(z,p)[1]],
                                   atol=[2e-13,2e-13,1e-17,1e-17],rtol=1e-10)
    partial,weights = coefficients('Radau')
    rows = replay('Radau',1e-10)
    for i,name in enumerate(('kinetic','trace')):
        p = -base[i]/slopes[i]
        print(name,'P4 %.12g'%p,flush=True)
        assert abs(contour(z,p)[i+1]) < (2e-13 if i==0 else 1e-17)
        value = direct(z,p)
        prediction = partial+(rows[0]+z*rows[3]+p*rows[4])@weights
        np.testing.assert_allclose(value,prediction,rtol=1e-8,atol=1e-16)
        assert value < -9e-7 if i==0 else value > 4e-6
        print('derivative %.12g'%value)
