"""Evolve the constrained quadratic system through the local crossing windows."""
import itertools
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp

from audit import bridge_background, parse_archive


def constrained_flow(background, axis, center, mode, angle, adm):
    centered = background(center)
    momentum = mode * np.exp(-axis(center))
    phase_scale = np.exp(3*centered["alpha"]) * max(momentum, abs(centered["H"]), abs(centered["shear"]))
    identity = np.eye(6)

    def scales(phi, state):
        axial = axis(phi)
        return np.array([(3*state["alpha"]-axial)/2, axial])

    comoving = momentum * np.array([np.sin(angle), np.cos(angle)]) * np.exp(scales(center, centered))

    def local(phi):
        state = background(phi)
        physical = comoving * np.exp(-scales(phi, state))
        k = np.linalg.norm(physical)
        direction = np.array([physical[0]/k, 0., physical[1]/k])
        x = state["y"]**2/2
        linear, quadratic = state["A"]*x, state["B"]*x*x
        material = (linear+quadratic-state["U"], linear+2*quadratic, linear+6*quadratic,
                    state["F"], state["G"])
        volume = np.exp(3*state["alpha"])
        hessian = adm.quadratic_adm_matrix(
            state["H"], state["shear"], direction, k*k, state["b"], material,
            derivative_scale=max(k, abs(state["H"]), abs(state["shear"])),
        )
        shifted = identity.copy()
        mixed = hessian[3:6, :3]
        shifted[3:, :3] = (mixed+mixed.T) * volume/(2*phase_scale)
        sources = np.concatenate((-hessian[3:, :3], np.eye(7,3)*phase_scale/volume), axis=1)
        constraints = np.linalg.solve(hessian[3:, 3:], sources)
        full = np.vstack((np.eye(3,6), constraints))
        generator = np.vstack((full[3:6], hessian[:3] @ full * volume/phase_scale)) / state["y"]
        return generator, shifted, constraints[3], direction

    return local


def transfer(background, axis, center, mode, angle, method, refinement, adm, *,
             half_window=.001, shifted_momenta=True):
    initial, final = center - half_window, center + half_window
    identity = np.eye(6)
    local = constrained_flow(background, axis, center, mode, angle, adm)

    def flow(phi, flat):
        return (local(phi)[0] @ flat.reshape(6,6)).ravel()

    def jacobian(phi, _flat):
        return np.kron(local(phi)[0], identity)

    options = {"jac": jacobian} if method == "Radau" else {}
    evolved = solve_ivp(flow, (initial,final), identity.ravel(), method=method,
                        rtol=3e-10/refinement**2, atol=1e-11/refinement**2,
                        max_step=(final-initial)/(12*refinement), **options)
    if not evolved.success:
        raise RuntimeError("Constrained transfer did not converge")
    raw = evolved.y[:,-1].reshape(6,6)
    initial_map = local(initial)[1] if shifted_momenta else identity
    matrix = np.linalg.solve(local(final)[1], raw @ initial_map)
    defect = np.max(np.abs(matrix.T @ adm.J6 @ matrix-adm.J6))
    odd_mixing = np.max(np.abs(matrix[np.ix_([0,1,3,4],[2,5])]))
    if defect >= 2e-6 or odd_mixing >= 1e-9:
        raise ValueError("Local transfer failed the archived symplectic or parity check")
    return {"scalar_from_unit_even_tensor":float(matrix[0,1]),
            "symplectic_defect":float(defect), "odd_to_even_max":float(odd_mixing)}


if __name__ == "__main__":
    archive = parse_archive(__doc__)
    sys.path.insert(0, str(archive))
    import oblique_dhost as adm

    angular = json.loads(Path(__file__).with_name("angular-receipt.json").read_text())
    crossings = {(row["solver"],row["width"]): row["crossings"] for row in angular}
    results = []
    for method, width in itertools.product(("DOP853","Radau"), (.01,.02)):
        background, axis, _, _, _, _, k = bridge_background(archive,method,width)
        for branch, record in enumerate(crossings[method,width]):
            center = record["phi_spin_0"]
            for multiplier in (1,3):
                results.append({
                    "method":method,"width":width,"branch":branch,"mode":multiplier,"center":center,
                    "oblique": [transfer(background,axis,center,multiplier*k,np.pi/4,method,r,adm)
                                for r in (1,2)],
                    "axial_reference": transfer(background,axis,center,multiplier*k,0.,method,1,adm),
                })
        print(f"Completed {method} width {width}",file=sys.stderr,flush=True)
    print(json.dumps(results,indent=2,allow_nan=False))
