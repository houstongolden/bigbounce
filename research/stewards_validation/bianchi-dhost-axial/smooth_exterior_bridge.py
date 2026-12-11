"""Reconstruct a smooth ADM bridge and screen its axial principal action."""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import expit

from axial_dhost import BETA, GAMMA, COEFFICIENTS, density, integrate, matter, rhs
from branch_extension import extended
from canonical_exterior_screen import RESCALED_CUT, canonical_data
from oblique_dhost import J6, frame, principal as case1_principal, quadratic_adm_matrix
from regular_axial import background as interior_background

ROOT = Path(__file__).resolve().parent


def switch(phi, left, right, *, steepness=1.):
    if phi <= left:
        return 0., 0.
    if phi >= right:
        return 1., 0.
    span = right - left
    z = (phi - left) / span
    value = expit(steepness * (1/(1-z) - 1/z))
    slope = steepness * (1/z**2 + 1/(1-z)**2)
    return float(value), value * (1-value) * slope/span


def legs(method, *, early=-8.):
    reference = brentq(lambda phi: matter(phi)[0] - 1, -.12, 0., xtol=5e-16)

    def fraction(seed):
        h, y, shear, *_ = integrate(seed, rtol=5e-13)(reference)
        return 3*shear**2 / density(reference, h, y)

    seed = brentq(lambda s: fraction(s) - .01, 0, 1e-5, xtol=5e-17)
    _, incoming, _ = extended(seed, method, 5e-13)
    outgoing, outgoing_axis = interior_background(seed, 5e-13)
    at_cut = canonical_data(RESCALED_CUT, incoming)
    h, y, s = (at_cut[key] for key in ("exterior_hubble", "exterior_scalar_velocity", "source_shear"))
    factor = at_cut["exterior_required_potential"] / at_cut["source_potential"]
    initial = (y/abs(h), s/abs(h), math.log(-h), incoming(RESCALED_CUT)[4])

    def exterior_rhs(phi, state):
        u, r, *_ = state
        eps = u*u/2 + 3*r*r
        _, _, potential, gradient = matter(phi)
        return ((3-eps)*(1-gradient/(potential*u)), (3-eps)*r/u, eps/u, -1/u)

    segments = [
        solve_ivp(exterior_rhs, (RESCALED_CUT, edge), initial, method=method,
                  rtol=5e-13, atol=2e-14, dense_output=True)
        for edge in (min(-8., early), -.019)
    ]
    assert all(segment.success for segment in segments)

    def exterior(phi):
        u, r, log_abs_h, alpha = segments[int(phi >= RESCALED_CUT)].sol(phi)
        h = -math.exp(log_abs_h)
        y, s = abs(h)*u, abs(h)*r
        return alpha, h, y, -y*y/2-3*s*s, -3*h*y-factor*matter(phi)[3]

    def interior(phi):
        h, y, s, _, alpha = outgoing(phi)
        dh, dy, _ = rhs(phi, h, y, s)
        return alpha, h, y, dh, dy

    return seed, exterior, interior, outgoing_axis


def make_bridge(seed, exterior, interior, left, right, method, *, switch_profile=switch):
    def rates(phi, shift):
        w, wp = switch_profile(phi, left, right)
        _, h0, y0, dh0, dy0 = exterior(min(phi, right))
        _, h1, y1, dh1, dy1 = interior(max(phi, left))
        h = (1-w)*h0 + w*h1
        h_prime = (1-w)*dh0/y0 + w*dh1/y1 + wp*(h1-h0)
        log0, log1 = math.log(y0), math.log(y1)
        y = math.exp((1-w)*log0 + w*log1 + shift*4*w*(1-w))
        log_prime = (1-w)*dy0/y0**2 + w*dy1/y1**2 + wp*(log1-log0+shift*4*(1-2*w))
        return h, y, h_prime*y, log_prime*y*y

    alpha_left, alpha_right = exterior(left)[0], interior(right)[0]

    def volume_gap(shift):
        def volume_slope(phi):
            h, y, *_ = rates(phi, shift)
            return h/y
        step = quad(volume_slope, left, right, epsabs=1e-13, epsrel=3e-11)[0]
        return step - (alpha_right-alpha_left)

    shift = brentq(volume_gap, -15., 15., xtol=1e-11)
    def alpha_rhs(phi, _state):
        h, y, *_ = rates(phi, shift)
        return (h/y,)
    alpha_bridge = solve_ivp(alpha_rhs, (left,right), (alpha_left,), method=method,
                             rtol=5e-13, atol=2e-15, dense_output=True)
    assert alpha_bridge.success and abs(alpha_bridge.y[0,-1]-alpha_right) < 2e-12

    def sample(phi):
        w, wp = switch_profile(phi, left, right)
        h, y, dh, dy = rates(phi, shift)
        if phi <= left:
            alpha = exterior(phi)[0]
        elif phi >= right:
            alpha = interior(phi)[0]
        else:
            alpha = alpha_bridge.sol(phi)[0]
        return reconstruct(y, h, dh, dy, alpha, seed, w, wp)

    return sample, shift


def reconstruct(y, h, dh, dy, alpha, seed, w, wp):
    shear = seed*math.exp(-3*alpha)
    ds = -3*h*shear
    x = y*y/2
    braid = GAMMA*w*y**3
    dbraid = GAMMA*(wp*y**4 + 3*w*y*y*dy)
    beta = BETA*w
    kinetic_coefficient = (-2*dh + dbraid/3 - beta*y**4 - 3*h*braid - 6*shear**2)/y**2
    potential = 3*(h*h-shear**2) - kinetic_coefficient*x - 3*beta*x*x - 3*h*braid
    f = COEFFICIENTS["x3"][1]*w*x**3
    df = COEFFICIENTS["x3"][1]*(wp*y*x**3 + 3*w*x*x*y*dy)
    ft, gt = 1+f, 1-5*f
    d = h-shear-braid/2
    dd = dh-ds-dbraid/2
    kinetic = x*(kinetic_coefficient+2*beta*x) + 4*beta*x*x + 3*h*braid + .75*braid*braid
    gradient = (h+2*shear)*gt*d - 5*df*d - gt*dd - ft*d*d
    return {
        "alpha": alpha, "H": h, "y": y, "shear": shear, "A": kinetic_coefficient,
        "U": potential, "B": beta, "b": braid, "F": ft, "D": d,
        "scalar_kinetic": kinetic, "scalar_gradient": gradient,
        "dH": dh, "ds": ds, "db": dbraid, "G": gt, "dG": -5*df,
    }


def principal(state, direction):
    h, shear, braid = (state[key] for key in ("H", "shear", "b"))
    dh, ds, db = (state[key] for key in ("dH", "ds", "db"))
    f, g, dg, kinetic = (state[key] for key in ("F", "G", "dG", "scalar_kinetic"))
    basis, hubble, longitudinal, off_diagonal = frame(h, shear, direction)
    rates = np.diag(basis @ hubble @ basis.T)
    d = (rates[1]+rates[2]-braid)/2
    delta = (rates[1]-rates[2])/2
    dlong = dh + (3*direction[2]**2-1)*ds - 2*off_diagonal**2
    dd = (3*dh-dlong-db)/2
    gradient = (longitudinal*g+dg)*d - g*dd - f*d*d
    transform = np.array([[1., 0.], [delta, 1.]]) @ np.diag([1/math.sqrt(kinetic), 1.])
    matrix = np.array([[gradient, -g*delta], [-g*delta, f]])
    even = np.linalg.eigvalsh(transform.T @ matrix @ transform)
    return d, np.r_[even, f]


def minimum_angular_gradient_product(state):
    """Minimize the normalized even gradient determinant over cos²(theta)."""
    h, shear, braid = (state[key] for key in ("H", "shear", "b"))
    dh, ds, db = (state[key] for key in ("dH", "ds", "db"))
    f, g, dg, kinetic = (state[key] for key in ("F", "G", "dG", "scalar_kinetic"))

    def product(u):
        longitudinal = h + (3*u-1)*shear
        dlong = dh + (3*u-1)*ds - 18*shear**2*u*(1-u)
        d = (3*h-longitudinal-braid)/2
        dd = (3*dh-dlong-db)/2
        delta = 1.5*shear*(1-u)
        gradient = (longitudinal*g+dg)*d - g*dd - f*d*d
        return (f*gradient-(g*delta)**2)/kinetic

    low, middle, high = (product(u) for u in (0., .5, 1.))
    quadratic = 2*(low+high-2*middle)
    linear = high-low-quadratic
    probe = .23
    assert math.isclose(low+linear*probe+quadratic*probe**2, product(probe), rel_tol=1e-10)
    if quadratic > 0:
        vertex = -linear/(2*quadratic)
        if 0 < vertex < 1:
            return min(low, high, product(vertex))
    return min(low, high)


def background_residuals(sample, left, right):
    def pressure(state):
        y = state["y"]
        return state["A"]*y*y/2 + state["B"]*y**4/4 - state["U"]

    def momentum(state):
        y = state["y"]
        return state["A"]*y + state["B"]*y**3 + 3*state["H"]*state["b"]/y

    def trace_momentum(state):
        return -6*state["H"] + state["b"]

    step = (right-left)*1.5e-6
    scalar_error, metric_error = 0., 0.
    for phi in np.linspace(left+4*step, right-4*step, 101):
        state = sample(phi)
        y, h, shear, braid = (state[k] for k in ("y", "H", "shear", "b"))
        neighbors = [sample(phi+offset*step) for offset in (-2, -1, 1, 2)]

        def derivative(fn):
            values = [fn(s) for s in neighbors]
            return (values[0]-8*values[1]+8*values[2]-values[3])/(12*step)

        def explicit_phi(neighbor):
            # Vary coefficients while holding H and y fixed.
            gamma = neighbor["b"]/neighbor["y"]**3
            return neighbor["A"]*y*y/2 + neighbor["B"]*y**4/4 - neighbor["U"] + h*gamma*y**3

        scalar_terms = (y*derivative(momentum), 3*h*momentum(state), -derivative(explicit_phi))
        lagrangian = -3*h*h+3*shear*shear + pressure(state) + h*braid
        metric_terms = (y*derivative(trace_momentum), 3*h*trace_momentum(state), -3*lagrangian)
        scalar_error = max(scalar_error, abs(sum(scalar_terms))/sum(map(abs,scalar_terms)))
        metric_error = max(metric_error, abs(sum(metric_terms))/sum(map(abs,metric_terms)))
    assert max(scalar_error, metric_error) < 5e-8
    return {"scalar_relative_residual": scalar_error, "metric_relative_residual": metric_error}


def axial_log_scale(sample, anchor_axis, right, early, end, method):
    def axis_rhs(phi, _state):
        state = sample(phi)
        return ((state["H"]+2*state["shear"])/state["y"],)

    axial = solve_ivp(axis_rhs, (right, early), (anchor_axis,), method=method,
                      rtol=5e-12, atol=2e-14, dense_output=True)
    forward = solve_ivp(axis_rhs, (right, end), (anchor_axis,), method=method,
                        rtol=5e-12, atol=2e-14, dense_output=True)
    assert axial.success and forward.success

    def log_axial(phi):
        return (axial if phi < right else forward).sol(phi)[0]

    return log_axial


def linear_transfer(sample, anchor_axis, right, early, end, wavenumber, unit, method, *, test_oblique):
    log_axial = axial_log_scale(sample, anchor_axis, right, early, end, method)

    def coefficients(phi):
        state = sample(phi)
        axis = log_axial(phi)
        volume = math.exp(3*state["alpha"])
        frequency = math.sqrt(state["F"])*wavenumber*math.exp(-axis)
        return volume, frequency, state["y"]

    def flow(phi, matrix):
        volume, frequency, velocity = coefficients(phi)
        generator = np.array([[0., unit/volume], [-volume*frequency**2/unit, 0.]])/velocity
        return (generator @ matrix.reshape(2, 2)).ravel()

    solution = solve_ivp(flow, (early, end), np.eye(2).ravel(), method=method,
                         rtol=4e-11, atol=2e-12, dense_output=True)
    assert solution.success
    matrix = solution.y[:, -1].reshape(2, 2)
    determinants = np.linalg.det(solution.sol(np.linspace(early, end, 301)).T.reshape(-1, 2, 2))
    determinant_error = float(max(abs(determinants-1)))
    volume, frequency, _ = coefficients(early)
    initial = np.array([1., -1j*volume*frequency/unit])
    propagated = matrix @ initial
    assert determinant_error < 5e-7
    result = {
        "transfer_matrix": matrix.tolist(),
        "maximum_determinant_error": determinant_error,
        "initial_axial_frequency": frequency,
        "instantaneous_input_amplitude_ratio": abs(propagated[0]),
    }
    if test_oblique:
        coupled = coupled_transfer(sample, log_axial, early, end, wavenumber, unit, method)
        result["coupled_angle_45"] = coupled
        if method == "DOP853":
            common_background = coupled_transfer(sample, log_axial, early, end, wavenumber, unit, "Radau")
            first = np.asarray(coupled["transfer_matrix"])
            second = np.asarray(common_background["transfer_matrix"])
            np.testing.assert_allclose(first, second, atol=5e-6, rtol=5e-6)
            coupled["relative_matrix_difference_on_common_background"] = np.linalg.norm(first-second)/np.linalg.norm(first)
    return result


def coupled_transfer(sample, log_axial, early, end, wavenumber, unit, method):
    def scales(phi, alpha):
        axial = log_axial(phi)
        return np.array([(3*alpha-axial)/2, axial])

    initial_scales = scales(early, sample(early)["alpha"])
    comoving = wavenumber * np.exp(initial_scales-initial_scales[1])/math.sqrt(2)
    phase_identity = np.eye(6)

    @lru_cache(maxsize=64)
    def local(phi):
        state = sample(phi)
        physical = comoving*np.exp(-scales(phi, state["alpha"]))
        k = np.linalg.norm(physical)
        direction = np.array([physical[0]/k, 0., physical[1]/k])
        x = state["y"]**2/2
        linear, quadratic = state["A"]*x, state["B"]*x*x
        terms = (linear+quadratic-state["U"], linear+2*quadratic, linear+6*quadratic, state["F"], state["G"])
        matrix = quadratic_adm_matrix(
            state["H"], state["shear"], direction, k*k, state["b"], terms,
            derivative_scale=max(k, abs(state["H"]), abs(state["shear"])),
        )
        volume = math.exp(3*state["alpha"])
        shifted = phase_identity.copy()
        shifted[3:, :3] = (matrix[3:6, :3]+matrix[3:6, :3].T)*(volume/(2*unit))
        source = np.concatenate((-matrix[3:, :3], np.eye(7, 3)*unit/volume), axis=1)
        auxiliary = np.linalg.solve(matrix[3:, 3:], source)
        full = np.vstack((np.eye(3, 6), auxiliary))
        generator = np.vstack((full[3:6], matrix[:3] @ full * volume/unit))/state["y"]
        return generator, shifted, direction

    def flow(phi, flat):
        generator, _, _ = local(phi)
        return (generator @ flat.reshape(6, 6)).ravel()

    def jacobian(phi, _flat):
        return np.kron(local(phi)[0], phase_identity)

    solver_options = {"jac": jacobian} if method == "Radau" else {}
    evolved = solve_ivp(flow, (early, end), phase_identity.ravel(), method=method,
                        rtol=3e-10, atol=1e-11, **solver_options)
    assert evolved.success
    _, initial_shift, _ = local(early)
    _, final_shift, _ = local(end)
    raw = evolved.y[:, -1].reshape(6, 6)
    transfer = np.linalg.solve(final_shift, raw @ initial_shift)
    defect = float(np.max(abs(transfer.T @ J6 @ transfer-J6)))
    parity_mixing = float(np.max(abs(transfer[np.ix_([0,1,3,4], [2,5])])))
    assert defect < 2e-6 and parity_mixing < 1e-9, (defect, parity_mixing)
    def direction_constraint(phi):
        _, _, direction = local(phi)
        return principal(sample(phi), direction)[0]
    pole = brentq(direction_constraint, -.01, .06)
    generator, _, _ = local(pole)
    assert np.isfinite(generator).all()
    return {
        "transfer_matrix": transfer.tolist(),
        "constraint_zero_phi": pole,
        "symplectic_defect": defect,
        "maximum_odd_to_even_mixing": parity_mixing,
    }


def scan():
    transport = json.loads((ROOT / "tensor-state-transport.json").read_text())
    early, end = -5.1, transport["exit_phi"]
    wavenumber, unit = transport["fixed_k"], transport["fixed_momentum_unit"]
    angles = np.linspace(0., math.pi/2, 19)
    directions = np.array([(math.sin(a), 0., math.cos(a)) for a in angles])
    results = {}
    for method in ("DOP853", "Radau"):
        seed, exterior, interior, axis = legs(method)
        rows = []
        for width in (.005, .01, .015, .02):
            left, right = RESCALED_CUT-width, RESCALED_CUT+width
            sample, shift = make_bridge(seed, exterior, interior, left, right, method)
            grid = np.linspace(left, right, 401)
            states = [sample(phi) for phi in grid]
            assert all(state["H"] < 0 < state["y"] for state in states)
            lo, hi = math.inf, -math.inf
            speeds_min = []
            for state in states:
                projected = [principal(state, direction) for direction in directions]
                lo = min(lo, *(item[0] for item in projected))
                hi = max(hi, *(item[0] for item in projected))
                speeds_min.append(min(min(item[1]) for item in projected))
            minimum_product = min(minimum_angular_gradient_product(state) for state in states)
            assert minimum_product > 0
            assert hi < 0 and min(speeds_min) > 0
            for field, expected in (("A", 1-matter(right)[0]), ("U", matter(right)[2])):
                assert math.isclose(states[-1][field], expected, rel_tol=5e-9, abs_tol=2e-12)
            for direction in directions:
                _, exterior_speeds = principal(states[0], direction)
                np.testing.assert_allclose(exterior_speeds, 1, atol=1e-9)
                _, h, y, _, _ = interior(right)
                _, c, even, odd = case1_principal(right, (h,y,states[-1]["shear"]), direction, COEFFICIENTS["x3"])
                _, actual = principal(states[-1], direction)
                np.testing.assert_allclose(actual, np.r_[even, odd], atol=2e-9)
                assert math.isclose(states[-1]["scalar_kinetic"], c, rel_tol=5e-9)
            rows.append({
                "half_width": width,
                "cut_interval": [left, right],
                "clock_shape_fit": shift,
                "background_checks": background_residuals(sample, left, right),
                "min_kinetic_numerator": min(state["scalar_kinetic"] for state in states),
                "min_directional_speed_squared": min(speeds_min),
                "min_even_speed_product_over_all_angles": minimum_product,
                "constraint_D_range": [lo, hi],
                "phi": grid[::20].tolist(),
                "min_speed_squared_by_phi": speeds_min[::20],
                "tensor": linear_transfer(sample, axis(right), right, early, end, wavenumber, unit, method,
                                          test_oblique=(width == .01)),
            })
        results[method] = rows
    for left, right in zip(*results.values(), strict=True):
        np.testing.assert_allclose(left["tensor"]["transfer_matrix"], right["tensor"]["transfer_matrix"],
                                   rtol=4e-6, atol=3e-6)
        assert abs(left["min_directional_speed_squared"]-right["min_directional_speed_squared"]) < 1e-5
        if "coupled_angle_45" in left["tensor"]:
            left_coupled = left["tensor"]["coupled_angle_45"]
            first = np.asarray(left_coupled["transfer_matrix"])
            second = np.asarray(right["tensor"]["coupled_angle_45"]["transfer_matrix"])
            np.testing.assert_allclose(first, second, atol=5e-6, rtol=2e-5)
            left_coupled["relative_matrix_difference_on_independent_backgrounds"] = np.linalg.norm(first-second)/np.linalg.norm(first)
    return {
        "clock_grid_per_width": 401, "physical_angle_count": len(angles),
        "tensor_input_phi": early, "tensor_output_phi": end, "fixed_comoving_k": wavenumber,
        "canonical_momentum_unit": unit, "results": results,
    }


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
