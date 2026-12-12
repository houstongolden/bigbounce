"""Enclose the scaled cubic pencil over the calibrated 1% trajectory."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'axial-expansion-bracket'))
from certify import B, ENTRY, EXIT, ORDER, bounce, check_constraint, entry, field, jet, step

if not __debug__:
    raise RuntimeError("Enable assertions")

center,radius = B('1.7725099365127051e-6'), B('3e-22')
seed = center+B(0,radius)
floor = B('.35')
ceiling = B(13)
rhs = lambda p,z: field(p,*z)[0]


def screen(T,box):
    H,y,s = box
    (hp,yp,sp),C = field(T,H,y,s)
    X = y*y/2
    f = 2000000*X**3
    F,G = 1+f,1-5*f
    # field returns d/dphi. Convert to proper time via dphi/dt=y.
    gd = -30000000*X**2*y*y*yp
    assert C>0 and y>0 and s>0
    # If any physical direction can hit D=0, demand positive derivative
    # at both endpoints. Angular drift adds a nonnegative term in between.
    da = H-s-B('.0015')*y**3
    dp = da+3*s/2
    crossing = da.union(dp).contains(0)
    for z in (0,1):
        ell = H+(2-3*z)*s
        delta = 3*z*s/2
        D = H-s+delta-B('.0015')*y**3
        dd = (hp-sp+3*z*sp/2-B('.0045')*y*y*yp)*y
        if crossing and not dd>0:
            return False
        A = (ell*G+gd)*D-G*dd-F*D**2
        for bound,sign in [(floor,1),(ceiling,-1)]:
            # Sylvester test for sign*(gradient - bound*kinetic)
            det = (A-bound*(C+delta**2))*(F-bound)-(G-bound)**2*delta**2
            if not (sign*(F-bound)>0 and det>0):
                return False
    return True


def march(end,direction):
    t,h,x = B(0),B(direction)/1024,bounce(seed)
    check_constraint(t,x)
    count,cells = 0,0
    cmin,ymin = B(1),B(1)
    while True:
        last = direction*(t+h-end)>0
        if last:
            h = end-t
        assert direction*h>0
        observed = []
        result = step(rhs,t,x,h,lambda T,box: observed.append((T,box)))
        if result is None:
            h /= 2
            assert abs(h)>B('1e-13')
            continue
        (T,box), = observed
        if screen(T,box):
            cells += 1
        else:
            # Taylor enclosure at every offset within each subinterval.
            rows = jet(rhs,t,x,ORDER-1)
            tails = [r[-1] for r in jet(rhs,T,box,ORDER)]
            def refine(lo,hi,depth):
                dt = lo.union(hi)
                sub = []
                for row,tail in zip(rows,tails,strict=True):
                    val = tail
                    for coeff in reversed(row):
                        val = coeff+dt*val
                    sub.append(val)
                if screen(t+dt,sub):
                    return 1
                assert depth<18,(t,h,lo,hi,sub)
                mid = (lo+hi)/2
                return refine(lo,mid,depth+1)+refine(mid,hi,depth+1)
            cells += refine(B(0),h,0)
        x,err,c,y = result
        count += 1
        t += h
        cmin,ymin = min(cmin,c),min(ymin,y)
        if last:
            assert t.contains(end) and direction*x[0]>0
            H,y,s = x
            assert direction*(H-s-B('.0015')*y**3)>0
            assert direction*(H+s/2-B('.0015')*y**3)>0
            print("direction",direction,"steps",count,"cells",cells,
                  "C lower",cmin.str(6),"y lower",ymin.str(6),flush=True)
            return x
        if err < B('1e-39'):
            h *= 2


if __name__ == '__main__':
    for sign in (-1,1):
        assert sign*(entry(center+sign*radius)[1]-B('.01'))>0
    march(ENTRY,-1)
    march(EXIT,1)
    print("PASS: each fixed nonzero comoving direction crosses D=0 once with positive derivative")
    print("PASS: 0.35 < scaled squared speeds < 13 at both angles on every cell")
