"""Evolve the small curvature difference directly, without subtracting exits."""
from matched_curvature import d, cut, end, sol, np, solve_ivp
from paper_check import axis, axial_dhost

# Difference in the cubic coefficient, evolved in field time.
# Third tensor coordinate eliminated in favor of R3. Momenta per volume.
def ode(t,x):
    H,y,s,_,mean = sol(t)
    A,v,Z,u,R,p = x
    K2 = d['fixed_k']**2*np.exp(-2*axis(t))
    X = y*y/2
    g = axial_dhost.matter(t)[0]
    b = .003*y**3
    D,B,delta = H-s-b/2,2*H+s-b,3*s
    C = X*(1-g+30*X)+3*H*b+.75*b*b
    F,G = 1+2e6*X**3,1-1e7*X**3
    alpha = (D*u-((B-D)*delta+4*K2*G)*Z)/C
    dz = delta*Z+D*alpha
    xi = u+dz-B*alpha
    du = 4*K2*(F*Z+G*alpha)-delta*xi-3*H*u
    dr = 9*p+v*(4.5*alpha-7*Z)+A*(2*dz+2.25*xi)
    dp = -F*K2*(R-2*A*Z)-1.5*(2*F*Z+G*alpha)*K2*A+.75*xi*v-3*H*p
    return np.array([v,-3*H*v-F*K2*A,dz,du,dr,dp])/y


def contrast(method):
    from paper_check import flow
    ref = solve_ivp(flow,(d['early_phi'],cut),
                    np.r_[.8192279148168076,-.46656965309535636,np.zeros(12)],
                    method=method,rtol=2e-11,atol=2e-17)
    assert ref.success
    x = ref.y[:,-1]
    unit = d['fixed_momentum_unit']*np.exp(-3*sol(cut)[4])
    values = []
    for which in ('Z','Pz','pair'):
        state = np.array([x[0],unit*x[1],0 if which=='Pz' else -x[6],
                          0 if which=='Z' else -x[7]*unit,0.,0.])
        state[5] = -ode(cut,state)[4]*sol(cut)[1]/9
        assert abs(ode(cut,state)[4])<1e-18
        out = solve_ivp(ode,(cut,end),state,method=method,rtol=2e-12,
                        atol=[1e-16,1e-21,1e-21,1e-26,1e-24,1e-27])
        assert out.success
        result = out.y[4,-1]
        print(method,which,'delta R3 %.13g ppm %.10g'%
              (result,1e6*result/d['methods'][method]['curvature']))
        values.append([result,ode(end,out.y[:,-1])[4]])
    values = np.array(values)
    np.testing.assert_allclose(values[0]+values[1],values[2],rtol=1e-8,atol=1e-18)
    ratio = -values[0,0]/values[1,0]
    print('columns as rows (value,slope)',values[:2])
    print('cancel value, remaining slope',ratio,values[0,1]+ratio*values[1,1])
    print('determinant',np.linalg.det(values[:2]))
    return values


if __name__=='__main__':
    from matched_curvature import run
    a,b = [contrast(m) for m in ('DOP853','Radau')]
    np.testing.assert_allclose(a,b,rtol=1e-7,atol=0)
    check = run('DOP853')
    np.testing.assert_allclose(check[-3:,2]-check[0,2],a[:,0],rtol=0,atol=8e-14)

    for method,data in (('DOP853',a),('Radau',b)):
        ratio = -data[0,0]/data[1,0]
        slope = data[0,1]+ratio*data[1,1]
        delta = run(method,ratio)
        print(method,'full cancellation check',*delta)
        assert abs(delta[0]) < 1e-13 and abs(slope)>3e-8
        assert abs(delta[1]-slope) < 1e-12
