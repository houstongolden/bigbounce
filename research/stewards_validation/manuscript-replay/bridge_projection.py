"""Audit every recorded gap and test the four-coordinate closure on a fresh run."""
import re
from pathlib import Path
import numpy as np
from bridge_scalar import b,src,line,cut,early,end,safe_switch,unit,k0
from cubic_exterior_transfer import bridge_material,curvature
from tensor_feedback import feedback_equations_for_material
from scipy.integrate import solve_ivp

if not __debug__:
    raise RuntimeError("enable assertions")
record=Path(__file__).with_name("bridge-full.txt").read_text()
ref=float(record.splitlines()[0].split()[2])
blocks=record.split("\nwidth ")[1:]
assert len(blocks)==4
fixed=1.7725104203235656e-6
ns=dict(vars(b),fixed=fixed)
exec(src.replace(line,"seed = fixed"),ns)
seed,ext,interior,axis=ns["legs"]("DOP853")
for block in blocks:
    w=float(block.split()[0])
    l,r=b.RESCALED_CUT-w,b.RESCALED_CUT+w
    bg,_=b.make_bridge(seed,ext,interior,l,r,"DOP853",switch_profile=safe_switch)
    material=bridge_material(bg,axis(r),r,early,end,"DOP853")
    flow,_=feedback_equations_for_material(material,1.0702183593630958e-5,unit,k0)
    gaps=re.findall(r'gap at edge (\S+)',block)
    changes=re.findall(r'zero higher exit (\S+) delta (\S+)',block)
    assert len(gaps)==len(changes)==2
    for j,(label,start) in enumerate([("at cut",cut),("early",early)]):
        out,delta=map(float,changes[j])
        assert abs(out-ref-delta)<1e-13
        ratio=float(gaps[j])/delta
        assert .9996<ratio<1
        x=np.fromstring(block.split("required "+label+" ")[1].splitlines()[0],sep=" ")
        assert len(x)==14
        x[2:6]=0
        x[8:12]=0
        for a,c in zip([start,l,r,0],[l,r,0,end]):
            sol=solve_ivp(flow,(a,c),x,method="DOP853",rtol=3e-11,atol=3e-15)
            assert sol.success
            x=sol.y[:,-1]
        error=abs(curvature(x)[0]-ref)
        print(w,start,"edge/exit",ratio,"projected exit error",error,flush=True)
        assert error<1e-8
