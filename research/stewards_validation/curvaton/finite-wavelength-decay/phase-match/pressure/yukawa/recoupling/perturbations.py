"""Finite-wavelength perturbations of the cold fermion bath history."""
import json
from dataclasses import dataclass
from math import exp, sqrt, tanh
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre

HERE = Path(__file__).resolve().parent
PRESSURE = HERE.parents[1]
sys.path.insert(0,str(PRESSURE))
from envelope import initial, onset
from solve import D, END_N, FRACTION, G_FERMION, G_VISIBLE, MASS, R, REFERENCE, REFERENCE_T, phase
from evolve import A

BACKGROUND = json.loads((HERE/"results.json").read_text())
SELECTED = next(row for row in BACKGROUND["rows"] if row["exchange"] == BACKGROUND["selected_exchange"])
YUKAWA = SELECTED["y"]
WIDTH = SELECTED["vacuum_width_over_m"]
GAMMA_MIX = SELECTED["exchange"]*D*REFERENCE["decay_radiation_density_over_3Mp2m2"]*FRACTION*(1-FRACTION)*.8
TEMP_NORM = (90/np.pi**2)**.25/sqrt(MASS)


@dataclass(frozen=True)
class Bath:
    y: float = YUKAWA
    width: float = WIDTH
    mixing: float = GAMMA_MIX
    degrees: float = G_FERMION

    @property
    def phase_coefficient(self):
        return (2*self.y/MASS)**2


DEFAULT = Bath()


def width(rho_f,sigma,model=DEFAULT):
    temperature = TEMP_NORM*(rho_f/model.degrees)**.25
    z = .25/temperature
    pauli = tanh(z)
    remain = max(0.,1-model.phase_coefficient*sigma*sigma)
    rate = model.width*pauli*remain*sqrt(remain)
    ds = -3*model.width*pauli*model.phase_coefficient*sigma*sqrt(remain)
    dlog_f = -model.width*(z/4)*(1-pauli*pauli)*remain*sqrt(remain)
    return rate,ds,dlog_f


def exchange(rv,rf,dv,df,uv,uf,drag,model=DEFAULT):
    jv = model.mixing*(TEMP_NORM*(rv/G_VISIBLE)**.25/REFERENCE_T)**5
    jf = model.mixing*(TEMP_NORM*(rf/model.degrees)**.25/REFERENCE_T)**5
    energy = jv-jf
    delta = 1.25*(jv*dv-jf*df)
    momentum = jv*uv-jf*uf+drag*(jv+jf)*(uv-uf)
    return energy,delta,momentum


def radiation(k2,h,hdot,phi,phid,r,d,u,energy,delta,momentum):
    return (
        -4*k2*u/(3*h)+4*phid+(delta+energy*(phi-d))/r,
        (h+hdot/h)*u+h*(d/4+phi)+(.75*momentum-energy*u)/r,
    )


def resolved(q,direction,turn,drag,model=DEFAULT):
    s0,v0 = phase["initial"]
    u0,w0 = direction
    common = -((s0*u0+v0*w0)/3+v0*u0)/(4*R)
    rf0 = R*model.degrees*.1**4/(G_VISIBLE+model.degrees*.1**4)
    rv0 = R-rf0

    def rhs(t,y):
        s,v,rv,rf,n,u,w,dv,uv,df,uf,phi = y
        h = sqrt(rv+rf+(s*s+v*v)/6)
        hdot = -2*(rv+rf)-v*v/2
        k2 = (q/(A*exp(n)))**2
        phid = -h*phi+v*u/2+2*(rv*uv+rf*uf)/h
        rate,ds,dr = width(rf,s,model)
        perturbed_rate = ds*u+dr*df
        fuel = rate*v*v/3
        perturbed_fuel = (perturbed_rate*v*v+2*rate*v*w)/3
        scalar_momentum = rate*h*v*u/3
        j,dj,j_u = exchange(rv,rf,dv,df,uv,uf,drag,model)
        dv_dot,uv_dot = radiation(k2,h,hdot,phi,phid,rv,dv,uv,-j,-dj,-j_u)
        df_dot,uf_dot = radiation(k2,h,hdot,phi,phid,rf,df,uf,fuel+j,perturbed_fuel+dj,scalar_momentum+j_u)
        return [
            v,-(3*h+rate)*v-s,-4*h*rv-j,-4*h*rf+j+fuel,h,
            w+v*phi,-(3*h+rate)*w-(1+k2)*u+3*v*phid-(s+rate*v)*phi-perturbed_rate*v,
            dv_dot,uv_dot,df_dot,uf_dot,phid,
        ]

    def peak(t,y):
        return y[1]

    peak.direction = -1
    out = solve_ivp(rhs,(0,(turn+2)*2*np.pi),[s0,v0,rv0,rf0,0.,u0,w0,0.,common,0.,common,0.],
                    method="DOP853",rtol=2e-10,atol=2e-18,events=peak,dense_output=True)
    assert out.success
    s,v,rv,rf,n,u,w,dv,uv,df,uf,phi = out.y
    h2 = rv+rf+(s*s+v*v)/6
    terms = np.array([(q/(A*np.exp(n)))**2*phi,1.5*v*u*np.sqrt(h2)+6*(rv*uv+rf*uf),
                      (s*u+v*w)/2+1.5*(rv*dv+rf*df)])
    defect = max(abs(terms.sum(axis=0))/(h2+abs(terms).sum(axis=0)))
    return out,float(defect)


def averaged(q,run,turn,tol,drag,end_ratio,model=DEFAULT):
    nodes,weights = roots_legendre(64)
    center = run.t_events[0][turn-1]
    n0 = run.sol(center)[4]
    s,v,rv,rf,n,u,w,dv,uv,df,uf,phi = run.sol(center+np.pi*nodes)
    mean = lambda x: weights@x/2
    a3,a4 = np.exp(3*(n-n0)),np.exp(4*(n-n0))
    c = mean(a3*(s*s+v*v)/6)
    rv0,rf0 = mean(a4*rv),mean(a4*rf)
    h = sqrt(c+rv0+rf0)
    dc = mean(a3*(s*u+v*w)/3)/c
    uc = h*mean(a3*v*u/3)/c
    dv,uv,df,uf,phi = mean(a4*rv*dv)/rv0,mean(a4*rv*uv)/rv0,mean(a4*rf*df)/rf0,mean(a4*rf*uf)/rf0,mean(phi)
    defect = (q/(A*exp(n0)))**2*phi+4.5*c*uc+6*(rv0*uv+rf0*uf)+1.5*(c*dc+rv0*dv+rf0*df)
    shift = -defect/(6*(rv0+rf0))
    angle = np.pi*(nodes+1)/4
    cos2 = np.cos(angle)**2
    angular_weight = weights*np.sin(angle)**2
    beta = 6*model.phase_coefficient*cos2

    def rhs(n,y):
        lc,lv,lf,dc,uc,dv,uv,df,uf,phi = y
        c,rv,rf = exp(lc),exp(lv),exp(lf)
        h2 = c+rv+rf
        h = sqrt(h2)
        ell = 1-(3*c+4*(rv+rf))/(2*h2)
        x2 = (q/(A*exp(n)))**2
        k2 = x2/h2
        phin = -phi+(1.5*c*uc+2*(rv*uv+rf*uf))/h2
        z = .25/(TEMP_NORM*(rf/model.degrees)**.25)
        pauli = tanh(z)
        allowed = np.maximum(0.,1-beta*c)
        root = np.sqrt(allowed)
        shape = angular_weight@(allowed*root)
        rate = model.width*pauli*shape
        d_rate_c = -1.5*model.width*pauli*c*(angular_weight@(beta*root))
        d_rate_f = -model.width*(z/4)*(1-pauli*pauli)*shape
        d = rate/h
        pressure = x2/(4+x2)*(dc+(3+d)*uc)
        fuel = rate*c
        delta_fuel = c*(rate*(dc+pressure)+d_rate_c*dc+d_rate_f*df)
        p_fuel = fuel*uc
        j,dj,j_u = exchange(rv,rf,dv,df,uv,uf,drag,model)
        return [
            -3-d,-4-j/(h*rv),-4+(j+fuel)/(h*rf),
            -k2*uc+3*phin-d*phi-(3+d)*pressure-(d_rate_c*dc+d_rate_f*df)/h,
            (ell-1)*uc+phi+pressure,
            -4*k2*uv/3+4*phin+(-dj-j*(phi-dv))/(h*rv),
            ell*uv+dv/4+phi+(-.75*j_u+j*uv)/(h*rv),
            -4*k2*uf/3+4*phin+(delta_fuel+dj+(fuel+j)*(phi-df))/(h*rf),
            ell*uf+df/4+phi+(.75*(p_fuel+j_u)-(fuel+j)*uf)/(h*rf),
            phin,
        ]

    def event(n,y):
        return sqrt(np.exp(y[:3]).sum())/D-end_ratio

    event.terminal = True
    start = [np.log(c),np.log(rv0),np.log(rf0),dc,uc,dv,uv+shift,df,uf+shift,phi]
    out = solve_ivp(rhs,(n0,END_N),start,
                    method="DOP853",rtol=tol,atol=tol*1e-7,dense_output=True,max_step=.08,events=event)
    assert out.success and len(out.t_events[0]) == 1
    c,rv,rf = np.exp(out.y[:3])
    dc,uc,dv,uv,df,uf,phi = out.y[3:]
    terms = np.array([(q/(A*np.exp(out.t)))**2*phi,4.5*c*uc+6*(rv*uv+rf*uf),1.5*(c*dc+rv*dv+rf*df)])
    defect = max(abs(terms.sum(axis=0))/(c+rv+rf+abs(terms).sum(axis=0)))
    return out,float(defect)


def propagate(q,direction,turn,tol,drag=0.,end_ratio=.02):
    early,early_defect = resolved(q,direction,turn,drag)
    late,late_defect = averaged(q,early,turn,tol,drag,end_ratio)
    return late,max(early_defect,late_defect)


def envelope(q,turn=200,tol=1e-8,drag=0.,end_ratio=.02):
    q0 = onset(q,initial(q))
    wave = []
    defects = []
    for direction in (q0.real,q0.imag):
        scale = max(abs(direction))
        out,defect = propagate(q,direction/scale,turn,tol,drag,end_ratio)
        end = out.t_events[0][0]
        hz = end_ratio*D
        c,rv,rf = np.exp(out.y_events[0][0,:3])
        dc,uc,dv,uv,df,uf,phi = out.y_events[0][0,3:]
        velocity_scale = q/(sqrt(3)*A*exp(end)*hz)
        x = (rv*dv+rf*df)/(4*(rv+rf))-phi
        y = velocity_scale*(rv*uv+rf*uf)/(rv+rf)
        wave.append(scale*np.array([x,y,dv/4-phi,velocity_scale*uv,df-dv,velocity_scale*(uf-uv)]))
        defects.append(defect)
    x,y,xv,yv,se,ve = wave[0]+1j*wave[1]
    return dict(q=q,envelope=float(np.hypot(abs(x),abs(y))),
                visible_envelope=float(np.hypot(abs(xv),abs(yv))),
                relative_density_amplitude=float(abs(se)),relative_velocity_amplitude=float(abs(ve)),
                max_constraint=max(defects),terminal_n=float(end))


def main():
    background = BACKGROUND["separate_universe_derivative"]
    zero,defect = propagate(0.,phase["entropy_direction"],200,1e-9)
    c,rv,rf = np.exp(zero.y_events[0][0,:3])
    dc,_,dv,_,df,_,phi = zero.y_events[0][0,3:]
    zeta = -phi+(c*dc+rv*dv+rf*df)/(3*c+4*(rv+rf))
    n0 = zero.t_events[0][0]
    np.testing.assert_allclose(zeta,background,rtol=2e-4,atol=0)
    np.testing.assert_allclose(n0,BACKGROUND["reference_N"],rtol=0,atol=2e-7)
    assert defect < 2e-6
    constant = json.loads((PRESSURE/"thermal-rate/results.json").read_text())
    qs = constant["q"]
    rows = [envelope(q) for q in qs]
    assert all(x["max_constraint"] < 2e-6 for x in rows)
    initial_norm = np.array([x["envelope"] for x in rows])/abs(zeta)
    baseline = constant["results"]["constant"]["envelope_per_large_scale_zeta"]
    logq,logs = np.log10(qs),np.log10(initial_norm)
    chord = logs[1]-np.interp(logq[1],logq[[0,-1]],logs[[0,-1]])
    check = envelope(qs[1],100,1e-9)
    later = envelope(qs[1],200,1e-9,end_ratio=.01)
    drag = envelope(qs[1],200,1e-9,drag=1.)
    assert all(x["max_constraint"] < 2e-6 for x in (check,later,drag))
    for control in (check,later):
        np.testing.assert_allclose(control["envelope"],rows[1]["envelope"],rtol=2e-3,atol=0)
    print(json.dumps(dict(large_scale_zeta=float(zeta),separate_universe_zeta=background,
                          large_scale_constraint=defect,rows=rows,normalized=initial_norm.tolist(),
                          ratios_to_constant=(initial_norm/baseline).tolist(),chord_deviation_dex=float(chord),
                          refinement=check,late_readout=later,extra_drag=drag),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
