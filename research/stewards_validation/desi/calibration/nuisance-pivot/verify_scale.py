"""Independent finite-training pivot check from raw, correlated 3D draws."""
from pathlib import Path
import json
import numpy as np
from scipy.stats import chi2, f

rng = np.random.default_rng(89001)
n_experiments = 16384
mix = np.array([[1.,.3,-.2],[0.,2.1,.9],[.5,-1.,.7]])
results = []
for n in [16,401]:
    statistic = []
    for _ in range(n_experiments//64):
        training = rng.normal(size=(64,n,3))@mix
        training -= training.mean(axis=1,keepdims=True)
        sample = training.transpose(0,2,1)@training/(n-1)
        y = rng.normal(size=(64,3))@mix
        values = (y*np.linalg.solve(sample,y[...,None])[...,0]).sum(axis=1)
        statistic.extend(values)
    q = np.asarray(statistic)
    cutoff = 3*(n-1)/(n-3)*f.ppf(.975,3,n-3)
    rate = np.mean(q<=cutoff)
    z = (rate-.975)/np.sqrt(.975*.025/n_experiments)
    assert abs(z) < 5
    results.append(dict(n=n,count=n_experiments,correct_fraction=float(rate),z=float(z),
                        chi_square_only_fraction=float(np.mean(q<=chi2.ppf(.975,3)))))
print(results)
Path(__file__).with_name('scale-check.json').write_text(json.dumps(results,indent=2)+'\n')
