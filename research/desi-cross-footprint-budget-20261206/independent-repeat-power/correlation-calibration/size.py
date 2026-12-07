"""Size a fixed public repeat-paint tranche for South shell 9."""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, roots_legendre
from scipy.stats import chi2, nct, norm

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from calculate import quadrature

NULL = .82720
LEVEL = .05
ALTERNATIVES = (.75,.65,.50,0.)
SIZES = (16,32,64,128,256,512)
REPLICATES = 32_768
BATCH = 256
VARIANCES = {
    "gaussian":1.,
    "student_t5":3.,
    "scale_contamination":.02*9**2+.98*((1-.02*9)/.98)**2,
}


@lru_cache(maxsize=256)
def mixture(n, nodes):
    x, w = roots_legendre(nodes)
    df = n-2
    q = (x+1)/2
    return np.sqrt(chi2.ppf(q,n-1)), np.sqrt(chi2.ppf(q,df)/df), w/2


def cdf(statistic, n, rho, nodes=256):
    predictor_norm, denominator, weights = mixture(n,nodes)
    delta = rho*predictor_norm/np.sqrt(1-rho**2)
    # Integrating the conditional normal also avoids far-tail NaNs in nct.cdf
    # when Brent's root bracket includes very small probabilities.
    probability = ndtr(statistic*denominator[:,None]-delta[None,:])
    return float(np.sum(probability*weights[:,None]*weights[None,:]))


@lru_cache(maxsize=4096)
def critical(n, nodes=256):
    middle = NULL*np.sqrt((n-1)/(1-NULL**2))
    return brentq(lambda v:cdf(v,n,NULL,nodes)-LEVEL,max(0,middle-15),middle+25,xtol=1e-11)


def power(n, rho, nodes=256):
    return cdf(critical(n,nodes),n,rho,nodes)


def required(rho, target):
    lo, hi = 4, 4096
    assert power(hi,rho)>target
    while lo < hi:
        mid = (lo+hi)//2
        if power(mid,rho) >= target:
            hi = mid
        else:
            lo = mid+1
    assert power(lo,rho,512)>=target and power(lo-1,rho,512)<target
    return lo


def latent(rng, n, law):
    x,z = rng.standard_normal((2,BATCH,n))
    if law == "student_t5":
        scale = np.sqrt(3/rng.chisquare(5,(BATCH,n)))
    elif law == "scale_contamination":
        scale = np.sqrt(np.where(rng.random((BATCH,n))<.02,9,(1-.02*9)/.98))
    else:
        return x,z
    return x*scale,z*scale


def sample_correlation(x,y):
    x = x-x.mean(axis=1,keepdims=True)
    y = y-y.mean(axis=1,keepdims=True)
    return np.sum(x*y,axis=1)/np.sqrt(np.sum(x*x,axis=1)*np.sum(y*y,axis=1))


def benchmark(n, law, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    counts = np.zeros((2,2),dtype=int)
    threshold = critical(n)
    normal_cutoff = np.arctanh(NULL)-norm.isf(LEVEL)*np.sqrt(VARIANCES[law]/(n-3))
    for _ in range(REPLICATES//BATCH):
        x,z = latent(rng,n,law)
        for i,rho in enumerate((NULL,.65)):
            y = rho*x+np.sqrt(1-rho**2)*z
            r = sample_correlation(x,y)
            t = r*np.sqrt((n-2)/(1-r*r))
            counts[i] += ((t<threshold).sum(),(np.arctanh(r)<normal_cutoff).sum())
    rows = []
    for rho,numbers in zip((NULL,.65),counts):
        exact = power(n,rho) if law=="gaussian" else None
        p,q = numbers/REPLICATES
        if exact is not None:
            assert abs(p-exact)<5*np.sqrt(exact*(1-exact)/REPLICATES)
        rows.append({
            "rho":rho,
            "gaussian_exact_calibration_rejections":int(numbers[0]),
            "known_law_fisher_calibration_rejections":int(numbers[1]),
            "gaussian_exact_calibration_rate":p,
            "known_law_fisher_calibration_rate":q,
            "exact_gaussian_model_power":exact,
        })
    return {"banks":n,"law":law,"rows":rows}


def main():
    if len(sys.argv)!=2:
        raise SystemExit("Usage: size.py PUBLIC_REPEAT_PILOT_RESULT_JSON")
    pilot=json.loads(Path(sys.argv[1]).read_bytes())
    seconds=pilot["median_new_elapsed_seconds"]
    assert pilot["fresh_shell_9"]["banks"]==4
    for n in (16,64,256):
        _, predictor, weights = quadrature(n,256)
        value=critical(n)
        for rho in (0.,.50,.65,NULL):
            delta=rho*predictor/np.sqrt(1-rho**2)
            assert abs(cdf(value,n,rho)-weights@nct.cdf(value,n-2,delta)) < 5e-6
    streams=iter(np.random.SeedSequence(2026121125).spawn(len(SIZES)*len(VARIANCES)))
    counts=[]
    for rho in ALTERNATIVES:
        n80,n90=(required(rho,p) for p in (.8,.9))
        counts.append({"alternative":rho,"banks_80":n80,"banks_90":n90,
                       "local_south_hours_80":n80*seconds/3600,"local_south_hours_90":n90*seconds/3600})
    print(json.dumps({
        "gaussian_null_correlation":NULL,"size":LEVEL,"simulation_replicates":REPLICATES,
        "south_median_elapsed_seconds":seconds,"gaussian_design_counts":counts,
        "asymptotic_gaussian_cutoff_rejections":{
            law:norm.cdf(norm.ppf(LEVEL)/np.sqrt(var)) for law,var in VARIANCES.items()
        },
        "simulation":[benchmark(n,law,next(streams)) for n in SIZES for law in VARIANCES],
    },indent=2,allow_nan=False))


if __name__=="__main__":
    main()
