"""Check the static relaxation hierarchy against its viscous limit."""
import json
import numpy as np

from kinetic import hierarchy

rows = []
for k_tau in (.005,.18,.57):
    def apply(state):
        return np.r_[-4*state[1]/3,state[0]/4-state[2]/2,
                     hierarchy(state[2:],state[1],1,1/k_tau)]

    operator = np.column_stack([apply(basis) for basis in np.eye(31)])
    frequencies = np.linalg.eigvals(operator)
    sound = frequencies[np.argmin(abs(frequencies-1j/np.sqrt(3)))]
    ratio = sound.real/(-2*k_tau/15)
    rows.append(dict(k_tau=k_tau,damping_over_viscous_limit=float(ratio),
                     frequency_over_k=float(sound.imag)))
assert abs(rows[0]["damping_over_viscous_limit"]-1)<1e-5
print(json.dumps(rows,indent=2))
