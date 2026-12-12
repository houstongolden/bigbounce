"""Direct field-time checks of the exit pair and fitted windows."""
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

# Full field-time state, no Taylor polynomials or fitted phase dependence.
freq=3*d['fixed_k']*np.exp(-axis(end))*np.sqrt(1+2e6*(sol(end)[1]**2/2)**3)
def read(initial,method):
    final=solve(flow,cut,end,initial,method,2e-18)
    return signal(end,final)*np.array([1.,sol(end)[1]/freq])

def pair(angle,method):
    ref=solve(flow,early,cut,np.r_[wave(angle),np.zeros(12)],method,2e-18)
    alt=ref.copy()
    alt[6:8]=0
    carried=read(ref,method)
    delta=read(match(cut,ref,alt),method)-carried
    ratios=[np.linalg.norm(delta*[1,h])/np.linalg.norm(carried*[1,h]) for h in (.1,1,10)]
    print(method,angle,'carried',*carried,'change',*delta,'ratios',*ratios,flush=True)
    return np.r_[carried,delta,ratios]

for angle in (.6128801228754006,-1.043554198299,-.8816789768541,.6089947749487):
    a=pair(angle,'DOP853')
    b=pair(angle,'Radau')
    np.testing.assert_allclose(a,b,rtol=1e-5,atol=2e-12)
    if angle==.6128801228754006:
        assert 2.08439<a[5]<2.08440 and a[4]<.22 and a[6]>20
    else:
        assert abs(a[0])<1e-12 and abs(a[1])>.001

for left,right in [(-.9928150605289,-.9897411602463),
                   (-.9477733057673,-.9448263719359),
                   (.6127794349281,.612980804487)]:
    for boundary in (left,right):
        assert abs(pair(boundary,'DOP853')[5]-1)<1e-6
    assert pair((left+right)/2,'DOP853')[5]>1
