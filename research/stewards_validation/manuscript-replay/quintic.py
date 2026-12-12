"""Fifth-order field-slice response for a specified higher-order preparation."""
import os, subprocess, sys, tempfile, io, tarfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
if len(sys.argv)!=2:
    raise SystemExit("Supply an existing scratch parent")
if sys.argv[1]!='refined':
    paths=['papers/cubic-boundary-response/code','papers/cubic-boundary-response/data',
           'research/stewards_validation/cubic-clock-persistence']
    ref='e97a5ee4ccb70d3f9ec96777b2852219bd77484f'
    with tempfile.TemporaryDirectory(dir=sys.argv[1]) as tmp:
        here=Path(__file__).resolve()
        data=subprocess.check_output(['git','archive',ref,*paths],cwd=here.parents[3])
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(tmp,filter='data')
        subprocess.run([sys.executable,'-B',here,'refined'],cwd=Path(tmp)/paths[2],check=True)
    sys.exit()

sys.path.insert(0,os.getcwd())
from matched_curvature import signal,match,flow,d,cut,end,sol,solve_ivp,np
from fourth_flow import stage,response,project
from scipy.special import roots_legendre
from paper_check import local

theta=.6128801228754006
grid=np.arange(16)*2*np.pi/16
c1,c2,c3,c4=np.cos(np.outer(range(1,5),grid))
s1,s2,s3,s4=np.sin(np.outer(range(1,5),grid))
def rhs(t,x,audit=False):
    args,params=stage(t,x)
    D,B,C,delta,F,G,q,unit,y=params
    _,_,X,_,_,_,_,w,E,a0,a2,xi,Z,_,_,_,v,p1,p3,A,t1,t3=args
    src=project(args)
    dz2,dp2,dz4,dp4,b2,b4=response(x[14:18],src,params)
    z2,m2,z4,m4,b,p=x[14:]
    j2=m2*unit+dz2-B*b2-src[0,2]
    j4=m4*unit+dz4-B*b4-src[1,2]
    h=w+2*Z*c2
    r=h-2*E
    alpha=a0+a2*c2
    beta=b2*c2+b4*c4
    H4=2*(z2*c2+z4*c4)
    shift=xi*s2/2
    shift4=j2*s2/2+j4*s4/4
    U=v*c1
    U3=p1*c1+p3*c3
    T=-A*s1
    T3=-t1*s1-3*t3*s3
    velocity=(alpha-h)*U3+(beta-H4+h*h/2-alpha*h)*U+shift*T3+shift4*T
    grad=(F*r+G*alpha)*T3+(F*(H4+r*r/2)+G*(beta+alpha*r)+15*(F-1)*alpha**2)*T
    flux=q*grad+shift*U3+shift4*U
    db=unit*p+2*np.mean(c3*velocity)
    dp=(-9*F*q*b+6*np.mean(s3*flux))/unit
    if audit:
        # Extract the sigma^2 term directly from the nonlinear velocity and flux.
        # Inject arbitrary fourth-order homogeneous pieces to test selection.
        z=.1*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
        N=1+z*alpha+z*z*(beta+.017)
        W=z*h+z*z*(H4-.013)
        axial=z*E+z*z*.021
        S=z*shift+z*z*shift4
        fullU=U+z*U3+z*z*unit*p*c3
        fullT=T+z*T3-z*z*3*b*s3
        assert np.max(abs(N-1))<.5
        vel=N*np.exp(-W)*fullU+S*fullT
        current=q*np.exp(W-2*axial)*(N+2e6*X**3/N**5)*fullT+S*fullU
        check=np.array([2*np.mean(c3*vel/z**2),6*np.mean(s3*current/z**2)/unit])
        np.testing.assert_allclose(check,[db,dp],rtol=2e-6,atol=1e-16)
    return np.r_[flow(t,x[:14]),np.array([dz2,dp2,dz4,dp4,db,dp])/y]

def read(t,x):
    y=sol(t)[1]
    args,params=stage(t,x)
    F,q=params[4],params[6]
    freq=3*np.sqrt(F*q)
    def product(a,b):
        return np.array([a[0]*b[0],a[0]*b[1]+a[1]*b[0]])
    z=np.stack([x,rhs(t,x)*y/freq],axis=1)
    term=9*z[18]+2*product(z[6],z[8]+z[10])+2*product(z[0],z[14]-2*z[16])
    return np.r_[signal(t,x[:14])*[1,y/freq],term]

def shoot(method,p4):
    def solve(lo,hi,x):
        ans=solve_ivp(rhs,(lo,hi),x,method=method,rtol=2e-10,atol=2e-19,dense_output=True)
        assert ans.success
        return ans.sol
    amplitude=.8192279148168076
    p=-.46656965309535636
    _,_,K,F,*_=local(d['early_phi'],np.zeros(14))
    scale=K*np.sqrt(F)*np.exp(3*sol(d['early_phi'])[4])/d['fixed_momentum_unit']
    c,s=np.cos(theta),np.sin(theta)
    initial=np.r_[amplitude*c-p*s/scale,p*c+amplitude*s*scale,np.zeros(18)]
    initial[17]=p4
    ref=solve(d['early_phi'],cut,initial)(cut)
    alt=ref.copy()
    alt[6:8]=0
    alt[:14]=match(cut,ref[:14],alt[:14])
    target=read(cut,ref)
    alt[18]+=(target[2]-read(cut,alt)[2])/9
    _,params=stage(cut,ref)
    alt[19]+=(target[3]-read(cut,alt)[3])*np.sqrt(params[4]*params[6])/(3*params[7])
    np.testing.assert_allclose(read(cut,alt),target,atol=1e-13,rtol=1e-10)
    paths=[solve(cut,end+.01,x) for x in (ref,alt)]
    for path in paths:
        for t in (cut,0.,end):
            rhs(t,path(t),audit=True)
    out=[]
    print(method,'P4',p4,'width Q C5norm M5norm joint5 dQ/dsigma',flush=True)
    nodes,weights=roots_legendre(24 if method=='DOP853' else 32)
    for width in (0,.0001,.0005,.001,.005,.01):
        panels=max(1,round(width/.001))
        times=end+width*((2*np.arange(panels)[:,None]+1+nodes)/panels-1)
        times=times.ravel() if width else [end]
        wt=np.tile(weights,panels)/np.array([sol(t)[1] for t in times]) if width else np.ones(1)
        wt/=wt.sum()
        samples=np.array([[read(t,f(t))*np.sqrt(a) for t,a in zip(times,wt)] for f in paths])
        C,M=samples[:,:,:2].reshape(2,-1)
        U,V=samples[:,:,2:].reshape(2,-1)
        norm=np.linalg.norm
        Q=norm(M-C)/norm(C)
        slope=Q*((M-C)@(V-U)/norm(M-C)**2-C@U/norm(C)**2)
        row=[width,Q,norm(U),norm(V),np.hypot(norm(U),norm(V)),slope]
        print(*('%.10g'%a for a in row),flush=True)
        out.append(row)
    return np.array(out)
a=shoot('DOP853',0.)
b=shoot('Radau',0.)
np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-12)
plus=shoot('DOP853',.01)
minus=shoot('DOP853',-.01)
np.testing.assert_allclose((plus[:,-1]+minus[:,-1])/2,a[:,-1],rtol=1e-5,atol=1e-9)
for p4,expected in ((.01,plus),(-.01,minus)):
    control=shoot('Radau',p4)
    np.testing.assert_allclose(control,expected,rtol=2e-5,atol=1e-11)
assert np.all(plus[:,-1]>0) and np.all(minus[:,-1]<0)
