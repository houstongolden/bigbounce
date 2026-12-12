"""Fourth-order scalar forcing by variation of the axial Routhian."""
import numpy as np
import sympy as s


def build():
    P,L,X,g,V,b,q = s.symbols('P L X g V b q')
    W,E,N,S,Sx,Zx,Zxx,Zt,Et = s.symbols('W E N S Sx Zx Zxx Zt Et')
    U,T = s.symbols('U T')  # tensor momentum and spatial derivative divided by epsilon
    r = s.Symbol('r')
    a,c = P+Zt-S*Zx,L+Et-Sx
    Y = X/N**2
    density = s.exp(W)*((-a*a-2*a*c)/N+b*(2*a+c)/(3*N**3)
              +N*((1-g)*Y+5*Y**2-V)
              -N*(1+2000000*Y**3)*q*s.exp(-2*E)*(2*Zxx+3*Zx**2+r*T**2))
    density -= r*(N*s.exp(-W)*U**2+2*S*U*T)
    params = (P,L,X,g,V,b,q)
    lower = (W,E,N,S,Sx,Zx,Zxx,Zt,Et)
    v,p3,t1,t3 = s.symbols('v p3 t1 t3')
    sub = {w:r*w for w in lower}
    sub.update({N:1+r*N,U:v+r*p3,T:t1+r*t3})
    result = []
    for variable in (N,S,Sx,Zt,W,Zx,Zxx):
        term = density.diff(variable).subs(sub,simultaneous=True)
        result.append(term.diff(r,2).subs(r,0)/2)
    return s.lambdify((*params,*lower,v,p3,t1,t3),result,'numpy',cse=True)


projected = build()


def angles(count):
    x = np.arange(count)*2*np.pi/count
    return np.cos(np.outer(range(1,5),x)),np.sin(np.outer(range(1,5),x))


grid = angles(16)


def project(args,order=projected,mesh=grid):
    (P,L,X,g,V,b,q,w,E,a0,a2,xi,Z,zd,wd,ed,v,p1,p3,A,t1,t3) = args
    (c1,c2,c3,c4),(s1,s2,s3,s4) = mesh
    RN,RS,RSx,RM,RW,Rx,Rxx = order(P,L,X,g,V,b,q,w+2*Z*c2,E,a0+a2*c2,
        xi*s2/2,xi*c2,-2*Z*s2,-4*Z*c2,(wd-ed)/2+zd*c2,ed,
        v*c1,p1*c1+p3*c3,-A*s1,-t1*s1-3*t3*s3)
    return np.array([[np.mean(c*RN),np.mean(c*RSx+sn*RS/n),np.mean(c*RM),
                      np.mean(2*c*RW-n*sn*Rx-n*n*c*Rxx)]
                     for n,c,sn in ((2,c2,s2),(4,c4,s4))])
