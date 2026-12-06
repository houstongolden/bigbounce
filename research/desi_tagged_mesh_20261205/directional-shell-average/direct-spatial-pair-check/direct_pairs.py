"""Unbiased catalogue-pair estimate of one exact spherical response bin."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from mpi4py import MPI
import numpy as np
from scipy.fft import irfftn
from scipy.stats import t

from angular_average import BIN, CHANNELS, RADIUS, rule
from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from dense_wave import BOX, REGION, DenseOperator
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES
from shell_average import phase_sum
from test_weighted_interlace import BINS, OFFSETS, FourierStencil, tsc

ANGLE_DIGEST = 'b837743216954eb33553cd585f778c95bf64bd83bba82fa7e9990aa7e02d9d02'
SEED = 20261205674
PILOT = 4096
GROUPS = 32
PER_GROUP = 2048
TILE = 256
MESH = 96
COMPONENTS = ((0,0), (1,1), (2,2), (0,1), (0,2), (1,2))
K = 2*np.pi*RADIUS/BOX


class PairLookup:
    """Exact Fourier-bin sums for separation between any two interlaced cells."""
    def __init__(self, bin_index, stencil):
        mask = BINS == bin_index
        self.extent = 2*MESH
        self.step = BOX/self.extent
        fourier = stencil.k[mask]
        indices = np.rint(fourier*BOX/(2*np.pi)).astype(int)
        np.testing.assert_allclose(fourier,indices*2*np.pi/BOX,rtol=1e-14,atol=1e-15)
        full = np.concatenate((indices,-indices))
        keep = full[:,2] >= 0
        index = tuple((full[keep] % self.extent).T)
        coef = 1/stencil.compensation[mask]
        components = np.column_stack((np.ones(len(fourier)),stencil.ell2[mask]))
        self.kernels = []
        for term in components.T:
            freq = np.zeros((self.extent,self.extent,self.extent//2+1))
            values = (coef*term)/(2*len(fourier))
            freq[index] = np.tile(values,2)[keep]
            grid = irfftn(freq,s=(self.extent,)*3,axes=(0,1,2))
            self.kernels.append((grid*self.extent**3).ravel())

    def stencil(self, points):
        addresses, weights = [], []
        for phase in (0,-1):
            center = 2*np.floor((points/self.step-phase)/2+.5).astype(int)+phase
            coords = center[:,None,:]+2*OFFSETS[None,:,:]
            coeff = tsc((points[:,None,:]/self.step-coords)/2).prod(axis=2)/2
            addresses.append(coords)
            weights.append(coeff)
        addresses = np.concatenate(addresses,axis=1)
        weights = np.concatenate(weights,axis=1)
        np.testing.assert_allclose(weights.sum(axis=1),1,rtol=0,atol=1e-14)
        assert np.max(abs(addresses)) < self.extent/2
        radii = np.linalg.norm(addresses,axis=2)
        assert radii.min() > 0
        return addresses,weights,addresses/radii[:,:,None]

    def evaluate(self, first, second):
        a, w, au = self.stencil(first)
        b, v, bu = self.stencil(second)
        dx = (a[:,:,None,0]-b[:,None,:,0]) % self.extent
        dy = (a[:,:,None,1]-b[:,None,:,1]) % self.extent
        dz = (a[:,:,None,2]-b[:,None,:,2]) % self.extent
        cells = (dx*self.extent+dy)*self.extent+dz
        pair_weight = w[:,:,None]*v[:,None,:]
        mono = np.sum(self.kernels[0][cells]*pair_weight,axis=(1,2))
        l2a, l2b = np.zeros(len(a)), np.zeros(len(b))
        for k,(i,j) in zip(self.kernels[1:],COMPONENTS,strict=True):
            values = k[cells]*pair_weight
            l2a += np.sum(values.sum(axis=2)*au[:,:,i]*au[:,:,j],axis=1)
            l2b += np.sum(values.sum(axis=1)*bu[:,:,i]*bu[:,:,j],axis=1)
        return np.column_stack((mono,2.5*(3*l2a-mono),2.5*(3*l2b-mono)))


def checks(lookup, stencil, bin_index):
    left = np.array([[150.,220.,280.],[-2400.,1700.,1150.],[480.2,-236.6,1390.6]])
    right = np.array([[220.,320.,440.],[2150.,-2100.,860.],[-350.1,600.2,1400.3]])
    expected = np.array([stencil.powers(a,b)[:,bin_index] for a,b in zip(left,right)])
    actual = lookup.evaluate(left,right)
    spread = np.max(abs(expected-actual),axis=0)/np.max(abs(expected),axis=0)
    np.testing.assert_array_less(spread,1e-10)
    flipped = lookup.evaluate(right,left)[:,[0,2,1]]
    np.testing.assert_allclose(flipped,actual,rtol=0,atol=1e-12)
    direction = np.array([1.,2.,3.])/np.sqrt(14)
    w = np.array([.8,.45,1.1])
    v = np.array([1.,.4,.22])
    a = np.repeat(left,len(right),axis=0)
    b = np.tile(right,(len(left),1))
    pair_free = lookup.evaluate(a,b)
    phase = np.cos(K*((a-b)@direction))
    direct = np.einsum('i,ij->j',phase*np.outer(w,v).ravel(),pair_free)
    dense = phase_sum(DenseOperator(MESH),[left,right],[w,v],1.,RADIUS*direction)[:,bin_index]
    repaint = abs(dense-direct)/np.maximum(abs(dense),1e-14)
    np.testing.assert_array_less(repaint,1e-10)
    return {'max_relative_to_legacy_fourier_peak':spread.tolist(),
            'max_absolute_order_swap':np.max(abs(flipped-actual),axis=0).tolist(),
            'max_relative_to_dense_repaint':repaint.tolist()}


def sample(generator, positions, weights, lookup, size):
    ids = [generator.choice(len(coords),size=size,p=weight/weight.sum())
           for coords,weight in zip(positions,weights,strict=True)]
    first,second = [coords[index] for coords,index in zip(positions,ids,strict=True)]
    vectors = first-second
    exact = np.sinc(K*np.linalg.norm(vectors,axis=1)/np.pi)
    angular,coefficients = rule(17,False)
    values = np.empty((size,3))
    approximate = np.empty(size)
    for start in range(0,size,TILE):
        block = slice(start,start+TILE)
        values[block] = lookup.evaluate(first[block],second[block])
        approximate[block] = np.cos(K*vectors[block]@angular.T)@coefficients
    return values*exact[:,None],values*approximate[:,None]


def main(catalogue, angular_path, output):
    assert MPI.COMM_WORLD.size == 1
    source = angular_path.read_bytes()
    assert sha256(source).hexdigest() == ANGLE_DIGEST
    anchor = json.loads(source)
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert sha256(raw).hexdigest() == NATIVE_SHA256 == anchor['native_receipt_sha256']
    native = json.loads(raw)['regions'][REGION]['spectra']['qso_lrg']
    norm = native['normalization']
    index = anchor['primary']['bin_index']
    assert abs(native['k'][index]-BIN) < 1e-11
    stencil = FourierStencil(MESH)
    assert 2*stencil.counts[index] == native['mode_counts'][index]
    lookup = PairLookup(index,stencil)
    evidence = checks(lookup,stencil,index)
    print('PASS full Fourier reference, order reversal and dense repaint',flush=True)
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    samples = [fft_catalog({role:read_selection(paths['SGC'][role])['low'] for role in ROLES})
               for paths in (qso,lrg)]
    positions = [sample[2] for sample in samples]
    weights = [sample[3]*sample[1].sum()/sample[3].sum() for sample in samples]
    assert all(weight.min() > 0 for weight in weights)
    scale = weights[0].sum()*weights[1].sum()/norm/np.array(anchor['primary']['reference_peaks'])
    baseline = np.array(anchor['primary']['rules'][1])
    streams = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    actual,control = sample(np.random.default_rng(streams[0]),positions,weights,lookup,PILOT)
    centered_a,centered_c = actual-actual.mean(axis=0),control-control.mean(axis=0)
    beta = (centered_a*centered_c).sum(axis=0)/(centered_c**2).sum(axis=0)
    print('Frozen pilot control coefficients:',beta.tolist(),flush=True)
    batches = []
    for i,seed in enumerate(streams[1:],start=1):
        target,ctrl = sample(np.random.default_rng(seed),positions,weights,lookup,PER_GROUP)
        batches.append({'raw':(target.mean(axis=0)*scale).tolist(),
                        'sampled_finite_rule':(ctrl.mean(axis=0)*scale).tolist(),
                        'adjusted':((target-beta*ctrl).mean(axis=0)*scale+beta*baseline).tolist()})
        if i%4==0:
            print(f'Completed {i}/{GROUPS} validation batches',flush=True)
    raw_b = np.array([row['raw'] for row in batches])
    adjust_b = np.array([row['adjusted'] for row in batches])
    ctrl_b = np.array([row['sampled_finite_rule'] for row in batches])
    estimate = adjust_b.mean(axis=0)
    raw_se = raw_b.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    se = adjust_b.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    ctrl_se = ctrl_b.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    critical = t.ppf(1-.05/4,GROUPS-1)
    interval = np.vstack((estimate-critical*se,estimate+critical*se)).T
    needed = np.ceil(GROUPS*PER_GROUP*(critical*se/abs(estimate))**2).astype(int)
    result = {'scope':'one angular radius and output bin, conditional on the released mock-1 SGC low masks',
              'mesh':MESH,'input_k':K,'output_k':BIN,'channels':CHANNELS,
              'source_angular_sha256':ANGLE_DIGEST,'seed':SEED,'pilot_pairs':PILOT,
              'validation_pairs':GROUPS*PER_GROUP,'batches':batches,
              'normalized_finite_rule':baseline.tolist(),'frozen_beta':beta.tolist(),
              'estimated_normalized_exact_sphere':estimate.tolist(),'standard_error':se.tolist(),
              'raw_estimate':raw_b.mean(axis=0).tolist(),'raw_standard_error':raw_se.tolist(),
              'paired_mc_variance_reduction_factor':((raw_se/se)**2).tolist(),
              'sampled_finite_rule_check_se_units':((ctrl_b.mean(axis=0)-baseline)/ctrl_se).tolist(),
              'approximate_simultaneous_quadrupole_intervals':interval[1:].tolist(),
              'both_quadrupole_upper_endpoints_negative':bool(np.all(interval[1:,1]<0)),
              'planning_pair_count_at_observed_estimate_and_variance':needed.tolist(),
              'lookup_controls':evidence}
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('angular_anchor',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    main(args.catalogue,args.angular_anchor,args.output)
