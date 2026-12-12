"""Compare B.23 of arXiv:0707.4179 and replay the odd flow in field time."""
import sympy as sp
import math
import numpy as np
from scipy.integrate import solve_ivp
from pathlib import Path
from finite_gain import src,sol,axis,entry,exit_,poly,unit

# Einstein gravity, canonical scalar only. T = dot(phi)^2/(2 M_Pl^2).
H,S,z,T,k=sp.symbols('H S z T k')
Ha,Hb=H+2*S,H-S
Hbdot=-T-3*S**2+3*H*S
M=9*S**2*z*(2-3*z)
canonical=k*k+M-Hbdot-Hb**2-Ha*Hb
prior=k*k-Ha**2-Hb**2+T+(Ha-Hb)**2*(1-z)*(1+3*z)
assert sp.expand(canonical-prior)==0
assert sp.expand(canonical-M-prior)!=0
print('Einstein-scalar limit matches B.23 after rescaling. Removing M fails.')

def compare(angle,ratio):
    wave=src.directions(sol,axis,entry,ratio,math.radians(angle))
    def generator(phi):
        state=sol(phi)
        n,k2=wave(phi)
        # Isolate odd coordinates only after forming the original probe matrix.
        raw=src.lagrangian_matrix(phi,state,n,k2,poly)
        odd=[2,5,9]
        leak=np.abs(raw[np.ix_(odd,[0,1,3,4,6,7,8])]).max()
        assert leak<1e-11,leak
        A=raw[np.ix_(odd,odd)]
        scale=unit*math.exp(-3*state[4])
        rhs=np.array([[-A[1,0],scale],[-A[2,0],0.]])
        velocity,shift=np.linalg.solve(A[1:,1:],rhs)
        force=A[0]@np.vstack(([1.,0.],velocity,shift))
        return np.vstack((velocity,force/scale))/state[1]
    def frame(phi):
        state=sol(phi)
        n,k2=wave(phi)
        F=src.material(phi,state[1],poly)[3]
        return np.vstack(([math.sqrt(F*k2),0.],generator(phi)[0]*state[1]+[3*state[2]*n[0]**2,0.]))
    result=solve_ivp(lambda phi,f:(generator(phi)@f.reshape(2,2)).ravel(),
        (entry,exit_),np.eye(2).ravel(),method='RK45',rtol=1e-10,atol=1e-14)
    assert result.success
    transfer=frame(exit_)@result.y[:,-1].reshape(2,2)@np.linalg.inv(frame(entry))
    return np.linalg.svd(transfer,compute_uv=False)[::-1]

lines=Path(__file__).with_name('odd-energy.txt').read_text().splitlines()
rows=[list(map(float,row.split())) for row in lines[lines.index(
    'incoming z, ratio, smaller and larger amplitude singular values')+1:]]
assert len(rows)==15
errors=[]
for z,r,lo,hi in rows:
    if not r:
        continue
    values=compare({0.:0,.5:45,1.:90}[z],r)
    error=max(abs(values/[lo,hi]-1))
    print(z,r,*values,error,flush=True)
    errors.append(error)
assert len(errors)==12 and max(errors)<1e-6
print('PASS maximum relative difference',max(errors))
