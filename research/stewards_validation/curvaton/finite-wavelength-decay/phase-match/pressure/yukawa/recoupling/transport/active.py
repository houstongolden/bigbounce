"""Move the conservative two-bath kinetic continuation into active decay."""
import argparse
import json
from math import exp, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from kinetic import A, D, HERE, MODEL, QS, averaged, continue_mode, initial, onset, resolved, summarize
from solve import R

LATE = json.loads((HERE/"kinetic-results.json").read_text())
SAMPLES = (10.,1.,.1)
FINAL_N = json.loads((HERE/"results.json").read_text())["gauge_boson_background"]["final"]["N"]
FINAL_RADIATION = (.02*D)**2*exp(4*FINAL_N)


def prepare(q):
    field = onset(q,initial(q))
    waves = []
    for direction in (field.real,field.imag):
        scale = max(abs(direction))
        early,defect = resolved(q,direction/scale,200,0.,MODEL)
        out,second_defect = averaged(q,early,200,1e-9,0.,30.,MODEL)
        assert max(defect,second_defect)<2e-7
        waves.append((scale,out))
    return waves


def snapshot(q,out,switch):
    def gap(n):
        return sqrt(np.exp(out.sol(n)[:3]).sum())/D-switch
    end = out.t_events[0][0]
    n = end if switch==30. else brentq(gap,out.t[0],end,xtol=1e-13)
    state = out.sol(n)
    c,rv,rf = np.exp(state[:3])
    h = sqrt(c+rv+rf)
    state[[4,6,8]] *= q/(A*exp(n)*h)
    return n,state,dict(
        N=float(n),H_over_reference_rate=switch,condensate_fraction=float(c/h**2),
        produced_comoving_radiation_fraction=float((exp(4*n)*(rv+rf)-R)/(FINAL_RADIATION-R)),
    )


def run(q,prepared,switch,**kwargs):
    final,defects = [],[]
    samples = {str(epoch):[] for epoch in SAMPLES}
    for scale,out in prepared:
        n,start,background = snapshot(q,out,switch)
        amplitudes,defect,partial = continue_mode(q,n,start,epoch_samples=SAMPLES,**kwargs)
        final.append(scale*amplitudes)
        defects.append(defect)
        for key in samples:
            samples[key].append(scale*partial[key])
    defect=max(defects)
    assert defect < 2e-7
    return dict(amplitudes=summarize(final),max_constraint=defect,start=background,
                intermediate={key:summarize(value) for key,value in samples.items()})


def mode(index):
    q = QS[index]
    prepared = prepare(q)
    initial_state = 100.
    ideal = run(q,prepared,initial_state)
    kinetic = run(q,prepared,initial_state,closure="kinetic")
    visible = run(q,prepared,initial_state,closure="kinetic",visible_eta=.1)
    expected = LATE["rows"][index]["modes"]["ideal"]["amplitudes"]
    np.testing.assert_allclose(ideal["amplitudes"],expected,rtol=4e-5,atol=0)
    controls = {}
    if index in (1,2):
        controls["earlier"] = run(q,prepared,300.,closure="kinetic",visible_eta=.1)
    if index==1:
        controls["later"] = run(q,prepared,30.,closure="kinetic",visible_eta=.1)
        controls["stationary_seed"] = run(q,prepared,initial_state,closure="kinetic",visible_eta=.1,
                                          stationary_seed=True)
    if index==2:
        fine = run(q,prepared,initial_state,closure="kinetic",visible_eta=.1,tol=1e-9,lmax=32)
        np.testing.assert_allclose(fine["amplitudes"],visible["amplitudes"],rtol=3e-4,atol=0)
        controls["angular_refinement"] = fine
    return dict(q=q,modes=dict(ideal=ideal,hidden_kinetic=kinetic,hidden_kinetic_visible_viscosity=visible),
                controls=controls)


def assemble(directory):
    rows = [json.loads((directory/f"{i}.json").read_text()) for i in range(len(QS))]
    np.testing.assert_array_equal([row["q"] for row in rows],QS)
    x = np.log10(QS)
    series = {}
    for key in rows[0]["modes"]:
        amp = np.array([row["modes"][key]["amplitudes"] for row in rows])
        log_amp = np.log10(amp[:,0])
        chord = log_amp[1]-np.interp(x[1],x[[0,-1]],log_amp[[0,-1]])
        prior = np.array([row["modes"][key]["amplitudes"] for row in LATE["rows"]])
        series[key] = dict(interior_excess_percent=float(100*(10**chord-1)),
                           ratios_to_late_switch=(amp/prior).tolist())
    return dict(rows=rows,comparison=series,amplitude_order=LATE["amplitude_order"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--index",type=int,choices=range(len(QS)))
    group.add_argument("--assemble",type=Path)
    args=parser.parse_args()
    output=mode(args.index) if args.assemble is None else assemble(args.assemble)
    print(json.dumps(output,indent=2,allow_nan=False))
