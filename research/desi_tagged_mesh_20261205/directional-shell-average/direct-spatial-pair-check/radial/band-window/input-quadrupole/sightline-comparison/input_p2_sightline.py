"""Test input LOS conventions without changing the fixed output estimator."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

from band_mesh import bind_anchor
from band_profile import BATCH_SIZE, PILOT_SIZE, fit, lookup_values
from direct_pairs import CHANNELS, GROUPS, MESH, FourierStencil, PairLookup
from input_p2_control import legendre, unit
from input_p2_profile import BAND_EDGES, INPUT_BAND_IDS, phases, radial_j2, reference_data, verify_integrals
from radial_baseline import setup

SEED = 20261205682
CONVENTIONS = ['symmetric endpoints','midpoint','angular bisector']
DIFFERENCES = ['midpoint minus symmetric endpoints','angular bisector minus symmetric endpoints',
               'midpoint minus angular bisector']
PRIOR_HASH = '12b0b348f8b928a525a004379c6406b691037014f4ba4cbd096abecad89f3bc7'
EXTRA_HASHES = ('a28916569f1acde7bb4749a0946d9356fefb1406ae99b0f7aef76ac126b10111',
                'f59d44a65dde7100137b5b31149951124c6806905faab99175a1278d413b1347')


def geometry(a,b,u,v):
    separation = a-b
    distance = np.linalg.norm(separation,axis=1)
    vector = np.divide(separation,distance[:,None],out=np.zeros_like(separation),where=distance[:,None]>0)
    midpoint = unit(a+b)
    bisector = unit(u+v)
    opening_cosine = np.einsum('ij,ij->i',u,v)
    values = np.column_stack([legendre(np.einsum('ij,ij->i',vector,sight))
                              for sight in (u,v,midpoint,bisector)])
    return distance,values, float(np.min(opening_cosine))


def exact_row(a,b,u,v,endpoint):
    distance,l2,cosine = geometry(a,b,u,v)
    symmetric = endpoint.reshape(len(a),2,2).mean(axis=2)
    alternate = -radial_j2(distance)[:,:,None]*l2[:,None,2:]
    change = alternate-symmetric[:,:,None]
    return np.concatenate((symmetric[:,:,None],change),axis=2).reshape(len(a),6),cosine


def verify_geometry():
    a = np.array([[100.,0.,0.],[300.,0.,0.],[320.,80.,-60.],[180.,240.,0.]])
    b = np.array([[0.,100.,0.],[210.,0.,0.],[320.,80.,-60.],[-144.,192.,180.]])
    u,v = unit(a),unit(b)
    distance,values,_ = geometry(a,b,u,v)
    backward = geometry(b,a,v,u)[1]
    np.testing.assert_allclose(values,backward[:,[1,0,2,3]],atol=1e-14)
    rotation = np.array([[0,-1,0],[1,0,0],[0,0,1]])
    moved = geometry(a@rotation,b@rotation,u@rotation,v@rotation)[1]
    np.testing.assert_allclose(values,moved,atol=1e-14)
    np.testing.assert_allclose(values[0,2],values[0,3],atol=1e-14)
    np.testing.assert_allclose(values[1],np.ones(4),atol=1e-14)
    assert distance[2]==0
    endpoint, _ = phases(a,b,u,v)
    constructed, _ = exact_row(a,b,u,v,endpoint)
    assert np.all(constructed[2]==0)
    return verify_integrals()


def draw(seed, positions, probability, lines,size):
    rng = np.random.default_rng(seed)
    ids = [rng.choice(len(p),size=size,p=w) for p,w in zip(positions,probability,strict=True)]
    a,b = [q[i] for q,i in zip(positions,ids,strict=True)]
    u,v = [q[i] for q,i in zip(lines,ids,strict=True)]
    exact,control = phases(a,b,u,v)
    targets,cosine = exact_row(a,b,u,v,exact)
    return a,b,targets,control,cosine


def summarize(samples):
    means = samples.mean(axis=0)
    standard_errors = samples.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    avg,err = means[:,:,1:,:],standard_errors[:,:,1:,:]
    multiplier = float(t.isf(.05/(2*avg.size),GROUPS-1))
    bounds = np.stack((avg-multiplier*err,avg+multiplier*err),axis=-1)
    return {'all_channel_means':means.tolist(),'all_channel_standard_errors':standard_errors.tolist(),
            'quadrupole_family_multiplier':multiplier,'joint_quadrupole_intervals':bounds.tolist()}


def evaluate(catalogue, angular,directory,output):
    checks = verify_geometry()
    old = bind_anchor(directory/'band-profile.json')
    prior = (directory/'input-p2-profile.json').read_bytes()
    assert sha256(prior).hexdigest() == PRIOR_HASH
    anchor,native,positions,weights,peaks = setup(catalogue,angular)
    reference,hashes = reference_data(directory,anchor,peaks)
    assert tuple(hashes[-2:]) == EXTRA_HASHES
    norm = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    probability = [w/w.sum() for w in weights]
    los = [unit(x) for x in positions]
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot = draw(seeds[0],positions,probability,los,PILOT_SIZE)
    draws = [draw(seed,positions,probability,los,BATCH_SIZE) for seed in seeds[1:]]
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids,old['output_k'],rtol=1e-12)
    samples,coefficients = [],[]
    for i in range(len(stencil.counts)):
        lookup = PairLookup(i,stencil)
        left,right,target,control,_ = pilot
        beta = fit(lookup_values(lookup,left,right),target,control)
        coefficients.append(beta)
        batch = []
        for left,right,target,control,_ in draws:
            pair = lookup_values(lookup,left,right)
            estimate = (target.T@pair)/len(pair)*norm
            centered = (control.T@pair)/len(pair)*norm-reference[:,:,i]
            batch.append(estimate-np.einsum('bcj,jc->bc',beta,centered))
        samples.append(batch)
        print(f'Finished three sight-line conventions for output bin {i+1}/9',flush=True)
    components = np.moveaxis(np.array(samples),0,-1).reshape(GROUPS,2,3,3,9)
    baseline,am,bm = [components[:,:,i] for i in range(3)]
    absolute = np.stack((baseline,baseline+am,baseline+bm),axis=2)
    paired = np.stack((am,bm,am-bm),axis=2)
    payload = {'scope':'input sight-line diagnostic on one development mask',
               'mesh':MESH,'conventions':CONVENTIONS,'paired_differences':DIFFERENCES,
               'channels':CHANNELS,'input_bands':BAND_EDGES.tolist(),'input_band_ids':INPUT_BAND_IDS,
               'output_k':old['output_k'],'primary_output_index':old['primary']['bin_index'],
               'seed':SEED,'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,
               'batch_count':GROUPS,'minimum_validation_opening_cosine':min(row[-1] for row in draws),
               'control_hashes':hashes,'kernel_checks':checks,
               'prior_input_p2_sha256':PRIOR_HASH,
               'prior_monopole_sha256':sha256((directory/'band-profile.json').read_bytes()).hexdigest(),
               'frozen_control_coefficients_by_bin':np.array(coefficients).tolist(),
               'shared_component_batches':components.tolist(),
               'component_axis_order':['input band','baseline and paired changes','channel','output bin'],
               'absolute':summarize(absolute),'paired':summarize(paired),
               'absolute_mean_covariance':(np.cov(absolute.reshape(GROUPS,-1),rowvar=False,ddof=1)/GROUPS).tolist()}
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
