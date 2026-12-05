"""Separate-universe conversion with the real vector present during decay."""

import argparse
import json
from math import log, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from mediator_storage import storage
from vector_portal import Current, DEGREES_U1, G_VISIBLE, G_V_SQUARED, RADIATION, VISIBLE_EXTRA, VisibleEOS, evolve, source
from symmetry import ScreenedCurrent, ThermalPhase
from radial import Radial,width_checks

HERE = Path(__file__).resolve().parent


def evaluate(handoff_factor, nodes, stationary, *, refine=False, fold_offsets=True,
             visible_masses=None, record_history=False, transition=None, screening=1.,
             higgs_thermal=None, radial_stationary=True, radial_leakage_scale=1.):
    case = json.loads((HERE/"results.json").read_text())["cases"][1]
    source_mass = case["mass_GeV"]
    reference_y = case["refitted_y"]
    reference_n = source("results.json")["gauge_boson_background"]["final"]["N"]
    baseline = source("plasma-results.json")
    grid = 6145 if refine else 3073
    table = 801 if refine else 401
    window = 160 if refine else 80
    eos = VisibleEOS(VISIBLE_EXTRA, 96, grid, maximum_temperature=3e11, masses=visible_masses)
    phase = None
    if transition is None:
        prefix = Current(source_mass,table)
        current = Current(source_mass,table,excluded_widths=window)
    else:
        phase = ThermalPhase(source_mass,transition,.01 if refine else .02,screening)
        prefix = ScreenedCurrent(phase,table)
        current = ScreenedCurrent(phase,table,excluded_widths=window)
    radial = None
    if higgs_thermal is not None:
        if phase is None or transition <= 0 or higgs_thermal < 0 or radial_leakage_scale < 0:
            raise ValueError("The radial test requires a positive thermal-curvature scale and nonnegative rates")
        radial = Radial(phase,higgs_thermal,leakage_scale=radial_leakage_scale)
    options = dict(
        exchange=1., visible_degrees=G_VISIBLE+VISIBLE_EXTRA,
        fermion_degrees=DEGREES_U1, portal_current=prefix,
        tol=8e-11 if refine else 4e-10,
        handoff_over_reference=handoff_factor,
    )

    def patch(y, offset=0., *, history=False):
        prefix_state = evolve(y, offset=offset, **options)["handoff"]
        handoff = dict(
            **prefix_state, H_over_reference=handoff_factor, y=y,
            angular_points=96 if refine else 64,
        )
        late = storage(
            case, nodes=nodes, stationary=stationary, widths=window, handoff=handoff,
            eos=eos, current=current, tolerance=1.2e-9 if refine else 6e-9,
            record_history=history, phase=phase, radial=radial,
            radial_stationary=radial_stationary,
        )
        return handoff, late

    def target(y):
        seed, flow = patch(y)
        return seed["N"]+flow["expansion_to_readout"]-reference_n

    fit_range = (.96,1.04) if transition is None else (.7,1.65)
    y = brentq(target,reference_y*fit_range[0],reference_y*fit_range[1],xtol=5e-15)
    seed, flow = patch(y, history=record_history)
    match = seed["N"]+flow["expansion_to_readout"]-reference_n
    assert abs(match) < 2e-8
    result = dict(
        handoff_H_over_reference=handoff_factor, start_N=seed["N"],
        handoff_curvaton_fraction=seed["curvaton_fraction"],
        handoff_temperature_ratio=seed["fermion_to_visible_temperature"],
        prehandoff_comoving_condensate_loss=seed["comoving_condensate_loss_since_averaging"],
        fitted_y=y, expansion_match_error=match,
        late=flow, initial_comoving_vector_population="stationary" if stationary else "empty",
    )
    if phase is not None:
        result["symmetry"] = dict(curvature_crossing_GeV=transition, screening_multiplier=screening,
                                  smoothing_interval=phase.smoothing)
        if transition > 0:
            quartic = phase.quartic()
            vacuum_vev = source_mass/sqrt(G_V_SQUARED)
            total_degrees = G_VISIBLE+VISIBLE_EXTRA+DEGREES_U1
            result["symmetry"].update(
                quartic=quartic,
                vacuum_potential_over_radiation_at_crossing=(
                    quartic*vacuum_vev**4/(4*RADIATION*total_degrees*transition**4)
                ),
            )
    if radial is not None:
        result["radial_model"] = dict(
            higgs_thermal_mass_over_T=higgs_thermal, leakage_scale=radial_leakage_scale,
            radial_vacuum_mass_GeV=radial.vacuum_mass,
            higgs_two_body_opening_scale_GeV=radial.threshold_temperature(),
            **width_checks(radial),
        )
    if not fold_offsets:
        return result
    step = 3e-5 if refine else 6e-5
    outputs = []
    for index in (-2,-1,0,1,2):
        if index == 0:
            a,b = seed,flow
        else:
            a,b = patch(y,index*step)
        outputs.append([a["N"]+b["elapsed_expansion"], 3*log(b["final_hidden_to_visible_temperature"])])
    density_slice = np.asarray(outputs)
    slope, entropy = np.array([1,-8,0,8,-1]) @ density_slice / (12*step)
    second = np.array([-1,16,-30,16,-1]) @ (density_slice[:,0]-density_slice[2,0]) / (12*step**2)
    reference = baseline["large_scale_response"]
    result.update(
        curvature_gradient=slope, curvature_second_derivative=second,
        curvature_power_relative_to_original=(slope/reference)**2,
        curvature_power_relative_to_no_mediator_storage=(slope/case["curvature_gradient"])**2,
        local_f_NL_if_gaussian_input=5*second/(6*slope**2),
        hidden_visible_entropy_per_curvature=entropy/slope,
        initial_rms_for_reference_As=sqrt(baseline["benchmark_flat_large_scale_As"])/abs(slope),
        finite_difference_step=step,
    )
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=float, default=300.)
    parser.add_argument("--nodes", type=int, default=64)
    parser.add_argument("--empty", action="store_true")
    parser.add_argument("--refine", action="store_true")
    parser.add_argument("--background-only", action="store_true")
    parser.add_argument("--split-visible-masses", action="store_true")
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--transition", type=float)
    parser.add_argument("--screening", type=float, default=1.)
    parser.add_argument("--higgs-thermal", type=float)
    parser.add_argument("--radial-empty", action="store_true")
    parser.add_argument("--radial-leakage-scale", type=float, default=1.)
    args = parser.parse_args()
    result = evaluate(args.start, args.nodes, not args.empty,
                      refine=args.refine, fold_offsets=not args.background_only,
                      visible_masses=np.linspace(8e6,12e6,32) if args.split_visible_masses else None,
                      record_history=args.history, transition=args.transition, screening=args.screening,
                      higgs_thermal=args.higgs_thermal, radial_stationary=not args.radial_empty,
                      radial_leakage_scale=args.radial_leakage_scale)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
