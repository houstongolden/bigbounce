"""Compare the same physical preparation on two different slices at a common background time."""
from pathlib import Path
import sys,json,math
from scipy.optimize import brentq
paper=Path(sys.argv[1])
sys.path.insert(0,str(paper/'code'))
from axial_dhost import integrate,density,rhs
from regular_axial import background
from tensor_feedback import feedback_equations
d=json.loads((paper/'data'/'transport-replay.json').read_text())
def residual(s):
    t=d['reference_phi']
    H,y,b,*_=integrate(s)(t)
    return 3*b*b/density(t,H,y)-0.01
seed=brentq(residual,0,1e-5,xtol=5e-17)
sol,axis=background(seed,5e-13)
_,local=feedback_equations(sol,axis,d['fixed_hubble_unit'],d['fixed_momentum_unit'],d['fixed_k'])
t=d['exit_phi']
H,y,s,*_=sol(t)
dy=rhs(t,H,y,s)[1]
for method,row in d["methods"].items():
    state=row['direct_exit_state']
    _,_,_,_,_,A,v,_,(_,alpha,_),*_=local(t,state)
    T=y*alpha/dy
    delta=T*(4.5*v+(2*(H-s)-2.25*(H+2*s))*A)
    print(json.dumps(dict(method=method,seed=seed,y=y,dy=dy,alpha=alpha,T=T,delta=delta,field=row['curvature'],kinetic=row['curvature']+delta,after_field_tuning=row['cancelled_curvature']+delta)))
