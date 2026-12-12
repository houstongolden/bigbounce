"""Derive lower-order axial constraints and replay the archived cubic branch."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import sympy as sp


def derive_actions():
    p, ell, b, x, g, beta, potential, f, grad, q = sp.symbols("p ell b X g beta V F G q")
    perturbation = sp.symbols("epsilon")
    alpha, xi = sp.symbols("alpha xi")
    cosine, sine = sp.symbols("c s")
    zeta, zeta_rate = sp.symbols("Z dZ")
    volume, shape, volume_rate, shape_rate = sp.symbols("w E dw dE")
    pressure = (1 - g) * x + beta * x**2 - potential
    background = -p**2 - 2*p*ell + b*(2*p + ell)/3 + pressure

    def expand(transverse, axial, lapse, log_volume, curvature):
        kinetic = (-transverse**2 - 2*transverse*axial) / lapse
        braiding = b*(2*transverse + axial) / (3*lapse**3)
        local_kinetic = x/lapse**2
        matter = lapse*((1 - g)*local_kinetic + beta*local_kinetic**2 - potential)
        density = sp.exp(log_volume)*(kinetic + braiding + matter + curvature)
        return sp.expand(sp.series(density, perturbation, 0, 3).removeO().coeff(perturbation, 2))

    transverse = p + perturbation*zeta_rate*cosine + perturbation**2*xi*zeta*sine**2
    axial = ell - perturbation*xi*cosine
    lapse = 1 + perturbation*alpha*cosine
    curvature = (f + perturbation*grad*alpha*cosine) * q * (
        2*perturbation*zeta*cosine - 3*perturbation**2*zeta**2*sine**2
    )
    raw = expand(transverse, axial, lapse, 2*perturbation*zeta*cosine, curvature)
    raw = sp.expand(raw.subs({cosine**2:sp.Rational(1,2), sine**2:sp.Rational(1,2)}))
    assert not raw.has(cosine, sine)
    # Transverse background Euler equation: d(V r_p)/dt = 2 V L0.
    r_p = -2*(p + ell) + 2*b/3
    lapse_residual = p**2 + 2*p*ell - b*(2*p + ell) + pressure - 2*x*sp.diff(pressure, x)
    reduced = sp.expand(raw - r_p*zeta*zeta_rate - background*zeta**2 - lapse_residual*alpha*zeta)
    d, difference, mixing, sigma = sp.symbols("D Delta B Sigma")
    expected = (
        -zeta_rate**2/2 + mixing*alpha*zeta_rate + sigma*alpha**2/2
        + xi*(zeta_rate - difference*zeta - d*alpha) + f*q*zeta**2/2 + grad*q*alpha*zeta
    )
    substitutions = {
        d:p-b/2, difference:ell-p, mixing:p+ell-b,
        sigma:x*sp.diff(pressure,x)+2*x**2*sp.diff(pressure,x,2)-p**2-2*p*ell+2*(2*p+ell)*b,
    }
    assert sp.simplify(reduced-expected.subs(substitutions)) == 0

    raw0 = expand(
        p + perturbation*(volume_rate-shape_rate)/2,
        ell + perturbation*shape_rate,
        1 + perturbation*alpha, perturbation*volume, 0,
    )
    # No gradient term for a homogeneous perturbation. The individual
    # derivative rows map velocity/lapse and coordinate basis independently.
    variables = (volume_rate, shape_rate, alpha)
    matrix0 = sp.hessian(raw0, variables)
    bulk0 = sp.Matrix([sp.diff(raw0, field).subs(dict.fromkeys(variables, 0)) for field in variables])
    volume_derivative = sp.diff(raw0, volume)
    assert sp.diff(raw0, shape) == 0
    canonical_c = substitutions[sigma] + 2*substitutions[mixing]*substitutions[d] - substitutions[d]**2
    assert sp.simplify(matrix0.det() + 2*canonical_c) == 0

    scalar_matrix = sp.hessian(expected, (zeta_rate, alpha, xi))
    scalar_bulk = sp.Matrix([sp.diff(expected, field).subs({zeta_rate:0,alpha:0,xi:0})
                             for field in (zeta_rate, alpha, xi)])
    scalar_gradient = sp.diff(expected, zeta)
    constraint = sp.symbols("C")
    scalar_parameters = (d, constraint, mixing, difference, f, grad, q)
    relation = {sigma:constraint - 2*mixing*d + d*d}
    assert sp.factor(scalar_matrix.det().subs(relation)) == -constraint
    moment, lapse_source, shift_source = sp.symbols("u h_alpha h_xi")
    exactly_at_crossing = scalar_matrix.subs(relation).subs(d,0).inv() * (
        sp.Matrix([moment,lapse_source,shift_source]) - scalar_bulk.subs(d,0)
    )
    assert sp.simplify(exactly_at_crossing[0] - (difference*zeta + shift_source)) == 0
    parameters0 = (p,ell,b,x,g,beta,potential)
    return (
        sp.lambdify(scalar_parameters, scalar_matrix.subs(relation), "numpy"),
        sp.lambdify((*scalar_parameters,zeta), scalar_bulk, "numpy"),
        sp.lambdify((*scalar_parameters,zeta,alpha,xi), scalar_gradient, "numpy"),
        sp.lambdify(parameters0, matrix0, "numpy"),
        sp.lambdify((*parameters0, volume), bulk0, "numpy"),
        sp.lambdify((*parameters0, volume, volume_rate, shape_rate, alpha), volume_derivative, "numpy"),
    )


angle = 2*np.pi*np.arange(32)/32
cosine = np.cos(angle)
sine = np.sin(angle)
cosine2 = np.cos(2*angle)
sine2 = np.sin(2*angle)


def project_tensor_sources(A, v, K, F, G):
    tensor_momentum = v*cosine
    proper_gradient = -K*A*sine
    energy_kinetic = tensor_momentum**2
    energy_gradient = proper_gradient**2
    return (
        np.mean(2*cosine2*(F*energy_gradient-energy_kinetic)),
        np.mean(cosine2*(energy_kinetic+G*energy_gradient)),
        np.mean(-A*sine2*sine*tensor_momentum),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.paper.resolve() / "code"))
    import tensor_feedback
    from tensor_state_transport import ATOL, run

    scalar_matrix, scalar_bulk, scalar_gradient, matrix0, bulk0, volume_derivative = derive_actions()
    original_source = tensor_feedback.auxiliary_sources
    original_scalar = tensor_feedback.regular_scalar
    original_homogeneous = tensor_feedback.force
    original_tensor = tensor_feedback.tensor_sources
    projector = Path(__file__).resolve().parents[1] / "cubic-forcing-audit" / "audit.py"
    projection_spec = spec_from_file_location("tensor_forcing_reference",projector)
    tensor_projection = module_from_spec(projection_spec)
    projection_spec.loader.exec_module(tensor_projection)
    fields = ("source", "scalar", "homogeneous", "tensor")
    comparisons = {field: {"calls":0, "max_scaled_delta":0.0, "max_absolute_delta":0.0} for field in fields}

    def compare(field, projected, reference):
        actual = np.asarray(projected)
        expected = np.asarray(reference)
        error = np.max(np.abs(actual - expected))
        stats = comparisons[field]
        stats["calls"] += 1
        stats["max_absolute_delta"] = max(stats["max_absolute_delta"], float(error))
        stats["max_scaled_delta"] = max(stats["max_scaled_delta"], float(error/(1e-24+np.max(np.abs(expected)))))

    def source(*inputs):
        projected = project_tensor_sources(*inputs)
        compare("source", projected, original_source(*inputs))
        return projected

    def scalar(Z, momentum, parameters, terms):
        matrix = scalar_matrix(*parameters)
        hz, ha, hxi = terms
        target = np.array([momentum, ha, hxi])
        rate, lapse, shift = np.linalg.solve(matrix, target - scalar_bulk(*parameters,Z).ravel())
        momentum_rate = scalar_gradient(*parameters,Z,lapse,shift) - hz
        driven = np.linalg.solve(matrix, np.array([0., ha, hxi]))
        contact = (ha*driven[1] + hxi*driven[2])/2
        result = (rate, momentum_rate, lapse, shift, contact)
        compare("scalar", result, original_scalar(Z, momentum, parameters, terms))
        return result

    def homogeneous(point, H, state, T, Q, *, beta):
        p,ell,b,X,g,potential,F,G,_ = point
        volume,shape,a,d = state
        parameters = p,ell,b,X,g,beta,potential
        target = np.array([a,d,T+G*Q])
        rates = np.linalg.solve(matrix0(*parameters), target - bulk0(*parameters,volume).ravel())
        volume_rate, shape_rate, lapse = rates
        a_rate = volume_derivative(*parameters,volume,*rates) + T-F*Q - 3*H*a
        d_rate = 2*F*Q - 3*H*d
        result = volume_rate,shape_rate,a_rate,d_rate
        original, original_lapse = original_homogeneous(point,H,state,T,Q,beta=beta)
        compare("homogeneous", (*result,lapse), (*original,original_lapse))
        return result,lapse

    def tensor(*arguments):
        projected = tensor_projection.project(*arguments)
        compare("tensor", projected, original_tensor(*arguments))
        return projected

    with (
        patch.object(tensor_feedback,"tensor_sources",tensor),
        patch.object(tensor_feedback,"auxiliary_sources",source),
        patch.object(tensor_feedback,"regular_scalar",scalar),
        patch.object(tensor_feedback,"force",homogeneous),
    ):
        tested = run()
    evaluations = comparisons["tensor"]["calls"]
    assert evaluations > 0
    # The transport also samples lower-order fields at two restart slices per solver.
    assert all(comparisons[field]["calls"] == evaluations + 4
               for field in ("source", "scalar", "homogeneous")), comparisons
    archive = json.loads((args.paper / "data" / "transport-replay.json").read_text())
    methods = {}
    for method, row in tested["methods"].items():
        baseline = archive["methods"][method]
        state = np.asarray(baseline["direct_exit_state"])
        error = np.abs(np.asarray(row["direct_exit_state"]) - state)
        max_scaled_state = float(np.max(error / (1000*ATOL + 1e-8*np.abs(state))))
        assert max_scaled_state <= 1, (method,max_scaled_state)
        changes = {}
        for key in ("curvature","reset_curvature","gain_per_initial_a3","cancelling_initial_a3","cancelled_curvature"):
            np.testing.assert_allclose(row[key], baseline[key], atol=1e-13, rtol=1e-8)
            changes[key] = abs(row[key]-baseline[key])
        methods[method] = {
            "absolute_delta":changes,
            "outgoing":row["curvature"],
            "reset":row["reset_curvature"],
            "max_exit_state_scaled_delta":max_scaled_state,
            "max_restart_curvature_delta":max(abs(actual["curvature"]-reference["curvature"])
                                          for actual,reference in zip(row["cuts"],baseline["cuts"],strict=True)),
        }
    report = {"scope":"homogeneous and 2k lower-order flows and cubic tensor forcing on the archived background",
              "symbolic_identities":{"on_shell_scalar_action":True,"constraint_matrix_determinants":True,
                                     "exact_crossing_velocity":True},
              "rhs_comparison":comparisons,"transport":methods}
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
