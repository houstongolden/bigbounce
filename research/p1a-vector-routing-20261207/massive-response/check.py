"""Check the massive real chiral-shift determinant and Hessian subtraction."""
import json
from math import log1p, pi

import numpy as np
from scipy.integrate import quad

MEASURE = 1/(8*pi*pi)
PAULI = np.array([[[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]])


def spin(k):
    return k[3]*np.eye(2)+1j*np.einsum("i,ijk->jk",k[:3],PAULI)


def axial_matrix(p,b,m):
    mass=m*np.eye(2)
    return np.block([[mass,1j*spin(p+b)],[1j*spin(p-b).conj().T,mass]])


def axial_determinant(p,b,m):
    p2,b2,dot=p@p,b@b,p@b
    return (p2+m*m+b2)**2-4*dot**2-4*m*m*b2


def check_matrix():
    rng=np.random.Generator(np.random.PCG64(2026121217))
    most=0.
    for _ in range(128):
        p,b=rng.normal(size=(2,4))
        m=float(rng.uniform(.05,2.5))
        expected=axial_determinant(p,b,m)
        actual=np.linalg.det(axial_matrix(p,b,m))
        error=abs(actual-expected)/max(abs(expected),1.)
        most=max(most,float(error))
    assert most<1e-12
    return most


def axial_numeric(m):
    return MEASURE*quad(lambda p:2*p**3*(p*p-2*m*m)/(p*p+m*m)**2,0,1,
                        epsabs=1e-12,epsrel=1e-11)[0]


def vector_numeric(m):
    return MEASURE*quad(lambda p:2*p**3*(p*p+2*m*m)/(p*p+m*m)**2,0,1,
                        epsabs=1e-12,epsrel=1e-11)[0]


def combined(m):
    vector=1/(8*pi*pi*(1+m*m))
    difference=(-m*m/(2*pi*pi)*(log1p(1/(m*m))-1/(1+m*m))) if m>0 else 0.
    return vector+difference,vector,difference


def local_hessian_check():
    p=np.array([.7,-.3,.4,1.1])
    e=np.array([1.,0.,0.,0.])
    n=.001
    m=.61
    def grad2(f):
        return (f(n)-2*f(0.)+f(-n))/(n*n)
    def logdet(b):
        sign,value=np.linalg.slogdet(axial_matrix(p,b*e,m))
        assert abs(sign-1)<1e-12
        return value
    axial=grad2(logdet)
    vector=grad2(lambda v:2*np.log((p+v*e)@(p+v*e)+m*m))
    predicted=-8*m*m/(p@p+m*m)**2
    assert abs(axial-vector-predicted)<1e-6
    return {"finite_difference":float(axial-vector),"analytic":float(predicted)}


def main():
    checks=[]
    for m in (0.,.001,.01,.05,.1,.3,.5,.7,1.,2.,5.):
        axial,vector,difference=combined(m)
        a_check,v_check=axial_numeric(m),vector_numeric(m)
        assert abs(a_check-axial)<2e-12 and abs(v_check-vector)<2e-12
        checks.append({"mass_over_cutoff":m,"axial":axial,"vector":vector,"difference":difference,
                       "axial_quadrature":a_check,"vector_quadrature":v_check})
    print(json.dumps({"scope":"Per-Dirac log determinant at zero shift in a fixed Euclidean four-ball",
                      "cutoff":1,"matrix_cases":128,"max_relative_matrix_error":check_matrix(),
                      "local_hessian_difference":local_hessian_check(),"checks":checks},
                     indent=2,allow_nan=False))


if __name__=="__main__":
    main()
