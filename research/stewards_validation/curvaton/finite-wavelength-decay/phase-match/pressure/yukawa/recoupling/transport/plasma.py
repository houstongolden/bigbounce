"""Apply a running weak-hypercharge shear estimate to the visible bath."""
import argparse
import json
from math import log, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from active import HERE, MODEL, QS, prepare, run
from kinetic import REFIT
from coefficients import eta_over_s
from kinetic import A, D
from benchmark import units
from solve import G_VISIBLE, MASS, evolve

ACTIVE = json.loads((HERE/"active-results.json").read_text())
M_GEV = MASS*2.435e18
G_TOP = .35830
MT_GEV = 173.34
BETA_Y = 41/6
ENTROPY_COUNT = 2*pi*pi*G_VISIBLE/45
RIGHT_HANDED_FRACTION = 5.25/G_VISIBLE


def hypercharge(t_over_mass):
    scale = pi*t_over_mass*M_GEV/MT_GEV
    return 1/sqrt(1/G_TOP**2-BETA_Y*log(scale)/(8*pi*pi))


def visible_shear(t_over_mass):
    g = hypercharge(t_over_mass)
    return 16/(g**4*log(5/(sqrt(11/6)*g))*ENTROPY_COUNT)


def mode(index):
    q = QS[index]
    prepared = prepare(q)
    central = run(q,prepared,100.,closure="kinetic",visible_eta=visible_shear)
    controls = {}
    if index==1:
        for charge in (.25,.40):
            controls[str(charge)] = run(q,prepared,100.,closure="kinetic",visible_eta=visible_shear,
                                        hidden_eta=eta_over_s(charge))
    if index==2:
        fine = run(q,prepared,100.,closure="kinetic",visible_eta=visible_shear,lmax=32,tol=1e-10)
        np.testing.assert_allclose(central["amplitudes"],fine["amplitudes"],rtol=.003,atol=0)
        controls["angular_refinement"] = fine
    return dict(q=q,central=central,controls=controls)


def rates():
    bg = evolve(MODEL.y,REFIT["exchange"],
                fermion_degrees=MODEL.degrees,transport_points=2401)
    trajectory = bg["transport"]
    n = trajectory["N"]
    h,tv,tf = [PchipInterpolator(n,trajectory[key]) for key in (
        "H_over_m","visible_temperature_over_m","fermion_temperature_over_m"
    )]
    epochs = (100.,10.,1.,.1,.02)
    points = [brentq(lambda a:h(a)/D-epoch,n[0],n[-1]) for epoch in epochs[:-1]] + [n[-1]]
    t_active = np.array([tv(z)*M_GEV for z in np.linspace(points[0],points[-1],1001)])
    assert min(t_active)>160
    samples = [dict(H_over_reference_rate=epoch, visible_temperature_GeV=float(tv(a)*M_GEV),
                    g_y=hypercharge(tv(a)),visible_eta_over_s=visible_shear(tv(a)),
                    hidden_temperature_over_m=float(tf(a))) for epoch,a in zip(epochs,points,strict=True)]
    values = []
    for q in QS:
        k = lambda a: q*np.exp(-a)/A
        damping = lambda a:(2/3)*visible_shear(tv(a))*k(a)**2/(h(a)*tv(a))
        start,end = points[0],points[-1]
        grid = np.linspace(start,end,1601)
        ratios = [visible_shear(tv(a))*max(k(a),h(a))/tv(a) for a in grid]
        # Isolated visible sound with locally equilibrated white noise.
        def local_eq(a):
            return 15/(4*pi**4*G_VISIBLE)*(k(a)/tv(a))**3

        equilibrium = local_eq(end)
        noise = solve_ivp(lambda a,y:2*damping(a)*(local_eq(a)/equilibrium-y),
                          (points[-2],end),[0.],rtol=2e-10,atol=2e-14,method="DOP853")
        assert noise.success
        integrated = solve_ivp(lambda a,y:2*damping(a),(points[-2],end),[0.],
                               rtol=2e-10,atol=2e-14,method="DOP853",dense_output=True)
        assert integrated.success
        final_depth = integrated.y[0,-1]
        def green_integrand(a):
            return 2*damping(a)*local_eq(a)/equilibrium*np.exp(integrated.sol(a)[0]-final_depth)

        check = quad(green_integrand,points[-2],end,epsabs=1e-10)[0]
        np.testing.assert_allclose(check,noise.y[0,-1],rtol=2e-7,atol=0)
        values.append(dict(q=q,max_visible_shear_transport_ratio=float(max(ratios)),
                           late_visible_equilibrium_X_rms=sqrt(equilibrium),
                           late_isolated_visible_noise_X_rms=sqrt(equilibrium*noise.y[0,-1]),
                           max_right_handed_relaxation_proxy=float(5*max(ratios)/RIGHT_HANDED_FRACTION),
                           isolated_visible_exponent_after_point_one=float(quad(damping,points[-2],end,epsabs=1e-8)[0]),
                           isolated_visible_exponent_since_switch=float(quad(damping,start,end,epsabs=1e-8)[0])))
    hidden = []
    t_decay = samples[2]["hidden_temperature_over_m"]
    for e in (.25,.303,.40):
        threshold = e*t_decay
        hidden.append(dict(charge=e,eta_over_s_nll=float(eta_over_s(e)),eta_over_s_ll=float(eta_over_s(e,False)),
                           approximate_pair_threshold_over_vacuum_mass=threshold,
                           hard_pole_phase_space_at_reference_decay=sqrt(max(0,1-threshold**2))))
    return dict(epochs=samples,transport_gates=values,hidden=hidden)


def assemble(directory):
    rows = [json.loads((directory/f"{i}.json").read_text()) for i in range(len(QS))]
    np.testing.assert_array_equal([row["q"] for row in rows],QS)
    x = np.log10(QS)
    amplitude = np.array([row["central"]["amplitudes"] for row in rows])
    ideal = np.array([row["modes"]["ideal"]["amplitudes"] for row in ACTIVE["rows"]])
    logamp = np.log10(amplitude[:,0])
    delta = logamp[1]-np.interp(x[1],x[[0,-1]],logamp[[0,-1]])
    rate_results = rates()
    # q=0 fit for this 5.5-degree bath, with the same initial entropy direction.
    eps = 2e-6
    a,b,c,d = [evolve(MODEL.y,REFIT["exchange"],fermion_degrees=MODEL.degrees,
                       tol=3e-11,offset=i*eps)["final"]["N"] for i in (-2,-1,1,2)]
    zeta = (a-8*b+8*c-d)/(12*eps)
    deterministic = amplitude[:,1]*sqrt(units["As"]/2)/abs(zeta)
    noise_ratio = [gate["late_isolated_visible_noise_X_rms"]/signal
                   for gate,signal in zip(rate_results["transport_gates"],deterministic,strict=True)]
    return dict(rows=rows,rates=rate_results,ratios_to_ideal=(amplitude/ideal).tolist(),
                benchmark_flat_large_scale_As=units["As"],large_scale_response=zeta,
                phase_averaged_deterministic_visible_X_rms=deterministic.tolist(),
                isolated_noise_to_deterministic_rms=noise_ratio,
                interior_excess_percent=float(100*(10**delta-1)),amplitude_order=ACTIVE["amplitude_order"])


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--index",type=int,choices=range(len(QS)))
    group.add_argument("--assemble",type=Path)
    group.add_argument("--rates",action="store_true")
    args = parser.parse_args()
    if args.rates:
        output = rates()
    elif args.assemble is not None:
        output = assemble(args.assemble)
    else:
        output = mode(args.index)
    print(json.dumps(output,indent=2,allow_nan=False))
