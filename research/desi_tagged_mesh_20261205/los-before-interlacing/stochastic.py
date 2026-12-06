"""Finite-direction stochastic recovery through a dense DESI mask."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from mpi4py import MPI
from scipy.stats import t

from dense_wave import BOX, REGION, WAVES, DenseOperator
from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES

BATCHES = 2048
DRAW_COUNT = 64
SEED = 20261205601
SCENARIOS = ((0,0),(.35,.65),(-.35,.45))


def fields(op, coordinates, weights):
    arguments = coordinates @ (2*np.pi*np.array(WAVES).T/BOX)
    basis = np.column_stack([fn(arguments[:,i])
                             for i in range(len(WAVES)) for fn in (np.cos,np.sin)])
    fields = [op.fields(coordinates,weights*wave,(0,0,0)) for wave in basis.T]
    return fields,basis


def observed(power):
    """Keep one copy of the symmetric monopole plus the two quadrupoles."""
    return np.vstack((power[0,0],power[0,1],power[1,1])).ravel()


def bilinear_tensor(op, first, second, norm):
    rows = []
    for a0,a2 in first:
        for b0,b2 in second:
            rows.append(np.array([
                op.shell(left*right.conj()*op.compensation)/norm
                for left,right in ((a0,b0),(a2,b0),(b2,a0))
            ]).ravel())
    return np.array(rows).T.reshape(len(rows[0]),len(first),len(second))


def cov_matrix(bilinear,rho):
    return (np.einsum('aij,bij->ab',bilinear,bilinear)
            + np.einsum('aij,bji,i,j->ab',bilinear,bilinear,rho,rho))


def projector(tensor, templates):
    null_cov = cov_matrix(tensor,np.zeros(tensor.shape[1]))
    norm = np.sqrt(np.diag(null_cov))
    normalized = null_cov/(norm[:,None]*norm[None,:])
    eigenvectors = np.linalg.eigh(normalized)
    values,vectors = eigenvectors
    keep = values > 1e-10*values[-1]
    whitener = vectors[:,keep].T/(np.sqrt(values[keep])[:,None]*norm[None,:])
    design = whitener@templates
    fit = np.linalg.pinv(design)@whitener
    np.testing.assert_allclose(fit@templates,np.eye(2),atol=1e-10,rtol=0)
    return fit,int(keep.sum()),float(np.linalg.cond(design))


def coverage(values,truth,alpha):
    sample_means = values.mean(axis=1)
    sample_stderr = values.std(axis=1,ddof=1)/np.sqrt(DRAW_COUNT)
    width = t.ppf(1-alpha/2,DRAW_COUNT-1)*sample_stderr
    inside = abs(sample_means-truth) <= width
    return inside, sample_means-width, sample_means+width


def scenario(i, rho, random, tensor, fit, op, catalogs, bases, norm):
    cross = np.repeat(rho,4)
    shape = (BATCHES*DRAW_COUNT,tensor.shape[1])
    left = random.standard_normal(shape)
    noise = random.standard_normal(shape)
    right = left*cross+noise*np.sqrt(1-cross**2)
    power = np.einsum('ni,aij,nj->na',left,tensor,right,optimize=True)
    replay = op.measure([r[0] for r in catalogs],
                        [record[1]*(basis@z) for record,basis,z
                         in zip(catalogs,bases,(left[0],right[0]))],norm)
    check = observed(replay)
    direct = float(np.max(abs(check-power[0]))/np.max(abs(check)))
    assert direct < 1e-10
    estimates = power@fit.T
    mean = estimates.mean(axis=0)
    sample_cov = np.cov(estimates.T,ddof=1)
    theory_cov = fit@cov_matrix(tensor,cross)@fit.T
    mean_mc_se = np.sqrt(np.diag(sample_cov)/len(estimates))
    relative_cov = np.linalg.norm(sample_cov-theory_cov)/np.linalg.norm(theory_cov)
    batches = estimates.reshape(BATCHES,DRAW_COUNT,2)
    inside, lower, upper = coverage(batches,rho,.05)
    marginal = inside.mean(axis=0)
    simultaneous = coverage(batches,rho,.05/2)[0].all(axis=1).mean()
    bias = (mean-rho)/mean_mc_se
    return {
        'scenario':i,'truth':rho,'fully_repainted_realization_max_relative_discrepancy':direct,
        'estimates':mean.tolist(),'aggregate_monte_carlo_se':mean_mc_se.tolist(),
        'bias_in_simulation_standard_errors':bias.tolist(),
        'analytic_covariance_per_realization':theory_cov.tolist(),
        'empirical_covariance_per_realization':sample_cov.tolist(),
        'relative_covariance_frobenius_error':float(relative_cov),
        'marginal_95_percent_coverage':marginal.tolist(),
        'marginal_coverage_binomial_se':np.sqrt(marginal*(1-marginal)/BATCHES).tolist(),
        'median_batch_interval_lower_by_group':np.median(lower,axis=0).tolist(),
        'median_batch_interval_upper_by_group':np.median(upper,axis=0).tolist(),
        'bonferroni_joint_coverage':float(simultaneous),
        'bonferroni_joint_coverage_binomial_se':float(np.sqrt(simultaneous*(1-simultaneous)/BATCHES)),
        'gates_passed':bool(max(abs(bias))<4 and relative_cov<.02 and
                            np.all((marginal>=.925)&(marginal<=.975))),
    }


def main(catalogue, archive, output):
    assert MPI.COMM_WORLD.size == 1
    archive_data = archive.read_bytes()
    dense = json.loads(archive_data)
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==NATIVE_SHA256==dense['native_receipt_sha256']
    native = json.loads(raw)['regions'][REGION]['spectra']['qso_lrg']
    _,qso = bind_inputs(catalogue)
    _,lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    samples = [fft_catalog({role:read_selection(paths['SGC'][role])['low'] for role in ROLES})
               for paths in (qso,lrg)]
    catalogs = [(sample[2],sample[3]*(sample[1].sum()/sample[3].sum())) for sample in samples]
    op = DenseOperator(96)
    np.testing.assert_array_equal(op.counts,native['mode_counts'])
    np.testing.assert_allclose(op.k_mean,native['k'],rtol=1e-12)
    frozen_norm = dense['fixed_96_normalization']
    assert frozen_norm == native['normalization']
    (first,first_basis),(second,second_basis) = [fields(op,*catalogue) for catalogue in catalogs]
    tensor = bilinear_tensor(op,first,second,frozen_norm)
    diagonal = np.diagonal(tensor,axis1=1,axis2=2)
    waves = diagonal.reshape(len(diagonal),4,2).sum(axis=-1)
    archive_rows = np.array([observed(np.array(w['candidate']))
                             for w in dense['regions']['96']['waves']]).T
    anchor_error = (np.max(abs(waves-archive_rows),axis=0)/np.max(abs(archive_rows),axis=0)).max()
    assert anchor_error < 1e-10
    templates = np.column_stack((waves[:,:2].sum(axis=1), waves[:,2:].sum(axis=1)))
    fit,rank,condition_number = projector(tensor,templates)
    result = {
        'scope':'finite-basis same-mask Gaussian cross-correlation recovery; synthetic injections only',
        'dense_archive_sha256':hashlib.sha256(archive_data).hexdigest(),
        'max_relative_dense_diagonal_receipt_error':float(anchor_error),
        'batches_per_scenario':BATCHES,'draws_per_batch':DRAW_COUNT,'seed':SEED,
        'retained_null_covariance_rank':rank,'whitened_two_template_condition_number':condition_number,
        'bilinear_response_tensor':tensor.tolist(),'cases':[],
    }
    for i,(truth,seed) in enumerate(zip(SCENARIOS,np.random.SeedSequence(SEED).spawn(len(SCENARIOS)))):
        record = scenario(i,truth,np.random.default_rng(seed),tensor,fit,op,catalogs,
                          (first_basis,second_basis),frozen_norm)
        result['cases'].append(record)
        print(f'Scenario {i}: '+json.dumps(record),flush=True)
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
