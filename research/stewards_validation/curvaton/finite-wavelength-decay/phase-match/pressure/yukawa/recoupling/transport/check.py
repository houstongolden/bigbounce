"""Transport and sound-damping diagnostics on fixed recoupling histories."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, simpson
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from perturbations import A, BACKGROUND, D, G_VISIBLE, REFERENCE_T, SELECTED
from solve import evolve

QS = [.0003,.009486832980505141,.03]
DEGREES_U1 = 5.5
EPOCHS = [10.,1.,.1,.02]
GATE = .1


def eta_over_s(charge,nll=True):
    logarithm = np.log((5.007*np.sqrt(3) if nll else 1)/charge)
    return 188.38/(charge**4*logarithm)/(2*np.pi**2*DEGREES_U1/45)


def analyze(trace):
    n = trace["N"]
    h,tv,tf,cond,hid = (PchipInterpolator(n,trace[key]) for key in (
        "H_over_m","visible_temperature_over_m","fermion_temperature_over_m","condensate_fraction","hidden_fraction"
    ))
    epochs = [brentq(lambda e:h(e)-target*D,n[0],n[-1]) for target in EPOCHS[:-1]]+[n[-1]]
    active = np.linspace(epochs[0],epochs[-1],1001)
    tail = np.linspace(epochs[-2],epochs[-1],1001)
    result = []
    for q in QS:
        k = lambda e: q*np.exp(-e)/A
        unit_viscosity = lambda e,temp: (2/3)*k(e)**2/(h(e)*temp(e))
        attenuations = [quad(unit_viscosity,tail[0],tail[-1],args=(temp,),epsabs=1e-10)[0] for temp in (tv,tf)]
        for temp,expected in zip((tv,tf),attenuations,strict=True):
            discrete = simpson(unit_viscosity(tail,temp),x=tail)
            np.testing.assert_allclose(discrete,expected,rtol=2e-7,atol=0)
        rows = []
        for target,e in zip(EPOCHS,epochs,strict=True):
            rr = h(e)**2
            rhof = hid(e)*rr
            rhov = (1-cond(e)-hid(e))*rr
            jv = trace["exchange_prefactor"]*(tv(e)/REFERENCE_T)**5
            jf = trace["exchange_prefactor"]*(tf(e)/REFERENCE_T)**5
            relaxation = 1.25*(jv/rhov+jf/rhof)
            rows.append(dict(
                H_over_reference_width=target,N=float(e), k_over_aH=float(k(e)/h(e)),
                k_over_aT_visible=float(k(e)/tv(e)), k_over_aT_hidden=float(k(e)/tf(e)),
                heat_relaxation_over_acoustic_frequency=float(np.sqrt(3)*relaxation/k(e)),
                visible_temperature_over_m=float(tv(e)),hidden_temperature_over_m=float(tf(e)),
                condensate_fraction=float(cond(e)),hidden_fraction=float(hid(e)),
            ))
        floors = [np.maximum(k(active),h(active))/temp(active) for temp in (tv,tf)]
        budgets = [GATE/np.max(floor) for floor in floors]
        hidden_local_tail = max(np.maximum(k(tail),h(tail))/tf(tail))
        scan = []
        for charge in (.1,.2,.303,.5):
            viscosity = eta_over_s(charge)
            kn_active = viscosity*np.max(floors[1])
            kn_tail = viscosity*hidden_local_tail
            tau = viscosity*attenuations[1]
            scan.append(dict(
                gauge_coupling=charge,eta_over_s=float(viscosity),
                eta_over_s_leading_log=float(eta_over_s(charge,nll=False)),
                max_hidden_transport_ratio_since_10_widths=float(kn_active),
                max_hidden_transport_ratio_on_late_interval=float(kn_tail),
                isolated_hidden_amplitude_exponent_if_valid=float(tau) if kn_tail<=GATE else None,
                approximate_hard_fermion_pair_threshold_at_reference_decay=float(charge*tf(epochs[1])),
            ))
        result.append(dict(
            q=q,epochs=rows,
            eta_over_s_limit_for_local_gate_both_baths=[float(b) for b in budgets],
            eta_over_s_limit_for_ten_percent_isolated_late_attenuation=[float(-np.log(.9)/a) for a in attenuations],
            isolated_late_exponent_per_unit_eta_over_s=[float(a) for a in attenuations],
            u1_hidden_scan=scan,
        ))
    return result


def main():
    target = BACKGROUND["reference_N"]
    exchange = SELECTED["exchange"]
    fit = brentq(lambda factor: evolve(
        SELECTED["y"]*factor,exchange,fermion_degrees=DEGREES_U1
    )["final"]["N"]-target,.7,1.5,xtol=2e-10)
    common = dict(y=SELECTED["y"]*fit,exchange=exchange,fermion_degrees=DEGREES_U1)
    gauge = evolve(**common,transport_points=1201)
    coarse = analyze(gauge.pop("transport"))
    refined = evolve(**common,transport_points=2401,tol=3e-11)
    fine = analyze(refined.pop("transport"))
    for left,right in zip(coarse,fine,strict=True):
        for key in ("eta_over_s_limit_for_local_gate_both_baths",
                    "eta_over_s_limit_for_ten_percent_isolated_late_attenuation"):
            np.testing.assert_allclose(left[key],right[key],rtol=2e-5,atol=0)
    assert abs(gauge["final"]["N"]-target)<1e-8
    reference = evolve(SELECTED["y"],exchange,transport_points=1201)
    prior = analyze(reference.pop("transport"))
    for row in prior:
        del row["u1_hidden_scan"]
    print(json.dumps(dict(reference_fermion_only=reference,reference_diagnostics=prior,
                          gauge_boson_background=gauge,gauge_diagnostics=coarse,
                          hidden_reference_charge=.303,diagnostic_viscosity_order=["visible","hidden"]),
                     indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
