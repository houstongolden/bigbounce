"""Project the exact pure-count bin covariance through the development fitter."""
import json
import sys

import numpy as np
from scipy.linalg import eigvalsh

from cross_variance import COUNTS, HERE, matched_grids, shell_kernels, variance

sys.path.insert(0, str(HERE.parents[1]))
from fit import estimate


def covariance(kernels, w, q):
    diagonal = [variance(k, w, q) for k in kernels]
    matrix = np.diag(diagonal)
    for i in range(len(kernels)):
        for j in range(i):
            both = variance(kernels[i]+kernels[j], w, q)
            matrix[i,j] = matrix[j,i] = (both-diagonal[i]-diagonal[j])/2
    return matrix


def dense_check():
    rng = np.random.default_rng(1903)
    shape = (4,)*3
    weights = rng.uniform(.1,1.,shape)
    weights /= weights.sum()
    q = rng.uniform(.1,1.,shape)
    q /= q.sum()
    pos = np.stack(np.unravel_index(np.arange(q.size),shape),axis=1)
    kernels = []
    dense = []
    for _ in range(3):
        a = rng.normal(size=shape)
        b = (a+a[tuple((-pos%4).T)].reshape(shape))/2
        kernels.append(b)
        k = b[tuple(((pos[:,None,:]-pos[None,:,:])%4).transpose(2,0,1))]
        h = k @ weights.ravel()
        dense.append(k-h[:,None]-h[None,:]+weights.ravel()@h)
    direct = np.einsum('i,j,aij,bij->ab',q.ravel(),q.ravel(),dense,dense)
    error = np.max(abs(direct-covariance(kernels,weights,q)))
    assert error < 1e-12
    return float(error)


def score(train, truth):
    c0,c1,c2 = train.mean(axis=0)
    x = truth/100.
    model = c0 + x*c1 + x*x*c2
    scale = train[:,0].std(axis=0,ddof=1)
    slope = c1 + 2*x*c2
    derivative = 100*slope/(scale**2 * np.sum((slope/scale)**2))
    eps = 1e-4
    step = eps * np.diag(scale)
    recovered = (estimate(train,model+step)-estimate(train,model-step))/(2*eps)
    rp = np.max(abs(recovered-derivative*scale))
    np.testing.assert_allclose(recovered,derivative*scale,atol=1e-7,rtol=1e-7)
    return derivative[:9], float(rp)


def correlation(cov):
    sd = np.sqrt(np.diag(cov))
    return cov/np.outer(sd,sd)


def run():
    archive = np.load(HERE.parents[1]/'powers.npz',allow_pickle=False)
    assert np.array_equal(archive['seed'][:64],np.arange(471000,471064))
    layout = json.loads((HERE.parents[1]/'input.json').read_text())
    assert layout['mask_order'] == ['low', 'high']
    assert layout['estimator_order'] == ['field', 'comparator']
    assert layout['pole_order'] == ['P0', 'P2']
    assert layout['coeff_order'] == ['constant', 'linear in f/100', 'quadratic in f/100']
    train = archive['coeff'][:64]
    assert train.shape == (64, 2, 2, 3, 2, 9)
    totals = json.loads((HERE.parent/'occupancy.json').read_text())
    diagonal_ref = json.loads((HERE/'cross-variance-results.json').read_text())
    oracle_error = dense_check()
    kernels = list(shell_kernels())
    uniform = np.full_like(kernels[0],1/kernels[0].size)
    expected = np.diag(1/COUNTS)
    uniform_error = np.max(abs(covariance(kernels,uniform,uniform)-expected)/np.sqrt(np.outer(1/COUNTS,1/COUNTS)))
    assert uniform_error < 1e-11
    result = {}
    combined = {name:0. for name in ['native','support','native_diagonal','support_diagonal']}
    for idx,(key,sha,w,q,s) in enumerate(matched_grids()):
        assert key == layout['mask_order'][idx]
        assert sha == diagonal_ref['data_sha256']
        a,b = (covariance(kernels,w,p) for p in (q,s))
        for label, cov, p in [('native',a,q),('support',b,s)]:
            assert eigvalsh(cov)[0]>0
            prior = [row[label] for row in diagonal_ref['normalized_variances'][key]]
            np.testing.assert_allclose(np.diag(cov),prior,rtol=2e-12,atol=0)
            mixed = np.linspace(-.3,.7,len(kernels))
            np.testing.assert_allclose(mixed@cov@mixed,variance(np.einsum('a,aijk->ijk',mixed,kernels),w,p),rtol=1e-11,atol=0)
        gradient, check = score(train[:,idx,0].reshape(64,3,18),[-30,70][idx])
        noise = 2/totals[key]['effective_data']
        projected = {label: float(noise**2 * (gradient@cov@gradient))
                     for label,cov in [('native',a),('support',b),('native_diagonal',np.diag(np.diag(a))),('support_diagonal',np.diag(np.diag(b)))]}
        for label,val in projected.items():
            combined[label] += val
        ca,cb = correlation(a),correlation(b)
        result[key] = dict(native=a.tolist(),support=b.tolist(),generalized_variance_ratios=eigvalsh(a,b).tolist(),
                           max_correlation_change=np.max(abs(ca-cb)),largest_offdiag_native=np.max(abs(ca-np.eye(9))),
                           largest_offdiag_support=np.max(abs(cb-np.eye(9))),projected_variance=projected,
                           monopole_score=gradient.tolist(),score_scaled_max_abs_error=check)
    return dict(source_sha256=sha,dense_max_abs_error=oracle_error,uniform_max_standardized_error=uniform_error,
                cells=result,contrast_monopole_block_variance=combined)


if __name__ == '__main__':
    report = run()
    (HERE/'covariance-results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(report['contrast_monopole_block_variance'])
