"""Reconstruct the equal-quadratic-energy cubic standing-wave phase response."""
import json
import math

import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import RATIOS, background
from tensor_feedback import integrate_feedback


BASIS_PHASES = (0., math.pi/4, -math.pi/4, math.pi/2)
CHECK_PHASES = (math.pi/8, 3*math.pi/8, -math.pi/3)


def quadratures(theta):
    # Pin the pure momentum basis exactly rather than using residual cos(pi/2).
    x,y=math.cos(theta),math.sin(theta)
    return (0. if abs(x)<1e-15 else x,0. if abs(y)<1e-15 else y)


def cubic_row(theta):
    x,y=quadratures(theta)
    return np.array((x**3,x*x*y,x*y*y,y**3))


def maximum_phase(coefs):
    """Maximize |cubic| on the phase circle using stationary points in tan(theta)."""
    n=Polynomial(coefs)
    t=Polynomial((0.,1.))
    derivative=(1+t*t)*n.deriv()-3*t*n
    angles=[math.pi/2]+[math.atan(root.real) for root in derivative.roots() if abs(root.imag)<1e-9]
    return max(({"theta_over_pi":theta/math.pi,"coefficient":float(cubic_row(theta)@coefs)}
                for theta in angles),key=lambda row:abs(row["coefficient"]))


def run_scan():
    left=brentq(lambda p:matter(p)[0]-1,-.12,0)
    right=brentq(lambda p:matter(p)[0]-1,0,.16)
    def fraction(seed):
        h,y,s,_,_=integrate(seed)(left)
        return 3*s*s/density(left,h,y)
    seed=brentq(lambda s:fraction(s)-.01,0,1e-5,xtol=5e-17)
    sol,axis=background(seed,5e-13)
    F_in=local_terms(sol,axis,left,COEFFICIENTS["x3"])[4]
    interpolation=np.stack([cubic_row(theta) for theta in BASIS_PHASES])
    cases=[]
    for ratio in RATIOS:
        pivot=math.sqrt(F_in)*ratio
        def evaluate(theta,method="DOP853",rtol=2e-12,scale=1., zero_cubic_velocity=False):
            x,y=quadratures(theta)
            run=integrate_feedback(sol,axis,left,right,ratio,method,rtol,(scale*x,scale*pivot*y),zero_cubic_velocity)
            exit=np.array(run["exit"])
            return exit[[8,6,9,7]],run["max_scaled_source_replay_error"]

        at_basis=[evaluate(theta) for theta in BASIS_PHASES]
        observed=np.array([value for value,_ in at_basis])
        coefficients=np.linalg.solve(interpolation,observed)
        check_rows=[]
        for theta in CHECK_PHASES:
            exact,replay=evaluate(theta)
            predicted=cubic_row(theta)@coefficients
            check_rows.append({"theta_over_pi":theta/math.pi,"exit":exact.tolist(),
                               "predicted":predicted.tolist(),
                               "absolute_delta":abs(exact-predicted).tolist(),"source_replay_error":replay})
        doubled_half,scaled_replay=evaluate(math.pi/4,scale=.5)
        scaling_residual=abs(8*doubled_half-observed[1])
        independent,independent_replay=evaluate(math.pi/2,method="Radau",rtol=7e-13)
        solver_change=abs(independent-observed[-1])
        max_error=np.max([row["absolute_delta"] for row in check_rows],axis=0)
        scale=np.max(abs(observed),axis=0)
        assert np.all(max_error<1e-7*scale+1e-21)
        assert np.all(scaling_residual<1e-7*scale+1e-21)
        assert np.all(solver_change<1e-7*scale+1e-21)
        antinode=coefficients[:,0]+coefficients[:,1]
        alternative=None
        if ratio==RATIOS[-1]:
            alternative=[{"theta_over_pi":theta/math.pi,
                          "zero_cubic_coordinate_velocity_exit":evaluate(theta,zero_cubic_velocity=True)[0].tolist()}
                         for theta in (0.,math.pi/2)]
        cases.append({"entry_ratio":ratio,"incoming_momentum_per_unit_velocity_quadrature":pivot,
                      "coefficients":coefficients.tolist(),"zero_velocity_exit":observed[0].tolist(),
                      "pure_velocity_exit":observed[-1].tolist(),"check_phases":check_rows,
                      "max_interpolation_error":max_error.tolist(),"cubic_rescaling_error":scaling_residual.tolist(),
                      "pure_velocity_solver_change":solver_change.tolist(),
                      "max_source_replay_error":max([replay for _,replay in at_basis] +
                                                    [row["source_replay_error"] for row in check_rows]+
                                                    [scaled_replay,independent_replay]),
                      "alternative_boundary_check":alternative,
                      "outgoing_antinode_maximum":maximum_phase(antinode),
                      "outgoing_fundamental_maximum":maximum_phase(coefficients[:,0]),
                      "outgoing_third_harmonic_maximum":maximum_phase(coefficients[:,1])})
    return {"basis_columns":["x^3","x^2 y","x y^2","y^3"],
            "observables":["fundamental_amplitude","third_harmonic_amplitude",
                           "fundamental_momentum","third_harmonic_momentum"],
            "incoming_shear_fraction":fraction(seed),"cases":cases}


if __name__=="__main__":
    print(json.dumps(run_scan(),indent=2,allow_nan=False))
