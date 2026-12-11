"""Restart the pinned 14-variable DHOST system with one canonical unit."""
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_dhost import density, integrate
from tensor_feedback import feedback_equations
from regular_axial import background
from tensor_intrinsic_ricci import curvature_amplitudes

ATOL = np.array((1e-15, 1e-18, 1e-23, 1e-23, 1e-19, 1e-19, 1e-23, 1e-19) + (1e-24, 1e-22)*3)


def ricci(state):
    return curvature_amplitudes(state[0], state[8]+state[10], state[12], state[3], state[6])[0][1]


def run(rtol=7e-13, atol_scale=1.0):
    record = json.loads((Path(__file__).resolve().parents[1] / "data" / "tensor-entry-slice-scan.json").read_text())
    reference, exit_phi = record['reference_clock'], record['exit_clock']
    early = -.16
    rows = [row for row in record['cases'] if row['reference_phase_over_pi'] < 0]
    start = next(row for row in rows if row['cut_phi'] == early)
    reference_reset = next(row for row in rows if row['cut_phi'] == reference)

    def shear_error(seed):
        h, y, s, _, _ = integrate(seed)(reference)
        return 3*s*s/density(reference, h, y) - .01

    seed = brentq(shear_error, 0, 1e-5, xtol=5e-17)
    sol, axis = background(seed, 5e-13)
    h0 = abs(sol(early)[0])
    momentum_unit = math.exp(3*sol(early)[4])*h0
    rhs, local = feedback_equations(sol, axis, h0, momentum_unit, record['fixed_comoving_k'])
    initial = np.zeros(14)
    initial[:2] = start['initial_linear_pair']
    output = {}
    for method in ('DOP853', 'Radau'):
        def evolve(left, right, state):
            run = solve_ivp(rhs, (left, right), state, method=method, rtol=rtol, atol=ATOL * atol_scale)
            assert run.success, run.message
            return run.y[:, -1]

        direct = evolve(early, exit_phi, initial)
        assert abs(ricci(direct)-start['outgoing_ricci_cubic_coefficients'][1]) < 1e-11
        carried = initial
        previous = early
        cuts = []
        for cut in (-.08, reference):
            carried = evolve(previous, cut, carried)
            previous = cut
            resumed = evolve(cut, exit_phi, carried)
            # Check every component, including the constrained Ricci projection separately.
            assert np.allclose(resumed, direct, atol=1000*ATOL, rtol=1e-8), (resumed-direct)
            assert abs(ricci(resumed)-ricci(direct)) < 1e-11
            _, _, _, _, _, _, _, h0_terms, h2_terms, *_ = local(cut, carried)
            cuts.append(dict(phi=cut, carried_state=carried.tolist(), lapse0=h0_terms[2],
                             lapse2=h2_terms[1], shift_divergence2=h2_terms[2],
                             curvature=ricci(resumed), error=abs(ricci(resumed)-ricci(direct))))
        reset = np.zeros(14)
        reset[:2] = carried[:2]
        reset_value = ricci(evolve(reference, exit_phi, reset))
        assert abs(reset_value-reference_reset['outgoing_ricci_cubic_coefficients'][1]) < 1e-13

        # Independent boundary direction: third-harmonic tensor coordinate at fixed canonical p.
        # Linear propagation about the same lower-order history makes the terminal map affine.
        probe = initial.copy()
        probe[12] = 1e-4
        gain = (ricci(evolve(early, exit_phi, probe))-ricci(direct))/probe[12]
        assert abs(gain) > 1
        null = initial.copy()
        null[12] = -ricci(direct)/gain
        cancelled = ricci(evolve(early, exit_phi, null))
        assert abs(cancelled) < 1e-11
        output[method] = dict(curvature=ricci(direct), cuts=cuts, reset_curvature=reset_value,
                              direct_exit_state=direct.tolist(), gain_per_initial_a3=gain,
                              cancelling_initial_a3=null[12], cancelled_curvature=cancelled)
    for name in ('curvature', 'reset_curvature', 'gain_per_initial_a3','cancelling_initial_a3'):
        np.testing.assert_allclose(output['DOP853'][name], output['Radau'][name], atol=1e-13, rtol=1e-9)
    return dict(early_phi=early, exit_phi=exit_phi, reference_phi=reference,
                reference_phase_over_pi=start['reference_phase_over_pi'], fixed_k=record['fixed_comoving_k'],
                fixed_hubble_unit=h0, fixed_momentum_unit=momentum_unit, methods=output)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
