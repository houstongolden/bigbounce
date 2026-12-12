"""Floating-point cross-check using the signed-background solver."""
import numpy as np
from signed_background import entry, flow, solve_ivp
from orientation import brentq, exit_field, fraction, run, trajectory

seed = brentq(lambda u: fraction(u)-.01, 0, 1.e-5, xtol=1.e-23)
sample = trajectory(seed)


def columns(model, end, r, *, return_rows=False):
    """Propagate both canonical columns, constructing endpoint traces directly."""
    a2, a3 = (300, 600000) if model == 'mixed' else (0, 2000000)

    def evaluate(t, matrix, trace=False):
        state, y, w, D, d, C, Q = sample(t)
        z, m = matrix.reshape(2, 2)
        X, q = y*y/2, Q*r*r
        F = 1+a2*X**2+a3*X**3
        G = F-4*a2*X**2-6*a3*X**3
        alpha = (D*w*m-((D+d)*d+G*q)*z)/C
        zdot = d*z+D*alpha
        xi = w*m+zdot-(2*D+d)*alpha
        if trace:
            hp, yp = flow(t, state, seed)[:2]
            phi = 2*zdot-xi-3*state[0]*alpha
            return np.array([phi, phi+(3*hp*y-q)*alpha/yp])
        return np.concatenate([zdot, (F*q*z+G*q*alpha-d*xi)/w])/y

    identity = np.eye(2)
    sol = solve_ivp(evaluate, (entry, end), identity.ravel(), method='DOP853',
                    atol=1e-19, rtol=3e-12, max_step=5e-4)
    assert sol.success
    U = sol.y[:, -1].reshape(2, 2)
    Lin = evaluate(entry, identity, True)
    Lout = evaluate(end, identity, True)
    if return_rows:
        assert abs(np.linalg.det(U)-1) < 1e-10
        return Lin, Lout@U
    M = np.linalg.solve(Lin.T, (Lout@U).T).T
    leakage = max(abs(M[0, 1]), abs(M[1, 0]))
    print('condition', np.linalg.cond(Lin), 'gains', M.diagonal(),
          'off diagonal max', leakage, flush=True)
    assert abs(np.linalg.det(U)-1) < 1e-10
    assert leakage < 1e-7
    assert abs(M[0, 0]*M[1, 1]-np.linalg.det(Lout)/np.linalg.det(Lin)) < 1e-8


if __name__ == '__main__':
    for model in ('mixed', 'x3'):
        def pair(offset):
            return [run(model, k, sample, seed, .01, 1, exit_field+offset)
                    for k in (False, True)]
        def gap(offset):
            a, b = pair(offset)
            return b-a
        offset = brentq(gap, -.001, -1.e-6, xtol=1.e-13)
        a, b = pair(offset)
        assert abs(a-b) < 1.e-9
        print(model, 'offset', offset, 'r_phi', a, 'r_X', b, flush=True)
        columns(model, exit_field+offset, a)
