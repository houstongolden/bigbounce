"""Compare uniform field and transversely uniform area at the exit epoch."""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
code=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(code))
from tensor_state_transport import ATOL,feedback_equations,background,density,integrate,ricci
if not __debug__: raise RuntimeError("enable assertions")
record=json.loads((code.parent/'data/tensor-state-transport.json').read_text())
early,ref,end=[record[k+'_phi'] for k in ('early','reference','exit')]
def shear(seed):
    H,y,s,*_=integrate(seed)(ref)
    return 3*s*s/density(ref,H,y)-.01
sol,axis=background(brentq(shear,0,1e-5,xtol=5e-17),5e-13)
H,y,s,*_=sol(end)
p,l=H-s,H+2*s
print('phi p ell',end,p,l)
assert abs(p)>1e-10
rhs,local=feedback_equations(sol,axis,record['fixed_hubble_unit'],
                            record['fixed_momentum_unit'],record['fixed_k'])
def check(state):
    A,v=local(end,state)[5:7]
    Z,a3=state[6],state[12]
    delay=-Z/p
    field=ricci(state)
    area=9*(a3+delay*(v/2-l*A/4))
    # Directly sample the tilted graph, project the tensor in proper distance.
    # Terms through eps^3 suffice. Overall length cancels in normalized phase.
    z=np.arange(4096)*2*np.pi/4096
    def project(e):
        m=e**2*l*delay
        u=z+m*np.sin(2*z)/2
        T=(A+e**2*v*delay*np.cos(2*z))*np.cos(z)+e**2*a3*np.cos(3*z)
        return 18*np.mean(T*np.cos(3*u)*(1+m*np.cos(2*z)))/e**2
    e=.04/max(1,abs(l*delay)**.5)
    est=(4*project(e/2)-project(e))/3
    assert abs(est-area)<1e-9
    return np.array([field,area,delay,A,v,Z,est-area])
all_rows=[]
states={}
for method,rec in record['methods'].items():
    carry=np.array(rec['cuts'][-1]['carried_state'])
    reset=np.zeros(14)
    reset[:2]=carry[:2]
    def slope(x):
        dx=rhs(ref,x)
        return 9*dx[12]+2*(dx[0]*x[6]+x[0]*dx[6])
    matched=carry.copy()
    matched[6:8]=0
    matched[12]=ricci(carry)/9
    step=matched.copy()
    step[13]+=1
    matched[13]+=(slope(carry)-slope(matched))/(slope(step)-slope(matched))
    assert abs(slope(matched)-slope(carry))<1e-13
    assert abs(ricci(matched)-ricci(carry))<1e-15
    rows=[]
    states[method]=[]
    for label,start in [('carry',carry),('reset',reset),('matched',matched)]:
        run=solve_ivp(rhs,(ref,end),start,method=method,rtol=7e-13,atol=ATOL)
        assert run.success
        states[method].append(run.y[:,-1])
        row=check(run.y[:,-1])
        if label!='matched': assert abs(row[0]-rec['curvature' if label=='carry' else 'reset_curvature'])<1e-11
        rows.append(row)
        print(method,label,'field area delay A v Z projection-error',*row)
    print('absolute ratios',*abs(rows[0][:2]/rows[1][:2]))
    gap=rows[2][:2]-rows[0][:2]
    print('matched minus carried',*gap,'relative ppm',*(1e6*gap/rows[0][:2]))
    assert abs(abs(gap[0])-4.7071e-10)<1e-14
    all_rows.append(np.array(rows))
np.testing.assert_allclose(all_rows[0][:,:6],all_rows[1][:,:6],rtol=1e-7,atol=1e-11)
gap=np.array([a[2,:2]-a[0,:2] for a in all_rows])
np.testing.assert_allclose(gap[0],gap[1],atol=1e-14,rtol=2e-6)
for a in all_rows:
    # Only change of readout. Field and area coincide for Z=0.
    for field,area,delay,A,v,Z,_ in a:
        assert abs(area-field-delay*(9*v/2-9*l*A/4+2*p*A))<1e-15
    frac=(a[2,1]-a[0,1])/a[0,1]
    assert -.0884<frac<-.0883
    print('matched fractional area change',frac)
if '--graphs' in sys.argv:
    from clock_graph import compare
    compare(globals())
