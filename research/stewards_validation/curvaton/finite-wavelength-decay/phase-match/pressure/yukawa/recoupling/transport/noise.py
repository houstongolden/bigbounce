"""Conservative late stochastic transfer using backward covariance propagation."""
import argparse
import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.linalg import expm
from scipy.optimize import brentq

from kinetic import A, D, HERE, HIDDEN_VISCOSITY, MODEL, REFIT, QS, REFERENCE_T
from plasma import visible_shear
from solve import evolve

REFERENCE = json.loads((HERE/"plasma-results.json").read_text())


def bath_operators(k,h,rv,rf,tv,tf,jv,jf,fuel,d_fuel,
                   p_visible,p_hidden,lmax):
    """Return drift, three covariance sources, and the local canonical covariance."""
    size = lmax+3
    a = np.zeros((size,size))
    b = k/h
    omega = b/np.sqrt(3)
    a[0,1],a[1,0] = -omega,omega
    a[2,3],a[3,2] = -omega,omega
    a[3,4] = -omega/2
    exchange = jv-jf
    a[0,0] += (exchange-1.25*jv)/(h*rv)
    a[0,2] += 1.25*jf/(h*rv)
    a[2,0] += 1.25*jv/(h*rf)
    a[2,2] += (-exchange-fuel-1.25*jf+d_fuel)/(h*rf)
    a[1,1] += (exchange-.75*jv)/(h*rv)
    a[1,3] += .75*jf/(h*rv)
    a[3,1] += .75*jv/(h*rf)
    a[3,3] += (-exchange-fuel-.75*jf)/(h*rf)
    visible_damping = (4/3)*visible_shear(tv)*k*k/(h*tv)
    a[1,1] -= visible_damping

    ell = np.arange(2,lmax+1)
    ids = ell+2
    a[4,3] = b*8/(5*np.sqrt(3))
    a[ids[1:],ids[:-1]] = b*ell[1:]/(2*ell[1:]+1)
    a[ids[:-1],ids[1:]] = -b*(ell[:-1]+1)/(2*ell[:-1]+1)
    hidden_damping = tf/(5*HIDDEN_VISCOSITY*h)+(jv+fuel)/(h*rf)
    a[ids,ids] = -hidden_damping

    canonical = np.r_[p_visible,p_visible,p_hidden,p_hidden,16*p_hidden/(2*ell+1)]
    q_self = np.zeros((2,size,size))
    q_self[0,1,1] = 2*visible_damping*p_visible
    q_self[1,ids,ids] = 2*hidden_damping*canonical[ids]

    # A redistribution of energy or momentum gives equal and opposite
    # physical kicks. L_i = 4 rho_i P_i is proportional to the donor T_i.
    donor_weight = (jv*rv*p_visible+jf*rf*p_hidden)/h
    q_exchange = np.zeros((size,size))
    energy_axis = np.array([-1/rv,1/rf])
    q_exchange[np.ix_([0,2],[0,2])] = 1.25*donor_weight*np.outer(energy_axis,energy_axis)
    q_exchange[np.ix_([1,3],[1,3])] = .75*donor_weight*np.outer(energy_axis,energy_axis)
    return a,np.concatenate([q_self,q_exchange[None]],axis=0),canonical


def equilibrium_control():
    tv = tf = 1.
    rv,rf = 3.,.75
    jv = jf = .2
    a,q,canonical = bath_operators(.12,.01,rv,rf,tv,tf,jv,jf,0.,0.,1/rv,1/rf,18)
    p = np.diag(canonical)
    residual = a@p+p@a.T+q.sum(axis=0)
    np.testing.assert_allclose(residual,0.,atol=4e-13,rtol=0)
    for positions in ([0,2],[1,3]):
        total = np.zeros(a.shape[0])
        total[positions] = [rv,rf]
        np.testing.assert_allclose(q[2]@total,0.,atol=4e-14,rtol=0)
    duration = .35
    response = expm(a*duration)
    analytic = p-response@p@response.T

    def forward(t,state):
        covariance = state.reshape(a.shape)
        return (a@covariance+covariance@a.T+q.sum(axis=0)).ravel()

    measured = solve_ivp(forward,(0.,duration),np.zeros(a.size),rtol=1e-10,atol=1e-13,
                         method="DOP853").y[:,-1].reshape(a.shape)
    np.testing.assert_allclose(measured,analytic,rtol=0,atol=2e-10)
    size = a.shape[0]
    selectors = np.eye(size)[:,[0,2]]
    def backward(t,state):
        response = state[:2*size].reshape(size,2)
        gain = response.T@q.sum(axis=0)@response
        return np.r_[(-a.T@response).ravel(),-gain.ravel()]

    propagated = solve_ivp(backward,(duration,0.),np.r_[selectors.ravel(),np.zeros(4)],
                           rtol=1e-10,atol=1e-13,method="DOP853").y[-4:,-1].reshape(2,2)
    selected = selectors.T@analytic@selectors
    np.testing.assert_allclose(propagated,selected,rtol=0,atol=2e-10)
    return dict(stationarity_max_residual=float(np.max(abs(residual))),
                finite_time_covariance_max_error=float(np.max(abs(measured-analytic))),
                adjoint_covariance_max_error=float(np.max(abs(propagated-selected))))


def history(start_ratio=.1, transport_points=1801):
    trajectory = evolve(MODEL.y,REFIT["exchange"],
                        fermion_degrees=MODEL.degrees,transport_points=transport_points)["transport"]
    n = trajectory["N"]
    h,tv,tf,cond,hid = [PchipInterpolator(n,trajectory[key]) for key in (
        "H_over_m","visible_temperature_over_m","fermion_temperature_over_m",
        "condensate_fraction","hidden_fraction",
    )]
    start = brentq(lambda a:h(a)/D-start_ratio,n[0],n[-1])
    end = n[-1]
    return h,tv,tf,cond,hid,trajectory["exchange_prefactor"],start,end


def covariance(q,coefficients,lmax,tol):
    h,tv,tf,cond,hid,prefactor,start,end = coefficients
    size = lmax+3
    norm = 15/(4*np.pi**4*106.75)*(q/(A*np.exp(end)*tv(end)))**3

    def coefficients_at(n):
        h_n,t_v,t_f = h(n),tv(n),tf(n)
        k = q*np.exp(-n)/A
        rc = cond(n)*h_n*h_n
        rf = hid(n)*h_n*h_n
        rv = h_n*h_n-rc-rf
        jv = prefactor*(t_v/REFERENCE_T)**5
        jf = prefactor*(t_f/REFERENCE_T)**5
        # The threshold correction for the residual condensate is negligible
        # in this interval. Include the local Pauli factor and its derivative.
        z = .25/t_f
        pauli = np.tanh(z)
        fuel = MODEL.width*pauli*rc
        d_fuel = -MODEL.width*(z/4)*(1-pauli*pauli)*rc
        p_v = 15/(4*np.pi**4*106.75)*(k/t_v)**3/norm
        p_f = 15/(4*np.pi**4*MODEL.degrees)*(k/t_f)**3/norm
        return bath_operators(k,h_n,rv,rf,t_v,t_f,jv,jf,fuel,d_fuel,p_v,p_f,lmax)

    # Each column is the backward response from terminal X_visible or X_hidden.
    selectors = np.eye(size)[:,[0,2]]
    start_value = np.r_[selectors.ravel(),np.zeros(12)]

    def adjoint(n,y):
        a,source,_ = coefficients_at(n)
        response = y[:2*size].reshape(size,2)
        gain = response.T @ source @ response
        return np.r_[(-a.T@response).ravel(),-gain.ravel()]

    result = solve_ivp(adjoint,(end,start),start_value,rtol=tol,atol=tol*1e-6,
                       method="DOP853",max_step=.04)
    assert result.success
    state = result.y[:,-1]
    responses = state[:2*size].reshape(size,2)
    _,_,p_initial = coefficients_at(start)
    input_cov = responses.T@(p_initial[:,None]*responses)
    contributions = state[2*size:].reshape(3,2,2)*norm
    zero = contributions.sum(axis=0)
    initialized = zero+input_cov*norm
    assert all(np.linalg.eigvalsh(c)[0]>=-norm*1e-10 for c in [*contributions,zero,initialized])
    fraction = float(hid(end)/(1-cond(end)))
    weights = np.array([1-fraction,fraction])
    return dict(q=q,variance_from_zero=zero.tolist(),
                variance_with_equilibrium_seed=initialized.tolist(),
                source_covariances=contributions.tolist(),visible_rms=float(np.sqrt(zero[0,0])),
                visible_rms_with_seed=float(np.sqrt(initialized[0,0])),
                total_rms=float(np.sqrt(weights@zero@weights)),
                total_rms_with_seed=float(np.sqrt(weights@initialized@weights)),
                correlation=float(zero[0,1]/np.sqrt(zero[0,0]*zero[1,1])),
                hidden_radiation_weight=fraction)


def mode(index):
    q = QS[index]
    coefficients = history()
    run = covariance(q,coefficients,18,1e-8)
    if index==2:
        fine = covariance(q,coefficients,32,1e-9)
        np.testing.assert_allclose(fine["visible_rms"],run["visible_rms"],rtol=2e-4,atol=0)
        np.testing.assert_allclose(fine["total_rms"],run["total_rms"],rtol=2e-4,atol=0)
        run["angular_refinement"] = fine
    return run


def assemble(directory):
    rows = [json.loads((directory/f"{i}.json").read_text()) for i in range(len(QS))]
    np.testing.assert_array_equal([row["q"] for row in rows],QS)
    for i,row in enumerate(rows):
        coherent = REFERENCE["phase_averaged_deterministic_visible_X_rms"][i]
        isolated = REFERENCE["rates"]["transport_gates"][i]["late_isolated_visible_noise_X_rms"]
        row["visible_rms_ratio_to_isolated"] = row["visible_rms"]/isolated
        row["visible_rms_ratio_to_coherent"] = row["visible_rms"]/coherent
    return dict(rows=rows,equilibrium_control=equilibrium_control(),
                covariance_source_order=["visible_internal","hidden_internal","reciprocal_exchange"],
                covariance_observable_order=["visible_density","hidden_density"])


if __name__=="__main__":
    from pathlib import Path
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--index",type=int,choices=range(len(QS)))
    group.add_argument("--assemble",type=Path)
    args = parser.parse_args()
    print(json.dumps(mode(args.index) if args.assemble is None else assemble(args.assemble),
                     indent=2,allow_nan=False))
