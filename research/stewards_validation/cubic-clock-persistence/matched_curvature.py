"""Hold entry R3 and dR3/dphi fixed while changing the scalar pair."""
from paper_check import d, flow, sol, np, solve_ivp

if not __debug__:
    raise RuntimeError("Assertions required")
cut, end = d['reference_phi'],d['exit_phi']


def signal(t,x):
    dx = flow(t,x)
    return np.array([9*x[12]+2*x[0]*x[6],
                     9*dx[12]+2*(dx[0]*x[6]+x[0]*dx[6])])


def match(t,ref,x):
    # The time derivative of a3 has canonical P3 coefficient unit/(V*y).
    y,mean = sol(t)[1],sol(t)[4]
    target = signal(t,ref)
    x[12] = (target[0]-2*x[0]*x[6])/9
    x[13] = 0.
    x[13] = (target[1]-signal(t,x)[1])*y*np.exp(3*mean)/(9*d['fixed_momentum_unit'])
    np.testing.assert_allclose(signal(t,x),target,atol=2e-16,rtol=1e-12)
    return x


def run(method,ratio=None):
    def shoot(t,u,x):
        ans = solve_ivp(flow,(t,u),x,method=method,rtol=2e-11,atol=2e-17)
        assert ans.success
        return ans.y[:,-1]
    ref = shoot(d['early_phi'],cut,np.r_[.8192279148168076,-.46656965309535636,np.zeros(12)])
    print(method,'reference field',cut,'R3 and slope',*signal(cut,ref))
    print('Z Pz a3 P3',*ref[[6,7,12,13]])
    if ratio is not None:
        x = ref.copy()
        x[6] = 0.
        x[7] *= 1-ratio
        altered = shoot(cut,end,match(cut,ref,x))
        return signal(end,altered)-signal(end,shoot(cut,end,ref))
    results = {}
    for name,slots in [('carry',[]),('reset',range(2,14)),('other',[2,3,4,5,8,9,10,11]),
                        ('tensor',[12,13]),('scalar',[6,7]),('match_Z',[6]),
                        ('match_Pz',[7]),('match_pair',[6,7])]:
        x = ref.copy()
        x[list(slots)] = 0.
        if name.startswith('match'):
            match(cut,ref,x)
        out = shoot(cut,end,x)
        np.testing.assert_allclose(out[:2],d['methods'][method]['direct_exit_state'][:2],
                                   rtol=1e-10,atol=1e-13)
        results[name] = np.array([9*out[12],2*out[0]*out[6],signal(end,out)[0]])
        print(name,*('%.12g'%v for v in results[name]))
    a = results
    for key,field in [('carry','curvature'),('reset','reset_curvature')]:
        np.testing.assert_allclose(a[key][2],d['methods'][method][field],rtol=1e-8)
    for lhs,rhs in [(a['carry'],a['other']),
                    (a['carry']+a['reset'],a['scalar']+a['tensor']),
                    (a['carry']+a['match_pair'],a['match_Z']+a['match_Pz'])]:
        np.testing.assert_allclose(lhs,rhs,atol=2e-14,rtol=0)
    return np.array(list(results.values()))


if __name__ == '__main__':
    a,b = [run(m) for m in ('DOP853','Radau')]
    np.testing.assert_allclose(a,b,rtol=1e-8,atol=2e-14)
