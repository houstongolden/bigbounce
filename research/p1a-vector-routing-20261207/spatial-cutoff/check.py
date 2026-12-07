"""Verify the static spatial Weyl cutoff without the four-ball formula."""
import json
from math import asin, cos, log, pi, sin, sqrt

from scipy.integrate import quad

MEASURE = 1/(2*pi*pi)
RADII = (0.,.01,.1,.5,.9,.999999,1.,1.000001,1.2,2.,5.)


def analytic(r):
    if r <= 1:
        return MEASURE*(r*r/6-r**4/60)
    return MEASURE*(r/3-.25+1/(15*r))


def canonical_spatial(r):
    def radial(p):
        def average(mu):
            return (sqrt((p-r)**2+2*p*r*(1+mu))-p)/2
        return p*p*quad(average,-1.,1.,epsabs=1e-12,epsrel=1e-11)[0]
    return MEASURE*quad(radial,0.,1.,points=[r] if 0 < r < 1 else None,
                        epsabs=1e-11,epsrel=1e-11)[0]


def displaced_spatial(r):
    angle = pi if r <= 1 else asin(1/r)
    def radial(theta):
        center = r*cos(theta)
        width = sqrt(max(0.,1-(r*sin(theta))**2))
        upper,lower = center+width,max(0.,center-width)
        return sin(theta)*(upper**4-lower**4)/8
    return MEASURE*(quad(radial,0.,angle,epsabs=1e-11,epsrel=1e-11)[0]-.25)


def time_integral(a,b):
    def frequency(w):
        return log((w*w+a*a)/(w*w+b*b))/pi
    return quad(frequency,0.,float("inf"),epsabs=1e-11,epsrel=1e-11)[0]


def main():
    compare = []
    for r in RADII:
        formula = analytic(r)
        spatial = canonical_spatial(r)
        displaced = displaced_spatial(r)
        assert abs(formula-spatial) < 2e-10
        assert abs(formula-displaced) < 2e-10
        compare.append({"radius_over_cutoff":r,"formula":formula,"canonical":spatial,"displaced":displaced})
    temporal=[]
    for a,b in ((0.,1.),(1.,0.),(1.,1.),(.03,.7),(.1,2.),(1.2,.8),(5.,1.)):
        numerical=time_integral(a,b)
        assert abs(numerical-(a-b)) < 1e-10
        temporal.append({"a":a,"b":b,"expected":a-b,"quadrature":numerical})
    surface=MEASURE/3
    hessian_numeric=2*displaced_spatial(.002)/.002**2
    assert abs(hessian_numeric/surface-1)<1e-6
    four_ball=1/(16*pi*pi)
    print(json.dumps({"scope":"One Weyl determinant, real spatial shift, infinite Euclidean time",
                      "cutoff":1,"spatial_hessian":surface,"spatial_hessian_numerical":hessian_numeric,
                      "four_ball_hessian":four_ball,"spatial_to_four_ball_hessian":surface/four_ball,
                      "temporal_checks":temporal,"spatial_checks":compare},
                     indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
