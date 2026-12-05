"""Independent one-dimensional reduction; the original vacuum determinants are polynomials."""
import json
from math import atanh, inf
from pathlib import Path
from scipy.integrate import quad
from gaussian_slice import AS

def angular(t):
    if t<.01:
        return 2/3-2*t*t/15-2*t**4/105-2*t**6/315
    if t==1:
        return .5
    return (1+t*t)/(4*t*t)-(1-t*t)**2*atanh(t)/(4*t**3)

def normalized(g):
    # t=p/q. Analytically integrate the two q powers from 2/(g*t) to 2.
    lower=1/g
    def integrand(t):
        h=lower/t
        sixth=2**6*(1-h**6)/6
        eighth=2**8*(1-h**8)/8
        return t*angular(t)*(1-t)**2*((1+t)**2*sixth+t*t*eighth)
    return (9/64)*quad(integrand,lower,1,epsabs=1e-14,epsrel=8e-13,
                        points=[.01] if lower<.01 else None,limit=200)[0]

if __name__=='__main__':
    rows=json.loads(Path(__file__).with_name('two-field.json').read_text())['rows']
    finite={g:normalized(int(g)) for g in rows}
    discrepancies={g:abs(v*AS**2/rows[g]['spectator']-1) for g,v in finite.items()}
    assert max(discrepancies.values())<5e-9
    limit=normalized(inf)
    # At extremely small lower limits ordinary adaptive quadrature may not resolve
    # the finite-boundary layer. Use intermediate g for this consistency check.
    estimates={g:(limit-normalized(g))*g*g for g in [32,128,512]}
    assert abs(estimates[512]-.75)<.001
    out=dict(limit_over_As_squared=limit,variance_limit=limit*AS**2,
             coefficient_of_missing_band_over_As_squared=.75,
             measured_coefficients=estimates,relative_3d_differences=discrepancies)
    Path(__file__).with_name('entropy-limit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
