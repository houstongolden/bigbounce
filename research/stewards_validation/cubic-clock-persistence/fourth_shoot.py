"""Reshoot the clock correction for changed incoming fourth-order momentum."""
from fourth_flow import initial,evolve,solve_ivp,d,np,stage,response,project
from fourth_controls import coefficients


def run(p4):
    ans = solve_ivp(evolve,(d['early_phi'],d['exit_phi']),initial+[0.,0.,0.,p4,0.,0.],
                    method='DOP853',rtol=2e-11,atol=2e-18,t_eval=[0,d['exit_phi']])
    assert ans.success
    b,e = ans.y.T
    args,params = stage(d['exit_phi'],e)
    beta = response(e[17:21],project(args),params)[-2:]
    partial,w = coefficients('DOP853')
    result = partial+w@np.r_[b[-2:],e[-2:]-b[-2:],beta]
    print('P4',p4,'derivative %.12g'%result,flush=True)
    return result


if __name__ == '__main__':
    pos,near,neg = [run(z) for z in (0.01,0.0107496990529,0.012)]
    assert pos>1e-7 and abs(near)<1e-13 and neg < -1e-7
