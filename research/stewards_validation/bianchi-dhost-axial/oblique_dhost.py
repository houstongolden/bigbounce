"""Exact quadratic ADM and first-order oblique modes of the positive-g DHOST branch."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, COEFFICIENTS, GAMMA, PHI_RANGE, coefficients, density, integrate, matter, rhs
from regular_axial import background, transfer

SIZE = 10
DIAGONAL = np.eye(SIZE)
PAIRS = np.triu_indices(SIZE, 1)
PROBES = np.concatenate((DIAGONAL, DIAGONAL[PAIRS[0]] + DIAGONAL[PAIRS[1]]))
J6 = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])


def comm(a, b):
    return a @ b - b @ a


def trace(a):
    return np.trace(a, axis1=-2, axis2=-1)


def outer(a, b):
    return np.outer(a, b)


def material(phi, y, polynomial):
    g, _, potential, _ = matter(phi)
    x = y*y/2
    a2, a3 = polynomial
    f = 1 + a2*x*x + a3*x**3
    fx = 2*a2*x + 3*a3*x*x
    fxx = 2*a2 + 6*a3*x
    pressure = (1-g)*x + BETA*x*x - potential
    px = 1-g + 2*BETA*x
    return pressure, x*px, x*px + 4*BETA*x*x, f, f-2*x*fx, fx, fxx


def frame(h, shear, n):
    basis = np.array([n, [n[2], 0., -n[0]], [0., 1., 0.]])
    hubble = np.diag([h-shear, h-shear, h+2*shear])
    l, v, _ = basis @ hubble @ n
    return basis, hubble, l, v


def lagrangian_matrix(phi, state, n, wave_squared, polynomial):
    """L^(2)/V = z^T M z, with z=(q, qdot, lapse, three shift amplitudes)."""
    h, y, shear, *_ = state
    return quadratic_adm_matrix(h, shear, n, wave_squared, GAMMA*y**3, material(phi, y, polynomial)[:5])


def quadratic_adm_matrix(h, shear, n, wave_squared, b, material_coefficients, *, derivative_scale=1.):
    """Use the local ADM coefficients of a supplied background."""
    # Probe rates in units comparable to the background and mode frequencies.
    scale = np.asarray([1., 1., 1., derivative_scale, derivative_scale, derivative_scale,
                        1., derivative_scale, derivative_scale, derivative_scale])
    probes = PROBES * scale
    basis, hubble, _, v = frame(h, shear, n)
    _, e, f = basis
    edot = v*n
    ee, ff = outer(e, e), outer(f, f)
    eedot = outer(edot, e) + outer(e, edot)
    ef_dot = outer(edot, f) + outer(f, edot)
    polarization = np.array([ee+ff, ee-ff, outer(e, f)+outer(f, e)])
    derivative = np.array([eedot, eedot, ef_dot])
    perturbation = np.einsum("bi,ijk->bjk", probes[:, :3], polarization)
    velocity = (np.einsum("bi,ijk->bjk", probes[:, 3:6], polarization)
                + np.einsum("bi,ijk->bjk", probes[:, :3], derivative))
    alpha = probes[:, 6]
    shift = np.einsum("bi,j->bij", probes[:, 7:] @ basis, n)
    shift_transpose = shift.swapaxes(-1, -2)
    shift_longitudinal = probes[:, 7]

    # E = h^{-1}(hdot - Lie_N h)/2 before division by the lapse.
    # E = H + E1 cos(kx) + E2 cos²(kx) + s_n Q sin²(kx) at quadratic order.
    hq = comm(hubble, perturbation)
    e1 = hq + velocity - (shift + shift_transpose)/2
    e2 = comm(hq, perturbation) + comm(velocity, perturbation) - comm(shift_transpose, perturbation)
    theta = 3*h
    tq = trace(perturbation)
    te = trace(e1)
    j0 = (trace(hubble @ hubble) - theta*theta)/2
    j1 = trace(hubble @ e1) - theta*te
    j2 = (trace(e1 @ e1) - te*te)/2 + trace(hubble @ e2)
    j2 += shift_longitudinal*(trace(hubble @ perturbation) - theta*tq)
    gravity = j2 + (tq-alpha)*j1 + (tq*tq/2-tq*alpha+alpha*alpha)*j0

    braiding = (b/3)*(shift_longitudinal*tq + (tq-3*alpha)*te
                     + (tq*tq/2-3*tq*alpha+6*alpha*alpha)*theta)
    pressure, xpx, matter_lapse, Ft, Gt = material_coefficients
    scalar = pressure*tq*tq/2 + (pressure-2*xpx)*alpha*tq + matter_lapse*alpha*alpha
    curvature = wave_squared*(Ft*(tq*tq-trace(perturbation @ perturbation))/2 + Gt*alpha*tq)
    action = gravity + braiding + scalar + curvature
    diagonal = action[:SIZE]
    matrix = np.diag(diagonal.copy())
    matrix[PAIRS] = (action[SIZE:] - diagonal[PAIRS[0]] - diagonal[PAIRS[1]])/2
    matrix[(PAIRS[1], PAIRS[0])] = matrix[PAIRS]
    return matrix / np.outer(scale, scale)


def directions(sol, axis_log, left, ratio, angle):
    def scale(phi):
        mean = sol(phi)[4]
        axial = axis_log(phi)
        return np.array([(3*mean-axial)/2, axial])

    h = sol(left)[0]
    comoving = ratio*abs(h)*np.exp(scale(left))*np.array([math.sin(angle), math.cos(angle)])

    def wave(phi):
        physical = comoving*np.exp(-scale(phi))
        k = np.linalg.norm(physical)
        return np.array([physical[0]/k, 0., physical[1]/k]), k*k

    return wave


def principal(phi, state, n, polynomial):
    h, y, shear, *_ = state
    dh, dy, ds = rhs(phi, h, y, shear)
    basis, H, l, v = frame(h, shear, n)
    projections = np.diag(basis @ H @ basis.T)
    transverse = (projections[1]+projections[2])/2
    delta = (projections[1]-projections[2])/2
    ldot = dh + (3*n[2]**2-1)*ds - 2*v*v
    b = GAMMA*y**3
    D = transverse-b/2
    Ddot = (3*dh-ldot-3*GAMMA*y*y*dy)/2
    _, _, scalar, F, G, fx, fxx = material(phi, y, polynomial)
    C = scalar + 3*h*b + .75*b*b
    Gdot = -(fx+y*y*fxx)*y*dy
    L = (l*G+Gdot)*D-G*Ddot-F*D*D
    kinetic = np.array([[C+delta*delta, -delta], [-delta, 1.]])
    gradient = np.array([[L, -G*delta], [-G*delta, F]])
    # Congruence triangularizes the kinetic matrix exactly, including at D=0.
    transform = np.array([[1., 0.], [delta, 1.]]) @ np.diag([1/math.sqrt(C), 1.])
    speeds = np.linalg.eigvalsh(transform.T @ gradient @ transform)
    return D, C, speeds, F


def system(phi, sol, wave, polynomial, momentum_unit):
    state = sol(phi)
    n, wave_squared = wave(phi)
    matrix = lagrangian_matrix(phi, state, n, wave_squared, polynomial)
    volume = math.exp(3*state[4])
    # The first three rows set momenta; the last four impose lapse and shift.
    source = np.concatenate((-matrix[3:, :3], np.eye(7, 3)*momentum_unit/volume), axis=1)
    auxiliary = np.linalg.solve(matrix[3:, 3:], source)
    full_state = np.vstack((np.eye(3, 6), auxiliary))
    field_rates = full_state[3:6]
    momentum_rates = (matrix[:3] @ full_state)*volume/momentum_unit
    return np.vstack((field_rates, momentum_rates))/state[1], full_state[6:]


def evolve(sol, axis_log, left, right, ratio, angle, polynomial, rtol):
    wave = directions(sol, axis_log, left, ratio, angle)
    entry = sol(left)
    unit = math.exp(3*entry[4])*abs(entry[0])
    pole = brentq(lambda phi:principal(phi, sol(phi), wave(phi)[0], polynomial)[0], left, right)

    def flow(phi, flat):
        generator, _ = system(phi, sol, wave, polynomial, unit)
        return (generator @ flat.reshape(6, 6)).ravel()

    solved = solve_ivp(flow, (left, right), np.eye(6).ravel(), rtol=rtol, atol=2e-16,
                       method="DOP853", dense_output=True)
    assert solved.success
    def momentum_shift(phi):
        state = sol(phi)
        n, wave_squared = wave(phi)
        quadratic = lagrangian_matrix(phi, state, n, wave_squared, polynomial)
        velocity_position = quadratic[3:6, :3]
        symmetric = (velocity_position+velocity_position.T)/2
        basis = np.eye(6)
        basis[3:, :3] = symmetric*math.exp(3*state[4])/unit
        return basis

    # Removing d(V q^T sym(M_vq) q)/dt changes the momentum by a shear
    # in phase space. Map the integrated raw momenta at both endpoints.
    start_basis = momentum_shift(left)
    end_basis = momentum_shift(right)
    matrix = np.linalg.solve(end_basis, solved.y[:, -1].reshape(6, 6) @ start_basis)
    generator, constraints = system(pole, sol, wave, polynomial, unit)
    omega = matrix.T @ J6 @ matrix - J6
    assert np.max(abs(omega)) < 5e-9
    assert np.max(abs(generator.T @ J6 + J6 @ generator)) < 5e-10
    assert np.max(abs(matrix[np.ix_([0, 1, 3, 4], [2, 5])])) < 5e-10
    return {
        "matrix": matrix.tolist(),
        "phi_constraint_zero": pole,
        "lapse_at_zero": (constraints[0] @ solved.sol(pole).reshape(6, 6) @ start_basis).tolist(),
        "max_symplectic_defect": float(np.max(abs(omega))),
    }


def main():
    entry = brentq(lambda phi: matter(phi)[0]-1, -.12, 0.)
    exit_ = brentq(lambda phi: matter(phi)[0]-1, 0., .16)
    def fraction(s):
        h,y,shear,*_ = integrate(s)(entry)
        return 3*shear*shear/density(entry,h,y)

    sb = brentq(lambda s: fraction(s)-.01, 0., 1e-5, xtol=5e-17)
    results, principal_rows = {}, {}
    maximum_axial_difference = 0.
    maximum_iso_angle_difference = 0.

    for background_name, initial_shear in (("isotropic", 0.), ("one_percent_shear", sb)):
        sol, logaxis = background(initial_shear, 2e-11)
        fine_sol, fine_logaxis = background(initial_shear, 5e-13)
        for case in ("mixed", "x3"):
            pol = COEFFICIENTS[case]
            key = background_name + "_" + case
            rows = []
            for ratio in (.05, .1, .25, .5):
                isotropic_ref = None
                for angle in (0., 30., 45., 60., 90.):
                    radians = math.radians(angle)
                    row = evolve(sol, logaxis, entry, exit_, ratio, radians, pol, 2e-10)
                    fine = evolve(fine_sol, fine_logaxis, entry, exit_, ratio, radians, pol, 5e-13)
                    matrix = np.array(row["matrix"])
                    error = float(np.max(abs(matrix-np.array(fine["matrix"]))))
                    assert error < 2e-8
                    if angle == 0:
                        axial = transfer(sol, logaxis, entry, exit_, ratio, pol, 2e-10)
                        discrepancy = float(np.max(abs(matrix[np.ix_([0, 3], [0, 3])] -
                                                       axial["regular_transfer_matrix"])))
                        assert discrepancy < 2e-9, (background_name, case, ratio, angle, discrepancy)
                        maximum_axial_difference = max(maximum_axial_difference, discrepancy)
                        isotropic_ref = matrix
                    if initial_shear == 0.:
                        discrepancy = float(np.max(abs(matrix-isotropic_ref)))
                        assert discrepancy < 2e-9, (background_name, case, ratio, angle, discrepancy)
                        maximum_iso_angle_difference = max(maximum_iso_angle_difference, discrepancy)
                    rows.append({"entry_K_over_abs_H":ratio, "entry_angle_deg":angle,
                                 "tolerance_change_max":error, **row})
            results[key] = rows

            angular = []
            for angle in np.linspace(0., 90., 91):
                wave = directions(fine_sol, fine_logaxis, entry, .5, math.radians(angle))
                smallest = math.inf
                minimum_at = None
                min_C = math.inf
                for phi in np.linspace(*PHI_RANGE, 1201):
                    n, _ = wave(phi)
                    _, C, speed, F = principal(phi, fine_sol(phi), n, pol)
                    local = min(speed[0], F)
                    if local < smallest:
                        smallest, minimum_at = local, phi
                    min_C = min(min_C, C)
                    if angle == 0:
                        d, numerator, gradient, t_speed = coefficients(phi, fine_sol(phi), pol)
                        np.testing.assert_allclose(speed, sorted([gradient/numerator, t_speed]), atol=3e-13)
                        np.testing.assert_allclose(4*C, numerator, atol=3e-15)
                angular.append({"entry_angle_deg":float(angle), "sampled_min_speed_squared":float(smallest),
                                "phi_at_sampled_minimum":float(minimum_at), "sampled_min_C":float(min_C)})
            principal_rows[key] = angular
    print(json.dumps({"entry_phi":entry,"exit_phi":exit_,"incoming_shear_fraction":fraction(sb),
                      "largest_axial_replay_difference":maximum_axial_difference,
                      "largest_isotropic_angular_difference":maximum_iso_angle_difference,
                      "transfers":results,"principal_screen":principal_rows},indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
