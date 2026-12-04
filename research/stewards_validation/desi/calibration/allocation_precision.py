"""Size the proposed covariance/holdout split under an explicit Gaussian design model."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from math import ceil, sqrt
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np
from scipy.linalg import solve

INDEX = 'https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/'
ROOT = Path(__file__).resolve().parent


class MockIndex(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        match = re.fullmatch(r'mock([0-9]+)/', dict(attrs).get('href', '')) if tag == 'a' else None
        if match:
            self.ids.append(int(match[1]))


def scatter(n, bands, parameters):
    d = bands-parameters
    if not (0 < parameters <= bands < n-1):
        raise ValueError('require full-rank training covariance')
    return sqrt(1+d/(n-d-2))


def numerical_check(n, p, q, draws):
    """Draw the full Wishart training scatter from independent Gaussian rows."""
    rng = np.random.default_rng(861920)
    nu, d = n-1, p-q
    contrast = np.array([0.,1.,0.,-1.])/sqrt(2.)
    design = np.eye(p)[:,:q]
    conditional, empirical = [], []
    gls_error = 0.
    for i in range(draws):
        # A centered covariance from N Gaussian samples has N-1 independent
        # Gaussian rows in an orthonormal basis of the centering subspace.
        z = rng.standard_normal((nu,p))
        scatter_matrix = z.T @ z
        cross = scatter_matrix[q:,:q] @ contrast
        slopes = solve(scatter_matrix[q:,q:],cross,assume_a='pos')
        conditional.append(1 + slopes@slopes)
        obs = rng.standard_normal((16,p))
        projected = obs[:,:q] @ contrast - obs[:,q:] @ slopes
        empirical.append(np.mean(projected**2))
        if i < 3:
            inv_design = solve(scatter_matrix,design,assume_a='pos')
            fitted = solve(design.T @ inv_design, inv_design.T @ obs.T,assume_a='pos')
            gls_error = max(gls_error,float(np.max(abs(fitted.T @ contrast-projected))))
    analytic = scatter(n,p,q)**2
    def summarize(values):
        mean = float(np.mean(values))
        se = float(np.std(values, ddof=1)/sqrt(draws))
        if abs(mean-analytic) > 6*se:
            raise ValueError('sample and analytic second moment disagree')
        return dict(mean=mean,mc_standard_error=se)
    if gls_error > 1e-12:
        raise ValueError('partitioned estimator differs from full GLS')
    return dict(covariance_draws=draws,independent_validation_vectors_per_draw=16,
                analytic_variance_ratio=analytic,conditional_variance_ratio=summarize(conditional),
                direct_mean_squared_contrast=summarize(empirical),max_abs_full_GLS_error=gls_error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws',type=int,default=2048)
    args = parser.parse_args()
    if args.draws < 10:
        parser.error('use at least ten covariance draws')
    index = MockIndex()
    with urlopen(INDEX,timeout=20) as response:
        index.feed(response.read().decode())
    ids = sorted(index.ids)
    if len(ids)!=len(set(ids)) or not ids:
        raise ValueError('invalid release index')
    fitpath = ROOT.parent/'fit-dev'/'mock1-development-fit.json'
    fits = json.loads(fitpath.read_text())['results']
    primary = [v for v in fits if v['excluded_low_bins']==0 and v['latitude']==v['window']]
    if sorted(v['latitude'] for v in primary)!=['high','low']:
        raise ValueError('ambiguous pilot fit')
    p = sum(v['bandpowers'] for v in primary)
    q, dev, hold = 4,100,499
    n = len(ids)-dev-hold
    target = 1.05
    minimum = ceil(2+p-q+(p-q)/(target*target-1))
    assert scatter(minimum,p,q) <= target < scatter(minimum-1,p,q)
    max_bands = max(k for k in range(q,n-1) if scatter(n,k,q) <= target)
    out = dict(release_index=INDEX, directory_count=len(ids),first=ids[0],last=ids[-1],
               contiguous=ids==list(range(ids[0],ids[-1]+1)),
               sorted_id_list_sha256=hashlib.sha256(('\n'.join(map(str,ids))+'\n').encode()).hexdigest(),
               fit_file_sha256=hashlib.sha256(fitpath.read_bytes()).hexdigest(),
               development=dev,covariance=n,holdout=hold,bands=p,linear_parameters=q,
               expected_sd_ratio=scatter(n,p,q),precision_mean_correction=(n-p-2)/(n-1),
               illustrative_sd_target=target,minimum_covariance_for_target=minimum,
               max_bands_for_target_at_proposed_allocation=max_bands,
               slack_with_target_and_holdout=len(ids)-minimum-hold,
               numerical=numerical_check(n,p,q,args.draws))
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
