"""Fixed-density homogeneous entropy columns on the FPV finite bounce history."""
import importlib.util
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

path = Path(__file__).resolve().parents[1] / 'fpv-independent/check.py'
spec = importlib.util.spec_from_file_location('fiducial', path)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
gl = model.g * model.lam
f = 2.1e-15
psi = np.arccosh(np.sqrt((1-model.epsilon)*(1+f)/(2*f))) / model.B

def initial(q=0., v=0.):
    potential, _, _ = model.potentials(0., psi+q)
    return np.array([0., psi+q, np.sqrt(2*(model.rhoC-potential)-v*v), v, np.pi/2])

def rhs(t, state):
    y = state[:5]
    vel = y[2:4]
    _, grad, hess = model.potentials(*y[:2])
    h = np.sin(2*y[4])/(2*gl)
    flow = np.r_[vel, -3*h*vel-grad, -4*np.pi*gl*(vel@vel)]
    if len(state)==5:
        return flow
    J = np.zeros((5,5))
    J[:2,2:4] = np.eye(2)
    J[2:4,:2] = -np.diag(hess)
    J[2:4,2:4] = -3*h*np.eye(2)
    J[2:4,4] = -3*np.cos(2*y[4])/gl*vel
    J[4,2:4] = -8*np.pi*gl*vel
    return np.r_[flow,(J@state[5:].reshape(5,2)).ravel()]

def final(y, method):
    so = solve_ivp(rhs,[0,1000],y,method=method,rtol=2e-12,atol=2e-15)
    assert so.success
    return so.y[:,-1]

y = initial()
C = np.zeros((5,2))
C[1,0],C[3,1] = 1.,1.
C[2,0] = -model.potentials(*y[:2])[1][1]/y[2]
z = final(np.r_[y,C.ravel()], 'DOP853')
v = z[2:4]
normal = np.array([-v[1],v[0]])/np.linalg.norm(v)
target = normal@z[5:].reshape(5,2)[:2]
data = dict(bounce=y.tolist(),exit=z[:5].tolist(),exit_normal=normal.tolist(),jacobi=target.tolist(),differences=[])
for eps in [1e-5,5e-6]:
    cols = []
    for shift in eps*np.eye(2):
        a,b = [final(initial(*(sign*shift)), 'RK45') for sign in [1,-1]]
        cols.append(normal@(a[:2]-b[:2])/(2*eps))
    error = abs(cols-target)/np.maximum(1,abs(target))
    data['differences'].append(dict(step=eps,columns=cols,error=error.tolist()))
data['passed'] = all(max(row['error'])<1e-4 for row in data['differences'])
print(json.dumps(data,indent=2))
assert data['passed']
