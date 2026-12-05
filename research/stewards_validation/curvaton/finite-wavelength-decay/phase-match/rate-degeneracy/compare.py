"""Match late radiation envelopes at fixed physical wavenumber and fixed q."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from inherited_mode import A,initial,onset,phase
from benchmark import C,R,D
read=lambda path:json.loads(path.read_text())
base=HERE.parents[2]/"phase-response"
rate_ratio=read(base/"calibration.json")["linear_matched_dust_rate_ratio"]
thermal=read(base/"thermal.json")
reference=read(HERE.parent/"pressure/envelope.json")[2]["envelope"]


def background(rate):
    def rhs(n,y):
        c,r=np.exp(y); d=rate/np.sqrt(c+r)
        return -3-d,-4+d*c/r
    def end(n,y):return np.sqrt(sum(np.exp(y)))/rate-.02
    end.terminal=True
    sol=solve_ivp(rhs,(0,16),np.log([C,R]),method="DOP853",rtol=1e-12,
                  atol=1e-13,max_step=.06,events=end,dense_output=True)
    assert sol.success and len(sol.t_events[0])==1
    n=sol.t[-1]; c,r=np.exp(sol.y[:,-1])
    assert c/r<1e-9
    entropy=(r*np.exp(4*n)/R)**.75
    return sol,entropy


def measure(bg,q,rate,tol,common_velocity=False):
    s,v=phase["initial"]
    u,w=onset(q,initial(q)) if q else 1j*np.array(phase["entropy_direction"])
    dc=(s*u+v*w)/(3*C)
    uc=v*u/(3*C)
    if common_velocity:uc=-C*dc/(3*C+4*R)
    ur=-(C*dc+3*C*uc)/(4*R)
    def rhs(n,y):
        c,r=np.exp(bg.sol(n)); total=c+r; h=np.sqrt(total)
        K=(q/(A*np.exp(n)*h))**2; d=rate/h; ell=1-(3*c+4*r)/(2*total)
        dc,dr,uc,ur,phi=y
        pn=-phi+1.5*(c*uc+4*r*ur/3)/total
        return [-K*uc+3*pn-d*phi,-4*K*ur/3+4*pn+d*c/r*(dc-dr+phi),
                (ell-1)*uc+phi,ell*ur+dr/4+phi+d*c/r*(.75*uc-ur),pn]
    n=bg.t[-1]
    run=solve_ivp(rhs,(0,n),[dc,0j,uc,ur,0j],method="DOP853",rtol=tol,
                  atol=tol*1e-7,dense_output=True,max_step=.08)
    assert run.success
    if not q:
        dc,dr,_,_,phi=run.y[:,-1]; c,r=np.exp(bg.sol(n))
        return float((-phi+(c*dc+r*dr)/(3*c+4*r)).imag)
    freq=q/(np.sqrt(3)*A*np.exp(n)*.02*rate)
    ns=n+np.log1p(np.linspace(-2*np.pi,0,257)/freq)
    _,dr,_,ur,phi=run.sol(ns); c,r=np.exp(bg.sol(ns))
    X=dr/4-phi
    Y=q*ur/(np.sqrt(3)*A*np.exp(ns)*np.sqrt(c+r))
    E=np.hypot(abs(X),abs(Y))
    return dict(q=q,envelope=E[-1],ratio=E[-1]/reference,period_drift=max(abs(E/E[-1]-1)))


def main():
    rows=[]
    for factor in [rate_ratio,1.]:
        rate=D*factor; bg,S=background(rate)
        qr=(S/thermal["entropy_growth"])**(1/3)
        row=dict(rate_ratio=factor,entropy=S,q_ratio=qr,zero_mode=measure(bg,0,rate,1e-10))
        for key,q in [("fixed_q",.0003),("fixed_physical_k",.0003*qr)]:
            row[key]=measure(bg,q,rate,1e-10)
            coarse=measure(bg,q,rate,1e-8)
            row[key]["tolerance_change"]=abs(coarse["envelope"]/row[key]["envelope"]-1)
        row["common_velocity_control"]=measure(bg,.0003*qr,rate,1e-10,True)
        rows.append(row)
    assert abs(rows[0]["zero_mode"]-26.95917455)<1e-5
    return dict(resolved_envelope=reference,physical_frequency_Hz=thermal["protocol_band_equivalent_frequencies_Hz"][0],rows=rows)
if __name__=="__main__":print(json.dumps(main(),indent=2))
