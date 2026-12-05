"""Three-component stochastic covariance during the active decay interval."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from kinetic import A, BETA, MODEL, QS, REFERENCE_T, WEIGHT
from noise import HERE, REFERENCE, bath_operators, history
from plasma import visible_shear
from solve import MASS

LATE = json.loads((HERE/"noise-results.json").read_text())
THERMODYNAMIC_COEFFICIENT = 15/(4*np.pi**4)


def counting_ratio(pauli):
    """Gross forward-plus-inverse count divided by net decay rate."""
    return (1+pauli**2)/(2*pauli)


def decay_axis(size,c,rf):
    axis = np.zeros(size)
    axis[-2],axis[2] = -1/c,1/(4*rf)
    np.testing.assert_allclose(c*axis[-2]+4*rf*axis[2],0.,atol=4e-16,rtol=0)
    return axis


def source_gain(response,reservoir,kick,magnitude,pauli):
    propagated = response[:-2].T@reservoir@response[:-2]
    terminal_kick = response.T@kick
    net = magnitude*np.outer(terminal_kick,terminal_kick)
    gross = counting_ratio(pauli)*net
    return np.concatenate((propagated,net[None],gross[None]),axis=0)


def control():
    np.testing.assert_allclose(counting_ratio(1.),1.,atol=0,rtol=0)
    axis = decay_axis(8,.23,.17)
    np.testing.assert_allclose(np.outer(axis,axis) @ [0.,0.,.68,0.,0.,0.,.23,0.],
                               np.zeros(8),atol=5e-15,rtol=0)
    # Nonzero initial response propagates without creating variance when Q=0.
    response = np.eye(8)[:,[2,6]]
    np.testing.assert_array_equal(source_gain(response,np.zeros((3,6,6)),axis,0.,.5),
                                  np.zeros((5,2,2)))
    return dict(vacuum_count_ratio=1.,no_source_covariance=0.)


def covariance(q,profile,lmax,tol,metric=False):
    h,tv,tf,cond,hidden,prefactor,start,end = profile
    size = lmax+5
    norm = THERMODYNAMIC_COEFFICIENT/106.75*(q/(A*np.exp(end)*tv(end)))**3
    # Unit coherent parent rest energy in the dimensionless density convention.
    count_coefficient = MASS**2/(6*np.pi**2*norm)

    def operators(n):
        h_n,t_v,t_f = h(n),tv(n),tf(n)
        k = q*np.exp(-n)/A
        b = k/h_n
        h2 = h_n*h_n
        c,rf = cond(n)*h2,hidden(n)*h2
        rv = h2-c-rf
        jv,jf = prefactor*(t_v/REFERENCE_T)**5,prefactor*(t_f/REFERENCE_T)**5
        z = .25/t_f
        pauli = np.tanh(z)
        allowed = np.maximum(0.,1-BETA*c)
        root = np.sqrt(allowed)
        shape = WEIGHT@(allowed*root)
        rate = MODEL.width*pauli*shape
        derivative_c = -1.5*MODEL.width*pauli*c*(WEIGHT@(BETA*root))
        derivative_f = -MODEL.width*(z/4)*(1-pauli*pauli)*shape
        fuel = rate*c
        p_v = THERMODYNAMIC_COEFFICIENT/106.75*(k/t_v)**3/norm
        p_f = THERMODYNAMIC_COEFFICIENT/MODEL.degrees*(k/t_f)**3/norm
        a_rad,q_rad,canonical = bath_operators(k,h_n,rv,rf,t_v,t_f,jv,jf,fuel,c*derivative_f,
                                              p_v,p_f,lmax)
        a = np.zeros((size,size))
        a[:-2,:-2] = a_rad
        d = rate/h_n
        pressure = k*k/(4+k*k)
        velocity_pressure = pressure*(3+d)/b
        a[-2,2] = -4*derivative_f/h_n
        a[-2,-2] = -(3+d)*pressure-derivative_c/h_n
        a[-2,-1] = -b-(3+d)*velocity_pressure
        a[-1,-2] = b*pressure
        a[-1,-1] = -1+b*velocity_pressure
        a[2,-2] = c*(rate*(1+pressure)+derivative_c)/(4*h_n*rf)
        a[2,-1] = fuel*velocity_pressure/(4*h_n*rf)
        a[3,-1] = .75*fuel/(np.sqrt(3)*h_n*rf)

        if metric:
            # In the metric check the state stores delta_r/4-Phi and
            # delta_c-3 Phi, so explicit time derivatives of Phi cancel.
            # Solve the Hamiltonian constraint for the Newtonian Phi.
            phi = np.zeros(size)
            phi[[0,1,2,3,-2,-1]] = [
                6*rv,6*np.sqrt(3)*rv/b,6*rf,6*np.sqrt(3)*rf/b,1.5*c,4.5*c/b,
            ]
            phi /= -(k*k+1.5*(3*c+4*(rv+rf)))
            psi = phi.copy()
            psi[1] -= 8*np.sqrt(3)*rv*visible_shear(t_v)/(k*t_v)
            psi[4] -= 3*rf/(k*k)
            density_shift = np.zeros(size)
            density_shift[[0,2,-2]] = [1.,1.,3.]
            lapse = np.zeros(size)
            lapse[[0,1,2,3,-2,-1]] = [
                -(jv-jf)/(4*rv*h_n),b/np.sqrt(3),
                (jv-jf+fuel)/(4*rf*h_n),b/np.sqrt(3),-d,b,
            ]
            a += np.outer(a@density_shift,phi)+np.outer(lapse,psi)

        # The source variance is quantum energy times deposited energy density
        # per volume. Fourier conversion produces (k/m)^3 (m/M)^2/(6 pi^2).
        axis = np.zeros(size)
        axis[-2],axis[2] = -1/c,1/(4*rf)
        magnitude = count_coefficient*k**3*fuel/h_n
        return a,q_rad,np.r_[canonical,0.,0.],axis,magnitude,pauli

    selector = np.eye(size)[:,[0,2]]
    initial = np.r_[selector.ravel(),np.zeros(20)]

    def adjoint(n,y):
        a,reservoir,_,kick,magnitude,pauli = operators(n)
        response = y[:2*size].reshape(size,2)
        gain = source_gain(response,reservoir,kick,magnitude,pauli)
        return np.r_[(-a.T@response).ravel(),-gain.ravel()]

    result = solve_ivp(adjoint,(end,start),initial,rtol=tol,atol=tol*1e-6,
                       method="DOP853",max_step=.04)
    assert result.success
    state = result.y[:,-1]
    responses = state[:2*size].reshape(size,2)
    _,_,canonical,_,_,_ = operators(start)
    seed = responses.T@(canonical[:,None]*responses)*norm
    sources = state[2*size:].reshape(5,2,2)*norm
    reservoirs = sources[:3].sum(axis=0)
    net,gross = reservoirs+sources[3],reservoirs+sources[4]
    for p in [*sources,reservoirs,net,gross,seed]:
        assert np.linalg.eigvalsh(p)[0]>=-norm*1e-10
    hidden_end = float(hidden(end)/(1-cond(end)))
    weight = np.array([1-hidden_end,hidden_end])

    def summary(cov):
        return dict(visible_rms=float(np.sqrt(cov[0,0])),
                    total_rms=float(np.sqrt(weight@cov@weight)),
                    correlation=float(cov[0,1]/np.sqrt(cov[0,0]*cov[1,1])))

    return dict(visible_and_hidden_covariances=sources.tolist(),reservoirs_only=summary(reservoirs),
                net_count=summary(net),gross_count=summary(gross),gross_count_with_seed=summary(gross+seed),
                gross_poisson_share_of_visible_variance=float(sources[4,0,0]/gross[0,0]),
                net_poisson_share_of_visible_variance=float(sources[3,0,0]/net[0,0]),
                gross_poisson_share_of_total_variance=float((weight@sources[4]@weight)/(weight@gross@weight)),
                minimum_k_over_aH=float(min(q*np.exp(-n)/(A*h(n)) for n in np.linspace(start,end,401))))


def mode(index):
    q = QS[index]
    profile = history(100.,2401)
    central = covariance(q,profile,18,1e-8)
    checks = {}
    if index==0:
        checks["metric_drift"] = covariance(q,profile,18,1e-8,metric=True)
    if index==1:
        checks["earlier_switch"] = covariance(q,history(300.,2401),18,1e-8)
    if index==2:
        fine = covariance(q,profile,32,1e-9)
        for key in ("visible_rms","total_rms"):
            np.testing.assert_allclose(fine["gross_count"][key],central["gross_count"][key],rtol=3e-4,atol=0)
        checks["angular_refinement"] = fine
    return dict(q=q,central=central,checks=checks)


def assemble(directory):
    rows = [json.loads((directory/f"{i}.json").read_text()) for i in range(len(QS))]
    np.testing.assert_array_equal([row["q"] for row in rows],QS)
    for index,row in enumerate(rows):
        rms = row["central"]["gross_count"]["visible_rms"]
        coherent = REFERENCE["phase_averaged_deterministic_visible_X_rms"][index]
        row["gross_visible_ratio_to_late_reservoir_noise"] = rms/LATE["rows"][index]["visible_rms"]
        row["gross_visible_ratio_to_coherent"] = rms/coherent
    return dict(rows=rows,controls=control(),
                covariance_source_order=["visible_internal","hidden_internal_and_reseeding",
                                         "reciprocal_bath_exchange","net_decay_counts","gross_decay_counts"])


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--index",type=int,choices=range(len(QS)))
    group.add_argument("--assemble",type=Path)
    args = parser.parse_args()
    print(json.dumps(mode(args.index) if args.assemble is None else assemble(args.assemble),
                     indent=2,allow_nan=False))
