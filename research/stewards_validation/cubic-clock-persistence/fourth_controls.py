"""Conditional fifth correction and dependence on the incoming order-four pairs."""
from fourth_flow import stage,project,response,augmented,d,initial,solve_ivp,np
from lapse_weights import weights
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
zero = np.zeros((2,4))


def extended(phi,state):
    args,params = stage(phi,state)
    u = state[17:].reshape(-1,6)
    out = [response(row[:4],project(args) if i==0 else zero,params) for i,row in enumerate(u)]
    return np.r_[augmented(phi,state[:17]),np.ravel(out)/params[-1]]


def replay(method,rtol):
    basis = np.zeros((5,6))
    basis[1:,:4] = np.eye(4)
    trace = solve_ivp(extended,(d['early_phi'],d['exit_phi']),np.r_[initial,basis.ravel()],
                      method=method,rtol=rtol,atol=rtol*1e-7,t_eval=[0,d['exit_phi']])
    assert trace.success
    a,b = trace.y.T
    args,params = stage(d['exit_phi'],b)
    data = []
    for i,(left,right) in enumerate(zip(a[17:].reshape(-1,6),b[17:].reshape(-1,6),strict=True)):
        beta = response(right[:4],project(args) if i==0 else zero,params)[-2:]
        data.append(np.r_[left[-2:],right[-2:]-left[-2:],beta])
    return np.array(data)


def coefficients(method):
    lines = Path('clock-replay-output.txt').read_text().splitlines()
    b,e = [np.array(line.split()[2:],dtype=float) for line in lines if line.startswith(method)]
    wb,we,wk = map(float,weights())
    partial = wb*b[1]+we*e[1]+wk*e[0]
    late = we*e[4:]
    return partial,np.r_[wb*b[4:]+late,late,wk*e[2:4]]


def report(method,tol):
    data = replay(method,tol)
    partial,w = coefficients(method)
    result = data@w
    result[0] += partial
    print(method,tol,'six inputs',' '.join('%.12g'%z for z in data[0]))
    print('partial %.12g, contributions'%partial,' '.join('%.12g'%z for z in data[0]*w))
    print('derivative and slopes',' '.join('%.12g'%z for z in result))
    print('zero via P4 alone %.12g'%(-result[0]/result[-1]),flush=True)
    return data,result


if __name__ == '__main__':
    coarse = report('DOP853',1e-9)
    fine = report('DOP853',1e-11)
    stiff = report('Radau',1e-10)
    for a,b in zip(fine,stiff,strict=True):
        np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-11)
