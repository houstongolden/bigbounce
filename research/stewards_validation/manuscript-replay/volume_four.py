"""Retarded fourth-order homogeneous metric pair from averaged ADM variations."""
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from fourth_flow import stage
from paper_check import d, flow, local, sol

H0 = d['fixed_hubble_unit']


def build():
    P,L,X,g,V,b,q = params = sp.symbols('P L X g V b q')
    w,e,n,u,v = unknown = sp.symbols('w e n u v')
    shift,div,grad,lap = spatial = sp.symbols('S div grad lap')
    U,T,U3,T3 = tensor = sp.symbols('U T U3 T3')
    r = sp.Symbol('r')
    a = P + (u-v)/2 - shift*grad
    c = L + v - div
    Y = X/n**2
    density = sp.exp(w)*((-a*a-2*a*c)/n+b*(2*a+c)/(3*n**3)
              +n*((1-g)*Y+5*Y**2-V)
              -n*(1+2000000*Y**3)*q*sp.exp(-2*e)*(2*lap+3*grad**2+r*(T+r*T3)**2))
    density -= r*(n*sp.exp(-w)*(U+r*U3)**2+2*shift*(U+r*U3)*(T+r*T3))
    variables = (u,v,n,w,e)
    variations = [density.diff(i) for i in variables]
    values = {i:r*i for i in (*unknown,*spatial)}
    values[n] += 1
    # r^2 sources with no fourth-order homogeneous variables. Nonzero
    # Fourier modes at fourth order average away in the linear operator.
    sources = [f.subs(values,simultaneous=True).diff(r,2).subs(r,0)/2 for f in variations]
    return sp.lambdify((*params,*unknown,*spatial,*tensor),sources,'numpy',cse=True)


sources = build()


def rates(t,state,count,audit=False):
    args,params = stage(t,state)
    P,L,X,g,V,b,q,w,e,n0,n2,xi,Z,zd,wd,ed,vel,p1,p3,A,t1,t3 = args
    D,B,C,delta,F,G,_,unit,y = params
    x = np.arange(count)*2*np.pi/count
    c,c2,c3 = np.cos(np.outer([1,2,3],x))
    s,s2,s3 = np.sin(np.outer([1,2,3],x))
    fields = (w+2*Z*c2,e,n0+n2*c2,wd+2*zd*c2,ed,xi*s2/2,xi*c2,-2*Z*s2,-4*Z*c2)
    tensor = (vel*c,-A*s,p1*c+p3*c3,-t1*s-3*t3*s3)
    pu,pv,rn,rw,re = [np.mean(f) for f in sources(*args[:7],*fields,*tensor)]
    W,E,a,h = state[14:]
    H = (2*P+L)/3
    r1,r2 = -2*(P+L)+2*b/3,-2*P+b/3
    j1 = 2*(a*H0-pu)-r1*W
    j2 = (a+h)*H0-pu-pv-r2*W
    alpha = (D*j1+(L-b/2)*j2-rn)/(2*C)
    l1,l2 = -j2/2+D*alpha,(j2-j1)/2+(L-b/2)*alpha
    m = P*P+2*P*L-b*(2*P+L)/3-((1-g)*X+5*X*X-V)
    result = np.array([2*l1+l2,l2,-3*H*a+(-m*W+r1*l1+r2*l2+rw)/H0,
                       -3*H*h+re/H0])
    if audit:
        verify(locals())
    return np.r_[flow(t,state[:14]),result/y],alpha


def verify(env):
    def get(names):
        return [env[n] for n in names.split()]
    P,L,X,g,V,b,q,W,E,alpha,result,H = get('P L X g V b q W E alpha result H')
    fields,tensor,state,t = get('fields tensor state t')
    # Independently expand the five full canonical residuals with a contour.
    r = .125*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
    w,e,dn,u,v,S,div,grad,lap = [r*f for f in fields]
    w += r*r*W
    e += r*r*E
    n = 1+dn+r*r*alpha
    u += r*r*result[0]
    v += r*r*result[1]
    assert np.max(abs(n-1))<.5
    U,T,U3,T3 = tensor
    a,c = P+(u-v)/2-S*grad,L+v-div
    Y = X/n**2
    R = q*np.exp(-2*e)*(2*lap+3*grad**2+r*(T+r*T3)**2)
    J = np.exp(w)
    B = a*a+2*a*c
    F = 1+2000000*Y**3
    kinetic = r*(U+r*U3)**2/J
    pu = J*(-(a+c)/n+b/(3*n**3))
    pv = J*(c-a)/n
    rn = J*(B/n**2-b*(2*a+c)/n**4-(1-g)*Y-15*Y**2-V-(6-5*F)*R)-kinetic
    rw = J*(-B/n+b*(2*a+c)/(3*n**3)+n*((1-g)*Y+5*Y**2-V-F*R))+n*kinetic
    re = 2*J*n*F*R
    derivatives = local(t,state[:14])[9]
    for power,indices,dr in [(1,state[4:6],derivatives[2:]),(2,state[16:18],result[2:]*H0)]:
        expected = np.r_[indices*H0,0.,np.array(dr)+3*H*indices*H0]
        actual = np.array([np.mean(f/r**power) for f in (pu,pv,rn,rw,re)])
        np.testing.assert_allclose(actual,expected,rtol=2e-8,atol=5e-15)


def check(shoot,cut,end):
    runs = []
    early = d['early_phi']
    for method,count in [('DOP853',16),('Radau',32)]:
        def solve(lo,hi,x):
            ans = solve_ivp(lambda t,z:rates(t,z,count)[0],(lo,hi),x,method=method,
                            rtol=2e-10,atol=2e-18,dense_output=True)
            assert ans.success
            for t in np.linspace(lo,hi,9):
                rates(t,ans.sol(t),count,True)
            if lo < 0 < hi:
                assert sol(0.)[0]==0.
                mid = ans.sol(0.)
                base = rates(0.,mid,count,True)
                # A pure fourth-order homogeneous perturbation must obey the
                # archived second-order homogeneous operator with no wave.
                step = np.array([.03,-.02,.04,-.07])
                shifted = mid.copy()
                shifted[14:] += step
                trial = rates(0.,shifted,count,True)
                empty = np.zeros(14)
                empty[2:6] = step
                np.testing.assert_allclose(trial[0][14:]-base[0][14:],
                                           flow(0.,empty)[2:6],rtol=1e-10,atol=1e-15)
                np.testing.assert_allclose(trial[1]-base[1],local(0.,empty)[7][2],
                                           rtol=1e-10,atol=1e-17)
            return ans.y[:,-1]
        initial,ref,k = shoot(method,0.,'kinetic')
        _,_,e = shoot(method,0.,'expansion')
        np.testing.assert_array_equal(k[:14],e[:14])
        incoming = solve(early,cut,np.r_[initial[:14],np.zeros(4)])
        np.testing.assert_allclose(incoming[:14],ref[:14],atol=2e-12,rtol=2e-8)
        rows = []
        for label,start in [('C',ref),('K=E',k)]:
            out = solve(cut,end,np.r_[start[:14],incoming[14:]])
            row = np.r_[incoming[14:],out[14:],rates(end,out,count)[1]]
            print(method,count,label,*row,flush=True)
            rows.append(row)
        runs.append(rows)
    np.testing.assert_allclose(*runs,rtol=2e-6,atol=1e-12)
