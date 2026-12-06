"""Sample the finite-band input-quadrupole window with shared catalogue pairs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.integrate import lebedev_rule
from scipy.special import roots_legendre, spherical_jn
from scipy.stats import t

from angular_average import rule
from band_mesh import bind_anchor
from band_profile import BANDS, BATCH_SIZE, PILOT_SIZE, REFERENCE_HASHES, fit, lookup_values
from dense_wave import DenseOperator
from direct_pairs import CHANNELS, GROUPS, MESH, TILE, FourierStencil, PairLookup, checks
from input_p2_control import POINT_IDS, directional_responses, legendre, unit
from radial_baseline import RADII, setup
from radial_profile import read_references

SEED = 20261205681
INPUT_BAND_IDS = (9,10)
BAND_EDGES = BANDS[list(INPUT_BAND_IDS)]


def radial_j2(distance, bands=BAND_EDGES, order=32):
    x,w = roots_legendre(order)
    curves = []
    for lo,hi in bands:
        k = (hi+lo)/2+(hi-lo)*x/2
        coefficient = w*k**2
        coefficient /= coefficient.sum()
        curves.append(spherical_jn(2,np.outer(distance,k))@coefficient)
    return np.column_stack(curves)


def verify_integrals():
    r = np.r_[0.,1e-9,1e-5,np.geomspace(.001,16000,250)]
    check = float(np.max(abs(radial_j2(r)-radial_j2(r,order=96))))
    assert check < 1e-13
    directions,weights = lebedev_rule(131)
    directions = directions.T
    triples = unit(np.array([[1.,0.,0.],[1.,2.,3.],[.3,1.,-.2]]))
    phase = directions@triples.T
    angular_error = 0.
    for kr in (0.,.02,2.,11.,30.,60.):
        observed = (np.cos(kr*phase).T*(weights/(4*np.pi)))@legendre(phase)
        expected = -spherical_jn(2,kr)*legendre(triples@triples.T)
        angular_error = max(angular_error,float(np.max(abs(observed-expected))))
    assert angular_error < 2e-12
    assert np.all(radial_j2(np.array([0.]))==0)
    return {'radial_32_vs_96_max_abs':check,'angular_identity_max_abs':angular_error,
            'max_radius_for_radial_check':float(np.max(r)),'angular_check_order':131}


def phases(left,right,left_sight,right_sight):
    difference = left-right
    distance = np.linalg.norm(difference,axis=1)
    vector = np.divide(difference,distance[:,None],out=np.zeros_like(difference),where=distance[:,None]>0)
    los = np.column_stack([legendre(np.einsum('nd,nd->n',vector,sight))
                           for sight in (left_sight,right_sight)])
    exact = (-radial_j2(distance)[:,:,None]*los[:,None,:]).reshape(len(left),4)
    points,weights = rule(17,False)
    controls = np.empty((len(left),8))
    for start in range(0,len(left),TILE):
        block = slice(start,start+TILE)
        wave_direction = difference[block]@points.T
        p0 = np.cos(wave_direction[:,:,None]*RADII)
        los_points = np.stack([legendre(sight[block]@points.T) for sight in (left_sight,right_sight)],axis=-1)
        p2 = np.einsum('ndr,nde,d->nre',p0[:,:,list(POINT_IDS)],los_points,weights,optimize=True)
        controls[block,:4] = p0.transpose(0,2,1)@weights
        controls[block,4:] = p2.reshape(len(p2),4)
    return exact,controls


def draw(seed,positions,probabilities,los,size):
    rng = np.random.default_rng(seed)
    ids = [rng.choice(len(pos),size=size,p=p) for pos,p in zip(positions,probabilities,strict=True)]
    a,b = [p[i] for p,i in zip(positions,ids,strict=True)]
    u,v = [n[i] for n,i in zip(los,ids,strict=True)]
    return a,b,*phases(a,b,u,v)


def reference_data(directory, anchor, peaks):
    isotropic, hashes = read_references(anchor,peaks,directory)
    assert tuple(hashes)==REFERENCE_HASHES
    new, new_hash = [], []
    for index in POINT_IDS:
        raw = (directory/f'input-p2-control-{index}.json').read_bytes()
        control = json.loads(raw)
        assert (control['mesh']==MESH and control['angular_order']==17
                and control['old_radius_index']==index and control['input_k']==RADII[index]
                and control['source_native_sha256']==anchor['native_receipt_sha256']
                and control['source_angular_sha256']==hashes[2]
                and control['output_k']==anchor['output_k'])
        np.testing.assert_array_equal(control['fixed_reference_peaks'],peaks)
        raw_curve = np.einsum('n,necb->ecb',control['angular_weights'],control['direction_responses'])
        np.testing.assert_allclose(raw_curve,control['endpoint_normalized_curve'],rtol=1e-14,atol=1e-15)
        new.extend(raw_curve)
        new_hash.append(sha256(raw).hexdigest())
    return np.concatenate((isotropic,np.stack(new)),axis=0), hashes+new_hash


def miniature():
    a = np.array([[150.,220.,280.],[-2400.,1700.,1150.],[480.2,-236.6,1390.6]])
    b = np.array([[150.,220.,280.],[2150.,-2100.,860.],[-350.1,600.2,1390.6]])
    w,v = np.array([.8,.45,1.1]),np.array([1.,.4,.22])
    direction = unit(np.array([[1.,2.,3.]]))[0]
    dense = directional_responses(DenseOperator(MESH),[a,b],[w,v],[unit(a),unit(b)],1.,RADII[2],direction)
    left,right = np.repeat(a,len(b),axis=0),np.tile(b,(len(a),1))
    phase = np.cos(RADII[2]*((left-right)@direction))*np.outer(w,v).ravel()
    p2 = np.column_stack([legendre(unit(p)@direction) for p in (left,right)])
    orientation = phase[:,None]*p2
    exact,_ = phases(left,right,unit(left),unit(right))
    assert np.all(exact[0]==0)
    return left,right,orientation,dense


def interval(average,error):
    multiplier = float(t.isf(.05/(2*average.size),GROUPS-1))
    return multiplier,np.stack((average-multiplier*error,average+multiplier*error),axis=-1)


def evaluate(catalogue,angular,directory,output):
    kernel_checks = verify_integrals()
    earlier = bind_anchor(directory/'band-profile.json')
    anchor,native,positions,weights,peaks = setup(catalogue,angular)
    reference,hashes = reference_data(directory,anchor,peaks)
    scale = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    probabilities = [w/w.sum() for w in weights]
    los = [unit(p) for p in positions]
    seed = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot = draw(seed[0],positions,probabilities,los,PILOT_SIZE)
    samples = [draw(s,positions,probabilities,los,BATCH_SIZE) for s in seed[1:]]
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids,earlier['output_k'],rtol=1e-12)
    left,right,orientation,dense = miniature()
    full,raw,betas,control_checks = [],[],[],[]
    for i in range(len(stencil.counts)):
        lookup = PairLookup(i,stencil)
        validation = checks(lookup,stencil,i)
        repaint = orientation.T@lookup.evaluate(left,right)
        np.testing.assert_allclose(repaint,dense[:,:,i],rtol=1e-10,atol=1e-12)
        validation['endpoint_directional_repaint_max_abs'] = float(np.max(abs(repaint-dense[:,:,i])))
        control_checks.append(validation)
        a,b,exact,controls = pilot
        beta = fit(lookup_values(lookup,a,b),exact,controls)
        betas.append(beta)
        rows,raw_rows = [],[]
        for a,b,exact,controls in samples:
            values = lookup_values(lookup,a,b)
            target = (exact.T@values)/len(a)*scale
            ctl = (controls.T@values)/len(a)*scale
            rows.append(target-np.einsum('bcj,jc->bc',beta,ctl-reference[:,:,i]))
            raw_rows.append(target)
        full.append(rows)
        raw.append(raw_rows)
        print(f'Completed both input endpoint choices at output bin {i+1}/9',flush=True)
    endpoints = np.moveaxis(np.array(full),0,-1).reshape(GROUPS,2,2,3,9)
    raw_endpoints = np.moveaxis(np.array(raw),0,-1).reshape(GROUPS,2,2,3,9)
    symmetric = endpoints.mean(axis=2)
    raw_symmetric = raw_endpoints.mean(axis=2)
    means = symmetric.mean(axis=0)
    errors = symmetric.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    raw_errors = raw_symmetric.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    coef,conf = interval(means[:,1:,:],errors[:,1:,:])
    registered = earlier['primary']['bin_index']
    coef_primary,conf_primary = interval(means[:,1:,registered],errors[:,1:,registered])
    payload = {'scope':'symmetric endpoint input quadrupole on one public development mask',
               'mesh':MESH,'channels':CHANNELS,'input_bands':BAND_EDGES.tolist(),
               'input_band_ids':INPUT_BAND_IDS,'output_k':earlier['output_k'],
               'primary_output_index':registered,'seed':SEED,'pilot_pairs':PILOT_SIZE,
               'validation_pairs':GROUPS*BATCH_SIZE,'batch_count':GROUPS,
               'control_hashes':hashes,'prior_monopole_result_sha256':sha256((directory/'band-profile.json').read_bytes()).hexdigest(),
               'kernel_checks':kernel_checks,'lookup_checks':control_checks,
               'pilot_control_coefficients_by_bin':np.array(betas).tolist(),
               'endpoint_normalized_means':endpoints.mean(axis=0).tolist(),
               'endpoint_axis_order':['input band','input endpoint QSO or LRG','output channel','output bin'],
               'shared_endpoint_batches':endpoints.tolist(),
               'symmetric_normalized_means':means.tolist(),'symmetric_mc_standard_errors':errors.tolist(),
               'symmetric_variance_reduction':((raw_errors/errors)**2).tolist(),
               'symmetric_quadrupole_family_multiplier':coef,'symmetric_quadrupole_joint_95_intervals':conf.tolist(),
               'primary_family_multiplier':coef_primary,'primary_joint_95_intervals':conf_primary.tolist(),
               'symmetric_mean_covariance':(np.cov(symmetric.reshape(GROUPS,-1),rowvar=False,ddof=1)/GROUPS).tolist()}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue',type=Path)
    p.add_argument('angular',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    evaluate(a.catalogue,a.angular,a.directory,a.output)
