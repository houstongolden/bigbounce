"""Fourier projection of unexpanded canonical rates at finite amplitude."""
import numpy as np
from functools import lru_cache
from scipy.integrate import solve_ivp
from fourth_flow import stage
from volume_four import H0
from paper_check import d
from absolute_exit import evolve,measure
from constraint_exit import constraints
from tensor_five import fields


@lru_cache(None)
def mesh(m,n):
    assert n>=8*m
    k=np.arange(1,2*m+1)
    phase=np.outer(k,np.arange(n)*2*np.pi/n)
    c,s=np.cos(phase),np.sin(phase)
    return k[1::2],k[::2],c[1::2],s[1::2],c[::2],s[::2]


def pack(x,eps,m):
    a=eps*eps
    out=np.zeros(4+4*m)
    out[:4]=a*x[2:6]+a*a*x[20:24]
    z,p,h,k=out[4:].reshape(4,m)
    z[:2]=a*np.array([x[6],0.])+a*a*x[14:18:2]+a**3*x[28:32:2]
    p[:2]=a*np.array([x[7],0.])+a*a*x[15:18:2]+a**3*x[29:32:2]
    h[:3]=eps*np.array([x[0]+a*(x[8]+x[10])+a*a*x[24],
                         a*x[12]+a*a*x[18]+a**3*x[32],a*a*x[26]])
    k[:3]=eps*np.array([x[1]+a*(x[9]+x[11])+a*a*x[25],
                         a*x[13]+a*a*x[19]+a**3*x[33],a*a*x[27]])
    return out


def rhs(t,state,n,subtract=True):
    args,params=stage(t,np.zeros(14))
    P,L,X,g,V,b,q=args[:7]
    unit,y=params[-2:]
    H=(2*P+L)/3
    w,e,pw,pe=state[:4]
    z,p,h,k=state[4:].reshape(4,-1)
    j,l,ce,se,co,so=mesh(len(z),n)
    Z,zx,zxx=z@ce,-(j*z)@se,-(j*j*z)@ce
    U,T=unit*k@co,-(l*h)@so
    f=dict(zip(('P','L','X','g','V','b','q'),args[:7]),unit=unit,C=params[2])
    v=constraints(f,w,e,pw,pe,Z,zx,zxx,p@ce,U,T,subtract,True)
    N,J,A,B,S,M,r1=(v[key] for key in ('N','J','A','B','shift','M','r1'))
    Y=X/N**2
    assert max(abs(v['h'])) < 1e-12*params[2]
    E=B.mean()-L
    W=2*v['u'].mean()+E
    zd=2*ce@(v['u']-v['u'].mean())/n
    F=1+2e6*Y**3
    Q=J*N*F*q*np.exp(-2*e)
    bg=-P*P-2*P*L+b*(2*P+L)/3+(1-g)*X+5*X**2-V
    rw=J*(-(A*A+2*A*B)/N+b*(2*A+B)/(3*N**3)+N*((1-g)*Y+5*Y**2-V-F*v['curvature']))+N*U**2/J-bg
    re=2*J*N*F*v['curvature']
    rx=-S*M-6*Q*zx
    rxx=-2*(Q-Q.mean())
    dp=((2*ce@rw-j*(se@rx)-j*j*(ce@rxx))/n-2*bg*z-r1*zd)/unit
    dh=2*co@(N*U/J+S*T)/n
    dk=2*l*(so@(Q*T+S*U))/(unit*n)
    return np.r_[W,E,rw.mean()/H0-3*H*pw,re.mean()/H0-3*H*pe,zd,dp,dh,dk]/y


def check(shoot,read,cut,end,experiment=None):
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
        dx=evolve(t,x,16)
        y=stage(t,x)[1][-1]
        for eps in (.05,.1,.2):
            a=pack(x,eps,4)
            expected=pack(dx,eps,4)
            actual=rhs(t,a,64)
            err=abs(actual-expected)*y/H0
            print(label,eps,*map(float,err[[2,3,8,9,16,17,18]]),flush=True)
            assert max(err[[2,3,8,9,16,17,18]])<2e-9
    (experiment or run)(cases,end)


def pair(t,a,n,subtract=True):
    da=rhs(t,a,n,subtract)
    params=stage(t,np.zeros(14))[1]
    da=da*params[-1]/(3*np.sqrt(params[4]*params[6]))
    z,p,h,k=np.stack([a[4:],da[4:]],axis=-1).reshape(4,-1,2)
    phase=np.arange(n)*2*np.pi/n
    j,l,ce,se,co,so=mesh(len(z),n)
    zx=-(j*se.T)@z
    T=-(l*so.T)@h
    mixed=np.column_stack([zx[:,0]*T[:,0],zx[:,1]*T[:,0]+zx[:,0]*T[:,1]])
    return 9*h[1]-4*(np.cos(3*phase)@mixed)/n


def run(cases,end):
    tests=[(4,64,.2,2e-10,True,True,'DOP853'),
           (4,64,.2,2e-12,True,True,'DOP853'),
           (6,96,.2,2e-12,True,False,'DOP853'),
           (6,96,.2,2e-12,True,True,'DOP853'),
           (6,96,.2,2e-12,False,True,'DOP853'),
           (8,128,.2,2e-12,True,True,'DOP853'),
           (6,96,.1,2e-12,True,True,'DOP853'),
           (6,96,.05,2e-12,True,True,'DOP853'),
           (6,96,.2,2e-11,True,True,'RK45')]
    for m,n,eps,rtol,adj,match,method in tests:
        pairs=[]
        for label,t,x in cases:
            if label not in ('C','K','E'):
                continue
            start=pack(x,eps,m)
            def signal(a):
                return pair(t,a,n,adj)/eps**3
            inp=signal(start)
            if label=='C':
                target=inp
            if match and label!='C':
                for col,j in enumerate((5+2*m,5+3*m)):
                    for _ in range(3):
                        trial=start.copy()
                        trial[j]+=eps**3*1e-6
                        slope=(signal(trial)[col]-signal(start)[col])/(eps**3*1e-6)
                        start[j]+=(target[col]-signal(start)[col])/slope
            delta=max(abs(signal(start)-target))
            if match:
                assert delta < 1e-12
            ans=solve_ivp(lambda t,z:rhs(t,z,n,adj),(t,end),start,method=method,
                          rtol=rtol,atol=rtol*1e-5)
            assert ans.success
            out=pair(end,ans.y[:,-1],n,adj)/eps**3
            print('trajectory',label,ans.nfev,max(abs(inp-target)),delta,*map(float,out),flush=True)
            pairs.append(out)
        ratios=[float(np.linalg.norm(v-pairs[0])/np.linalg.norm(pairs[0])) for v in pairs[1:]]
        print('Q',m,n,eps,rtol,adj,match,method,*ratios,flush=True)
        assert ratios[0]<2.08439509184<ratios[1]
