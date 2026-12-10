"""Screen matched linear waves over a denser wavenumber grid."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np
from numpy.polynomial import Polynomial

from cubic_exterior_transfer import ROOT, prepare
from cubic_phase_coalescence import direct_at, discriminant_path
from cubic_phase_history import EARLY, MATCH, linear_transfer
from cubic_phase_map import CALIBRATION, angular_value, fit_basis, zeros_in_half_turn
from cubic_preparation_controls import HALF_WIDTH, integrate, momentum_scale
from second_harmonic_response import auxiliary_sources, regular_scalar
from tensor_feedback import feedback_equations_for_material, tensor_sources

FACTORS = (.68, .72, .76, .80, .82, .84, .86, .90, .95, 1.0, 1.05, 1.10, 1.20)
ZERO = (0., 0., 0.)


def reduced_rhs(material, k, unit):
    def rhs(phi, state):
        amplitude, momentum, scalar, scalar_momentum, third, third_momentum = state
        _, y, volume, terms, _, _ = material(phi)
        D, C, B, delta, F, G, inverse_axis_sq, _ = terms
        K = k*math.sqrt(inverse_axis_sq)
        velocity = momentum*unit/volume
        sources = auxiliary_sources(amplitude, velocity, K, F, G)
        dz, dpz, lapse, shift, _ = regular_scalar(
            scalar, scalar_momentum*unit/volume, (D,C,B,delta,F,G,4*K*K), sources)
        da3, dp3 = tensor_sources(amplitude, velocity, K, F, G, ZERO, (scalar,lapse,shift))[-1]
        return np.array([velocity, -volume*F*K*K*amplitude/unit, dz, dpz*volume/unit,
                         third_momentum*unit/volume+da3,
                         volume/unit*(-9*F*K*K*third+dp3)])/y
    return rhs


def exit_coefficient(state):
    return float(9*state[4]+2*state[0]*state[2])


def stable_chart(basis):
    offset = max((0., math.pi/4, math.pi/2, 3*math.pi/4),
                 key=lambda theta: abs(angular_value(basis,theta+math.pi/2)))
    rotated = fit_basis([angular_value(basis,theta+offset) for theta in CALIBRATION])
    return offset, rotated


def projective_roots(basis):
    offset, rotated = stable_chart(basis)
    return sorted((theta+offset)%math.pi for theta in zeros_in_half_turn(rotated))


def events_between(fresh, history):
    delta = history-fresh
    discriminant = discriminant_path(fresh,delta)
    fractions = sorted(float(root.real) for root in discriminant.roots()
                      if abs(root.imag)<1e-10 and 0<root.real<1)
    bounds = [0.,*fractions,1.]
    counts = [len(projective_roots(fresh+(left+right)/2*delta))
              for left,right in zip(bounds[:-1],bounds[1:],strict=True)]
    events = []
    for index, weight in enumerate(fractions):
        offset, rotated = stable_chart(fresh+weight*delta)
        polynomial = Polynomial(rotated)
        stationary = [r.real for r in polynomial.deriv().roots() if abs(r.imag)<1e-9]
        tangent = min(stationary, key=lambda root: abs(polynomial(root)))
        theta = (math.atan(tangent)+offset)%math.pi
        assert abs(angular_value(fresh+weight*delta,theta)) < 2e-9*max(abs(rotated))
        events.append({"weight": weight, "theta": theta,
                       "roots_before": counts[index], "roots_after": counts[index+1]})
    pole = float(-fresh[-1]/delta[-1]) if fresh[-1]*history[-1]<0 else None
    return events, pole


def scan(factor):
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end, k0, unit = (bridge[name] for name in ("tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit"))
    k = k0*factor
    material, left, right = prepare("DOP853", HALF_WIDTH, EARLY, end)
    rhs = reduced_rhs(material,k,unit)
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    full_rhs, _ = feedback_equations_for_material(material,h_unit,unit,k)
    probe = np.array([.7,.19,.2,-.1,.03,.04,-.24,.034,.05,.08,.12,-.02,.17,-.18])
    active = [0,1,6,7,12,13]
    for clock in (EARLY,left,(left+right)/2,right,0.,end):
        np.testing.assert_allclose(rhs(clock,probe[active]),full_rhs(clock,probe)[active],
                                   rtol=2e-12,atol=2e-13)
    transfer = linear_transfer(material,k,unit)
    scale = momentum_scale(material,MATCH,k,unit)
    values = {"history": [], "fresh": []}
    for theta in CALIBRATION:
        target = np.array([math.cos(theta),scale*math.sin(theta)])
        earlier = np.linalg.solve(transfer,target)
        history = integrate(rhs,(EARLY,MATCH),np.r_[earlier,np.zeros(4)],"DOP853").y[:, -1]
        np.testing.assert_allclose(history[:2]/[1.,scale], target/[1.,scale], rtol=8e-9, atol=8e-9)
        for mode, higher in (("fresh",np.zeros(4)),("history",history[2:])):
            final = integrate(rhs,(MATCH,end),np.r_[target,higher],"DOP853").y[:, -1]
            values[mode].append(exit_coefficient(final))
    coefficients = {mode: fit_basis(values[mode]) for mode in values}
    summary = {
        "wavenumber_factor": factor,
        "results": {mode: {"coefficients": basis.tolist(), "roots": projective_roots(basis)}
                    for mode,basis in coefficients.items()},
    }
    reference = json.loads((ROOT/"cubic-phase-history.json").read_text())
    for row in reference:
        if row["wavenumber_factor"] != factor:
            continue
        for mode, basis in coefficients.items():
            baseline = np.array(row["results"][mode]["coefficients"])
            np.testing.assert_allclose(basis, baseline, rtol=0, atol=3e-7*np.max(np.abs(baseline)))
    events, pole = events_between(coefficients["fresh"],coefficients["history"])
    return {**summary, "interior_events": events, "vertical_axis_fraction": pole}


def full_model_recheck():
    rows = json.loads((ROOT/"cubic-wavelength-map.json").read_text())
    cases = [(row,event) for row in rows if row["wavenumber_factor"] != .8
             for event in row["interior_events"]]
    outputs = []
    for direction in ((3,1),(1,3)):
        matching = [(r,e) for r,e in cases if (e["roots_before"],e["roots_after"]) == direction]
        if not matching:
            continue
        row,event = min(matching,key=lambda item: abs(item[1]["weight"]-.5))
        fresh, history = (np.array(row["results"][mode]["coefficients"]) for mode in ("fresh","history"))
        adjacent = [e["weight"] for e in row["interior_events"] if e != event]
        step = min(.002, event["weight"]/4, (1-event["weight"])/4,
                   *(abs(other-event["weight"])/4 for other in adjacent))
        theta, weight = event["theta"],event["weight"]
        sample = [direct_at(row["wavenumber_factor"], value, theta,
                            angular_value(fresh+value*(history-fresh),theta))
                  for value in (weight-step,weight+step)]
        assert sample[0]["direct"]*sample[1]["direct"] < 0
        outputs.append({"wavenumber_factor": row["wavenumber_factor"], "transition": list(direction),
                        "probes": sample})
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-full", action="store_true")
    args = parser.parse_args()
    if args.check_full:
        output = full_model_recheck()
    else:
        with ProcessPoolExecutor(max_workers=4) as pool:
            output = list(pool.map(scan,FACTORS))
    print(json.dumps(output, indent=2, allow_nan=False))
