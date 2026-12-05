"""Finite-band constant-curvature-gauge comparison using the separable Eq. 87 transfer."""
import json
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre, sici

AS=2.1e-9


def clock(w,g):
    sg,cg=sici(w*g)
    se,ce=sici(w)
    return np.exp(1j*w)-np.exp(1j*w*g)/g+1j*w*((cg-ce)+1j*(sg-se))


def integrate(r,g,cs,n):
    nodes,weights=roots_legendre(n)
    low,high=1/(r*g),1/r
    cuts=sorted({low,high,*[p for p in (.5,high-1) if low<p<high]})
    total=np.zeros(3)
    for l,h in zip(cuts,cuts[1:]):
        # Integrate the smaller momentum y logarithmically to resolve the squeezed corner.
        logspan=np.log(h/l)
        y=l*np.exp((1+nodes[:,None])*logspan/2)
        wy=y*weights[:,None]*logspan/2
        xl=np.maximum(y,1-y)
        width=np.minimum(high,1+y)-xl
        x=xl+width*(1+nodes)/2
        wx=weights*width/2
        a=(y*y-(x-1)*(x+1))/2 # k.p/k² for p/k=y
        perp=(y-a)*(y+a)
        D=x**-2+y**-2
        dot=(1-x*x-y*y)/2
        printed_p=a*(5.25+2.25*(1+y*y)*D/cs**2)
        printed_q=-(1-a)*(5.25+2.25*(1+x*x)*D/cs**2)
        from_tensor=(1-2*a)*(-5.25+2.25*dot*D/cs**2)
        difference=printed_p+printed_q-from_tensor
        np.testing.assert_allclose(difference,4.5*(y*y-x*x)*D/cs**2,rtol=1e-8,atol=1e-8)
        T=(2*r/cs)*clock(2*r*(x+y),g)
        measure=wx*wy*perp/(x*y)**2*abs(T)**2
        for i,shape in enumerate([printed_p**2+printed_q**2,(printed_p+printed_q)**2/2,from_tensor**2/2]):
            total[i]+=np.sum(measure*shape)
    return total*AS**2


if __name__=="__main__":
    errors=[]
    for w,g in [(0.2,32),(2.001,10000),(.21,10000),(3.8,10000)]:
        numerical=sum(unit*quad(lambda u:u**-2,1,g,weight=kind,wvar=w,
                                epsabs=1e-12,limit=300)[0] for unit,kind in [(1,"cos"),(1j,"sin")])
        errors.append(float(abs(numerical/clock(w,g)-1)))
    assert max(errors)<1e-9
    cases=[]
    for g in [32,1024,10000]:
        for r in [.1,.3,1.]:
            for cs in ([1.,.1] if g==10000 else [1.]):
                orders=[96,192,384]
                series=[integrate(r,g,cs,n) for n in orders]
                direct,both,source=series[-1]
                relative=float(max(abs(series[-1]/series[-2]-1)))
                assert relative<.002
                cases.append(dict(g=g,k_over_kmax=r,cs=cs,printed_direct=direct,
                    printed_both=both,eq114_both=source,printed_both_over_direct=both/direct,
                    eq114_over_printed_both=source/both,eq114_over_printed_direct=source/direct,
                    relative_refinement=relative,by_order=[v.tolist() for v in series]))
    print(json.dumps(dict(scalar_power=AS,orders=orders,time_relative_errors=errors,cases=cases),indent=2))
