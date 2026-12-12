"""Floating point check from entry using the observer's spatial momentum."""
from math import exp
import numpy as np
from scipy.integrate import solve_ivp
from signed_background import entry, exit_field, flow
from orientation import trajectory

if not __debug__:
    raise RuntimeError('Run with assertions')
seed = 1.7725099365127051e-6
sample = trajectory(seed)


def run(a, c, r, offset):
    end = exit_field+offset

    def evaluate(t, z, observe=False):
        state, y, _, D, d, C, Q = sample(t)
        H, _, volume, _ = state
        w = 2e-5*exp(-volume)
        X, q = y*y/2, Q*r*r
        F = 1+a*X**2+c*X**3
        G = 1-3*a*X**2-5*c*X**3
        u, m, vel = z.reshape(3, 2)
        alpha = (D*w*m-((D+d)*d+G*q)*u)/C
        ud = d*u+D*alpha
        shift = w*m+ud-(2*D+d)*alpha
        md = (F*q*u+G*q*alpha-d*shift)/w
        # vel is the divergence of contravariant peculiar velocity.
        vd = -2*(H+2*d/3)*vel+q*alpha
        if observe:
            Hd = y*flow(t, state, seed)[0]
            bare = 2*ud-3*H*alpha-shift
            return bare, bare+vel-3*Hd*vel/q
        return np.concatenate([ud, md, vd])/y

    initial = np.array([1., 0., 0., 1., 0., 0.])
    solution = solve_ivp(evaluate, (entry, end), initial, method='DOP853',
                         atol=1e-25, rtol=1e-13, max_step=2e-4)
    assert solution.success
    final = solution.y[:, -1]
    assert abs(np.linalg.det(final[:4].reshape(2, 2))-1) < 1e-10
    incoming, initial_observer = evaluate(entry, initial, True)
    assert np.array_equal(incoming, initial_observer)
    bare, proper = evaluate(end, final, True)
    values = [np.linalg.det([incoming, row]) for row in (bare, proper)]
    print(a, c, 'field', values[0], 'proper', values[1])
    return values


if __name__ == '__main__':
    mixed = run(300, 600000, .455771615, -.0005582964)
    cubic = run(0, 2000000, .380749060, -.0005580917)
    # Compare to the outward-rounded interval results in PROPER.md.
    assert -2.17885e-16 < mixed[1] < -2.17847e-16
    assert -1.71207e-16 < cubic[1] < -1.71170e-16
