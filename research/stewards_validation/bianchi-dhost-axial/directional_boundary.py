"""Refine the unstable angular band and cross-check the analytic principal symbol."""
import json
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

from axial_dhost import COEFFICIENTS, density, integrate, matter
from oblique_dhost import directions, frame, lagrangian_matrix, material, principal
from regular_axial import background


def reduced(matrix):
    return matrix[:6, :6] - matrix[:6, 6:] @ np.linalg.solve(matrix[6:, 6:], matrix[6:, :6])


def check_symbol(sol, axis, entry, poly):
    maximum = 0.
    for angle in (0., 25., 48., 68., 90.):
        wave = directions(sol, axis, entry, .5, math.radians(angle))
        for phi in (-.12, -.07, -.03, -.015, -.005, .009, .025, .07, .13):
            state = sol(phi)
            n, _ = wave(phi)
            D, C, _, F = principal(phi, state, n, poly)
            basis, H, l, _ = frame(state[0], state[2], n)
            _, he, hf = np.diag(basis @ H @ basis.T)
            delta, transverse = (he-hf)/2, (he+hf)/2
            G = material(phi, state[1], poly)[4]
            at_zero = reduced(lagrangian_matrix(phi, state, n, 0., poly))
            at_unit = reduced(lagrangian_matrix(phi, state, n, 1., poly))
            wave_block = at_unit-at_zero
            rescale = np.diag([D, 1., 1.])
            scaled_velocity = rescale @ at_zero[3:, 3:] @ rescale
            expected_kinetic = np.array([[C+delta*delta, -delta, 0.],
                                         [-delta, 1., 0.], [0., 0., 1.]])
            expected_potential = np.diag([F*D*D-2*G*(l-transverse)*D, -F, -F])
            expected_potential[0, 1] = expected_potential[1, 0] = G*delta
            expected_cross = np.zeros((3, 3))
            expected_cross[0, 0] = G*D
            for actual, expected in (
                (scaled_velocity, expected_kinetic),
                (rescale @ wave_block[:3, :3] @ rescale, expected_potential),
                (rescale @ wave_block[:3, 3:] @ rescale, expected_cross),
                (rescale @ wave_block[3:, 3:] @ rescale, np.zeros((3, 3))),
            ):
                maximum = max(maximum, float(np.max(abs(actual-expected))))
    assert maximum < 2e-11
    return maximum


def main():
    entry = brentq(lambda phi: matter(phi)[0]-1, -.12, 0.)
    exit_ = brentq(lambda phi: matter(phi)[0]-1, 0., .16)
    def incoming(s):
        h,y,shear,*_ = integrate(s, rtol=5e-13)(entry)
        return 3*shear*shear/density(entry,h,y)

    sb = brentq(lambda s: incoming(s)-.01, 0., 1e-5, xtol=5e-17)
    sol, axis = background(sb, 5e-13)
    grid = np.linspace(-.16, .16, 641)

    def minimum(angle, poly):
        wave = directions(sol, axis, entry, .5, math.radians(angle))
        def point(phi):
            n,_ = wave(phi)
            D,C,speeds,F = principal(phi, sol(phi), n, poly)
            return float(min(speeds[0], F))
        sampled = np.array([point(p) for p in grid])
        indices = np.flatnonzero((sampled[1:-1] <= sampled[:-2]) & (sampled[1:-1] <= sampled[2:]))+1
        candidates = [(point(grid[0]),grid[0]), (point(grid[-1]),grid[-1])]
        for idx in indices:
            fit = minimize_scalar(point, bounds=(grid[idx-1],grid[idx+1]), method="bounded",
                                  options={"xatol":1e-13})
            candidates.append((fit.fun,fit.x))
        return min(candidates)

    poly = COEFFICIENTS["mixed"]
    edge = brentq(lambda angle: minimum(angle,poly)[0], 0., 90., xtol=2e-9)
    perp = directions(sol, axis, entry, .5, math.pi/2)
    speed, phi_min = minimum(90., poly)
    def perpendicular_speed(phi):
        return principal(phi, sol(phi), perp(phi)[0], poly)[2][0]
    negative_start = brentq(perpendicular_speed, entry, phi_min)
    negative_end = brentq(perpendicular_speed, phi_min, exit_)
    impulse = quad(lambda phi: math.sqrt(max(0.,-perpendicular_speed(phi))*perp(phi)[1])/sol(phi)[1],
                   negative_start, negative_end, epsabs=1e-15)[0]
    D, C, _, _ = principal(phi_min, sol(phi_min), perp(phi_min)[0], poly)
    result = {
        "perpendicular_mixed_minimum": {
            "phi":float(phi_min), "speed_squared":float(speed), "D":float(D), "C":float(C),
            "negative_phi_range":[negative_start, negative_end],
            "negative_band_wkb_integral_at_entry_ratio_half":impulse,
        },
        "entry_angle_deg_at_first_resolved_zero":edge,
        "samples": {name:[{"entry_angle_deg":a,"min_speed_squared":float(minimum(a,COEFFICIENTS[name])[0])}
                          for a in (0.,30.,45.,60.,70.,75.,80.,85.,90.)]
                    for name in ("mixed","x3")},
        "reduced_action_symbol_check_max_absolute_errors": {
            name:check_symbol(sol, axis, entry, COEFFICIENTS[name]) for name in ("bare","mixed","x3")
        },
    }
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
