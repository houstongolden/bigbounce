"""Fifth-order field-slice response for a specified higher-order preparation."""
import os, subprocess, sys, tempfile, io, tarfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
mode=sys.argv[2] if len(sys.argv)==3 else ''
if mode in ('finite','nonlinear','constraint','physical','absolute','tensor5','hom4','budget','contrast','pullback','conditioning','compare'):
    sys.argv.pop()
absolute,tensor5,hom4,budget,conditioning,compare=[mode==m for m in
    ('absolute','tensor5','hom4','budget','conditioning','compare')]
contrast=mode in ('finite','nonlinear','constraint','physical','absolute','tensor5','hom4','budget','contrast')
pullback=contrast or mode=='pullback'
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
        sys_flags=[mode] if mode else []
        subprocess.run([sys.executable,'-B',here,'refined']+sys_flags,cwd=Path(tmp)/paths[2],check=True)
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

def geometry(t,x):
    args,params=stage(t,x)
    P,L,X,g,V,b,q,w,E,a0,a2,xi,Z,zd,wd,ed,*_=args
    D,B,C,delta,F,G,_,unit,y=params
    src=project(args)
    _,_,dz,_,_,beta=response(x[14:18],src,params)
    div=unit*x[17]+dz-B*beta-src[1,2]
    transverse=dz-P*beta-xi*Z/2-a2*(zd-P*a2)/2
    axial=-div-L*beta+a2*(xi+L*a2)/2
    return np.array([2*x[16]+Z**2,-2*beta+1.5*a2**2,2*transverse+axial])

def slopes(t,x):
    args,params=stage(t,x)
    D,B,C,delta,F,G,q,unit,y=params
    db=D*unit/C
    # Check local inversion gain against a target perturbation in model units.
    values=np.array([-2*db,-unit-1.5*args[5]*db])
    assert np.isfinite(values).all() and np.all(1e-15/abs(values)<1e-9)
    return values

if conditioning:
    for t in (d['early_phi'],cut):
        x=np.zeros(20)
        derivative=slopes(t,x)
        shifted=x.copy()
        shifted[17]=1.
        np.testing.assert_allclose(geometry(t,shifted)[1:]-geometry(t,x)[1:],derivative,rtol=1e-10,atol=0)
        print('phi',t,'slopes',*derivative,'P4 change for 1e-15 field error',*(1e-15/abs(derivative)))
    sys.exit()

def impose(t,x,target,rule):
    i={'kinetic':1,'expansion':2}[rule]
    x[16]+=(target[0]-geometry(t,x)[0])/2
    slope=slopes(t,x)[i-1]
    x[17]+=(target[i]-geometry(t,x)[i])/slope
    np.testing.assert_allclose(geometry(t,x)[[0,i]],target[[0,i]],rtol=2e-9,atol=1e-17)

def shoot(method,p4,rule='canonical'):
    def solve(lo,hi,x):
        ans=solve_ivp(rhs,(lo,hi),x,method=method,rtol=2e-12 if contrast else 2e-10,
                      atol=2e-21 if contrast else 2e-19,dense_output=True)
        assert ans.success
        return ans.sol
    amplitude=.8192279148168076
    p=-.46656965309535636
    _,_,K,F,*_=local(d['early_phi'],np.zeros(14))
    scale=K*np.sqrt(F)*np.exp(3*sol(d['early_phi'])[4])/d['fixed_momentum_unit']
    c,s=np.cos(theta),np.sin(theta)
    initial=np.r_[amplitude*c-p*s/scale,p*c+amplitude*s*scale,np.zeros(18)]
    if isinstance(p4,str):
        impose(d['early_phi'],initial,np.zeros(3),p4)
    else:
        initial[17]=p4
    ref=solve(d['early_phi'],cut,initial)(cut)
    alt=ref.copy()
    alt[6:8]=0
    alt[:14]=match(cut,ref[:14],alt[:14])
    if rule!='canonical':
        impose(cut,alt,geometry(cut,ref),rule)
    if compare:
        print('rule',rule,'early P4',initial[17],'restart shift',*(alt[16:18]-ref[16:18]),flush=True)
    target=read(cut,ref)
    alt[18]+=(target[2]-read(cut,alt)[2])/9
    _,params=stage(cut,ref)
    np.testing.assert_array_equal(stage(cut,alt)[1],params)
    alt[19]+=(target[3]-read(cut,alt)[3])*np.sqrt(params[4]*params[6])/(3*params[7])
    np.testing.assert_allclose(read(cut,alt),target,atol=1e-13,rtol=1e-10)
    if pullback:
        return initial,ref,alt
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
if mode=="finite":
    from finite_match import run
    from nonlinear_exit import check
    check(shoot,read,cut,end,run)
    sys.exit()
if mode=="nonlinear":
    from nonlinear_exit import check
    check(shoot,read,cut,end)
    sys.exit()
if mode=="constraint":
    from constraint_exit import check
    check(shoot,cut,end)
    sys.exit()
if mode=="physical":
    from physical_exit import check
    check(shoot,read,cut,end)
    sys.exit()
if absolute:
    from absolute_exit import check
    check(shoot,read,cut,end)
    sys.exit()
if tensor5:
    from tensor_five import check
    check(shoot,rhs,read,cut,end)
    sys.exit()
if hom4:
    from volume_four import check
    check(shoot,cut,end)
    sys.exit()
if budget:
    from exit_budget import check
    check(shoot,rhs,read,cut,end)
    sys.exit()
if contrast:
    from exit_contrast import check
    check(shoot,rhs,read,cut,end)
    sys.exit()
if pullback:
    from early_paths import check
    check(shoot,rhs,read,geometry,d['early_phi'],cut,end)
    sys.exit()
if compare:
    for rule in ('kinetic','expansion','canonical'):
        for p in (0.,'kinetic','expansion',-.01,.01):
            if rule=='canonical' and not isinstance(p,str):
                continue
            result=shoot('DOP853',p,rule)
            control=shoot('Radau',p,rule)
            np.testing.assert_allclose(result,control,rtol=3e-5,atol=1e-10)
    sys.exit()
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
