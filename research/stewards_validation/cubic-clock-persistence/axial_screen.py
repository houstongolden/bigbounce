"""Pointwise axial principal coefficients and the canonical tensor oscillator."""
from contraction import background, entry, adm, d, rhs, np, quad, solve_ivp
from axial_cubic import local_terms
from second_harmonic_response import regular_scalar


def screen(method,correct):
    turn,bg,axis = background(method,correct)
    def terms(t):
        return local_terms(bg,axis,t,adm.COEFFICIENTS['x3'])
    def sample(t):
        h,v,s,_,mean = bg(t)
        hd,vd,sd = rhs(t,h,v,s)
        D,C,B,delta,F,G,ai2,_ = terms(t)
        P,L = h-s,h+2*s
        Pd = hd-sd
        Dd = Pd-1.5*adm.GAMMA*v*v*vd
        Gd = -30*adm.COEFFICIENTS['x3'][1]*(v*v/2)**3*vd/v
        kinetic = C/D**2
        gradient = (Gd*D-G*Dd+L*G*D)/D**2-F
        k2 = d['fixed_k']**2*ai2
        pump = Pd+P*(P+L)
        omega2 = F*k2-pump
        return np.array([D,C,kinetic,gradient,gradient/kinetic,F,pump,
                         -pump/(F*k2),omega2,omega2/ai2])
    grid = np.linspace(turn,entry,1001)
    data = np.array([sample(t) for t in grid])
    assert np.all(data[:,0]<0) and np.all(data[:,6]<0)
    assert np.all(data[:,[1,2,3,4,5,7,8,9]]>0)
    # Reconstruct the q coefficient of -z'' at fixed (z,zdot)=(1,0)
    # from the original first-order canonical system. q redshifts with time.
    def acceleration(t,q):
        h,v = bg(t)[:2]
        def rows(x,u):
            par = (*terms(x)[:6],q*np.exp(2*(axis(t)-axis(x))))
            return regular_scalar(1.,u,par,(0.,0.,0.))[:2]
        a = rows(t,0.)[0]
        b = rows(t,1.)[0]-a
        u = -a/b
        ud = rows(t,u)[1]-3*h*u
        step = 1e-5
        diff = sum(w*rows(t+i*step,u)[0] for i,w in
                   [(-2,1),(-1,-8),(1,8),(2,-1)])/(12*step)
        return v*diff+b*ud
    for t in grid[10:-10:40]:
        q = 1e-8
        cs = (acceleration(t,0.)-acceleration(t,q))/q
        np.testing.assert_allclose(cs,sample(t)[4],rtol=2e-8)
    def omega(t):
        return np.sqrt(sample(t)[-1])
    # eta derivative of conformal frequency, including the directional scale.
    def ratio(t):
        step = 1e-5
        slope = (omega(t+step)-omega(t-step))/(2*step)
        return abs(np.exp(axis(t))*bg(t)[1]*slope)/omega(t)**2
    ad = np.array([ratio(t) for t in grid[1:-1]])
    phase = quad(lambda t:np.sqrt(sample(t)[8])/bg(t)[1],turn,entry)[0]
    # Estimate rotation of the (u,u_eta/M) plane with M=max sampled Omega.
    M = np.max(np.sqrt(data[:,-1]))
    duration = quad(lambda t:np.exp(-axis(t))/bg(t)[1],turn,entry)[0]
    # Propagate both real basis columns, once in each variable convention.
    def change(t):
        h,_,s,_,mean = bg(t)
        aL = np.exp(axis(t))
        aP = np.exp((3*mean-axis(t))/2)
        return np.array([[aP,0.],[aL*aP*(h-s),aL*aP]])
    def transport(raw):
        def equation(t,state):
            h,v = bg(t)[:2]
            if raw:
                k2 = terms(t)[4]*d['fixed_k']**2*np.exp(-2*axis(t))
                matrix = np.array([[0.,1.],[-k2,-3*h]])
            else:
                matrix = np.exp(-axis(t))*np.array([[0.,1.],[-omega(t)**2,0.]])
            return (matrix@state.reshape(2,2)).ravel()/v
        seed = np.linalg.inv(change(turn)) if raw else np.eye(2)
        out = solve_ivp(equation,(turn,entry),seed.ravel(),method=method,
                        rtol=1e-11,atol=1e-18)
        assert out.success
        end = out.y[:,-1].reshape(2,2)
        return change(entry)@end if raw else end
    mat = transport(False)
    np.testing.assert_allclose(mat,transport(True),rtol=1e-9,atol=1e-15)
    np.testing.assert_allclose(np.linalg.det(mat),1.,rtol=1e-10)
    u,p = mat@np.array([1.,-1j*omega(turn)])/np.sqrt(2*omega(turn))
    plus,minus = [(omega(entry)*u+sign*1j*p)/np.sqrt(2*omega(entry))
                  for sign in (1,-1)]
    assert abs(abs(plus)**2-abs(minus)**2-1)<1e-10
    assert ad.min()>3 and phase<.14 and .2<abs(minus)<.25
    output = np.r_[data.min(axis=0),data.max(axis=0),ad.min(),ad.max(),phase,M*duration,abs(minus)]
    print('D C kinetic gradient cs2 F pump -pump/gradient omega2/aL2 omega2')
    for label,row in [('min',output[:10]),('max',output[10:20]),('adiabatic_min_max phase rotation_scale abs_beta',output[20:])]:
        print(label,' '.join('%.10g'%x for x in row))
    return output


if __name__ == '__main__':
    a = screen('DOP853',False)
    b = screen('Radau',False)
    c = screen('DOP853',True)
    np.testing.assert_allclose(a,b,rtol=1e-6)
    np.testing.assert_allclose(a,c,rtol=1e-5)
