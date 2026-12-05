"""Late matched continuation with shear stress and a massless hierarchy."""
import json
from math import exp, sqrt, tanh
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre, spherical_jn

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from perturbations import A, Bath, D, G_VISIBLE, REFERENCE, REFERENCE_T, TEMP_NORM, averaged, exchange, initial, onset, resolved
from coefficients import DEGREES_U1, QS, eta_over_s

INPUT = json.loads((HERE/"results.json").read_text())
REFIT = INPUT["gauge_boson_background"]
FRACTION = DEGREES_U1/(G_VISIBLE+DEGREES_U1)
MODEL = Bath(REFIT["y"],REFIT["vacuum_width_over_m"],
             REFIT["exchange"]*D*REFERENCE["decay_radiation_density_over_3Mp2m2"]*FRACTION*(1-FRACTION)*.8,
             DEGREES_U1)
HIDDEN_VISCOSITY = eta_over_s(INPUT["hidden_reference_charge"])
NODES, WEIGHTS = roots_legendre(48)
ANGLE = np.pi*(NODES+1)/4
WEIGHT = WEIGHTS*np.sin(ANGLE)**2
BETA = 6*MODEL.phase_coefficient*np.cos(ANGLE)**2


def hierarchy(moments,velocity,b,loss):
    ell = np.arange(2,moments.size+2)
    previous = np.r_[4*velocity/3,moments[:-1]]
    following = np.r_[moments[1:],0.]
    return b*(ell*previous-(ell+1)*following)/(2*ell+1)-loss*moments


def test_hierarchy():
    # Initially isotropic collisionless plane wave: F_l = j_l(k eta).
    def rhs(x,y):
        return np.r_[-4*y[1]/3,y[0]/4-y[2]/2,hierarchy(y[2:],y[1],1.,0.)]

    y = np.zeros(25)
    y[0] = 1.
    result = solve_ivp(rhs,(0,4),y,rtol=1e-11,atol=1e-14,method="DOP853").y[:,-1]
    expected = spherical_jn(np.arange(len(y)),4)
    result[1] *= 4/3
    np.testing.assert_allclose(result,expected,rtol=0,atol=3e-12)
    return float(max(abs(result-expected)))


def setup(q):
    field = onset(q,initial(q))
    runs = []
    for direction in (field.real,field.imag):
        scale = max(abs(direction))
        early,_ = resolved(q,direction/scale,200,0.,MODEL)
        late,_ = averaged(q,early,200,1e-9,0.,.1,MODEL)
        n = late.t_events[0][0]
        state = late.y_events[0][0].copy()
        b = q/(A*exp(n)*.1*D)
        state[[4,6,8]] *= b
        runs.append((scale,n,state,early))
    return runs


def continue_mode(q,n0,start,*,closure="ideal",visible_eta=0.,lmax=18,tol=1e-8,stationary_seed=False,epoch_samples=(),
                  hidden_eta=HIDDEN_VISCOSITY):
    count = lmax-1 if closure=="kinetic" else 0
    varying_viscosity = callable(visible_eta)

    def rhs(n,z):
        lc,lv,lf,dc,vc,dv,vv,df,vf,phi = z[:10]
        c,rv,rf = exp(lc),exp(lv),exp(lf)
        h2 = c+rv+rf
        h = sqrt(h2)
        k = q/(A*exp(n))
        b = k/h
        tv = TEMP_NORM*(rv/G_VISIBLE)**.25
        tf = TEMP_NORM*(rf/MODEL.degrees)**.25
        eta_visible = visible_eta(tv) if varying_viscosity else visible_eta
        sv = (4/3)*eta_visible*k/tv*vv
        if closure=="kinetic":
            sf = z[10]/2
        elif closure=="shear":
            sf = (4/3)*hidden_eta*k/tf*vf
        else:
            sf = 0.
        psi = phi-6*(rv*sv+rf*sf)/k**2
        phin = -psi+(1.5*c*vc+2*(rv*vv+rf*vf))/(h2*b)

        z_pauli = .25/tf
        pauli = tanh(z_pauli)
        allowed = np.maximum(0.,1-BETA*c)
        root = np.sqrt(allowed)
        shape = WEIGHT@(allowed*root)
        rate = MODEL.width*pauli*shape
        rate_c = -1.5*MODEL.width*pauli*c*(WEIGHT@(BETA*root))
        rate_f = -MODEL.width*z_pauli/4*(1-pauli*pauli)*shape
        d = rate/h
        pressure = k*k/(4+k*k)*(dc+(3+d)*vc/b)
        fuel = rate*c
        delta_fuel = c*(rate*(dc+pressure)+rate_c*dc+rate_f*df)
        j,dj,jv = exchange(rv,rf,dv,df,vv,vf,0.,MODEL)
        values = [
            -3-d,-4-j/(h*rv),-4+(j+fuel)/(h*rf),
            -b*vc+3*phin-d*psi-(3+d)*pressure-(rate_c*dc+rate_f*df)/h,
            -vc+b*(psi+pressure),
            -4*b*vv/3+4*phin+(-dj-j*(psi-dv))/(h*rv),
            b*(dv/4+psi-sv)+(-.75*jv+j*vv)/(h*rv),
            -4*b*vf/3+4*phin+(delta_fuel+dj+(fuel+j)*(psi-df))/(h*rf),
            b*(df/4+psi-sf)+(.75*(fuel*vc+jv)-(fuel+j)*vf)/(h*rf),
            phin,
        ]
        if closure=="kinetic":
            incoming = MODEL.mixing*(tv/REFERENCE_T)**5+fuel
            loss = tf/(5*hidden_eta*h)+incoming/(h*rf)
            return np.r_[values,hierarchy(z[10:],vf,b,loss)]
        return values

    def event(n,z):
        return sqrt(np.exp(z[:3]).sum())/D-.02

    event.terminal = True
    moments = np.zeros(count)
    if stationary_seed and count:
        h = sqrt(np.exp(start[:3]).sum())
        rf = exp(start[2])
        tf = TEMP_NORM*(rf/MODEL.degrees)**.25
        b = q/(A*exp(n0)*h)
        moments[0] = (8/15)*b*start[8]*5*hidden_eta*h/tf
    out = solve_ivp(rhs,(n0,14),np.r_[start,moments],rtol=tol,atol=tol*1e-7,
                    dense_output=bool(epoch_samples),
                    method="DOP853",max_step=.04,events=event)
    assert out.success and len(out.t_events[0])==1
    c,rv,rf = np.exp(out.y[:3])
    dc,vc,dv,vv,df,vf,phi = out.y[3:10]
    h2 = c+rv+rf
    k = q/(A*np.exp(out.t))
    b = k/np.sqrt(h2)
    terms = np.array([k*k*phi,(4.5*c*vc+6*(rv*vv+rf*vf))/b,1.5*(c*dc+rv*dv+rf*df)])
    defect = float(max(abs(terms.sum(axis=0))/(h2+abs(terms).sum(axis=0))))
    final = out.y_events[0][0]
    if epoch_samples:
        from scipy.optimize import brentq
        samples = {}
        for epoch in epoch_samples:
            at = brentq(lambda n:sqrt(np.exp(out.sol(n)[:3]).sum())/D-epoch,n0,out.t[-1])
            samples[str(epoch)] = components(out.sol(at))
        return components(final),defect,samples
    return components(final),defect


def components(final):
    rv,rf = np.exp(final[1:3])
    dv,vv,df,vf,phi = final[5:10]
    return np.array([
        (rv*dv+rf*df)/(4*(rv+rf))-phi,(rv*vv+rf*vf)/(sqrt(3)*(rv+rf)),
        dv/4-phi,vv/sqrt(3),df/4-phi,vf/sqrt(3),
    ])


def summarize(waves):
    wave = waves[0]+1j*waves[1]
    return np.sqrt(np.sum(abs(wave.reshape(3,2))**2,axis=1)).tolist()


def evaluate(q,starts,**kwargs):
    waves,defects = [],[]
    for scale,n,start,_ in starts:
        wave,defect = continue_mode(q,n,start,**kwargs)
        waves.append(scale*wave)
        defects.append(defect)
    return dict(amplitudes=summarize(waves),max_constraint=max(defects))


def main():
    hierarchy_error = test_hierarchy()
    rows = []
    for q in QS:
        starts = setup(q)
        modes = dict(
            ideal=evaluate(q,starts),
            hidden_kinetic=evaluate(q,starts,closure="kinetic"),
            hidden_kinetic_visible_viscosity=evaluate(q,starts,closure="kinetic",visible_eta=.1),
        )
        if q<QS[-1]:
            modes["hidden_shear"] = evaluate(q,starts,closure="shear")
        if q==QS[1]:
            waves = []
            for scale,_,_,early in starts:
                control,_ = averaged(q,early,200,1e-9,0.,.02,MODEL)
                n = control.t_events[0][0]
                end = control.y_events[0][0].copy()
                end[[4,6,8]] *= q/(A*exp(n)*.02*D)
                waves.append(scale*components(end))
            unsplit = summarize(waves)
            np.testing.assert_allclose(modes["ideal"]["amplitudes"],unsplit,rtol=2e-5,atol=0)
        if q==QS[-1]:
            fine = evaluate(q,starts,closure="kinetic",visible_eta=.1,lmax=32,tol=1e-9)
            np.testing.assert_allclose(fine["amplitudes"],modes["hidden_kinetic_visible_viscosity"]["amplitudes"],
                                       rtol=2e-4,atol=0)
        assert all(x["max_constraint"]<2e-7 for x in modes.values())
        rows.append(dict(q=q,modes=modes))
        print(f"completed q={q}",file=sys.stderr,flush=True)
    x = np.log10(QS)
    series = {}
    for key in ("ideal","hidden_kinetic","hidden_kinetic_visible_viscosity"):
        values = np.array([row["modes"][key]["amplitudes"] for row in rows])
        log_amp = np.log10(values[:,0])
        chord = log_amp[1]-np.interp(x[1],x[[0,-1]],log_amp[[0,-1]])
        series[key] = dict(interior_excess_percent=float(100*(10**chord-1)))
    print(json.dumps(dict(rows=rows,comparison=series,collisionless_test_max_error=hierarchy_error,
                          middle_unsplit_control=unsplit,upper_refinement=fine,
                          amplitude_order=["total","visible","hidden"]),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
