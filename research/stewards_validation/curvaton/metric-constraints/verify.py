"""Compare independent longitudinal constraint integration to pinned curvature matrices."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "smooth-history"))
import solve as history

Y = np.arcsinh(1)
C = 1 + history.W
PD = 2 / (3 * C)
REFERENCE = "27276faa:research/stewards_validation/curvaton/scalar-continuation/results.json"


def calculate(row, tolerance):
    width = row["width_y"]
    k2 = 3 * PD**2 / (8 * np.pi * row["rho_c_unreduced_planck4"])

    def coefficients(y, log_a):
        a = np.exp(log_a)
        h = C + (history.WE-history.W)*(1-history.step((y+width)/(2*width)))
        sech = 1 / np.cosh(y)
        hubble = PD*a*np.tanh(y)*sech
        field2 = 3*PD**2*a*a*h*sech**2
        return h, hubble, field2, 1-2*sech**2, C/(h*a*sech)

    def rhs(y, state):
        h, hubble, field2, omega, clock = coefficients(y, state[0])
        generator = np.array([[-hubble, omega*field2/2], [1-2*k2/field2, -hubble]])
        return np.r_[2*np.tanh(y)/(3*h), (clock*generator @ state[1:].reshape(2,2)).ravel()]

    def at(sign):
        state = np.r_[0., np.eye(2).ravel()]
        for left, right in [(0.,sign*width),(sign*width,sign*Y)]:
            result = solve_ivp(rhs,(left,right),state,method="DOP853",
                               rtol=tolerance,atol=tolerance*.01)
            assert result.success
            state = result.y[:,-1]
        _, hubble, _, _, _ = coefficients(sign*Y,state[0])
        endpoint = np.array([[1.,hubble],[-2*np.exp(2*state[0])*k2/(3*hubble),0.]])
        return endpoint @ state[1:].reshape(2,2)

    return np.linalg.solve(at(-1).T,at(1).T).T


if __name__ == "__main__":
    rows = json.loads((HERE.parent/"smooth-history/results.json").read_text())["cases"]
    reference = json.loads(subprocess.check_output(["git","show",REFERENCE],cwd=HERE))
    out = []
    for row, ref in zip(rows, reference, strict=True):
        assert row["width_y"] == ref["width_y"]
        matrix = calculate(row, 1e-12)
        delta = np.max(abs(matrix-np.array(ref["matrix_R_Pi"])))
        convergence = np.max(abs(matrix-calculate(row,1e-10)))
        assert delta < 1e-9 and convergence < 1e-8 and abs(np.linalg.det(matrix)-1)<1e-10
        out.append(dict(width=row["width_y"],matrix=matrix.tolist(),max_reference_error=delta,
                        tolerance_shift=convergence,determinant=float(np.linalg.det(matrix))))
    print(json.dumps(out,indent=2))
