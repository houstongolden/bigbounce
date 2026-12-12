"""Integrate enclosing logarithmic amplitude slopes over both field branches."""
from angle_certificate import B, ENTRY, EXIT, ORDER, seed, bounce, check_constraint, field, jet, step, rhs

def integrate(end,direction):
    t,h,x=B(0),B(direction)/1024,bounce(seed)
    check_constraint(t,x)
    total=B(0)
    cells=0
    while True:
        last=direction*(t+h-end)>0
        if last:
            h=end-t
        assert direction*h>0
        observed=[]
        result=step(rhs,t,x,h,lambda T,box:observed.append((T,box)))
        if result is None:
            h/=2
            assert abs(h)>B('1e-13')
            continue
        (T,box),=observed
        rows=jet(rhs,t,x,ORDER-1)
        tails=[r[-1] for r in jet(rhs,T,box,ORDER)]
        def slopes(dt):
            xx=[]
            for row,val in zip(rows,tails,strict=True):
                for c in reversed(row):
                    val=c+dt*val
                xx.append(val)
            H,y,s=xx
            (_,yp,_),C=field(t+dt,H,y,s)
            assert y>0 and s>0 and C>0
            f=2000000*(y*y/2)**3
            A=3*f*yp/(1+f)-H-2*s
            return A.union(-3*H).union(-3*H+3*s)/y
        def integral(a,b,depth):
            value=slopes(a.union(b))*abs(b-a)
            if value.rad()<B('.0002'):
                return value,1
            assert depth<24
            mid=(a+b)/2
            l,n=integral(a,mid,depth+1)
            r,m=integral(mid,b,depth+1)
            return l+r,n+m
        val,n=integral(B(0),h,0)
        total+=val
        cells+=n
        x,err,_,_=result
        t+=h
        if last:
            assert t.contains(end)
            print('branch',direction,'cells',cells,'log lower',total.lower(),'upper',total.upper(),flush=True)
            return total
        if err<B('1e-39'):
            h*=2

if __name__=='__main__':
    combined=integrate(ENTRY,-1)+integrate(EXIT,1)
    print('amplitude bounds',combined.lower().exp(),combined.upper().exp())
    assert combined.lower().exp()>B('.5') and combined.upper().exp()<B(2)
    print('PASS: 1/2 < odd amplitude ratio < 2 for every nonzero wave')
