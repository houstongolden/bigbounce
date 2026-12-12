"""Compare one unchanged wave with a phase refitted at each field slice."""
import os, subprocess, sys, tempfile, io, tarfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
margin_mode=sys.argv[2:]==['margin']
if margin_mode:
    sys.argv.pop()  # paper_check expects exactly one argument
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
        subprocess.run([sys.executable,'-B',here,'refined']+(['margin'] if margin_mode else []),cwd=Path(tmp)/paths[2],check=True)
    sys.exit()

sys.path.insert(0,os.getcwd())
from matched_curvature import signal,match,flow,d,cut,end,sol,solve_ivp,np
from paper_check import axis

early=d['early_phi']
base=np.array([.8192279148168076,-.46656965309535636])
unit=lambda t:d['fixed_momentum_unit']*np.exp(-3*sol(t)[4])
omega=d['fixed_k']*np.exp(-axis(early))*np.sqrt(1+2e6*(sol(early)[1]**2/2)**3)
scale=omega/unit(early)
def wave(angle):
    c,s=np.cos(angle),np.sin(angle)
    return np.array([base[0]*c-base[1]*s/scale,base[1]*c+base[0]*s*scale])

def solve(rhs,t,u,x,method,atol):
    result=solve_ivp(rhs,(t,u),x,method=method,rtol=2e-11,atol=atol)
    assert result.success
    return result.y[:,-1]

from axial_dhost import PHI_RANGE
from scipy.optimize import brentq
import sympy as sp

fixed=.6128801228754006
slices=np.array([0.,.04,.08,end-.001,end-.0001,end,end+.0001,end+.001,.11,.14])
assert PHI_RANGE[0]<=early<cut<slices[0] and slices[-1]<=PHI_RANGE[1]
def freq(t):
    return 3*d['fixed_k']*np.exp(-axis(t))*np.sqrt(1+2e6*(sol(t)[1]**2/2)**3)

def trace(angle,method):
    ref=solve(flow,early,cut,np.r_[wave(angle),np.zeros(12)],method,2e-18)
    alt=ref.copy()
    alt[6:8]=0
    def integrate(x):
        result=solve_ivp(flow,(cut,slices[-1]),x,method=method,rtol=2e-11,
                         atol=2e-18,dense_output=True)
        assert result.success
        return result.sol
    return integrate(ref),integrate(match(cut,ref,alt))

def pair(paths,t,scale_at):
    a,b=[signal(t,path(t))*[1.,sol(t)[1]/freq(scale_at)] for path in paths]
    return np.r_[a,b-a]

def ratio(row):
    return np.linalg.norm(row[2:])/np.linalg.norm(row[:2])

if margin_mode:
    from correction_margin import check
    check(trace,fixed,end,sol,freq,flow,signal)
    sys.exit()

def basis(a):
    c,s=np.cos(a),np.sin(a)
    return [c**3,c*c*s,c*s*s,s**3]

def peak(matrix):
    t=sp.symbols('t')
    r,v,u,w=[sum(sp.Rational(str(float(coef)))*t**j for j,coef in enumerate(row))
             for row in matrix.T]
    den=sp.Poly(r*r+v*v,t)
    assert den.degree()==6 and den.count_roots(-sp.oo,sp.oo)==0
    num=sp.Poly(u*u+w*w,t)
    crit=num.diff()*den-num*den.diff()
    roots=crit.intervals(eps=sp.Rational(1,10**18))
    angles=[np.pi/2]+[np.arctan(float((a+b)/2)) for (a,b),_ in roots]
    return max((ratio(basis(a)@matrix),a) for a in angles)

def run(method,offset):
    paths=trace(fixed,method)
    angles=np.arange(4)*np.pi/4+offset
    fits=[trace(a,method) for a in angles]
    def margin(t):
        x=pair(paths,t,t)
        return np.dot(x[2:],x[2:])-np.dot(x[:2],x[:2])
    print(method,'phi Q_fixed Q_frozen_scale Q_peak phase_peak',flush=True)
    rows=[]
    for t in slices:
        data=[pair(f,t,t) for f in fits]
        matrix=np.linalg.solve([basis(a) for a in angles],data)
        actual=pair(paths,t,t)
        np.testing.assert_allclose(basis(fixed)@matrix,actual,atol=3e-11,rtol=1e-7)
        high,angle=peak(matrix)
        row=[t,ratio(actual),ratio(pair(paths,t,end)),high,angle]
        print(*('%.12g'%x for x in row),flush=True)
        rows.append(row)
    assert abs(rows[5][1]-2.08439509)<1e-6
    return np.array(rows),margin,paths

a,m,first=run('DOP853',0.)
b,n,second=run('Radau',np.pi/8)
np.testing.assert_allclose(a[:,:4],b[:,:4],rtol=2e-5,atol=1e-8)
np.testing.assert_allclose(np.sin(a[:,4]-b[:,4]),0,atol=1e-6)

# Locate observed sign changes, without assuming these are the only ones.
def crossings(f,count):
    grid=np.linspace(end-.001,end+.001,count+1)
    values=np.array([f(t) for t in grid])
    return [brentq(f,grid[i],grid[i+1],xtol=1e-14)
            for i in np.flatnonzero(values[:-1]*values[1:]<0)]

edges=crossings(m,256)
print('crossings',*edges)
assert len(edges)>=2 and edges[0]<end<edges[-1]
np.testing.assert_allclose(edges,crossings(n,512),rtol=0,atol=1e-10)

# Integrate squared norms separately in proper time, never average ratios.
from scipy.special import roots_legendre
def exposure(paths,halfwidth,count):
    nodes,weights=roots_legendre(count)
    totals=np.zeros(3)
    panels=max(1,int(np.ceil(halfwidth/.001)))
    times=end+halfwidth*((2*np.arange(panels)[:,None]+1+nodes)/panels-1)
    for t,weight in zip(times.ravel(),np.tile(weights*halfwidth/panels,panels),strict=True):
        x=pair(paths,t,t)
        totals+=np.array([1.,x[:2]@x[:2],x[2:]@x[2:]])*weight/sol(t)[1]
    duration,ref,change=totals
    return [duration,np.sqrt(ref/duration),np.sqrt(change/duration),np.sqrt(change/ref)]

print('halfwidth proper_duration carried_rms delta_rms Q_rms')
for width in (.0001,.0005,.001,.005,.01):
    rows=[exposure(paths,width,count) for paths,count in
          [(first,32),(second,64),(second,128)]]
    np.testing.assert_allclose(rows[0],rows[-1],rtol=1e-6,atol=0)
    np.testing.assert_allclose(rows[1],rows[-1],rtol=1e-7,atol=0)
    print('%.6g'%width,*('%.11g'%x for x in rows[-1]),flush=True)
for i in (3,7,8,9):
    t,_,_,peak_q,angle=a[i]
    direct=ratio(pair(trace(angle,'DOP853'),t,t))
    np.testing.assert_allclose(peak_q,direct,rtol=2e-6,atol=0)
    print('direct peak check',t,direct,flush=True)
