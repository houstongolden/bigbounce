"""Reproduce the two conversion-bispectrum sign changes at fixed field amplitude."""
import csv
import json
from math import exp
from pathlib import Path
from continuous_decay import check, gamma, radiation, s0

ROOT = Path(__file__).parent


def crossing(function, low, high, iterations=28):
    f_low, f_high = function(low), function(high)
    if f_low*f_high >= 0:
        raise ValueError("expected opposite endpoint signs")
    for _ in range(iterations):
        mid = (low+high)/2
        if function(mid)*f_low > 0:
            low = mid
        else:
            high = mid
    return (low+high)/2


def sudden(ratio):
    rate = ratio*gamma
    sigma = s0**2/6
    n = crossing(lambda n: radiation*exp(-4*n)+sigma*exp(-3*n)-rate**2, 0, 30, 55)
    efficiency = 3*sigma*exp(n)/(4*radiation + 3*sigma*exp(n))
    return 5/(4*efficiency)-5/3-5*efficiency/6


def continuous(ratio, steps):
    _, fnl, tail = check(steps, .002, 13.5, ratio*gamma)
    if tail >= 1.e-12:
        raise ValueError("late density slice still contains matter")
    return fnl


if __name__ == '__main__':
    bounds = (0.5, 3.0)
    rates = [0.5*(6**(i/36)) for i in range(37)]
    with (ROOT/'decay-scan.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['gamma_over_reference','continuous_fnl','sudden_fnl'])
        w.writerows((x,continuous(x,2400),sudden(x)) for x in rates)
    roots = {str(n):crossing(lambda x: continuous(x,n),*bounds) for n in (2400,4800)}
    if abs(roots['2400']-roots['4800']) >= 1e-6:
        raise ValueError("root refinement exceeded numerical tolerance")
    report = dict(gamma_ref_over_mass=gamma,sigma_over_mpl=s0,continuous_roots=roots,
                  sudden_root=crossing(sudden,*bounds),field_step_fraction=.002,end_efolds=13.5)
    (ROOT/'decay-roots.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
