"""Pointwise nonlinear lapse and shift on fixed canonical slices."""
import numpy as np
from scipy.integrate import solve_ivp
from paper_check import d
from tensor_five import fields, even
from volume_four import H0
from absolute_exit import evolve,measure


def constraints(f,w,e,pw,pe,Z,zx,zxx,pz,U,T,subtract=True,full=False):
    P,L,X,g,V,b,q,unit,C=(f[k] for k in ('P','L','X','g','V','b','q','unit','C'))
    phase=np.arange(len(Z))*2*np.pi/len(Z)
    modes=np.arange(2,len(Z)//2,2)
    co=np.cos(np.outer(modes,phase))
    si=np.sin(np.outer(modes,phase))
    r1=-2*(P+L)+2*b/3
    J=np.exp(w+2*Z)
    M=r1+2*(pw*H0+unit*pz+r1*Z)
    source=-M*zx-2*U*T
    # R = minus the sum of log-volume and axial canonical momenta.
    R=2*P-b/3-(pe+pw)*H0-((2*si@source/len(Z))/modes)@co
    curvature=q*np.exp(-2*e)*(2*zxx+3*zx*zx+T*T)
    base=P*P+2*P*L-b*(2*P+L)-(1-g)*X-15*X*X-V
    def local(N):
        A=N*(R/J+b/(3*N**3))/2
        B=N*(-M/(2*J)+b/(3*N**3))-A
        Y=X/N**2
        h=(A*A+2*A*B)/N**2-b*(2*A+B)/N**4-(1-g)*Y-15*Y**2-V
        h-=(1-1e7*Y**3)*curvature+U**2/J**2
        return A,B,h-(base if subtract else 0.)
    N=np.ones_like(Z)
    for _ in range(5):
        A,B,h=local(N)
        derivative=local(N+1e-20j)[2].imag/1e-20
        assert min(derivative)>C
        N-=h/derivative
    A,B,h=local(N)
    # Reconstruct all momenta from the solved rates.
    pu=J*(-(A+B)/N+b/(3*N**3))
    pe_full=J*(B-A)/N
    np.testing.assert_allclose(2*pu,M,atol=2e-18,rtol=1e-13)
    np.testing.assert_allclose(pe_full.mean(),L-P+pe*H0,atol=2e-18,rtol=1e-13)
    deriv=-(modes*(2*co@R/len(Z)))@si
    assert max(abs(deriv-source))<1e-15*H0+1e-11*max(abs(R))
    div=B.mean()-B
    shift=((2*co@div/len(Z))/modes)@si
    u=A-P+shift*zx
    if full:
        return locals()
    return N,div,shift,u-u.mean(),max(abs(h))/C,base/C


def inspect(t,x,count,eps,subtract=True):
    f=fields(t,x[:28],count)
    y,unit,c,s=(f[k] for k in ('y','unit','c','s'))
    ce,se=c[1::2],s[1::2]
    a=eps**2
    w,e,pw,pe=a*x[2:6]+a*a*x[20:24]
    z=a*np.array([x[6],0.])+a*a*x[14:18:2]+a**3*x[28:32:2]
    p=a*np.array([x[7],0.])+a*a*x[15:18:2]+a**3*x[29:32:2]
    U,T=[eps*(f[i]+a*f[i+'3']+a*a*f[i+'5']) for i in ('U','T')]
    U+=eps**7*unit*x[33]*c[2]
    T-=eps**7*3*x[32]*s[2]
    N,div,shift,zd,err,base=constraints(f,w,e,pw,pe,z@ce,-(even*z)@se,
                                         -(even**2*z)@ce,p@ce,U,T,subtract)
    dx=evolve(t,x,count)*y
    series=a*np.array([dx[6],0.])+a*a*dx[14:18:2]+a**3*dx[28:32:2]
    vel=N*np.exp(-w-2*z@ce)*U+shift*T
    predicted=eps**3*(dx[12]+a*dx[18]+a*a*dx[32])
    return np.r_[err,abs(base),max(abs(2*ce@zd/count-series))/H0,
                 abs(2*c[2]@vel/count-predicted)/H0,
                 max(abs(N-1-a*f['alpha']-a*a*f['beta']))]


def check(shoot,cut,end):
    initial,ref,k=shoot('DOP853',0.,'kinetic')
    _,_,e=shoot('DOP853',0.,'expansion')
    ans=solve_ivp(lambda t,x:evolve(t,x,16),(d['early_phi'],end),np.r_[initial,np.zeros(14)],
                  method='DOP853',rtol=2e-11,atol=2e-19,dense_output=True)
    assert ans.success
    incoming=ans.sol(cut)
    target=measure(cut,incoming,16)
    cases=[('C',cut,incoming),('bounce',0.,ans.sol(0.)),('exit',end,ans.sol(end))]
    for label,lower in [('K',k),('E',e)]:
        x=np.r_[lower,incoming[20:]]
        x[32]+=(target[0]-measure(cut,x,16)[0])/9
        f=fields(cut,x[:28],16)
        x[33]+=(target[1]-measure(cut,x,16)[1])*np.sqrt(f['F']*f['q'])/(3*f['unit'])
        cases.append((label,cut,x))
    for label,t,x in cases:
        rows=[]
        for eps in (.025,.05,.1,.2):
            row=inspect(t,x,64,eps)
            fine=inspect(t,x,128,eps)
            raw=inspect(t,x,64,eps,False)
            assert max(row[0],fine[0],raw[0])<1e-14
            assert max(row[2:])<2e-11
            np.testing.assert_allclose(row[2:],fine[2:],rtol=0.,atol=1e-14)
            rows.append(row)
            print(label,eps,*row,*raw[2:],flush=True)
        if label in ('K','E'):
            orders=np.log2(rows[-1][2:]/rows[-2][2:])
            np.testing.assert_allclose(orders,[8.,9.,6.],atol=.05)
            print(label,'orders',*orders)
