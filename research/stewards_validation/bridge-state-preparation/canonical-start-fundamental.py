"""Finite-clock linear initialization check on BigBounce's archived smooth bridge."""
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
source = Path(__file__).parent / "research/stewards_validation/bianchi-dhost-axial"
sys.path.insert(0, str(source))
from canonical_exterior_screen import RESCALED_CUT
from smooth_exterior_bridge import axial_log_scale, legs, make_bridge
data = json.loads((source / "tensor-state-transport.json").read_text())
starts = (-7., -6., -5.1)
end = data["exit_phi"]
reference_k = data["fixed_k"]


def solve(method, width):
    seed, exterior, interior, axis = legs(method, early=starts[0])
    left, right = RESCALED_CUT-width, RESCALED_CUT+width
    sample, _ = make_bridge(seed, exterior, interior, left, right, method)
    log_axis = axial_log_scale(sample, axis(right), right, starts[0] -.005, end, method)
    items = []
    for multiplier in (1, 3):
        def local(phi):
            state = sample(phi)
            H = state["H"]
            K = multiplier * reference_k * math.exp(-log_axis(phi))
            principal = math.sqrt(state["F"]) * K
            return principal, state["y"], state["alpha"], H, principal**2 - 1.5 * state["dH"] - 2.25 * H**2
        ref = math.sqrt(local(starts[0])[-1])
        def generator(phi, state):
            _, y, _, _, frequency_squared = local(phi)
            a,b,c,d = state
            return np.array([ref*c,ref*d,-frequency_squared*a/ref,-frequency_squared*b/ref])/y
        propagator = solve_ivp(generator, (starts[0],end), np.eye(2).ravel(), method=method,
                             rtol=1e-10, atol=1e-12, dense_output=True)
        if not propagator.success:
            raise RuntimeError(propagator.message)
        at_exit = propagator.y[:, -1].reshape(2,2)
        for start in starts:
            principal, velocity, alpha, H, frequency_squared = local(start)
            row = {"start": start, "mode": multiplier, "frequency_squared": frequency_squared}
            if frequency_squared <= 0 or velocity <= 0:
                items.append({**row, "status": "no real positive-frequency data"})
                continue
            omega = math.sqrt(frequency_squared)
            step = .001
            fm2, fm1, fp1, fp2 = [local(start + m * step)[-1] for m in (-2,-1,1,2)]
            omega_dot = velocity * (fm2 - 8 * fm1 + 8 * fp1 - fp2) / (24 * omega * step)

            start_matrix = propagator.sol(start).reshape(2,2)
            if abs(np.linalg.det(start_matrix) - 1) > 1e-5:
                raise ValueError("Normalization of the shared fundamental matrix is unreliable")
            transfer = np.linalg.solve(start_matrix.T, at_exit.T).T
            inferred = {}
            for label, q_initial, p_initial in (
                ("canonical_instantaneous", 1/math.sqrt(2*omega), -1j*omega/math.sqrt(2*omega)),
                ("canonical_wkb", 1/math.sqrt(2*omega), (-omega_dot/(2*omega)-1j*omega)/math.sqrt(2*omega)),
                ("archived_principal_pair_normalized", 1/math.sqrt(2*principal),
                 (1.5*H-1j*principal)/math.sqrt(2*principal)),
            ):
                q,p_scaled = transfer @ [q_initial,p_initial/ref]
                p = ref*p_scaled
                inferred[label] = {"exit_amplitude": abs(q) * math.exp(-1.5*local(end)[2]),
                                   "wronskian_error": float(abs(2*(q.conjugate()*p).imag+1))}
            items.append({**row, "status": "computed", "principal_to_canonical_frequency": principal/omega,
                          "adiabaticity": abs(omega_dot)/omega**2, "values": inferred})
    return {"method": method, "width": width, "cases": items}


if __name__ == "__main__":
    cases = []
    for method in ("DOP853", "Radau"):
        for width in (.01, .02):
            cases.append(solve(method,width))
            print(f"Completed {method}, width {width}", file=sys.stderr, flush=True)
    print(json.dumps(cases, indent=2, allow_nan=False))
