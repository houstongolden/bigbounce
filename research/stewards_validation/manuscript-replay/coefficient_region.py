"""Parameter vertices and a separating witness on the same calibrated seed box."""
from angle_certificate import (B, ENTRY, EXIT, ORDER, seed, bounce, check_constraint,
                               field, jet, step, rhs)
if not __debug__:
    raise RuntimeError("Run with assertions")

corners = [(a,c) for a in (-300,300) for c in (1500000,2500000)]
def chord(t):
    return 300*(1-t),600000+1400000*t


def data(T,state):
    H,y,s = state
    (hp,yp,sp),C = field(T,H,y,s)
    assert C>0 and y>0 and s>0
    X = y*y/2
    for z in (1,0):
        delta = 3*z*s/2
        D = H-s+delta-B('.0015')*y**3
        dd = (hp-sp+3*z*sp/2-B('.0045')*y*y*yp)*y
        yield X,y*y*yp,C,H+(2-3*z)*s,delta,D,dd


def pencil(point,coeff):
    X,xd,C,ell,d,D,dd = point
    a,c = coeff
    q,r = a*X**2,c*X**3
    F,G = 1+q+r,1-3*q-5*r
    gd = -(6*a*X+15*c*X**2)*xd
    A = (ell*G+gd)*D-G*dd-F*D**2
    def det(b):
        return (A-b*(C+d**2))*(F-b)-(G-b)**2*d**2
    return F,det


def test(points,vertices,lo,hi):
    for point in points:
        for coeff in vertices:
            F,det = pencil(point,coeff)
            if not (lo<F and F<hi and det(lo)>0 and det(hi)>0):
                return False
    return True


def witness(T,state):
    trans,axial = list(data(T,state))
    assert trans[5]<0 and axial[5]<0
    for t in (B(0),B('.0159')):
        F,det = pencil(trans,chord(t))
        assert F>0 and det(B('-.00001'))<0
        F,det = pencil(axial,chord(t))
        assert F>0 and det(B(0))>0
        print("At phi -0.015384, t",t.str(6),"perpendicular min < -1e-5, axial min > 0",flush=True)


def run(end,direction):
    t,h,x = B(0),B(direction)/1024,bounce(seed)
    check_constraint(t,x)
    count = [0,0]
    witnessed = False
    target = B('-.015384') if direction<0 else B('.093019')
    while True:
        last = direction*(t+h-end)>0
        if last:
            h = end-t
        assert direction*h>0
        observed = []
        result = step(rhs,t,x,h,lambda T,box:observed.append((T,box)))
        if result is None:
            h /= 2
            assert abs(h)>B('1e-13')
            continue
        (T,box), = observed
        points = list(data(T,box))
        cache = []
        def enclose(dt):
            if not cache:
                rows = jet(rhs,t,x,ORDER-1)
                tails = [r[-1] for r in jet(rhs,T,box,ORDER)]
                cache.extend(zip(rows,tails,strict=True))
            sub = []
            for row,tail in cache:
                val = tail
                for coef in reversed(row):
                    val = coef+dt*val
                sub.append(val)
            return sub
        if direction==-1 and t+h<target and target<t:
            witness(target,enclose(target-t))
            witnessed = True
        if direction==1 and t<target and target<t+h:
            _,point = list(data(target,enclose(target-t)))
            F,det = pencil(point,(-300,1500000))
            assert point[5]>0 and F>B('.132') and det(B('.132'))<0
            print("At phi 0.093019, lower corner axial min < 0.132",flush=True)
            witnessed = True
        for i,(vertices,lo,hi) in enumerate(((corners,B('.13'),B(16)),
                                            ([chord(B('.016'))],B('.00001'),B(16)))):
            if test(points,vertices,lo,hi):
                count[i] += 1
                continue
            def refine(a,b,depth):
                dt = a.union(b)
                if test(data(t+dt,enclose(dt)),vertices,lo,hi):
                    return 1
                assert depth<22,(t,h,depth,i)
                mid = (a+b)/2
                return refine(a,mid,depth+1)+refine(mid,b,depth+1)
            count[i] += refine(B(0),h,0)
        x,err,_,_ = result
        t += h
        if last:
            assert t.contains(end) and witnessed
            print("direction",direction,"rectangle and chord endpoint cells",*count,flush=True)
            return
        if err<B('1e-39'):
            h *= 2


if __name__=='__main__':
    run(ENTRY,-1)
    run(EXIT,1)
    print("PASS: rectangle vertices 0.13 < c^2 < 16, chord t=0.016 vertex 1e-5 < c^2 < 16")
