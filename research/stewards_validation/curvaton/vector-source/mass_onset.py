"""Common linear mass onset for background and long-wave curvaton response."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent
U, MU, S = 1000., 1/3, .02
ALPHA = .5 + np.arctan(U)/np.pi
BETA = 3/(2*np.pi*U)  # plateau derivative in units of matched H0


def transfer(end, tol, zero_mass=False):
    def rhs(t, pair):
        x,v = pair.reshape(2,-1)
        turn = min(1.,t)
        smooth = turn**3*(10-15*turn+6*turn**2)
        mass2 = 0. if zero_mass else MU**2*smooth
        return np.array([v,-3*v/(1+2*t)-mass2*x]).ravel()
    def evolve(y):
        run = solve_ivp(rhs,(0.,end),np.asarray(y).ravel(),method="DOP853",rtol=tol,atol=tol*.01)
        assert run.success
        return run.y[:,-1].reshape(2,-1)
    mat = evolve(np.eye(2))
    initial = np.array([ALPHA,BETA])
    np.testing.assert_allclose(evolve(initial)[:,0],mat@initial,rtol=1e-8,atol=1e-10)
    np.testing.assert_allclose(np.linalg.det(mat),(1+2*end)**-1.5,rtol=2e-8)
    return mat


def energy_readout(mat):
    output = np.diag([1.,1/MU]) @ mat
    b = output[:,0]
    row = b @ output / np.linalg.norm(b)
    g = row @ [ALPHA,BETA]
    def amplitude(epsilon):
        return np.linalg.norm(output @ (np.array([S,0])+epsilon*np.array([ALPHA,BETA])))
    fd = (amplitude(1e-6)-amplitude(-1e-6))/2e-6
    np.testing.assert_allclose(g,fd,rtol=1e-8)
    return row, g


def main():
    target = json.loads((ROOT/'dust-bounce-transfer.json').read_text())['required_post_plateau_gain_at_example']
    checks = []
    for end in (1.,15.):
        mat = transfer(end,2e-11)
        fine = transfer(end,2e-12)
        row,g = energy_readout(mat)
        free = transfer(end,2e-11,zero_mass=True)
        np.testing.assert_allclose(free,[[1.,1-1/np.sqrt(1+2*end)],[0.,(1+2*end)**-1.5]],atol=1e-10)
        checks.append(dict(tau=end,m_over_H=MU*(1+2*end),energy_background=S*row[0],
            energy_gain_background=row[0],entropy_gain=g,relative_fractional_gain=g/row[0],
            energy_row=row.tolist(),fundamental=mat.tolist(),determinant=float(np.linalg.det(mat)),
            tolerance_change=float(np.max(abs(mat-fine)))))
    return dict(t_exit_over_tb=U,plateau_position=ALPHA,plateau_velocity_over_H0=BETA,
        required_abs_gain=target,required_row2_range_if_background_preserved=[
            (-target-ALPHA)/BETA,(target-ALPHA)/BETA],
        hypothetical_retuned_initial_s_if_gain_common=S/target,checks=checks)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
