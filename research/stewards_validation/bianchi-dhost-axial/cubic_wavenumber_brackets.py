"""Locate two sampled sign changes of the fully carried cubic."""
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial

from cubic_wavelength_map import (
    ROOT, prepare, HALF_WIDTH, EARLY, MATCH, reduced_rhs,
    linear_transfer, momentum_scale, CALIBRATION, integrate,
    exit_coefficient, fit_basis, projective_roots, direct_at, stable_chart, angular_value,
)


def discriminant(basis):
    a,b,c,d = basis/max(abs(basis))
    return float(b*b*c*c-4*a*c**3-4*b**3*d-27*a*a*d*d+18*a*b*c*d)


def evaluate(material, end, k, unit):
    rhs = reduced_rhs(material,k,unit)
    transfer = linear_transfer(material,k,unit)
    scale = momentum_scale(material,MATCH,k,unit)
    values = []
    for theta in CALIBRATION:
        target = np.array([math.cos(theta),scale*math.sin(theta)])
        earlier = np.linalg.solve(transfer,target)
        carried = integrate(rhs,(EARLY,MATCH),np.r_[earlier,np.zeros(4)],"DOP853").y[:, -1]
        np.testing.assert_allclose(carried[:2]/[1.,scale],target/[1.,scale],rtol=8e-9,atol=8e-9)
        final = integrate(rhs,(MATCH,end),np.r_[target,carried[2:]],"DOP853").y[:, -1]
        values.append(exit_coefficient(final))
    return fit_basis(values)


def locate(bounds):
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end,k0,unit = (bridge[n] for n in ("tensor_output_phi","fixed_comoving_k","canonical_momentum_unit"))
    material,_,_ = prepare("DOP853",HALF_WIDTH,EARLY,end)
    left,right = bounds
    samples = []

    def sample(factor):
        basis = evaluate(material,end,k0*factor,unit)
        value = discriminant(basis)
        roots = projective_roots(basis)
        assert len(roots) == (3 if value>0 else 1)
        samples.append({"factor":factor,"discriminant":value,"roots":roots,"basis":basis.tolist()})
        return value

    left_sign,right_sign = sample(left),sample(right)
    assert left_sign*right_sign < 0
    while right-left > 2e-4:
        midpoint = (left+right)/2
        if sample(midpoint)*left_sign > 0:
            left = midpoint
        else:
            right = midpoint
    return {"seed":bounds, "bracket":[left,right], "samples":samples}


def check(row):
    endpoints = [next(sample for sample in row["samples"] if sample["factor"]==factor)
                 for factor in row["bracket"]]
    left,right = (np.array(sample["basis"]) for sample in endpoints)
    left_disc,right_disc = (sample["discriminant"] for sample in endpoints)
    fraction = -left_disc/(right_disc-left_disc)
    candidate = left+fraction*(right-left)
    offset, rotated = stable_chart(candidate)
    polynomial = Polynomial(rotated)
    critical = [root.real for root in polynomial.deriv().roots() if abs(root.imag)<1e-10]
    root = min(critical,key=lambda x: abs(polynomial(x)))
    theta = (math.atan(root)+offset)%math.pi
    probes = [direct_at(sample["factor"],1.,theta,angular_value(basis,theta))
              for sample,basis in zip(endpoints,(left,right),strict=True)]
    assert probes[0]["direct"]*probes[1]["direct"] < 0
    assert all(abs(probe["direct"])>10*abs(probe["direct"]-probe["cubic"]) for probe in probes)
    return {"bracket":row["bracket"],"probes":probes,
            "estimated_boundary":endpoints[0]["factor"]+fraction*(endpoints[1]["factor"]-endpoints[0]["factor"]),
            "theta":theta}


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(locate, [(.76, .80), (.80, .82)]))
        rechecks = list(executor.map(check, results))
    print(json.dumps({"reduced_scan": results, "full_rechecks": rechecks}, indent=2, allow_nan=False))
