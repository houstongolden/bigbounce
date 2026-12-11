"""Reconstruct the cubic paper's Bianchi I background in proper time."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sympy as sp


def derive_background():
    hubble, shear, velocity, lapse, field = sp.symbols("H s y N phi")
    g, potential = sp.Function("g")(field), sp.Function("V")(field)
    beta, gamma = sp.Rational(5), sp.Rational(3, 1000)
    transverse, axial = hubble - shear, hubble + 2 * shear
    kinetic = velocity**2 / (2 * lapse**2)
    reduced = (
        -(transverse**2 + 2 * transverse * axial) / lapse
        + gamma * velocity**3 * (2 * transverse + axial) / (3 * lapse**3)
        + lapse * ((1 - g) * kinetic + beta * kinetic**2 - potential)
    )
    constraint = sp.diff(reduced, lapse).subs(lapse, 1).expand()
    proper = reduced.subs(lapse, 1)
    rates = (hubble, shear, velocity)
    momenta = sp.Matrix([sp.diff(proper, rate) for rate in rates])
    forces = sp.Matrix([3 * proper, 0, sp.diff(proper, field)])
    mass = momenta.jacobian(rates)
    assert mass[1, 1] == 6 and mass[1, 0] == mass[1, 2] == 0
    source = forces - 3 * hubble * momenta - velocity * momenta.diff(field)
    assert sp.simplify(source[1] / mass[1, 1] + 3 * hubble * shear) == 0
    assert sp.simplify(sp.diff(constraint, field) * velocity
                       + sp.Matrix([constraint]).jacobian(rates).dot(mass.inv() * source)
                       + 3 * hubble * constraint) == 0
    replacement = dict(zip(
        (g, potential, g.diff(field), potential.diff(field)),
        sp.symbols("g V gp Vp"),
        strict=True,
    ))
    arguments = (*rates, *replacement.values())
    return tuple(sp.lambdify(arguments, term.xreplace(replacement), "numpy")
                 for term in (mass, source, constraint))


def profile(field, numerator, left, right):
    terms = np.exp(np.array([left, right]) * field)
    value = numerator / sum(terms)
    slope = -value * np.dot(terms, [left, right]) / sum(terms)
    return value, slope


def matter(field):
    g, gp = profile(field, 2.2, -np.sqrt(200), np.sqrt(200) / 2)
    potential, vp = profile(field, -2e-8, -np.sqrt(20), 100 * np.sqrt(20))
    return g, potential, gp, vp


def replay(paper, background_method):
    sys.path.insert(0, str(paper.resolve() / "code"))
    import tensor_state_transport as transport

    mass, force, constraint = derive_background()

    def prepare(shear_at_bounce):
        velocity = brentq(
            lambda y: constraint(0, shear_at_bounce, y, *matter(0)),
            .10, .20, xtol=1e-16,
        )
        initial = [0., 0., 0., 0., shear_at_bounce, velocity]

        def evolution(_time, state):
            field, _, _, hubble, shear, speed = state
            arguments = (hubble, shear, speed, *matter(field))
            return [speed, hubble, shear, *np.linalg.solve(mass(*arguments), force(*arguments).ravel())]

        def leg(field_limit):
            def reached(_time, state):
                return state[0] - field_limit

            reached.terminal = True
            trace = solve_ivp(
                evolution, (0., np.copysign(10000., field_limit)), initial,
                method=background_method, rtol=2.3e-14, atol=2e-16,
                dense_output=True, events=reached,
            )
            assert trace.status == 1, trace.message
            return trace

        negative, positive = leg(-.16), leg(.16)

        @lru_cache(maxsize=64)
        def at(field):
            trace = positive if field >= 0 else negative
            limits = sorted((0., trace.t[-1]))
            left, right = limits
            if abs(trace.sol(trace.t[-1])[0] - field) < 5e-16:
                time = trace.t[-1]
            else:
                time = brentq(lambda t: trace.sol(t)[0] - field, left, right, xtol=1e-14)
            _, scale, anisotropy, hubble, shear, speed = trace.sol(time)
            return np.array([hubble, speed, shear, time, scale]), scale + 2 * anisotropy

        return at

    def independent_density(field, hubble, speed):
        return 3 * hubble**2 - constraint(hubble, 0., speed, *matter(field))

    scan = json.loads((paper / "data" / "tensor-entry-slice-scan.json").read_text())
    early, anchor, exit_field = -.16, scan["reference_clock"], scan["exit_clock"]
    initial_pair = next(row["initial_linear_pair"] for row in scan["cases"]
                        if row["cut_phi"] == early and row["reference_phase_over_pi"] < 0)

    def shear_fraction_error(seed):
        hubble, speed, shear, *_ = prepare(seed)(anchor)[0]
        return 3 * shear**2 / independent_density(anchor, hubble, speed) - .01

    seed = brentq(shear_fraction_error, 0, 1e-5, xtol=5e-17)
    at = prepare(seed)
    reference, reference_axis = transport.background(seed, 5e-13)
    samples = np.linspace(-.16, .16, 513)
    residuals, differences, axis_differences, shear_drift, speeds, determinants = [], [], [], [], [], []
    for field in samples:
        state, axis = at(field)
        hubble, speed, shear, _, scale = state
        arguments = (hubble, shear, speed, *matter(field))
        residuals.append(abs(constraint(*arguments)))
        differences.append(abs(state - reference(field)))
        axis_differences.append(abs(axis - reference_axis(field)))
        shear_drift.append(abs(shear * np.exp(3 * scale) / seed - 1))
        speeds.append(speed)
        determinants.append(abs(np.linalg.det(mass(*arguments))))
    recorded = dict(
        proper_time_integrator=background_method,
        area_of_comparison=[early, exit_field],
        bounce_shear=seed,
        max_abs_constraint=float(max(residuals)),
        max_abs_archived_state_delta=dict(zip(
            ("H", "field_velocity", "shear", "proper_time", "log_mean_scale"),
            np.max(differences, axis=0).tolist(), strict=True,
        )),
        max_abs_archived_axis_log_delta=float(max(axis_differences)),
        max_relative_shear_charge_drift=float(max(shear_drift)),
        sampled_field_positions=len(samples),
        min_field_velocity=float(min(speeds)),
        min_abs_velocity_hessian_determinant=float(min(determinants)),
    )
    assert max(residuals) < 1e-14
    assert max(shear_drift) < 1e-10
    assert min(speeds) > 0 and min(determinants) > 0

    # Use archived perturbation vertices and readout with the independent background.
    from tensor_feedback import feedback_equations

    def state(field):
        return at(field)[0]

    def axis(field):
        return at(field)[1]

    early_state = state(early)
    hubble_unit = abs(early_state[0])
    momentum_unit = hubble_unit * np.exp(3 * early_state[4])
    rhs, _ = feedback_equations(state, axis, hubble_unit, momentum_unit, scan["fixed_comoving_k"])
    initial = np.zeros(14)
    initial[:2] = initial_pair
    methods = {}
    for method in ("DOP853", "Radau"):
        def evolve(left, right, incoming):
            trace = solve_ivp(rhs, (left, right), incoming, method=method,
                              rtol=7e-13, atol=transport.ATOL)
            assert trace.success, trace.message
            return trace.y[:, -1]

        direct = evolve(early, exit_field, initial)
        carried = initial
        restart_errors = []
        left = early
        for cut in (-.08, anchor):
            carried = evolve(left, cut, carried)
            resumed = evolve(cut, exit_field, carried)
            assert np.allclose(resumed, direct, atol=1000 * transport.ATOL, rtol=1e-8), resumed - direct
            restart_errors.append(abs(transport.ricci(resumed) - transport.ricci(direct)))
            left = cut
        reset = np.zeros(14)
        reset[:2] = carried[:2]
        probe = initial.copy()
        probe[12] = 1e-4
        outgoing = transport.ricci(direct)
        gain = (transport.ricci(evolve(early, exit_field, probe)) - outgoing) / probe[12]
        null = initial.copy()
        null[12] = -outgoing / gain
        methods[method] = dict(
            direct_exit_state=direct,
            curvature=outgoing,
            reset_curvature=transport.ricci(evolve(anchor, exit_field, reset)),
            gain_per_initial_a3=gain,
            cancelling_initial_a3=null[12],
            cancelled_curvature=transport.ricci(evolve(early, exit_field, null)),
            max_restart_curvature_delta=max(restart_errors),
        )

    archived = json.loads((paper / "data" / "transport-replay.json").read_text())
    results = {}
    for method, values in methods.items():
        baseline = archived["methods"][method]
        state = np.asarray(baseline["direct_exit_state"])
        delta = np.abs(state - np.asarray(values["direct_exit_state"]))
        scaled_error = delta / (1000 * transport.ATOL + 1e-8 * np.abs(state))
        scalar_keys = ("curvature", "reset_curvature", "gain_per_initial_a3",
                       "cancelling_initial_a3", "cancelled_curvature")
        for key in scalar_keys:
            np.testing.assert_allclose(values[key], baseline[key], atol=1e-13, rtol=1e-7)
        results[method] = {
            "max_exit_state_scaled_delta": float(max(scaled_error)),
            "max_exit_state_scaled_delta_index": int(np.argmax(scaled_error)),
            "exit_state_absolute_delta": delta.tolist(),
            "max_restart_curvature_delta": values["max_restart_curvature_delta"],
            "passes_archive_direct_absolute_gate": bool(abs(values["curvature"]-baseline["curvature"]) < 1e-11),
            "absolute_delta": {key: abs(values[key] - baseline[key]) for key in scalar_keys},
            "outgoing": values["curvature"],
            "reset": values["reset_curvature"],
        }

    return {
        "scope": "proper-time Bianchi I background from the homogeneous ADM action",
        "symbolic_identities": {"constraint_propagation": True, "shear_equation": True},
        "background": recorded,
        "transport": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--background-method", choices=("DOP853", "Radau", "RK45"), default="DOP853")
    arguments = parser.parse_args()
    arguments.output.write_text(json.dumps(replay(arguments.paper, arguments.background_method), indent=2, allow_nan=False) + "\n")
