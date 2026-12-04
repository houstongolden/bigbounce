"""Dimensionless periodic-box test of the canonical spectator's transverse stress source."""
import json
from itertools import product
import numpy as np

n = 32
v = np.arange(n)*2*np.pi/n
pos = np.stack(np.meshgrid(v,v,v,indexing='ij'))
p = np.array([1,2,0])

def calculate(q):
    k = p+q
    phase = lambda t: np.einsum('i,ixyz->xyz',t,pos)
    # sigma=cos(p.x)+cos(q.x), with zero homogeneous spectator gradient.
    grad = -p[:,None,None,None]*np.sin(phase(p))-q[:,None,None,None]*np.sin(phase(q))
    tensor = np.stack([grad[i]*grad[j] for i,j in product(range(3),repeat=2)]).reshape(3,3,n,n,n)
    coeff = np.mean(tensor*np.exp(-1j*phase(k)),axis=(2,3,4))
    projection = np.eye(3)-np.outer(k,k)/(k@k)
    numerical = projection@(1j*coeff@k)
    exact = -1j*(q@q-p@p)*(projection@p)/4
    np.testing.assert_allclose(numerical,exact,atol=1.e-13)
    return dict(p=p.tolist(),q=q.tolist(),k=k.tolist(),imaginary_source=exact.imag.tolist(),
                max_abs_difference=float(abs(numerical-exact).max()))

print(json.dumps({'equal_norm':calculate(np.array([2,0,1])),
                  'unequal_norm':calculate(np.array([2,0,0]))},indent=2))
