"""Compare the finite-band response on 96³ and 128³ using paired draws."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.fft import irfftn
from scipy.stats import t

from band_profile import BANDS, BATCH_SIZE, PILOT_SIZE, REFERENCE_HASHES
from band_profile import band_kernel, fit, lookup_values
from dense_wave import BOX, DenseOperator
from direct_pairs import CHANNELS, COMPONENTS, GROUPS, FourierStencil, PairLookup
from radial_baseline import setup
from radial_profile import pair_phases, read_references
from shell_average import phase_sum
from test_weighted_interlace import BINS

SEED = 20261205679
BAND_IDS = [3, 4, 9, 10]
OUT_IDS = [3, 4, 5]
ANCHOR_HASH = '2f9e8dca051bd2be3117c1a1ad1af29ed59d4823b3d68e0324b85a302cf276cf'


class RefinedLookup(PairLookup):
    """Compile the exact 128³ subcell Fourier sums."""
    def __init__(self, index, stencil):
        self.extent = 256
        self.step = BOX/self.extent
        selected = BINS == index
        waves = stencil.k[selected]
        modes = np.rint(waves*BOX/(2*np.pi)).astype(int)
        np.testing.assert_allclose(waves,modes*(2*np.pi/BOX),rtol=1e-14,atol=1e-15)
        modes = np.vstack((modes,-modes))
        hemisphere = modes[:,2] >= 0
        address = tuple((modes[hemisphere] % self.extent).T)
        terms = np.column_stack((np.ones(len(waves)),stencil.ell2[selected]))
        weights = terms/stencil.compensation[selected,None]/(2*len(waves))
        kernels = []
        shape = (self.extent,self.extent,self.extent//2+1)
        for moment in weights.T:
            frequency = np.zeros(shape)
            frequency[address] = np.tile(moment,2)[hemisphere]
            kernel = irfftn(frequency, s=(self.extent,)*3, axes=(0,1,2))
            kernel *= self.extent**3
            kernels.append(kernel.ravel())
        assert len(kernels) == len(COMPONENTS)+1
        self.kernels = kernels


def bind_anchor(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == ANCHOR_HASH
    reference = json.loads(raw)
    np.testing.assert_array_equal(reference['bands'], BANDS)
    assert reference['primary']['bin_index'] == 4
    assert reference['primary']['band_indices'] == [9,10]
    return reference


def draw(seed, positions, probabilities, size):
    rng = np.random.default_rng(seed)
    left, right = (xyz[rng.choice(len(xyz),size=size,p=p)]
                   for xyz,p in zip(positions,probabilities,strict=True))
    _, point_control = pair_phases(left,right)
    exact = band_kernel(np.linalg.norm(left-right,axis=1),BANDS[BAND_IDS])
    return left,right,exact,point_control


def checks(fine_op, stencil, positions, weights, norm, archived_shell):
    fine_shell = json.loads(archived_shell.read_text())
    assert fine_shell['mesh'] == 128 and fine_shell['native_receipt_sha256']
    high = next(item for item in fine_shell['shells'] if item['radius_squared']==214)
    direction = np.array(high['representative'])
    assert direction.tolist() == [13,6,3]
    full = phase_sum(fine_op, positions, weights, norm, direction)
    archived = np.array(high['single_direction_template'])
    full_error = float(np.max(abs(full-archived)/np.max(abs(archived),axis=1)[:,None]))
    assert full_error < 1e-10
    a = np.array([[150.,220.,280.],[-2400.,1700.,1150.],[480.2,-236.6,1390.6]])
    b = np.array([[150.,220.,280.],[2150.,-2100.,860.],[-350.1,600.2,1510.6]])
    w,v = np.array([.8,.45,1.1]),np.array([1.,.4,.22])
    left,right = np.repeat(a,len(b),axis=0),np.tile(b,(len(a),1))
    plane = np.cos(2*np.pi/BOX*((left-right)@direction))
    pair_weights = np.outer(w,v).ravel()
    sparse = np.array([stencil.powers(first,second) for first,second in zip(left,right,strict=True)])
    paint = phase_sum(fine_op,[a,b],[w,v],1.,direction)
    return full_error, (left,right,plane,pair_weights,sparse,paint)


def check_lookup(lookup, config, index):
    left,right,plane,w,sparse,paint = config
    fields = lookup.evaluate(left,right)
    expected = sparse[:,:,index]
    np.testing.assert_allclose(fields,expected,rtol=1e-10,atol=1e-12)
    reverse = lookup.evaluate(right,left)[:,[0,2,1]]
    np.testing.assert_allclose(fields,reverse,rtol=1e-10,atol=1e-12)
    repaint = np.einsum('i,ic->c',plane*w,fields)
    np.testing.assert_allclose(repaint,paint[:,index],rtol=1e-10,atol=1e-12)
    return {'sparse_max_absolute_error':float(np.max(abs(expected-fields))),
            'order_swap_max_absolute_error':float(np.max(abs(fields-reverse))),
            'dense_max_absolute_error':float(np.max(abs(repaint-paint[:,index])))}


def reduce(samples):
    means = samples.mean(axis=0)
    errors = samples.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    changes = means[:,1:,:]
    change_errors = errors[:,1:,:]
    critical = float(t.isf(.05/(2*changes.size),GROUPS-1))
    intervals = np.stack((changes-critical*change_errors,changes+critical*change_errors),axis=-1)
    main_value = changes[2:,:,1]
    main_error = change_errors[2:,:,1]
    primary_critical = float(t.isf(.05/(2*main_value.size),GROUPS-1))
    primary_intervals = np.stack((main_value-primary_critical*main_error,
                                  main_value+primary_critical*main_error),axis=-1)
    return {'means':means.tolist(),'standard_errors':errors.tolist(),
            'quadrupole_95_percent_intervals':intervals.tolist(),
            'primary_95_percent_intervals':primary_intervals.tolist(),
            'full_family_multiplier':critical,'primary_family_multiplier':primary_critical}


def evaluate(catalogue, angular, directory, archived_shell, output):
    earlier = bind_anchor(directory/'band-profile.json')
    anchor,native,positions,weights,peaks = setup(catalogue,angular)
    refs,hashes = read_references(anchor,peaks,directory)
    assert tuple(hashes)==REFERENCE_HASHES
    norm = native['normalization']
    normalization = weights[0].sum()*weights[1].sum()/norm/peaks
    coarse_stencil,fine_stencil = FourierStencil(96),FourierStencil(128)
    fine = DenseOperator(128)
    for modes,centroids in ((coarse_stencil.counts*2,coarse_stencil.centroids),
                            (fine_stencil.counts*2,fine_stencil.centroids),(fine.counts,fine.k_mean)):
        np.testing.assert_array_equal(modes,native['mode_counts'])
        np.testing.assert_allclose(centroids,earlier['output_k'],rtol=1e-12)
    mask_check,synthetic = checks(fine,fine_stencil,positions,weights,norm,archived_shell)
    print('128³ full-mask plane wave reproduced the archived repaint',flush=True)
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    probabilities = [weight/weight.sum() for weight in weights]
    pilot = draw(seeds[0],positions,probabilities,PILOT_SIZE)
    batches = [draw(seed,positions,probabilities,BATCH_SIZE) for seed in seeds[1:]]
    coarse_bins,delta_bins,fit_coefficients,controls = [],[],[],[]
    for index in OUT_IDS:
        old,new = PairLookup(index,coarse_stencil),RefinedLookup(index,fine_stencil)
        controls.append(check_lookup(new,synthetic,index))
        left,right,exact,control = pilot
        w_old = lookup_values(old,left,right)
        w_change = lookup_values(new,left,right)-w_old
        b_old = fit(w_old,exact,control)
        # Use the SAME archived coarse control vector for both targets.
        b_change = []
        for delta,coarse in zip(w_change.T,w_old.T,strict=True):
            x = coarse[:,None]*control
            y = delta[:,None]*exact
            coeff,_,rank,_ = np.linalg.lstsq(x-x.mean(axis=0),y-y.mean(axis=0),rcond=1e-9)
            assert rank == control.shape[1] and np.all(np.isfinite(coeff))
            b_change.append(coeff.T)
        b_change = np.stack(b_change,axis=1)
        fit_coefficients.append([b_old.tolist(),b_change.tolist()])
        coarse_eval,delta_eval = [],[]
        for left,right,exact,control in batches:
            w_old = lookup_values(old,left,right)
            w_change = lookup_values(new,left,right)-w_old
            centered_control = (control.T@w_old)/len(w_old)*normalization-refs[:,:,index]
            est_old = (exact.T@w_old)/len(w_old)*normalization
            est_change = (exact.T@w_change)/len(w_change)*normalization
            coarse_eval.append(est_old-np.einsum('bcj,jc->bc',b_old,centered_control))
            delta_eval.append(est_change-np.einsum('bcj,jc->bc',b_change,centered_control))
        coarse_bins.append(coarse_eval)
        delta_bins.append(delta_eval)
        del old,new
        print(f'Finished both meshes for output bin {index+1}/9',flush=True)
    coarse = np.moveaxis(np.array(coarse_bins),0,-1)
    delta = np.moveaxis(np.array(delta_bins),0,-1)
    refined = coarse+delta
    stacked = np.stack((coarse,delta,refined),axis=1)
    covariance = np.cov(stacked.reshape(GROUPS,-1),rowvar=False,ddof=1)/GROUPS
    payload = {'scope':'four input bands and three output bins on one released development mask',
               'coarse_mesh':96,'fine_mesh':128,'bands':BANDS[BAND_IDS].tolist(),
               'band_indices':BAND_IDS,'out_indices':OUT_IDS,
               'output_k':[earlier['output_k'][i] for i in OUT_IDS],'channels':CHANNELS,
               'components':['coarse','fine_minus_coarse','fine'],'seed':SEED,
               'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,
               'batch_count':GROUPS,'control_hashes':hashes,'prior_band_sha256':ANCHOR_HASH,
               'archived_128_shell_sha256':sha256(archived_shell.read_bytes()).hexdigest(),
               'fine_repaint_full_mask_peak_relative_error':mask_check,
               'fine_lookup_controls':controls,'coefficients_by_bin':fit_coefficients,
               'coarse':reduce(coarse),'fine_minus_coarse':reduce(delta),'fine':reduce(refined),
               'shared_batches':stacked.tolist(),'joint_mean_covariance':covariance.tolist()}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue',type=Path)
    p.add_argument('angular',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('archived_shell',type=Path)
    p.add_argument('output',type=Path)
    args = p.parse_args()
    evaluate(args.catalogue,args.angular,args.directory,args.archived_shell,args.output)
