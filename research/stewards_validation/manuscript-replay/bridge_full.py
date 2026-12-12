"""Match the cubic reference packet on the interior side of a smooth bridge."""
import numpy as np
from scipy.integrate import solve_ivp
from bridge_scalar import b,src,line,initial,k0,unit,cut,early,end,safe_switch
from cubic_exterior_transfer import bridge_material,checks
from tensor_feedback import feedback_equations_for_material,feedback_equations

h0=1.0702183593630958e-5
fixed=1.7725104203235656e-6
ns=dict(vars(b),fixed=fixed)
exec(src.replace(line,"seed = fixed"),ns)
seed,ext,interior,anchor=ns["legs"]("DOP853")
sol,axis=b.interior_background(seed,5e-13)
original,_=feedback_equations(sol,axis,h0,unit,k0)
base=np.r_[initial,np.zeros(12)]

def run(flow,points,x,method="DOP853"):
    for a,c in zip(points,points[1:]):
        out=solve_ivp(flow,(a,c),x,method=method,rtol=2e-11,atol=2e-15)
        assert out.success
        x=out.y[:,-1]
    return x

def signal(x):
    return 9*x[12]+2*x[0]*x[6]

reference=run(original,[cut,0,end],base)
assert abs(signal(reference)-.0019528922482)<5e-14
print("original exit",signal(reference),*reference,flush=True)
for width in (.005,.01,.015,.02):
    l,r=b.RESCALED_CUT-width,b.RESCALED_CUT+width
    bg,_=b.make_bridge(seed,ext,interior,l,r,"DOP853",switch_profile=safe_switch)
    material=bridge_material(bg,anchor(r),r,early,end,"DOP853")
    flow,local=feedback_equations_for_material(material,h0,unit,k0)
    target=run(original,[cut,r],base)
    np.testing.assert_allclose(flow(r,target),original(r,target),rtol=1e-7,atol=1e-11)
    print("width",width,flush=True)
    for t in [l,b.RESCALED_CUT,r]:
        checks(t,run(flow,[r,t],target),local,material,l,r,h0,unit,switch_profile=safe_switch)
    back=run(flow,[r,l,cut],target)
    print("required at cut",*back,flush=True)
    assert abs(back[6])>1e-9
    for start,points,x in [(cut,[cut,l,r],back),(early,[early,cut,l,r],run(flow,[cut,early],back))]:
        replay=run(flow,points,x)
        zero=run(flow,points,np.r_[x[:2],np.zeros(12)])
        out=run(original,[r,0,end],zero)
        matched=run(original,[r,0,end],replay)
        assert abs(signal(matched)-signal(reference))<2e-8
        print("gap at edge",signal(zero)-signal(target),"matched exit error",signal(matched)-signal(reference))
        assert (0.007<signal(out)<.008) if start==cut else (7<signal(out)<8)
        if width==.01:
            # Reintegrate the two forward histories with an implicit solver.
            for ix,packet in enumerate((x,np.r_[x[:2],np.zeros(12)])):
                cross=run(flow,points,packet,"Radau")
                final=run(original,[r,0,end],cross,"Radau")
                print("Radau",start,ix,"exit",signal(final),flush=True)
                assert abs(signal(final)-signal((matched,out)[ix]))<2e-7
        err=max(abs(replay-target))
        print("start",start,"replay max",err,"linear max",max(abs(zero[:2]-target[:2])),
              "zero higher exit",signal(out),"delta",signal(out)-signal(reference),flush=True)
        if start==early: print("required early",*x,flush=True)
        assert err<1e-6 and max(abs(zero[:2]-target[:2]))<1e-8
