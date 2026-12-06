"""Expand the exact angular-kernel estimate to all nine output bins."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from mpi4py import MPI
import numpy as np
from scipy.stats import t

from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from dense_wave import REGION
from direct_pairs import ANGLE_DIGEST, CHANNELS, GROUPS, K, MESH, PER_GROUP, PILOT, PairLookup, checks, sample
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES
from test_weighted_interlace import FourierStencil

SEED = 20261205676


def calculate(index, baseline, normalization, stencil, positions, weights, seeds):
    lookup = PairLookup(index,stencil)
    validation = checks(lookup,stencil,index)
    target, control = sample(np.random.default_rng(seeds[0]),positions,weights,lookup,PILOT)
    a, b = target-target.mean(axis=0), control-control.mean(axis=0)
    beta = (a*b).sum(axis=0)/(b*b).sum(axis=0)
    values = []
    for seed in seeds[1:]:
        raw, ctrl = sample(np.random.default_rng(seed),positions,weights,lookup,PER_GROUP)
        values.append((raw-beta*ctrl).mean(axis=0)*normalization + beta*baseline)
    return np.array(values), beta, validation


def main(catalogue, angular, output):
    assert MPI.COMM_WORLD.size == 1
    source = angular.read_bytes()
    assert sha256(source).hexdigest() == ANGLE_DIGEST
    anchor = json.loads(source)
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert sha256(raw).hexdigest() == NATIVE_SHA256 == anchor['native_receipt_sha256']
    native = json.loads(raw)['regions'][REGION]['spectra']['qso_lrg']
    _,qso = bind_inputs(catalogue)
    _,lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    samples = [fft_catalog({role:read_selection(paths['SGC'][role])['low'] for role in ROLES})
               for paths in (qso,lrg)]
    positions = [sample[2] for sample in samples]
    weights = [sample[3]*sample[1].sum()/sample[3].sum() for sample in samples]
    assert all(weight.min() > 0 for weight in weights)
    peaks = np.array(anchor['primary']['reference_peaks'])
    baseline = np.array(anchor['quadratures'][1]['curve'])/peaks[:,None]
    normalization = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids,anchor['output_k'],rtol=1e-12)
    all_draws, coefficients, controls = [], [], []
    for index in range(baseline.shape[1]):
        draws, beta, validation = calculate(index,baseline[:,index],normalization,
                                            stencil,positions,weights,seeds)
        all_draws.append(draws)
        coefficients.append(beta.tolist())
        controls.append(validation)
        print(f'Finished output bin {index+1}/{baseline.shape[1]} with the common pair draws',flush=True)
    batches = np.stack(all_draws,axis=2)
    means = batches.mean(axis=0)
    errors = batches.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    critical = t.ppf(1-.05/(2*means[1:,:].size),GROUPS-1)
    intervals = np.stack((means-critical*errors,means+critical*errors),axis=2)[1:]
    differences = means-baseline
    result = {'scope':'one continuous input radius over nine output bins on one released development mask',
              'mesh':MESH,'input_k':K,'output_k':anchor['output_k'],'channels':CHANNELS,
              'base_angular_sha256':ANGLE_DIGEST,'seed':SEED,'pilot_pairs':PILOT,
              'shared_validation_pairs':GROUPS*PER_GROUP,'batch_count':GROUPS,
              'order_17_reference':baseline.tolist(),'estimates':means.tolist(),'standard_errors':errors.tolist(),
              'joint_95_percent_quadrupole_intervals':intervals.tolist(),
              'max_absolute_difference_by_channel':np.max(abs(differences),axis=1).tolist(),
              'approx_joint_95_percent_multiplier':float(critical),
              'pilot_coefficients_by_bin':coefficients,'lookup_controls_by_bin':controls,
              'shared_draw_batch_estimates':batches.tolist(),
              'batch_mean_covariance_scaled_to_full_draw':(np.cov(batches.reshape(GROUPS,-1).T,ddof=1)/GROUPS).tolist()}
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('catalogue',type=Path)
    cli.add_argument('angular',type=Path)
    cli.add_argument('output',type=Path)
    args = cli.parse_args()
    main(args.catalogue,args.angular,args.output)
