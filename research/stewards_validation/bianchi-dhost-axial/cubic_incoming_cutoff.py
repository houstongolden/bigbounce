"""Test finite retarded initialization on the modeled canonical exterior."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad

from cubic_exterior_transfer import ROOT, prepare
from cubic_phase_history import MATCH
from cubic_phase_map import CALIBRATION, fit_basis
from cubic_preparation_controls import HALF_WIDTH, integrate, momentum_scale
from cubic_wavelength_map import exit_coefficient, projective_roots, reduced_rhs
from cubic_wavenumber_brackets import discriminant
from cubic_wavenumber_robustness import matching_transfer
from cubic_window_attribution import four_coordinate_operator

CLOCKS = (-5.5, -6., -6.5, -7., -7.5, -8.)
FACTOR = .8


def diagnostic(material, k, clock):
    h, y, _, terms, _, _ = material(clock)
    axis_inverse_sq = terms[6]
    # The exterior braid vanishes, so terms[0] is the transverse rate.
    transverse = terms[0]
    shear = h - transverse
    axial = h + 2*shear
    assert terms[4] == 1. and material(clock)[4][2] == 0.
    h_dot = -.5*y*y - 3*shear*shear
    shear_dot = -3*h*shear
    curvature = (4*(2*(h_dot-shear_dot+transverse**2)**2
                    +(h_dot+2*shear_dot+axial**2)**2
                    +transverse**4+2*transverse**2*axial**2))**.25
    physical_k = k*math.sqrt(axis_inverse_sq)

    def clock_frequency(phi):
        _, velocity, _, x, _, _ = material(phi)
        return k*math.sqrt(x[4]*x[6])/velocity

    phase, _ = quad(clock_frequency, clock, MATCH)
    return {"physical_k_over_curvature": physical_k/curvature,
            "principal_frequency_drift": abs(axial)/physical_k,
            "phase_to_match": phase}


def scan(case):
    clock, method = case
    reference = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end, k0, unit = (reference[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    k = k0*FACTOR
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(beginning, min(CLOCKS)), end)
    scale = momentum_scale(material, MATCH, k, unit)
    rhs = reduced_rhs(material,k,unit)
    transfer = matching_transfer(rhs, clock, method)
    coefficients = []
    match_states = []
    for theta in CALIBRATION:
        target = np.array([math.cos(theta), scale*math.sin(theta)])
        linear = np.linalg.solve(transfer,target)
        carried = integrate(rhs, (clock,MATCH), np.r_[linear,np.zeros(4)], method).y[:, -1]
        np.testing.assert_allclose(carried[:2]/[1.,scale],target/[1.,scale],rtol=8e-9,atol=8e-9,
                                   err_msg=f"{method}, starting clock {clock}, phase {theta}")
        final = integrate(rhs, (MATCH,end), np.r_[target,carried[2:]], method).y[:, -1]
        coefficients.append(exit_coefficient(final))
        match_states.append(carried[2:].tolist())
    basis = fit_basis(coefficients)
    return {"clock":clock, "method":method, "basis":basis.tolist(),
            "basis_norm":float(np.linalg.norm(basis)), "discriminant":discriminant(basis),
            "roots":projective_roots(basis), "matched_higher_states":match_states,
            **diagnostic(material,k,clock)}


def wave_configuration(theta, beginning=min(CLOCKS), *, factor=FACTOR):
    reference = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end = reference["tensor_output_phi"]
    k = factor*reference["fixed_comoving_k"]
    unit = reference["canonical_momentum_unit"]
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(CLOCKS), end)
    scale = momentum_scale(material, MATCH, k, unit)
    target = np.array([math.cos(theta), scale*math.sin(theta)])

    def linear_rhs(phi, state):
        _, velocity, volume, terms, _, _ = material(phi)
        amplitude, momentum = state
        return np.array([momentum*unit/volume,
                         -volume*terms[4]*k*k*terms[6]*amplitude/unit])/velocity

    past = integrate(linear_rhs, (MATCH,beginning), target, "DOP853", dense=True) if beginning < MATCH else None
    future = integrate(linear_rhs, (MATCH,end), target, "DOP853", dense=True)

    def wave(phi):
        return (past.sol if past is not None and phi < MATCH else future.sol)(phi)

    return material, wave, end, k, unit


def peak_check(case):
    """Use LSODA for the higher state on a prescribed matched linear trajectory."""
    clock, theta = case
    material, wave, end, k, unit = wave_configuration(theta)
    rhs = reduced_rhs(material,k,unit)

    def driven(phi, higher):
        return rhs(phi,np.r_[wave(phi),higher])[2:]

    at_match = integrate(driven,(clock,MATCH),np.zeros(4),"LSODA").y[:, -1]
    final = integrate(driven,(MATCH,end),at_match,"LSODA").y[:, -1]
    return {"clock":clock, "theta":theta, "projection":exit_coefficient(np.r_[wave(end),final])}


def adjoint_check(theta):
    """Attribute the output to disjoint early source intervals."""
    material, wave, end, k, unit = wave_configuration(theta)
    operator = four_coordinate_operator(material,wave,k,unit)

    def dual_rhs(phi, state):
        matrix, source = operator(phi)
        weight = state[:4]
        return np.r_[-matrix.T@weight,-weight@source]

    weight = np.array([2*wave(end)[0],0.,9.,0.])
    windows = []
    bounds = [end,*CLOCKS]
    for right, left in zip(bounds[:-1],bounds[1:],strict=True):
        terminal = integrate(dual_rhs, (right,left), np.r_[weight,0.], "DOP853").y[:, -1]
        weight = terminal[:4]
        windows.append({"start":left,"end":right,"projection":float(terminal[4])})
    return {"theta":theta, "windows":windows}


def source_tail_check(case):
    """Propagate the differences in matched higher-order data without sources."""
    theta, states = case
    material, wave, end, k, unit = wave_configuration(theta, beginning=MATCH)
    operator = four_coordinate_operator(material,wave,k,unit)
    differences = np.diff(states,axis=0).T
    shape = differences.shape

    def homogeneous(phi, state):
        matrix, _ = operator(phi)
        return (matrix @ state.reshape(shape)).ravel()

    propagated = integrate(homogeneous, (MATCH,end), differences.ravel(), "LSODA").y[:, -1]
    projection = np.array([2*wave(end)[0],0.,9.,0.])
    return {"theta":theta, "window_projections":(projection @ propagated.reshape(shape)).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--check", action="store_true", help="Recheck selected clocks with LSODA transport")
    parser.add_argument("--adjoint", action="store_true", help="Check source windows at two phases")
    parser.add_argument("--peak-phase", type=float, help="Recheck two earliest starts at this phase")
    parser.add_argument("--source-tails", type=Path, help="Check matched differences from a forward receipt")
    args = parser.parse_args()
    cases = [(-5.5,"LSODA"),(-7.5,"LSODA"),(-8.,"LSODA")] if args.check else [
        (clock,"DOP853") for clock in CLOCKS]
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        if args.source_tails is not None:
            receipt = json.loads(args.source_tails.read_text())
            forward = receipt["forward"] if isinstance(receipt,dict) else receipt
            states = np.array([result["matched_higher_states"] for result in forward])
            report = executor.map(source_tail_check, ((phase,states[:,idx]) for idx,phase in enumerate(CALIBRATION)))
        elif args.peak_phase is not None:
            report = executor.map(peak_check, ((clock,args.peak_phase) for clock in CLOCKS[-2:]))
        elif args.adjoint:
            report = executor.map(adjoint_check, (0.,math.pi/4))
        else:
            report = executor.map(scan,cases)
        print(json.dumps(list(report),indent=2,allow_nan=False))
