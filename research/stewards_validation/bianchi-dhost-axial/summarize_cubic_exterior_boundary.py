"""Summarize independent boundary-state directions and matched phase curves."""
import json
import math
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial import Polynomial

from cubic_incoming_cutoff import CALIBRATION, fit_basis, projective_roots

RESPONSE = ("abrupt","ramp","prepared","resonant")
SEEDS = ("scalar_amplitude","scalar_momentum","tensor_amplitude","tensor_momentum")


def values(basis, theta):
    x,y = np.cos(theta),np.sin(theta)
    a,b,c,d = basis
    return a*x**3+b*x*x*y+c*x*y*y+d*y**3


def peak(basis):
    a,b,c,d = basis
    derivative = Polynomial([b,2*c-3*a,3*d-2*b,-c])
    angles = [0.,math.pi/2,*[math.atan(z.real) for z in derivative.roots() if abs(z.imag)<1e-10]]
    return float(max(abs(values(basis,theta)) for theta in angles))


if __name__=="__main__":
    rows=[json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    assert len(rows)==20
    maps=[]
    errors=[]
    for clock in (-6.5,-8.):
        for factor in (.8,.82):
            cases=[row for row in rows if (row["clock"],row["factor"])==(clock,factor)]
            phase_check=next(row for row in cases if row["theta"]==1.88)
            cubic=cases[:4]
            assert tuple(row["theta"] for row in cubic)==CALIBRATION
            for name in (*RESPONSE,*SEEDS):
                value=(lambda row: row[name]) if name in RESPONSE else (lambda row: row["components"][name])
                basis=fit_basis([value(row) for row in cubic])
                replay=float(values(basis,1.88))
                error=abs(replay-value(phase_check))
                assert error < max(3e-3,1e-6*peak(basis)), (factor,clock,name,error)
                errors.append({"factor":factor,"clock":clock,"name":name,"held_out_absolute_error":error})
                maps.append({"factor":factor,"clock":clock,"name":name,"basis":basis.tolist(),
                             "peak":peak(basis),"roots":projective_roots(basis)})
    summary=[]
    for factor in (.8,.82):
        for name in (*RESPONSE,*SEEDS):
            a,b=(np.asarray(row["basis"]) for row in maps if row["name"]==name and row["factor"]==factor)
            summary.append({"factor":factor,"name":name,"start_difference_peak":peak(b-a)})
    print(json.dumps({"rows":rows,"maps":maps,"summary":summary,"verification":errors},
                     indent=2,allow_nan=False))
