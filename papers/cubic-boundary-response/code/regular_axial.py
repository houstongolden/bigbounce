"""Regular Hamiltonian transfer of axial Case 1 DHOST perturbations."""


from scipy.integrate import solve_ivp

from axial_dhost import PHI_RANGE, integrate


def background(s_b, rtol):
    sol = integrate(s_b, rtol=rtol)

    def axis_rate(phi, _axis_log):
        h,y,s,_,_ = sol(phi)
        return [(h+2*s)/y]

    axes = [solve_ivp(axis_rate,(0.,edge),[0.],method="DOP853",
                     rtol=rtol,atol=rtol/50,dense_output=True) for edge in PHI_RANGE]
    assert all(trace.success for trace in axes)
    return sol, lambda phi: float(axes[int(phi>=0)].sol(phi)[0])
