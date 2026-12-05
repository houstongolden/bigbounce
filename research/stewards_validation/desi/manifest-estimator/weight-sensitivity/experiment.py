"""Measure sensitivity to finite training sets conditional on fixed released mock1 powers."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import toeplitz
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from joint_gls import solve
from compress_model import load_model


def experiment():
    tables, powers, _, windows = load_model()
    corr = toeplitz(.55**np.arange(9))
    for r in (-.15,.20,.45):
        corr = np.kron([[1,r],[r,1]],corr)
    sigmas = 1e4*np.tile(np.linspace(1.6,.9,9),8)
    population = corr*np.outer(sigmas,sigmas)
    chol = np.linalg.cholesky(population)

    def contrast(cov):
        result = solve(tables, powers, cov)
        return result['high']['fnl']-result['low']['fnl']

    known = contrast(population)
    base = np.random.default_rng(240615).standard_normal((384, 72)) @ chol.T
    original = contrast(np.cov(base,rowvar=False))
    receipt = json.loads((HERE.parent/'synthetic-fixture/receipt.json').read_text())['joint']
    np.testing.assert_allclose(original,receipt['high']['fnl']-receipt['low']['fnl'],atol=2e-6,rtol=0)
    sizes = (192,384,768)
    rows = {n:[] for n in sizes}
    failures = []
    for i, child in enumerate(np.random.SeedSequence(20261205).spawn(192)):
        simulation = np.random.default_rng(child).standard_normal((max(sizes),len(powers))) @ chol.T
        for n in sizes:
            try:
                rows[n].append(contrast(np.cov(simulation[:n],rowvar=False)))
            except ValueError as exc:
                rows[n].append(None)
                failures.append(dict(stream=i,training_size=n,reason=str(exc)))
    summary = {}
    for n in sizes:
        v = np.asarray([a for a in rows[n] if a is not None])
        m = int(np.count_nonzero(v>0))
        ci = binomtest(m,len(v)).proportion_ci()
        summary[n] = dict(successes=len(v),percentiles_2p5_50_97p5=np.percentile(v,[2.5,50,97.5]).tolist(),
                          positive=m,positive_fraction=m/len(v),binomial_95=[ci.low,ci.high],
                          opposite_to_population=int(np.count_nonzero(v*known<0)))
    return dict(population_contrast=known,original_seed_contrast=original,windows=windows,summary=summary,
                failures=failures,contrasts_in_stream_order=rows)


if __name__=='__main__':
    print(json.dumps(experiment(),indent=2,allow_nan=False))
