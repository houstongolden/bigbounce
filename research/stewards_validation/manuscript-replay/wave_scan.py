"""Matched curvature sensitivity at equal early quadratic tensor energy."""
import os, subprocess, sys, tempfile, io, tarfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
if len(sys.argv)!=2:
    raise SystemExit("Supply an existing scratch parent")
if sys.argv[1]!='refined':
    paths=['papers/cubic-boundary-response/code','papers/cubic-boundary-response/data',
           'research/stewards_validation/cubic-clock-persistence']
    ref='190a13522684c3ae56db82bf087698e926ee631a'
    with tempfile.TemporaryDirectory(dir=sys.argv[1]) as tmp:
        here=Path(__file__).resolve()
        data=subprocess.check_output(['git','archive',ref,*paths],cwd=here.parents[3])
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(tmp,filter='data')
        subprocess.run([sys.executable,'-B',here,'refined'],cwd=Path(tmp)/paths[2],check=True)
    sys.exit()

sys.path.insert(0,os.getcwd())
from matched_curvature import signal,match,flow,d,cut,end,sol,solve_ivp,np
from matched_difference import ode
from paper_check import axis,local
from scipy.optimize import brentq
errors=[]
energies=[]

early=d['early_phi']
base=np.array([.8192279148168076,-.46656965309535636])
unit=lambda t:d['fixed_momentum_unit']*np.exp(-3*sol(t)[4])
omega=d['fixed_k']*np.exp(-axis(early))*np.sqrt(1+2e6*(sol(early)[1]**2/2)**3)
scale=omega/unit(early)
radius=np.hypot(base[0],base[1]/scale)
def wave(angle):
    c,s=np.cos(angle),np.sin(angle)
    return np.array([base[0]*c-base[1]*s/scale,base[1]*c+base[0]*s*scale])

def solve(rhs,t,u,x,method,atol):
    result=solve_ivp(rhs,(t,u),x,method=method,rtol=2e-11,atol=atol)
    assert result.success
    return result.y[:,-1]

def probe(t,angle,method='DOP853',test=False):
    pair=wave(angle)
    assert abs(np.hypot(pair[0],pair[1]/scale)-radius)<1e-14
    initial=np.r_[pair,np.zeros(12)]
    volume,y,k,f,_,amp,v,*_=local(early,initial)
    energies.append(volume*(v*v+f*k*k*amp*amp)/2)
    ref=solve(flow,early,t,np.r_[pair,np.zeros(12)],method,2e-17)
    carried=signal(end,solve(flow,t,end,ref,method,2e-17))[0]
    state=np.array([ref[0],ref[1]*unit(t),-ref[6],-ref[7]*unit(t),0.,0.])
    state[5]=-ode(t,state)[4]*sol(t)[1]/9
    delta=solve(ode,t,end,state,method,[1e-16,1e-21,1e-21,1e-26,1e-24,1e-27])[4]
    if test:
        alt=ref.copy()
        alt[6:8]=0
        value=signal(end,solve(flow,t,end,match(t,ref,alt),method,2e-17))[0]
        errors.append((abs(value-carried-delta),abs(delta)))
        np.testing.assert_allclose(value-carried,delta,rtol=1e-6,atol=2e-13)
    return np.array([carried,delta])

def basis(a):
    x,y=np.cos(a),np.sin(a)
    return [x**3,x*x*y,x*y*y,y**3]

def evaluate(t):
    angles=np.arange(4)*np.pi/4
    coeff=np.linalg.solve([basis(a) for a in angles],[probe(t,a) for a in angles])
    for a in (.27,1.87):
        np.testing.assert_allclose(probe(t,a,'Radau',True),basis(a)@coeff,
                                   rtol=2e-7,atol=2e-16)
    # Stationary points of |delta| occur among stationary points of delta.
    # For u=tan(angle), delta=P(u)/(1+u^2)^(3/2) up to sign.
    a,b,c,e=coeff[:,1]
    real=[z.real for z in np.roots([-c,3*e-2*b,2*c-3*a,b]) if abs(z.imag)<1e-9]
    choices=[0.,np.pi/2,*np.arctan(real)]
    peak=max(choices,key=lambda z:abs(basis(z)@coeff[:,1]))
    truth=probe(t,peak,'DOP853',True)
    np.testing.assert_allclose(truth,basis(peak)@coeff,rtol=1e-7,atol=1e-15)
    original=coeff[0]
    print('cut %.11g original %.10g delta %.10g ppm %.8g max_abs_delta %.10g angle %.10g'%
          (t,*original,1e6*original[1]/original[0],abs(truth[1]),peak),flush=True)
    print('delta coefficients',*('%.12g'%x for x in coeff[:,1]),flush=True)
    if t==cut:
        assert abs(original[1]-4.707064783112e-10)<1e-17
    return coeff

data=[evaluate(t) for t in (-.08,-.04,cut,0.)]
for coeff in data[1:]:
    np.testing.assert_allclose(coeff[:,0],data[0][:,0],rtol=0,atol=3e-12)

# Check for a pole in the relative response on the chosen slice.
coeff=data[2]
roots=np.roots(coeff[::-1,0])
angles=[np.arctan(z.real) for z in roots if abs(z.imag)<1e-9]
zero=max(angles,key=lambda a:abs(basis(a)@coeff[:,1]))
carried,delta=probe(cut,zero,'Radau',True)
assert abs(carried)<1e-13 and abs(delta)>1e-13
print('near carried zero angle %.13g |carried| < 1e-13 delta %.9g'%(zero,delta))
for offset in (-1e-5,1e-5):
    value,shift=probe(cut,zero+offset,'DOP853',True)
    assert abs(shift-delta)<abs(delta)*.01
    print('offset %g carried %.8g delta %.8g'%(offset,value,shift))

def all_roots(coef):
    # Split at real derivative zeros, including possible repeated roots.
    from numpy.polynomial import Polynomial
    p=Polynomial(coef)
    assert p.degree()==3 and p.coef[3]!=0
    bound=1+max(abs(p.coef[:-1]/p.coef[-1]))
    a,b,c=p.deriv().coef
    disc=b*b-4*a*c
    assert abs(disc)>1e-10*(b*b+abs(4*a*c))
    points=[-bound,bound]
    if disc>0:
        points+=sorted(x for x in ((-b-np.sqrt(disc))/(2*c),(-b+np.sqrt(disc))/(2*c))
                       if abs(x)<bound)
    points.sort()
    # Reject numerically ambiguous tangencies instead of discarding roots.
    assert min(abs(p(x)) for x in points)>1e-10*max(abs(p.coef))
    return [np.arctan(brentq(p,x,y,xtol=1e-14))
            for x,y in zip(points,points[1:]) if p(x)*p(y)<0]

for t,coef in zip((-.08,-.04,cut,0.),data):
    errors.clear()
    angles=np.pi/8+np.arange(4)*np.pi/4
    other=np.linalg.solve([basis(a) for a in angles],[probe(t,a,test=True) for a in angles])
    a,b,c,e=other[:,1]
    stationary=all_roots([b,2*c-3*a,3*e-2*b,-c])
    peak=max(abs(basis(x)@other[:,1]) for x in [np.pi/2,*stationary])
    residual=[]
    for angle in np.r_[np.arange(32)*np.pi/32+.01,stationary]:
        exact=probe(t,angle,test=True)
        residual.append(abs(exact-basis(angle)@other))
    worst=np.max(residual,axis=0)
    assert worst[0]<1e-12 and worst[1]<1e-17
    print('cut %.10g stationary %d peak %.10g max fit errors %.3g %.3g'%(
        t,len(stationary),peak,*worst))
    print('full subtraction max abs %.3g max relative %.3g'%(
        max(x for x,y in errors),max(x/y for x,y in errors)),flush=True)
    if t==cut:
        for angle in all_roots(other[:,0]):
            value,shift=probe(t,angle,test=True)
            assert abs(value)<1e-13
            print('carried zero mod pi %.13g delta %.10g'%(angle,shift))
spread=np.ptp(energies)/energies[0]
assert spread<1e-13
print('relative spread of early quadratic energy %.3g'%spread)
