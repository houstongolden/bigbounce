"""Absolute third harmonic through seventh order for one extension at the cut."""
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from fourth_flow import response
from paper_check import d
from tensor_five import fields, even


def build():
    P,L,X,g,V,b,q=pars=sp.symbols('P L X g V b q')
    W,E,N,S,D,z,l,u,v=variables=sp.symbols('W E N S D z l u v')
    U,T=sp.symbols('U T')
    r=sp.Symbol('r')
    a,c=P+u-S*z,L+v-D
    Y=X/N**2
    density=sp.exp(W)*((-a*a-2*a*c)/N+b*(2*a+c)/(3*N**3)
        +N*((1-g)*Y+5*Y**2-V)
        -N*(1+2000000*Y**3)*q*sp.exp(-2*E)*(2*l+3*z**2+r*T**2))
    density-=r*(N*sp.exp(-W)*U**2+2*S*U*T)
    low=sp.symbols('h0:9')
    high=sp.symbols('k0:9')
    tensor=sp.symbols('t0:6')
    sub={var:r*i+r*r*j for var,i,j in zip(variables,low,high,strict=True)}
    sub[N]+=1
    sub[U],sub[T]=[sum(r**i*tensor[2*i+j] for i in range(3)) for j in range(2)]
    deriv=[density.diff(var).subs(sub,simultaneous=True) for var in (N,S,D,u,W,z,l)]
    coeff=[f.diff(r,3).subs(r,0)/6 for f in deriv]
    return sp.lambdify((*pars,*low,*high,*tensor),coeff,'numpy',cse=True)


sources=build()


def evolve(t,x,count,audit=False,observables=False):
    f=fields(t,x[:28],count)
    def get(names):
        return [f[key] for key in names.split()]
    P,L,X,g,V,b,q,E,xi,Z,zd,wd,ed=get('P L X g V b q E xi Z zd wd ed')
    ce,se,c,s,lower,scalar,div=get('ce se c s lower scalar div')
    h,H4,alpha,beta,shift,shift4=get('h H4 alpha beta shift shift4')
    U,T,U3,T3,U5,T5=get('U T U3 T3 U5 T5')
    F,G,B,unit,y=get('F G B unit y')
    low=(h,E,alpha,shift,xi*ce[0],-2*Z*se[0],-4*Z*ce[0],(wd-ed)/2+zd*ce[0],ed)
    high=(H4,x[21],beta,shift4,div@ce,-(even*x[14:18:2])@se,
          -(even**2*x[14:18:2])@ce,(lower[14]-lower[15])*y/2+scalar[:4:2]@ce,lower[15]*y)
    rn,rs,rsx,rm,rw,rx,rxx=sources(P,L,X,g,V,b,q,*low,*high,U,T,U3,T3,U5,T5)
    src=np.column_stack([ce@rn,ce@rsx+(se@rs)/even,ce@rm,
                         2*(ce@rw)-even*(se@rx)-even**2*(ce@rxx)])/count
    rates=response(x[28:32],src,f['params'])
    div6=x[29:32:2]*unit+rates[:4:2]-B*rates[4:]-src[:,2]
    H6=2*x[28:32:2]@ce
    gamma=rates[4:]@ce
    shift6=(div6/even)@se
    if observables:
        from physical_exit import local_fields
        return local_fields(locals())
    R=h-2*E
    R4=H4-2*x[21]
    vel=(alpha-h)*U5+(beta-H4+h*h/2-alpha*h)*U3
    vel+=(gamma-H6+h*H4-h**3/6+alpha*(h*h/2-H4)-beta*h)*U
    vel+=shift*T5+shift4*T3+shift6*T
    g2=F*R+G*alpha
    g4=F*(R4+R**2/2)+G*(beta+R*alpha)+15*(F-1)*alpha**2
    g6=F*(H6+R*R4+R**3/6)+G*(gamma+R*beta+(R4+R**2/2)*alpha)
    g6+=(F-1)*(30*alpha*beta-35*alpha**3+15*R*alpha**2)
    flux=q*(g2*T5+g4*T3+g6*T)+shift*U5+shift4*U3+shift6*U
    da=unit*x[33]+2*np.mean(c[2]*vel)
    dp=(-9*F*q*x[32]+6*np.mean(s[2]*flux))/unit
    if audit:
        verify(locals())
    return np.r_[f['result'],rates[:4]/y,da/y,dp/y]


def measure(t,x,count):
    f=fields(t,x[:28],count)
    scale=f['y']/(3*np.sqrt(f['F']*f['q']))
    z=np.column_stack([x,evolve(t,x,count)*scale])
    def mul(a,b):
        return np.array([a[0]*b[0],a[0]*b[1]+a[1]*b[0]])
    result=9*z[32]+2*(mul(z[0],z[28]-2*z[30])+mul(z[8]+z[10],z[14]-2*z[16])
                      +mul(z[6],z[24]-5*z[26]))

    # Direct spatial sampling with additional harmonics six and seven.
    phase=np.arange(32)*np.pi/16
    def sine(j):
        return -j*np.sin(j*phase)[:,None]
    def prod(a,b):
        return np.column_stack([a[:,0]*b[:,0],a[:,1]*b[:,0]+a[:,0]*b[:,1]])
    z2=sine(2)*z[6]
    z4=sine(2)*z[14]+sine(4)*z[16]
    z6=sine(2)*z[28]+sine(4)*z[30]+sine(6)*[.001,.002]
    t1=sine(1)*z[0]
    t3=sine(1)*(z[8]+z[10])+sine(3)*z[12]
    t5=sine(1)*z[24]+sine(3)*z[18]+sine(5)*z[26]
    sample=9*np.cos(3*phase)[:,None]*z[32]+49*np.cos(7*phase)[:,None]*[.001,.002]
    sample-=2*(prod(z2,t5)+prod(z4,t3)+prod(z6,t1))
    np.testing.assert_allclose(2*np.mean(np.cos(3*phase)[:,None]*sample,axis=0),
                               result,atol=1e-15,rtol=0.)
    return result


def check(shoot,read,cut,end):
    runs=[]
    for method,count in [('DOP853',16),('Radau',32)]:
        def solve(lo,hi,x):
            ans=solve_ivp(lambda t,a:evolve(t,a,count),(lo,hi),x,method=method,
                          rtol=2e-10,atol=2e-18,dense_output=True)
            assert ans.success
            for t in np.r_[np.linspace(lo,hi,5),[0.] if lo<0<hi else []]:
                evolve(t,ans.sol(t),count,True)
            return ans.y[:,-1]
        initial,ref,k=shoot(method,0.,'kinetic')
        _,_,e=shoot(method,0.,'expansion')
        incoming=solve(d['early_phi'],cut,np.r_[initial,np.zeros(14)])
        np.testing.assert_allclose(incoming[:20],ref,rtol=1e-7,atol=5e-13)
        target=measure(cut,incoming,count)
        rows=[]
        for label,state in [('C',ref),('K',k),('E',e)]:
            start=np.r_[state,incoming[20:]]
            start[32]+=(target[0]-measure(cut,start,count)[0])/9
            f=fields(cut,start[:28],count)
            start[33]+=(target[1]-measure(cut,start,count)[1])*np.sqrt(f['F']*f['q'])/(3*f['unit'])
            np.testing.assert_allclose(measure(cut,start,count),target,atol=1e-15,rtol=0)
            out=solve(cut,end,start)
            row=np.r_[out[28:32],read(end,out[:20]),measure(end,out,count)]
            rows.append(row)
            print(method,count,label,*row,flush=True)
        c,u,v=np.array(rows)[:,4:].reshape(3,3,2)
        np.testing.assert_allclose(v[2]-u[2],[-2.001005534e-13,3.242146097e-8],atol=1e-15,rtol=1e-7)
        def coeff(a):
            n=a[0]@a[0]
            r=a[0]@a[1]/n
            return r,a[0]@a[2]/n+(a[1]@a[1]/n-r*r)/2
        r,b=coeff(c)
        results=[]
        for p in (u,v):
            q=np.linalg.norm(p[0]-c[0])/np.linalg.norm(c[0])
            l,j=coeff(p-c)
            results.append([q,q*(l-r),q*(j-b-r*(l-r))])
        print(method,'Q0 slope quadratic K then E',*np.ravel(results),flush=True)
        np.testing.assert_allclose(results[1][2]-results[0][2],.00130111223,atol=2e-9)
        runs.append(np.r_[np.ravel(rows),np.ravel(results)])
    np.testing.assert_allclose(*runs,rtol=3e-6,atol=0)


def verify(env):
    def get(keys):
        return [env[key] for key in keys.split()]
    P,L,X,g,V,b,q,low,high,src,unit=get('P L X g V b q low high src unit')
    U,T,U3,T3,U5,T5,ce,se,c,s,count=get('U T U3 T3 U5 T5 ce se c s count')
    x,H6,gamma,shift6,da,dp=get('x H6 gamma shift6 da dp')
    z=.45*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
    W,E,n,S,D,zx,zxx,u,v=[z*i+z*z*j for i,j in zip(low,high,strict=True)]
    N=1+n
    assert np.max(abs(n))<.4
    mom=U+z*U3+z*z*U5
    grad=T+z*T3+z*z*T5
    A=P+u-S*zx
    C=L+v-D
    Y=X/N**2
    J=np.exp(W)
    R=q*np.exp(-2*E)*(2*zxx+3*zx**2+z*grad**2)
    F=1+2e6*Y**3
    Q=J*N*F*q*np.exp(-2*E)
    rn=J*((A*A+2*A*C)/N**2-b*(2*A+C)/N**4-(1-g)*Y-15*Y**2-V-(6-5*F)*R)-z*mom**2/J
    rm=J*(-2*(A+C)/N+2*b/(3*N**3))
    rs=-rm*zx-2*z*mom*grad
    rsx=J*(2*A/N-b/(3*N**3))
    rw=J*(-(A*A+2*A*C)/N+b*(2*A+C)/(3*N**3)+N*((1-g)*Y+5*Y**2-V-F*R))+z*N*mom**2/J
    rx=-S*rm-6*Q*zx
    rxx=-2*Q
    proj=np.stack([rn@ce.T,rsx@ce.T+(rs@se.T)/even,rm@ce.T,
                   2*(rw@ce.T)-even*(rx@se.T)-even**2*(rxx@ce.T)],axis=2)
    extracted=np.mean(proj/z[:,:,None]**3,axis=0)/count
    np.testing.assert_allclose(extracted,src,atol=1e-16,rtol=1e-6)
    N=N+z**3*gamma
    W=W+z**3*H6
    S=S+z**3*shift6
    mom=mom+z**3*unit*x[33]*c[2]
    grad=grad-z**3*3*x[32]*s[2]
    vel=N*np.exp(-W)*mom+S*grad
    flux=q*np.exp(W-2*E)*(N+2e6*X**3/N**5)*grad+S*mom
    # Probe an arbitrary homogeneous sixth-order axial scale.
    probe=q*np.exp(W-2*(E+.037*z**3))*(N+2e6*X**3/N**5)*grad+S*mom
    np.testing.assert_allclose(6*np.mean(s[2]*(probe-flux)/z**3)/unit,
                               0.,atol=2e-16)
    pair=[2*np.mean(c[2]*vel/z**3),6*np.mean(s[2]*flux/z**3)/unit]
    np.testing.assert_allclose(pair,[da,dp],atol=2e-16,rtol=1e-6)
