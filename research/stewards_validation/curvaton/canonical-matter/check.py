"""Canonical dominant matter on the smooth homogeneous solution. M=rho_c=1 in the tests."""
import csv
import json
from math import cosh, pi, sqrt, tanh
from pathlib import Path
import sys

from scipy.integrate import quad
from scipy.optimize import brentq

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "smooth-history"))
import solve as smooth


def reconstruct(width, density):
    def w(y):
        return smooth.W + (smooth.WE-smooth.W)*smooth.step((y-smooth.YS+width)/(2*width))*(1-smooth.step((y+width)/(2*width)))
    def dphi(y):
        return 2/sqrt(3*(1+w(y)))
    breaks = [smooth.YS-width,smooth.YS+width,-width,0,width]
    def phi(y):
        lo,hi = sorted([y,0])
        sign = 1 if y >= 0 else -1
        return sign*quad(dphi, lo, hi, points=[x for x in breaks if lo<x<hi],epsabs=1e-13)[0]
    def potential(y):
        return (1-w(y))/(2*cosh(y)**2)
    def velocity(y):
        return sqrt(1+w(y))/cosh(y)
    def derivative(fun,y,s):
        return (fun(y-2*s)-8*fun(y-s)+8*fun(y+s)-fun(y+2*s))/(12*s)
    maximum_error=0.
    for center in [smooth.YS,0.]:
        for i in range(-80,81):
            y=center+i*width/60
            dt_dy=2*cosh(y)/(sqrt(3)*(1+w(y)))
            acc=derivative(velocity,y,width*.0001)/dt_dy
            friction=sqrt(3)*tanh(y)/cosh(y)*velocity(y)
            slope=derivative(potential,y,width*.0001)/dphi(y)
            err=abs(acc+friction+slope)/max(abs(acc)+abs(friction)+abs(slope),1e-28)
            maximum_error=max(maximum_error,err)
    w0=w(0)
    wy=-(smooth.WE-smooth.W)/width
    curvature=.75*(w0*w0-1-wy*wy/4)
    def v_at(phi_value):
        return potential(brentq(lambda y:phi(y)-phi_value,-width,width,xtol=5e-16))
    step=width*.002
    numeric=(-v_at(2*step)+16*v_at(step)-30*v_at(0)+16*v_at(-step)-v_at(-2*step))/(12*step**2)
    assert abs(numeric/curvature-1)<2e-7 and maximum_error<2e-6
    rows=[]
    for y in sorted(set([smooth.YS+d*width/16 for d in range(-16,17)] +
                        [d*width/16 for d in range(-16,17)] + [smooth.YS-1,-5.,1.])):
        rows.append([width,y,phi(y),w(y),potential(y),velocity(y)])
    return {"width_y":width,"matched_rho_c_over_mPlanck4":density,
            "max_scaled_KG_residual_across_ramps":maximum_error,
            "Vphiphi_bounce_in_rhoc_over_M2":curvature,"independent_finite_difference":numeric,
            "sqrt_abs_Vphiphi_over_mPlanck":sqrt(abs(curvature)*8*pi*density)},rows


if __name__ == "__main__":
    source=json.loads((here.parent/"smooth-history/results.json").read_text())
    cases=[]
    with (here/"potential.csv").open("w",newline="") as out:
        writer=csv.writer(out,lineterminator="\n")
        writer.writerow(["width_y","y","phi_over_M","w","V_over_rho_c","phidot_over_sqrt_rho_c"])
        for case in source["cases"]:
            record, rows=reconstruct(case["width_y"],case["rho_c_unreduced_planck4"])
            cases.append(record);writer.writerows(rows)
    print(json.dumps({"conventions":"one canonical dominant field; reduced M; phi(0)=0",
                      "smooth_history_commit":"6aa5542ed4f497353be82b5ec572a9036a538202",
                      "cases":cases},indent=2))
