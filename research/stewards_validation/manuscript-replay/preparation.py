"""Pull the compensated restart back to the early slice using the full flow."""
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
from paper_check import axis,local

early=d['early_phi']
base=np.array([.8192279148168076,-.46656965309535636])
unit=lambda t:d['fixed_momentum_unit']*np.exp(-3*sol(t)[4])
omega=d['fixed_k']*np.exp(-axis(early))*np.sqrt(1+2e6*(sol(early)[1]**2/2)**3)
scale=omega/unit(early)

def evolve(t,u,x,method):
    result=solve_ivp(flow,(t,u),x,method=method,rtol=2e-12,atol=2e-18)
    assert result.success
    return result.y[:,-1]

def trace(angle,method):
    c,s=np.cos(angle),np.sin(angle)
    x=np.r_[base[0]*c-base[1]*s/scale,base[1]*c+base[0]*s*scale,np.zeros(12)]
    incoming=evolve(early,cut,x,method)
    reset=incoming.copy()
    reset[6:8]=0
    matched=match(cut,incoming,reset)
    err=np.max(abs(signal(cut,matched)-signal(cut,incoming)))
    control=evolve(cut,early,incoming,method)
    recovered=evolve(cut,early,matched,method)
    back=evolve(early,cut,recovered,method)
    residual=max(abs(control-x).max(),abs(back-matched).max())
    selected=recovered[[6,7,12,13]]
    print('%s %.13g matched %.3g roundtrip %.3g early Z Pz a3 P3'%(method,angle,err,residual),
          *('%.11g'%a for a in selected),flush=True)
    assert residual<1e-10 and err<1e-12
    np.testing.assert_allclose(recovered[:6],x[:6],rtol=0,atol=1e-10)
    assert np.max(abs(selected[:2]))>1e-8
    return recovered

rows=Path(__file__).with_name('wave-scan.txt').read_text().splitlines()
angles=[0.]+[float(l.split()[4]) for l in rows if l.startswith('carried zero mod pi')]
assert len(angles)==4
for angle in angles:
    first=trace(angle,'DOP853')
    second=trace(angle,'Radau')
    np.testing.assert_allclose(first,second,rtol=1e-8,atol=1e-12)
