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

            def evolution(phi, vector):
                _, y, _, _, f = local(phi)
                q, p, r, s = vector
                return np.array([omega*p, -f*q/omega, omega*s, -f*r/omega])/y

            inferred = {}
            for label, q0, real_slope, imag_slope in (
                ("canonical_instantaneous", 1., 0., -1.),
                ("canonical_wkb", 1., -omega_dot/(2*omega**2), -1.),
                ("archived_principal_pair_normalized", math.sqrt(omega/principal), 1.5*H/omega, -principal/omega),
            ):
                trace = solve_ivp(evolution, (start,end), [q0, q0*real_slope, 0., q0*imag_slope],
                                  method=method, rtol=1e-10, atol=1e-12)
                if not trace.success:
                    raise RuntimeError(trace.message)
                q, p, r, s = trace.y[:, -1]
                normalized_amplitude = abs(complex(q,r)) / math.sqrt(2*omega) * math.exp(-1.5 * local(end)[2])
                inferred[label] = {"exit_amplitude": normalized_amplitude,
                                   "wronskian_error": float(abs(q*s-r*p+1))}
            items.append({**row, "status": "computed", "principal_to_canonical_frequency": principal/omega,
                          "adiabaticity": abs(omega_dot)/omega**2, "values": inferred})
    return {"method": method, "width": width, "cases": items}


if __name__ == "__main__":
    print(json.dumps([solve(method,width) for method in ("DOP853","Radau")
                      for width in (.01,.02)], indent=2, allow_nan=False))
