"""Entropy transfer and nonlinear homogeneous Jacobi check on a kinetic LQC bounce."""
import json
from math import cosh, sinh, sqrt
import numpy as np
from scipy.integrate import solve_ivp

U = sinh(1.)
a_in = cosh(1.) ** (1 / 3)
rho_in = 1 / (1 + U**2)

def end(rhs, interval, initial, method):
    solution = solve_ivp(rhs, interval, initial, method=method, rtol=2e-12, atol=2e-14)
    assert solution.success
    return solution.y[:, -1]

def transfer(m, k):
    def column(q, p):
        def rhs(x, y):
            frequency = k*k*cosh(x)**(4/3) + m*m*cosh(x)**2
            return [y[1], -frequency*y[0]]
        return end(rhs, [-1, 1], [q, p], 'DOP853')
    return np.column_stack((column(1, 0), column(0, 1)))

def patch(m, q, p):
    # Match total density, scale factor and negative H at the entrance.
    v = p/a_in**3
    radial = sqrt(rho_in-v*v-m*m*q*q)
    def rhs(u, y):
        a,h,b,s,v = y
        kinetic = b*b+v*v
        r = kinetic + m*m*s*s
        return [a*h,-kinetic*(1-2*r)/3,-3*h*b,v,-3*h*v-m*m*s]
    a,h,b,s,v = end(rhs, [-U,U], [a_in,-U/(3*(1+U*U)),radial,q,v], 'RK45')
    r=b*b+v*v+m*m*s*s
    assert abs(9*h*h-r*(1-r)) < 1e-10
    return np.array([s,a**3*v])

def jacobi(m, eps):
    seeds=np.eye(2)*eps
    return np.column_stack([(patch(m,*seed)-patch(m,*(-seed)))/(2*eps) for seed in seeds])

if __name__ == '__main__':
    rows=[]
    for m in (0.,1.):
        zero=transfer(m,0)
        if m==0: np.testing.assert_allclose(zero,[[1,2],[0,1]],atol=2e-12)
        errors=[float(np.max(abs(jacobi(m,e)-zero))) for e in (1e-2,1e-3,1e-4)]
        assert errors[-1]<1e-7
        for k in (0.,0.1,1.):
            matrix=transfer(m,k)
            assert abs(np.linalg.det(matrix)-1)<1e-10
            rows.append(dict(m_tB=m,k_tB_over_aB=k,transfer=matrix.tolist(),
                             jacobi_errors=errors if k==0 else None))
    print(json.dumps(rows,indent=2))
