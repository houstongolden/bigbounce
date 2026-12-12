"""Scan classical incoming slices and the preceding turnaround on the pinned branch."""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def study(paper):
    sys.path.insert(0, str(paper.resolve() / "code"))
    from axial_cubic import local_terms
    from axial_dhost import COEFFICIENTS, density, integrate, matter, rhs as background_rates
    from tensor_feedback import feedback_equations
    from tensor_state_transport import ATOL, ricci

    scan = json.loads((paper / "data" / "tensor-entry-slice-scan.json").read_text())
    archived = json.loads((paper / "data" / "transport-replay.json").read_text())
    entry, anchor, exit_field = (archived[key] for key in ("early_phi", "reference_phi", "exit_phi"))
    k, hubble_unit, momentum_unit = (
        archived[key] for key in ("fixed_k", "fixed_hubble_unit", "fixed_momentum_unit")
    )
    initial_pair = next(row["initial_linear_pair"] for row in scan["cases"]
                        if row["cut_phi"] == entry and row["reference_phase_over_pi"] < 0)

    def mismatch(seed):
        h, y, s, *_ = integrate(seed)(anchor)
        return 3*s*s/density(anchor, h, y) - .01

    seed = brentq(mismatch, 0, 1e-5, xtol=5e-17)
    bounce_velocity = float(integrate(seed)(0)[1])
    earliest = -.42
    profiles = COEFFICIENTS["x3"]
    results = {}

    def flow(field, state):
        h, y, s, *_ = state
        return np.array((*background_rates(field, h, y, s), 1., h, h + 2*s))/y

    for method in ("DOP853", "Radau"):
        def background_leg(edge):
            trace = solve_ivp(
                flow, (0., edge), [0., bounce_velocity, seed, 0., 0., 0.],
                method=method, rtol=1e-13,
                atol=[1e-17, 1e-17, 1e-18, 1e-13, 1e-15, 1e-15],
                dense_output=True,
            )
            assert trace.success, trace.message
            return trace.sol

        negative = background_leg(earliest)
        positive = background_leg(exit_field)

        def point(field):
            return (negative if field < 0 else positive)(field)

        def sol(field):
            return point(field)[:5]

        def axis(field):
            return float(point(field)[5])

        turnaround = brentq(lambda field: sol(field)[0], -.42, -.28, xtol=1e-14)
        h, y, s, time, _ = sol(turnaround)
        dh = background_rates(turnaround, h, y, s)[0]
        rho = density(turnaround, h, y)
        assert dh < 0 and y > 0
        assert sol(turnaround-.001)[0] > 0 > sol(turnaround+.001)[0]

        def diagnostics(field):
            h, y, s, _, mean = sol(field)
            terms = local_terms(sol, axis, field, profiles)
            _, c, _, _, f, _, ai_squared, _ = terms
            dh = background_rates(field, h, y, s)[0]
            gradient_frequency_squared = f*k*k*ai_squared
            omega_squared = gradient_frequency_squared - 1.5*dh - 2.25*h*h
            return h, y, c, gradient_frequency_squared, omega_squared, mean

        window = np.linspace(turnaround+.0001, entry, 401)
        samples = [diagnostics(field) for field in window]
        assert all(row[0] < 0 and row[1] > 0 and row[2] > 0 and row[4] > 0 for row in samples)

        def wave_variation(field, step):
            _, y, _, _, omega_squared, _ = diagnostics(field)
            plus = diagnostics(field+step)[4]
            minus = diagnostics(field-step)[4]
            derivative = y*(plus-minus)/(2*step)
            return abs(derivative)/(2*omega_squared**1.5)

        # Use the same linear trajectory in every nonlinear preparation.
        def linear(field, state):
            _, y, _, gradient_frequency_squared, _, mean = diagnostics(field)
            volume = math.exp(3*mean)
            a, p = state
            return np.array((p*momentum_unit/volume,
                             -volume*gradient_frequency_squared*a/momentum_unit))/y

        backward = solve_ivp(linear, (entry, earliest), initial_pair, method=method,
                             rtol=1e-13, atol=ATOL[:2], dense_output=True)
        forward = solve_ivp(linear, (entry, anchor), initial_pair, method=method,
                            rtol=1e-13, atol=ATOL[:2], dense_output=True)
        assert backward.success and forward.success
        evolve, _ = feedback_equations(sol, axis, hubble_unit, momentum_unit, k)

        def propagate(left, right, state):
            trace = solve_ivp(evolve, (left, right), state, method=method,
                              rtol=7e-13, atol=ATOL)
            assert trace.success, trace.message
            return trace.y[:, -1]

        rows = []
        for cut in [earliest, turnaround, -.34, -.30, -.26, -.22, -.18, entry, -.12, -.08, anchor]:
            initial = np.zeros(14)
            initial[:2] = (backward if cut < entry else forward).sol(cut)
            # Carry the generated components to the reference slice, or erase them there.
            carried = propagate(cut, anchor, initial) if cut < anchor else initial
            terminal = propagate(anchor, exit_field, carried)
            reset = np.zeros(14)
            reset[:2] = carried[:2]
            reset_terminal = propagate(anchor, exit_field, reset)
            rows.append(dict(
                cut=float(cut),
                h=float(sol(cut)[0]),
                linear_pair_at_cut=initial[:2].tolist(),
                linear_pair_at_anchor=carried[:2].tolist(),
                r3=float(ricci(terminal)),
                r3_reset=float(ricci(reset_terminal)),
                r3_over_reset=float(ricci(terminal)/ricci(reset_terminal)),
            ))

        anchor_pairs = np.asarray([row["linear_pair_at_anchor"] for row in rows])
        matching = np.max(np.abs(anchor_pairs-forward.sol(anchor)))
        np.testing.assert_allclose(anchor_pairs, np.broadcast_to(forward.sol(anchor), anchor_pairs.shape),
                                   atol=1e-11, rtol=1e-10)
        baseline = next(row for row in rows if row["cut"] == entry)
        assert abs(baseline["r3"]-archived["methods"][method]["curvature"]) < 1e-11

        variations = np.array([wave_variation(field, 1e-5) for field in window])
        refined = np.array([wave_variation(field, 5e-6) for field in window])
        results[method] = dict(
            turnaround=dict(field=float(turnaround), proper_time=float(time),
                            hubble_rate=float(dh), field_velocity=float(y), shear=float(s),
                            constraint_residual=float(3*h*h-rho-3*s*s), g=float(matter(turnaround)[0])),
            contracting_samples=dict(
                interval=[float(window[0]), float(window[-1])],
                sample_count=len(window),
                min_C=float(min(row[2] for row in samples)),
                min_omega_squared_over_gradient=float(min(row[4]/row[3] for row in samples)),
                max_omega_squared_over_gradient=float(max(row[4]/row[3] for row in samples)),
                min_abs_omega_rate_over_omega_squared=float(min(refined)),
                max_abs_omega_rate_over_omega_squared=float(max(refined)),
                max_frequency_derivative_refinement_error=float(max(abs(variations-refined))),
            ),
            max_linear_anchor_mismatch=float(matching),
            preparations=rows,
        )

    left, right = (results[method] for method in ("DOP853", "Radau"))
    assert abs(left["turnaround"]["field"] - right["turnaround"]["field"]) < 1e-7
    np.testing.assert_allclose([r["r3"] for r in left["preparations"]],
                               [r["r3"] for r in right["preparations"]],
                               atol=1e-10, rtol=1e-8)
    return dict(scope="classical zero higher-order data at varied cuts, with shared linear pair",
                source_commit="7198aeb0a22228c76333c3e62c6cb852f2b0ba1c",
                fixed_comoving_k=k, entry=entry, anchor=anchor, exit=exit_field, methods=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    arguments.output.write_text(json.dumps(study(arguments.paper), indent=2, allow_nan=False) + "\n")
