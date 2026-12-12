"""Feed the manuscript baseline backgrounds into the six-root calculation."""
import sys,json
from pathlib import Path
from axial_calibration import calibrate,background,point,roots,np,brentq
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from regular_axial import matter,integrate,density,check_background_constraints
record=json.loads((Path(sys.argv[1]).parent/'data/replay.json').read_text())
vin=brentq(lambda q:matter(q)[0]-1,-.12,0)
vout=brentq(lambda q:matter(q)[0]-1,0,.16)
def incoming(seed):
    H,y,s,*_=integrate(seed)(vin)
    return 3*s*s/density(vin,H,y)
seed=brentq(lambda s:incoming(s)-.01,0,1e-5,xtol=5e-17)
assert abs(incoming(seed)-record['incoming_shear_fraction'])<1e-14
ref=roots(background(calibrate(.01),2e-13),2e-12)
for tol in (2e-11,5e-13):
    sol=integrate(seed,tol)
    err=check_background_constraints(sol,vin,vout)['lapse_constraint_relative_residual']
    if tol==2e-11:
        assert abs(err-record['on_shell_checks']['one_percent_shear']['lapse_constraint_relative_residual'])<1e-13
    def bg(q):
        H,y,s,*_=sol(q)
        return H,s,*point(q,H,s,y)
    r=roots(bg,2e-12)
    print('baseline seed tolerance residual',seed,tol,err)
    print('roots',*r)
    print('max shift',max(abs(r-ref)),'same six places',np.array_equal(r.round(6),ref.round(6)))
bg=background(seed,2e-13)
H,s,*_=bg(vin)
fraction=s*s/(H*H-s*s)
print('projected fraction of baseline seed',fraction)
same_seed=roots(bg,2e-12)
print('projected baseline seed roots',*same_seed)
print('seed shift',*(same_seed-ref))
print('last solver shift',*(r-same_seed))
print('rounded reference',*ref.round(6))
print('rounded baseline seed',*same_seed.round(6))
assert np.array_equal(np.where(ref.round(6)!=same_seed.round(6))[0],[2,5])
assert 1.2e-7<max(abs(same_seed-ref))<1.3e-7
assert max(abs(r-same_seed))<1e-9
