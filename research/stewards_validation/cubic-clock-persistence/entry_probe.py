"""Numerical entry mismatch for the rounded elapsed-time example only."""
from math import exp, sqrt
from scipy.integrate import solve_ivp
from exceptional import elapsed, jet, R, K, acb_mat

s0 = R('9.39740978684667e-6')
v0 = R('6.42510310594978e-6')
bg = jet.background(s0,K)
initial = [1,v0,0,0,0,0,0]
base = elapsed.column(bg,initial)[:5]
cols = []
for i in range(2,7):
    trial = initial.copy()
    trial[i] = 1
    cols.append([x-y for x,y in zip(elapsed.column(bg,trial)[:5],base,strict=True)])
fit = acb_mat(cols).transpose().solve(acb_mat([[-x] for x in base]))
Z0,u0,_,_,h0 = [float(fit[i,0].real) for i in range(5)]
k = float(K.real)


def profile(z,c,a,b):
    l,r = exp(a*z),exp(b*z)
    return c/(l+r),-c*(a*l+b*r)/(l+r)**2


def rhs(z,state):
    H,y,s,l,A,v,Z,u,h = state
    X = y*y/2
    g,gp = profile(z,2.2,-sqrt(200),sqrt(50))
    V,Vp = profile(z,-2e-8,-sqrt(20),100*sqrt(20))
    ray = (1-g)*X+5*X*X-V+3*(H*H+s*s)
    den = 1-g+.018*H*y+30*X+.000054*X*X
    dy = (.009*X*ray-3*H*y*(1-g+10*X+.009*H*y)+gp*X-Vp)/den
    b = .003*y**3
    D,B,C = H-s-b/2,2*H+s-b,X*den
    if y<=0 or C<=0:
        raise ArithmeticError('outside regular domain')
    q,F,G = k*k*exp(-2*l),1+2e6*X**3,1-1e7*X**3
    hx = -v*A/4
    alpha = (D*u-((B-D)*3*s+4*G*q)*Z+(v*v-G*q*A*A)/4-(B-D)*hx)/C
    zd = 3*s*Z+D*alpha+hx
    xi = u+zd-B*alpha
    ud = 4*q*(F*Z+G*alpha)-3*s*xi+(v*v+F*q*A*A)/2-3*H*u
    return [r/y for r in (.003*X*dy-ray/2,dy,-3*H*s,H+2*s,v,-3*H*v-F*q*A,zd,ud,-alpha)]


data = [0,float(bg[-2][0].real),float(s0.real),0,1,float(v0.real),Z0,u0,h0]
if __name__ == '__main__':
    print('bounce h',h0)
    for method in ('DOP853','Radau'):
        for tol in (1e-9,1e-11):
            sol = solve_ivp(rhs,(0,-.16),data,method=method,rtol=tol,atol=tol*1e-8)
            assert sol.success and sol.t[-1]==-.16
            print(method,tol,'entry h',sol.y[-1,-1])

    # A constant offset of h is conserved. Check a forward replay with h(entry)=0.
    start = sol.y[:,-1].copy()
    start[-1] = 0
    back = solve_ivp(rhs,(-.16,0),start,method='DOP853',rtol=1e-12,atol=1e-20)
    assert back.success and back.t[-1]==0
    print('synchronized bounce h',back.y[-1,-1])
    print('largest absolute return error excluding h',max(abs(back.y[:-1,-1]-data[:-1])))
    print('offset check',back.y[-1,-1]+sol.y[-1,-1]-h0)
