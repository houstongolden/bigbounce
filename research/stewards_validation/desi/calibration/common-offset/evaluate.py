"""Single-threaded BLAS per worker. Run from any directory with fit-dev Python."""
import csv
import hashlib
import itertools
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nonlinear_coverage as fit
from nuisance.evaluate import nearest

P = .6827
TRAIN = [(d,*bias,m) for d,bias,m in itertools.product([0,120],[(2.15,2.45),(2.45,2.75)],[-100,0,100])]
TEST = [(0,2.15,2.45,-100),(0,2.45,2.75,100),(120,2.45,2.75,-100),(120,2.15,2.45,100),
        (30,2.25,2.65,-50),(90,2.35,2.55,50),(60,2.30,2.60,0),(60,2.30,2.60,300),
        (240,2.30,2.60,50),(60,1.85,2.95,-50)]
AXIS = list(range(-120,241,30))
training_path = HERE.parent/'nuisance/results.json'
prior = json.loads(training_path.read_bytes())
cuts = {tuple(row['point']): row['pointwise'] for row in prior['calibration']}


def setup():
    global model
    model, windows, operator = fit.templates()
    assert windows == prior['window_sha256'] and operator == prior['operator_sha256']


def score(data, d):
    constrained, free = fit.profile_fits(model,data,d/100)
    cell = nearest((d,constrained.x[0],constrained.x[2]))
    return fit.profile_statistic(constrained,free)/cuts[cell]


def cell_run(job):
    phase, i, point = job
    d,low,high,m = point
    n, seed = (128,810100+i) if phase=='train' else (256,820100+i)
    mean = fit.value(model,[low,(m-d/2)/100,high,(m+d/2)/100])
    obs = mean + np.random.Generator(np.random.PCG64(seed)).standard_normal((n,10))
    scores, intervals = [], []
    before = fit.RETRIED_STARTS
    for j,data in enumerate(obs):
        s = score(data,d)
        scores.append(s)
        if phase=='test' and i<7 and j<6:
            intervals.append([s if x==d else score(data,x) for x in AXIS])
    return scores,intervals,fit.RETRIED_STARTS-before


def main():
    start=time.monotonic()
    jobs = [(phase,i,pt) for phase,grid in [('train',TRAIN),('test',TEST)] for i,pt in enumerate(grid)]
    with ProcessPoolExecutor(max_workers=4,initializer=setup) as pool:
        results=list(pool.map(cell_run,jobs))
    train=results[:len(TRAIN)]
    rank=int(binom.ppf(1-.05/len(TRAIN),128,P))+1
    upper=[sorted(scores)[rank-1] for scores,_,_ in train]
    pooled=sorted(s for scores,_,_ in train for s in scores)
    thresholds={'original':1.,'pooled':pooled[math.ceil((len(pooled)+1)*P)-1],'protected':max(upper)}
    report=dict(protocol='c195c25f149534e905e98a7c4accece2e4d4b91c',training_sha256=hashlib.sha256(training_path.read_bytes()).hexdigest(),
        operator_sha256=prior['operator_sha256'],window_sha256=prior['window_sha256'],multipliers=thresholds,
        order_rank=rank,simultaneous_confidence_lower_bound=1-len(TRAIN)*binom.sf(rank-1,128,P),
        cells=[dict(point=pt,upper=u) for pt,u in zip(TRAIN,upper)],evaluation=[],precision={})
    groups={k:[] for k in thresholds}
    for pt,(scores,intervals,_) in zip(TEST,results[len(TRAIN):]):
        flags={k:np.asarray(scores)<=v for k,v in thresholds.items()}
        coverage={k:dict(covered=int(a.sum()),n=len(a),wilson95=fit.wilson(int(a.sum()),len(a)),
                       gained_vs_original=int((a & ~flags['original']).sum()),lost_vs_original=int((~a & flags['original']).sum())) for k,a in flags.items()}
        report['evaluation'].append(dict(point=pt,coverage=coverage))
        for row in intervals:
            for k,t in thresholds.items():
                groups[k].append([x for x,s in zip(AXIS,row) if s<=t])
    for k,g in groups.items():
        report['precision'][k]=dict(datasets=len(g),mean_points=float(np.mean(list(map(len,g)))),
            edges=sum(AXIS[0] in a or AXIS[-1] in a for a in g),empty=sum(not a for a in g),
            disconnected=sum(bool(a) and (a[-1]-a[0])//30+1!=len(a) for a in g))
    with (HERE/'scores.csv').open('w',newline='') as stream:
        w=csv.writer(stream,lineterminator='\n');w.writerow(['phase','cell','trial','score'])
        for (phase,i,_),(scores,_,_) in zip(jobs,results):
            w.writerows((phase,i,j,s) for j,s in enumerate(scores))
    report['axis']=AXIS
    report['grid_scores']=[rr[1] for rr in results[len(TRAIN):len(TRAIN)+7]]
    report['retried_starts']=sum(r[2] for r in results)
    report['elapsed_seconds']=time.monotonic()-start
    (HERE/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
