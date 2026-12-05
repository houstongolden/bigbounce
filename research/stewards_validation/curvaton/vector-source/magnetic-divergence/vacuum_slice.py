"""Equal-time connected variance of the magnetic-divergence operator on the vacuum."""
import json
from pathlib import Path
import numpy as np
from gaussian_slice import gaussian_power, AS

def vacuum_shift(v):
    x=2*v
    # u(eta) ∝ exp(-ix eta)(1-i/(x eta))/eta², evaluated at eta=-1.
    rate=2-1j*x+1j/(x+1j)
    return .5-1.5*rate/x**2

def final_power(v):
    return 1+(2*v)**2

def pair_check():
    # Compare ratio factorization to the original positive-frequency mode pair,
    # with time derivatives estimated before forming the antisymmetric product.
    tests=[]
    for x,y in [(.0002,1.9),(.4,.9),(.8,.8),(1.61,1.84)]:
        def u(w,t):
            return w*np.exp(-1j*w*t)*(1-1j/(w*t))/t**2
        def b(w):
            h=1e-4
            dt=(u(w,-1-2*h)-8*u(w,-1-h)+8*u(w,-1+h)-u(w,-1+2*h))/(12*h)
            return .5*u(w,-1)-1.5*dt/w**2
        determinant=b(x)*u(y,-1)-b(y)*u(x,-1)
        expected=abs(vacuum_shift(x/2)-vacuum_shift(y/2))**2*(1+x*x)*(1+y*y)
        measured=abs(determinant)**2
        error=abs(measured-expected)/max(1,expected)
        assert error<1e-9
        tests.append(dict(x=x,y=y,relative_or_absolute_error=error,
                          conjugate_norm=abs(determinant.conjugate())**2))
    return tests

if __name__=='__main__':
    rows={}
    for g in (32,128,1000,10000,100000,1000000):
        flat=gaussian_power(g,1,112,transfer=vacuum_shift)
        values=[gaussian_power(g,1,n,transfer=vacuum_shift,spectrum=final_power)
                for n in (64,112,192)]
        assert abs(values[-1]/values[-2]-1)<5e-8
        rows[g]=dict(endpoint_vacuum=values[-1],counterfactual_flat=flat,
                     at_cs_0_002=values[-1]/.002**6,quadrature=values)
    slope=(rows[1000000]['endpoint_vacuum']-rows[100000]['endpoint_vacuum'])/np.log(10)
    theory=3*27/80*AS**2
    assert abs(slope/theory-1)<1e-6
    receipt=dict(rows=rows,soft_slope=slope,prediction=theory,original_mode_checks=pair_check())
    Path(__file__).with_name('vacuum-slice.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(rows[32],rows[10000],slope/theory)
