"""Vary the finite-clock preparation, mode, and reconstructed switch profile."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math

import numpy as np

from cubic_exterior_transfer import ROOT, bridge_material, checks
from cubic_window_attribution import replay_windowed
from tensor_feedback import feedback_equations_for_material
from smooth_exterior_bridge import (
    RESCALED_CUT, legs, make_bridge, minimum_angular_gradient_product, switch,
)

HALF_WIDTH = .02
METHOD = "DOP853"
CASES = (
    ("reference", -5.1, 1., 1.),
    ("earlier launch", -5.5, 1., 1.),
    ("later launch", -4.7, 1., 1.),
    ("longer wavelength", -5.1, .8, 1.),
    ("shorter wavelength", -5.1, 1.2, 1.),
    ("slower switch", -5.1, 1., .8),
    ("faster switch", -5.1, 1., 1.2),
)


def check_switch_vertices(material, left, right, h_unit, unit, k, profile):
    _, local = feedback_equations_for_material(material, h_unit, unit, k)
    state = np.array([1., .3, .02, -.01, .03, -.01, .04, .07, .01, -.02, .03, -.04, .05, .06])
    for fraction in (.2, .5, .8):
        clock = left + fraction*(right-left)
        checks(clock, state, local, material, left, right, h_unit, unit, switch_profile=profile)


def simulate(configuration):
    label, start, factor, steepness = configuration
    baseline = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    end, baseline_k, unit = (baseline[name] for name in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    k = baseline_k*factor
    left, right = RESCALED_CUT-HALF_WIDTH, RESCALED_CUT+HALF_WIDTH
    seed, exterior, interior, axis = legs(METHOD)
    switch_profile = partial(switch, steepness=steepness)
    background, shift = make_bridge(seed, exterior, interior, left, right, METHOD,
                                    switch_profile=switch_profile)
    material = bridge_material(background, axis(right), right, start, end, METHOD)
    transition_states = [background(phi) for phi in np.linspace(left, right, 301)]
    minimum_kinetic = min(row["scalar_kinetic"] for row in transition_states)
    minimum_tensor = min(row["F"] for row in transition_states)
    minimum_gradient = (min(minimum_angular_gradient_product(row) for row in transition_states)
                        if minimum_kinetic > 0 else None)
    accepted = (minimum_kinetic > 0 and minimum_tensor > 0
                and minimum_gradient is not None and minimum_gradient > 0)
    summary = {
        "case": label,
        "input_phi": start,
        "output_phi": end,
        "k": k,
        "switch_steepness": steepness,
        "volume_adjustment": shift,
        "sampled_minimum_kinetic": minimum_kinetic,
        "sampled_minimum_tensor_gradient": minimum_tensor,
        "sampled_minimum_angular_gradient_product": minimum_gradient,
        "passes_transition_screen": bool(accepted),
    }
    if not accepted:
        return {**summary, "results": {}}
    check_switch_vertices(material, left, right, h_unit, unit, k, switch_profile)
    _, _, volume, terms, _, _ = material(start)
    _, _, _, _, f, _, inverse_axis_sq, _ = terms
    velocity_momentum = volume*k*math.sqrt(f*inverse_axis_sq)/unit
    rows = {}
    for phase, pair in (("displacement", (1., 0.)), ("velocity", (0., velocity_momentum))):
        data = replay_windowed(material, (start,left,right,end), h_unit, unit, k, pair,
                               tolerance=1e-13)
        components = data["forward"]
        magnitude = sum(abs(value) for value in components.values())
        rows[phase] = {
            "initial_pair": pair,
            "before_bridge_absolute_share": abs(components["before_bridge"])/magnitude,
            **data,
        }
    return {**summary, "results": rows}


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        print(json.dumps(list(pool.map(simulate, CASES)), indent=2, allow_nan=False))
