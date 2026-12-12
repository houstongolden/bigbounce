"""Conditional sign protection for errors on the normalized Table III exit pairs."""
import numpy as np
from numpy.linalg import norm
from scipy.integrate import solve_ivp


def budget(H, X, V, sign):
    # Equality is sum_j x_j^T H x_j=0, one column per readout component.
    eig, U = np.linalg.eigh(H)
    assert eig[0] < 0 < eig[-1] and np.max(abs(eig[1:-1]),initial=0.) < 1e-13
    m, p = np.sqrt(-eig[0]), np.sqrt(eig[-1])
    scale = np.hypot(m,p)
    def form(A,B):
        return np.sum(A*(H@B))
    def den(A):
        z = U.T@A
        return scale*(m*norm(z[0])+p*norm(z[-1]))
    assert abs(form(X,X)) < 1e-23
    a,b = sign*2*form(X,V),sign*form(V,V)
    assert a > 0
    values = []
    for eps in (.01,.03,.1,.2):
        s = eps**2
        Y = X+s*V
        assert a+b*s > 0
        z = U.T@Y
        r,t = norm(z[0]),norm(z[-1])
        signed = (p*t-m*r)/scale
        assert sign*signed > 0
        # Nearest equal-ratio pair and an error just beyond it.
        delta = np.zeros_like(z)
        delta[0] = signed*m/scale*z[0]/r
        delta[-1] = -signed*p/scale*z[-1]/t
        step = U@delta
        assert abs(form(Y+step,Y+step)) < 1e-23
        assert sign*form(Y+1.001*step,Y+1.001*step)<0
        d = s*(a+b*s)/den(Y)
        np.testing.assert_allclose(norm(step),d,rtol=1e-8,atol=0)
        lower = (a/s+b)/max(den(X),den(Y))
        cmin = norm(X[0])-s*norm(V[0])
        assert cmin > lower*s*s
        values.append([eps,d,d/s**2,lower,d/(s*norm(V))])
    return np.array(values)


def check(shoot,rhs,read,cut,end):
    rows = []
    for method in ('DOP853','Radau'):
        _,ref,k = shoot(method,0.,'kinetic')
        _,same,e = shoot(method,0.,'expansion')
        np.testing.assert_array_equal(ref,same)
        def exit_pair(state):
            out = solve_ivp(rhs,(cut,end),state,method=method,rtol=2e-12,atol=2e-21)
            assert out.success
            return read(end,out.y[:,-1])
        data = np.array([exit_pair(state) for state in (ref,k,e)])
        np.testing.assert_allclose(data[1,:2],data[2,:2],atol=1e-16,rtol=0)
        X,V = data[:,:2].copy(), data[:,2:]
        X[2] = X[1]
        q = norm(X[1]-X[0])/norm(X[0])
        H = np.array([[1-q*q,-1.],[-1.,1.]])
        G = np.array([[0.,1.,-1.],[1.,-1.,0.],[-1.,0.,1.]])
        print(method,'Q0',q,'rows C K E, cubic then quintic',flush=True)
        for line in data:
            print(*line)
        sets = [budget(H,X[:2],V[:2],-1),budget(H,X[::2],V[::2],1),
                budget(G,X,V,1)]
        for name,group in zip(('K','E','E>K'),sets,strict=True):
            print(name,'epsilon distance point_budget interval_budget fraction_of_quintic')
            for line in group:
                print(*('%.10g'%v for v in line))
        rows.append(sets)
    np.testing.assert_allclose(*rows,rtol=2e-6,atol=0)
