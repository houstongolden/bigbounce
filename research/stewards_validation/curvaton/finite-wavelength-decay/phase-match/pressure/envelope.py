"""Complex radiation phase-space quadratures over one terminal sound period."""
import json
import numpy as np
from evolve import A,D,early,evolve,onset,initial

def measure(q,turn,tol,*,end_ratio=.02,pressure=True,state=None,decay=None):
    z=onset(q,initial(q)) if state is None else state
    wave=[]
    early_constraint=0.
    late_constraint=0.
    terminal_n=None
    for direction in (z.real,z.imag):
        scale=max(abs(direction))
        sol,defect=early(q,2e-10,direction/scale,decay=decay)
        run=evolve(q,sol,turn,tol,pressure=pressure,epochs=(1.,.1,end_ratio),window=True,decay=decay)
        early_constraint=max(early_constraint,defect)
        lc,lr,dc,dr,uc,ur,phi=run.y
        c,r=np.exp(lc),np.exp(lr)
        terms=np.array([(q/(A*np.exp(run.t)))**2*phi,4.5*(c*uc+4*r*ur/3),1.5*(c*dc+r*dr)])
        late_constraint=max(late_constraint,max(abs(terms.sum(axis=0))/((c+r)+abs(terms).sum(axis=0))))
        terminal_n=run.t_events[-1][0]
        end=run.t_events[-1][0]
        freq=q/(np.sqrt(3)*A*np.exp(end)*end_ratio*D)
        # In radiation expansion, acoustic phase offset = freq_end*(a/a_end-1).
        theta=np.linspace(-2*np.pi,0.,513)
        n=end+np.log1p(theta/freq)
        lc,lr,dc,dr,uc,ur,phi=run.sol(n)
        c,r=np.exp(lc),np.exp(lr)
        h=np.sqrt(c+r)
        f=q/(np.sqrt(3)*A*np.exp(n)*h)
        wave.append(scale*np.array([dr/4-phi,f*ur,phi,(c*dc+r*dr)/(3*c+4*r)-phi]))
    X,Y,phi,total=wave[0]+1j*np.asarray(wave[1])
    energy=abs(X)**2+abs(Y)**2
    # |X cos(theta) - Y sin(theta)|^2 = C + Re[S exp(2i theta)]/2
    S=abs(X[-1])**2-abs(Y[-1])**2+2j*np.real(X[-1]*Y[-1].conjugate())
    extrema=np.sqrt(np.maximum(0,(energy[-1]+np.array([-1,1])*abs(S))/2))
    # Product of the two ellipse semiaxes is its determinant.
    extrema[0]=abs(np.imag(X[-1]*Y[-1].conjugate()))/extrema[1]
    harmonic=X[-1]*np.cos(theta)-Y[-1]*np.sin(theta)
    E=np.sqrt(energy[-1])
    result=dict(q=q,turn=turn,tol=tol,envelope=E,phase_mod_pi=.5*np.angle(S),
        ellipse_extrema=extrema.tolist(),observed_extrema=[min(abs(X)),max(abs(X))],
        max_wave_residual_over_E=max(abs(harmonic-X))/E,
        max_envelope_drift=max(abs(np.sqrt(energy)/E-1)),
        potential_over_E=max(abs(phi))/E,max_c_over_r=max(c/r),
        max_total_minus_rad_over_E=max(abs(total-X))/E,terminal_abs_X=abs(X[-1]),
        terminal_abs_total=abs(total[-1]),freq_end=freq)
    if decay is not None:
        result.update(terminal_n=terminal_n,max_early_constraint=early_constraint,
                      max_late_constraint=late_constraint)
    return result

if __name__=='__main__':
    rows=[measure(q,turn,tol) for q in (.0003,.03)
          for turn,tol in [(100,1e-8),(200,1e-8),(200,1e-9)]]
    print(json.dumps(rows,indent=2))
