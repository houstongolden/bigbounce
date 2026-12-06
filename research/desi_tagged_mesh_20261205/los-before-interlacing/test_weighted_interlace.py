"""Direct Fourier reference for local LOS weighting before interlacing."""
from itertools import product
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from mpi4py import MPI
from pypower.mesh import _get_compensation_window
from scipy.stats import t

from compare_resolution import FOLLOWUP_DRAWS, FOLLOWUP_SEED
from confirm_sgc_low import EDGES, NATIVE_SHA256, bind_inputs, bind_lrg, read_selection, sample_data
from compare_origin import evaluate as native
from radial_pairs import modes

BOX = 9000.
OFFSETS = np.array(list(product((-1,0,1), repeat=3)))
GRID_MODES, LENGTHS, _, BINS = modes()


def tsc(distance):
    distance = np.abs(distance)
    return np.where(distance <= .5, .75-distance**2,
                    .5*np.maximum(1.5-distance,0)**2)


class FourierStencil:
    def __init__(self, mesh, primary_only=False):
        self.h = BOX/mesh
        self.primary = primary_only
        self.k = GRID_MODES
        self.khat = self.k/LENGTHS[:,None]
        self.ell2 = self.unit_products(self.khat, twice_cross=True)
        self.phase = np.exp(-1j*self.h*(self.k@OFFSETS.T))
        self.compensation = _get_compensation_window(
            resampler='tsc', shotnoise=primary_only)(*(self.h*self.k).T)**2
        self.counts = np.bincount(BINS)
        self.centroids = np.bincount(BINS, weights=LENGTHS)/self.counts

    @staticmethod
    def unit_products(coords, twice_cross):
        x,y,z = coords.T
        factor = 2 if twice_cross else 1
        return np.column_stack((x*x,y*y,z*z,factor*x*y,factor*x*z,factor*y*z))

    def fields(self, point, phase_origin):
        origin = np.asarray(phase_origin)*self.h
        phases = (0,) if self.primary else (0,-.5)
        moments = np.zeros((len(self.k),7), dtype=complex)
        for shift in phases:
            base = origin+shift*self.h
            cell_center = base+self.h*np.floor((point-base)/self.h+.5)
            coords = cell_center+self.h*OFFSETS
            # All controls are interior. Physical coordinates define the LOS.
            assert np.all(np.abs(coords-origin) < BOX/2)
            assert np.min(np.linalg.norm(coords,axis=1)) > 0
            weights = tsc((point-coords)/self.h).prod(axis=1)
            np.testing.assert_allclose(weights.sum(), 1, atol=1e-14, rtol=0)
            directions = coords/np.linalg.norm(coords,axis=1)[:,None]
            coefficients = np.column_stack((weights,weights[:,None]*self.unit_products(directions,False)))
            moments += (self.phase@coefficients)*np.exp(-1j*(self.k@cell_center))[:,None]
        moments /= len(phases)
        a0 = moments[:,0]
        a2 = 2.5*(3*np.einsum('ij,ij->i',moments[:,1:],self.ell2)-a0)
        return a0,a2

    def powers(self,a,b,phase_origin=(0,0,0)):
        a0,a2 = self.fields(a,phase_origin)
        b0,b2 = self.fields(b,phase_origin)
        products = ((a0*b0.conj()).real,(a2*b0.conj()).real,(b2*a0.conj()).real)
        return np.array([np.bincount(BINS,weights=part/self.compensation)/self.counts
                         for part in products])


def main(catalogue, output):
    assert MPI.COMM_WORLD.size == 1
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == NATIVE_SHA256
    reference = json.loads(raw)
    identity = reference['intake']['SGC']['low']
    spectrum = reference['regions']['SGC_low_96']['spectra']
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    q = read_selection(qso['SGC']['random'])['low']
    l = read_selection(lrg['SGC']['random'])['low']
    rng = np.random.default_rng(np.random.SeedSequence(FOLLOWUP_SEED).spawn(1)[0])
    directions, ra, rb, weight, count, unique = sample_data(q,l,rng,identity,FOLLOWUP_DRAWS)
    first,second = directions*ra[:,None],directions*rb[:,None]
    peak = np.max(np.abs([row['raw_real'][1] for row in spectrum.values()]))
    scale = 100*weight/peak
    controls, contrasts, evaluators = {}, {}, {}
    for size in (96,128):
        single = FourierStencil(size,primary_only=True)
        interlaced = FourierStencil(size)
        modes_ref = spectrum['qso_lrg']['mode_counts']
        np.testing.assert_array_equal(2*single.counts,modes_ref)
        np.testing.assert_allclose(single.centroids,spectrum['qso_lrg']['k'],rtol=1e-12)
        a,b = first[0],second[0]
        one_grid = single.powers(a,b)
        two_grids = interlaced.powers(a,b)
        native_single_error,native_interlaced_monopole_error = 0.,0.
        for i,(p,q1) in enumerate(((a,b),(b,a)),start=1):
            single_expected = native(p,q1,size,(0,0,0),interlacing=0)[0]
            two_expected = native(p,q1,size,(0,0,0))[0]
            native_single_error = max(native_single_error,
                                      float(np.max(abs(single_expected-one_grid[[0,i]]))))
            native_interlaced_monopole_error = max(native_interlaced_monopole_error,
                                                  float(np.max(abs(two_expected[0]-two_grids[0]))))
        whole_cell = interlaced.powers(a,b,(1,-1,1))
        diagonal_half_cell = interlaced.powers(a,b,(.5,.5,.5))
        controls[size] = {
            'native_single_grid_max_error':native_single_error,
            'native_interlaced_monopole_max_error':native_interlaced_monopole_error,
            'whole_cell_max_error':float(np.max(abs(two_grids-whole_cell))),
            'half_cell_diagonal_max_error':float(np.max(abs(two_grids-diagonal_half_cell))),
        }
        assert max(controls[size].values()) < 1e-9, controls[size]
        print(f'Controls at {size} cubed: {controls[size]}',flush=True)
        evaluators[size] = interlaced
    for size,interlaced in evaluators.items():
        tic = time.monotonic()
        pairs = []
        for p,q1 in zip(first,second,strict=True):
            powers = interlaced.powers(p,q1)
            pairs.append(float(scale*(powers[1,-1]-powers[2,-1])))
        contrasts[size] = pairs
        print(f'{len(pairs)} full draws at {size} cubed in {time.monotonic()-tic:.2f}s',flush=True)
    difference = np.array(contrasts[128])-contrasts[96]
    value = float(difference.mean())
    se = float(difference.std(ddof=1)/np.sqrt(FOLLOWUP_DRAWS))
    halfwidth = float(t.ppf(.975,FOLLOWUP_DRAWS-1)*se)
    payload = {
        'scope':'LOS-weighted-before-interlacing unit pair operator on fixed public mock-1 follow-up',
        'draws':FOLLOWUP_DRAWS,'unique_pairs':unique,'eligible_pairs':count,'seed':FOLLOWUP_SEED,
        'native_receipt_sha256':NATIVE_SHA256, 'shell_Mpc_over_h':[.018,.020],
        'controls':controls, 'percentage_point_pair_order_contrasts':contrasts,
        'grid_change_percentage_points':value,'paired_mc_se_percentage_points':se,
        'approximate_95_percent_interval':[value-halfwidth,value+halfwidth],
    }
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
