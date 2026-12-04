"""Run with one BLAS thread and fit-dev Python. Outputs are small synthetic trial receipts."""
import csv
from itertools import product
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.stats import binom

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import nonlinear_coverage as fit

P=.6827
GRID=list(product([0,60,120],[2.15,2.45],[2.45,2.75]))
CASES=[(0,2.15,2.45),(120,2.45,2.75),(30,2.25,2.65),(90,2.35,2.55),(240,2.30,2.60),(60,1.85,2.95)]
AXIS=list(range(-60,181,20))


def observations(M,point,seed,n):
    d,b0,b1=point
    mean=fit.value(M,[b0,-d/200,b1,d/200])
    return mean+np.random.Generator(np.random.PCG64(seed)).standard_normal((n,10))


def nearest(point):
    return tuple(min(sorted(set(g[i] for g in GRID)),key=lambda x:round(abs(x-p),9))
                 for i,p in enumerate(point))


def main():
    start=time.monotonic()
    M,windows,operator=fit.templates()
    ordinary=math.ceil(161*P)
    upper=int(binom.ppf(1-.05/len(GRID),160,P))+1
    rows=[]; calibrated={}; per_cell=[]
    for i,point in enumerate(GRID):
        vals=[]
        for j,y in enumerate(observations(M,point,390100+i,160)):
            lr,cb,fb=fit.statistic(M,y,point[0]/100)
            vals.append(lr);rows.append(['train',i,j,lr,int(cb),int(fb)])
        ordered=sorted(vals)
        calibrated[point]=ordered[ordinary-1]
        per_cell.append(dict(point=point,seed=390100+i,pointwise=ordered[ordinary-1],upper=ordered[upper-1]))
    cut=max(cell['upper'] for cell in per_cell)
    maximum=max(calibrated.values())
    def thresholds(pt):
        return dict(conservative=cut,unadjusted_max=maximum,nearest=calibrated[nearest(pt)],plain=1.)
    evaluation=[];size_rows=[]
    for i,point in enumerate(CASES):
        d,b0,b1=point
        cuts=thresholds(point)
        counts={k:0 for k in cuts};constrained=free=0
        for j,y in enumerate(observations(M,point,480200+i,384)):
            lr,cb,fb=fit.statistic(M,y,d/100)
            constrained+=int(cb);free+=int(fb)
            rows.append(['eval',i,j,lr,int(cb),int(fb)])
            for k,t in cuts.items():counts[k]+=int(lr<=t)
            if i<4 and j<8:
                accepted={k:[] for k in cuts}
                for trial_d in AXIS:
                    v=lr if trial_d==d else fit.statistic(M,y,trial_d/100)[0]
                    for k,t in thresholds((trial_d,b0,b1)).items():
                        if v<=t:accepted[k].append(trial_d)
                size_rows.append(dict(case=i,trial=j,accepted=accepted))
        evaluation.append(dict(point=point,kind=['grid','grid','interstitial','interstitial','outside_contrast','outside_bias'][i],
            seed=480200+i,nearest_cell=nearest(point),constrained_boundary=constrained,free_boundary=free,
            coverage={k:dict(covered=v,n=384,wilson95=fit.wilson(v,384)) for k,v in counts.items()}))
    size={}
    for k in size_rows[0]['accepted']:
        groups=[row['accepted'][k] for row in size_rows]
        diffs=[len(row['accepted']['conservative'])-len(row['accepted'][k]) for row in size_rows]
        size[k]=dict(datasets=len(groups),mean_count=sum(map(len,groups))/len(groups),
            mean_paired_extra_count_conservative=sum(diffs)/len(diffs),
            edge=sum(AXIS[0] in g or AXIS[-1] in g for g in groups),
            holes=sum(bool(g) and len(g)!=(g[-1]-g[0])//20+1 for g in groups),empty=sum(not g for g in groups))
    with (HERE/'trials.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['phase','cell','trial','lr','constrained_boundary','free_boundary']);writer.writerows(rows)
    report=dict(protocol='718880ca7a01376c9ac6e108eec202acd6d56f38',operator_sha256=operator,
        window_sha256=windows,ordinary_rank=ordinary,upper_rank=upper,conservative=cut,unadjusted_max=maximum,
        simultaneous_confidence_lower_bound=1-len(GRID)*binom.sf(upper-1,160,P),calibration=per_cell,
        evaluation=evaluation,size_axis=AXIS,accepted_sets=size_rows,size_summary=size,
        optimizer_retried_starts=fit.RETRIED_STARTS,failed_trials=0,elapsed_seconds=time.monotonic()-start)
    (HERE/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
