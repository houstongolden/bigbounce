"""Compute curvature at minimum volume with an added conserved radiation fluid."""
from math import isclose, log10, sqrt
import json
from pathlib import Path

def min_volume(deficit, radiation):
    lower, upper = 0.0, deficit ** (1 / 3)
    for _ in range(100):
        scale = (lower + upper) / 2
        if scale**3 + radiation * scale**2 < deficit:
            lower = scale
        else:
            upper = scale
    return ((lower + upper) / 2) ** 3

def curvature(deficit, radiation):
    volume = min_volume(deficit, radiation)
    assert isclose(volume + radiation * volume**(2/3), deficit, rel_tol=1e-13)
    h_dot = (1/volume + 2*radiation/(3*volume**(4/3))) / 2
    shear_norm = 2 * (1 - deficit)
    closed = 12*h_dot**2 + 8*h_dot*shear_norm/volume**2 + 3*shear_norm**2/volume**4
    for shape in ((1,-1,0), (1,1,-2), (5,-2,-3)):
        scale = sqrt(shear_norm / sum(value**2 for value in shape))
        h_i = [value * scale / volume for value in shape]
        orthonormal = 4 * (sum((h_dot + h**2)**2 for h in h_i) +
                           sum((h_i[i]*h_i[j])**2 for i,j in ((0,1),(0,2),(1,2))))
        assert isclose(closed, orthonormal, rel_tol=1e-13)
    return closed

runs = []
for c, exponent in ((0.0,4), (0.01,6), (0.1,6)):
    d = 1e-16
    values = [curvature(x,c) for x in (10*d,d)]
    measured = log10(values[1]/values[0])
    coefficient = values[1] * d**exponent
    expected = 12.0 * (c**6 if c else 1)
    assert abs(measured-exponent)<0.0001 and isclose(coefficient,expected,rel_tol=0.0001)
    runs.append(dict(radiation=c, measured_exponent=measured, coefficient=coefficient, expected=expected))
Path(__file__).with_name("results.json").write_text(json.dumps(runs,indent=2)+"\n")
print(json.dumps(runs))
