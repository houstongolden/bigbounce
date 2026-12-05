"""Compare constant damping and a bath-sensitive law at fixed final expansion."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from envelope import measure
from evolve import D, early, evolve
from match import R, phase

TARGET = .02 * D


def thermal_rate(amplitude):
    def law(rad):
        x = rad / D**2
        return amplitude * (1 + x)**.25, x / (4*(1 + x))
    return law


def expansion(offset, law, turn=200):
    """Independent homogeneous calculation on flat initial slices."""
    s, v = np.asarray(phase["initial"]) + offset * np.asarray(phase["entropy_direction"])

    def resolved(t, state):
        s, v, rad, n = state
        h = np.sqrt(rad + (s*s + v*v)/6)
        rate, _ = law(rad)
        injection = rate*v*v/3
        return [v, -(3*h + rate)*v - s, -4*h*rad + injection, h]

    def peak(t, state):
        return state[1]

    peak.direction = -1
    run = solve_ivp(resolved, (0, (turn+2)*2*np.pi), [s, v, R, 0.],
                    method="DOP853", dense_output=True, events=peak, rtol=2e-12, atol=2e-18)
    assert run.success
    center = run.t_events[0][turn-1]
    n0 = run.sol(center)[3]
    nodes, weights = roots_legendre(64)
    s, v, rad, n = run.sol(center + np.pi * nodes)
    cold = weights @ (np.exp(3*(n-n0))*(s*s+v*v)/6) / 2
    hot = weights @ (np.exp(4*(n-n0))*rad) / 2

    def averaged(n, state):
        c, r = np.exp(state)
        rate, _ = law(r)
        d = rate / np.sqrt(c+r)
        return [-3-d, -4+d*c/r]

    def density(n, state):
        return np.sqrt(np.exp(state).sum()) - TARGET

    density.terminal = True
    run = solve_ivp(averaged, (n0, 13), np.log([cold, hot]),
                    method="DOP853", events=density, rtol=2e-12, atol=2e-14, max_step=.06)
    assert run.success and len(run.t_events[0]) == 1
    return float(run.t_events[0][0])


def linear_check(law):
    sol, early_constraint = early(0., 2e-10, decay=law)
    run = evolve(0., sol, 200, 1e-9, window=True, decay=law)
    c, r = np.exp(run.y_events[-1][0][:2])
    dc, dr, _, _, phi = run.y_events[-1][0][2:]
    zeta = -phi + (c*dc+r*dr)/(3*c+4*r)
    h = 2e-6
    a, b, c2, d = [expansion(x*h, law) for x in (-2,-1,1,2)]
    independently = (a-8*b+8*c2-d)/(12*h)
    np.testing.assert_allclose(zeta, independently, rtol=2e-4, atol=0)
    return dict(zeta=float(zeta), delta_n=independently, terminal_n=float(run.t_events[-1][0]),
                remaining_fraction=float(c/(c+r)), early_constraint=float(early_constraint))


def curvature(qs, values):
    x = np.log10(qs)
    y = np.log10(values)
    return float(y[1] - np.interp(x[1], x[[0,-1]], y[[0,-1]]))


def main():
    archive = json.loads((HERE.parent/"band/results.json").read_text())
    samples = archive["samples"]
    ref = [samples[0], samples[archive["largest_residual_index"]], samples[-1]]
    qs = [row["q"] for row in ref]
    constant = lambda rad: (D, 0.)
    target = expansion(0., constant)
    amplitude = D * brentq(lambda ratio: expansion(0., thermal_rate(ratio*D)) - target,
                            .03, 3., xtol=2e-11)
    thermal = thermal_rate(amplitude)
    fit_error = expansion(0., thermal) - target
    assert abs(fit_error) < 1e-8
    results = {}
    for name, law in (("constant",constant),("thermal",thermal)):
        long_wave = linear_check(law)
        assert long_wave["remaining_fraction"] < 1e-6
        rows = [measure(q, 200, 1e-8, decay=law) for q in qs]
        envelope = [row["envelope"] for row in rows]
        normalized = [e/abs(long_wave["zeta"]) for e in envelope]
        if name == "constant":
            np.testing.assert_allclose(envelope,[row["envelope"] for row in ref],rtol=1e-7,atol=0)
        for row in rows:
            assert row["max_wave_residual_over_E"] < 2e-4
            assert row["max_early_constraint"] < 2e-6 and row["max_late_constraint"] < 2e-6
        results[name] = dict(long_wave=long_wave, rows=rows, envelope_per_large_scale_zeta=normalized,
                             chord_deviation_dex=curvature(qs, envelope))
    refined = measure(qs[1], 100, 1e-9, decay=thermal)
    baseline = results["thermal"]["rows"][1]
    np.testing.assert_allclose(refined["envelope"],baseline["envelope"],rtol=1e-3,atol=0)
    late = measure(qs[1], 200, 1e-9, decay=thermal, end_ratio=.01)
    np.testing.assert_allclose(late["envelope"],baseline["envelope"],rtol=1e-3,atol=0)
    print(json.dumps(dict(q=qs, terminal_H_over_m=TARGET, constant_rate_over_m=D,
                          fitted_vacuum_rate_over_m=amplitude, independent_background_fit_error=fit_error,
                          matched_final_expansion=target, results=results, thermal_refinement=refined,
                          thermal_later_readout=late),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
