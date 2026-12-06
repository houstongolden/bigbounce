"""Apply a fixed cross-Kaiser spectrum to the released DESI development mask."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.integrate import lebedev_rule
from scipy.interpolate import CubicSpline
from scipy.special import eval_legendre,roots_legendre,spherical_jn
from scipy.stats import t

from band_profile import BANDS,BATCH_SIZE,PILOT_SIZE
from direct_pairs import GROUPS,MESH,FourierStencil
from input_p2_control import unit
from input_p2_profile import phases,reference_data
from input_p2_sightline import EXTRA_HASHES
from output_p2_sightline import OUTPUT_IDS as BINS_USED,OutputLookup,lookup_many,preflight
from radial_baseline import setup

TEMPLATE_HASH='910963a466d775a7abfe10288a3f0e89b85386f08f93a40aea47fe607b4b6ad9'
SEED=20261205684
MODEL_BANDS=BANDS[:11]
ELLS=(0,2,4)
SIGNS=(1,-1,1)
COARSE_BANDS=slice(0,9)
REGISTERED_BANDS=[9,10]
MAX_R=16000.
OUTPUTS=['assignment-cell endpoint average','physical midpoint']


def weights(model,order):
    spectrum=np.asarray(model['matter_pk_subset'])
    interp=CubicSpline(np.log(spectrum[:,0]),np.log(spectrum[:,1]),extrapolate=False)
    x,g=roots_legendre(order)
    nodes,measure=[],[]
    for lo,hi in MODEL_BANDS:
        k=(hi+lo)/2+(hi-lo)*x/2
        weight=g*(hi-lo)/2*k*k*np.exp(interp(np.log(k)))
        assert np.all(np.isfinite(weight)) and np.all(weight>0)
        nodes.append(k)
        measure.append(weight)
    return np.array(nodes),np.array(measure)


def radial(distance,nodes,measure):
    curves=[]
    for k,weight in zip(nodes,measure,strict=True):
        phase=np.outer(distance,k)
        w=weight/weight.sum()
        curves.append(np.column_stack([spherical_jn(ell,phase)@w for ell in ELLS]))
    return np.stack(curves,axis=1)


def kernels(model):
    nodes,measure=weights(model,64)
    radii=np.arange(0.,MAX_R+.25,.25)
    table=radial(radii,nodes,measure)
    spline=CubicSpline(radii,table,axis=0,extrapolate=False)
    validation=np.r_[0.,1e-9,.002,np.linspace(.7,MAX_R-.3,383)]
    d_nodes,d_measure=weights(model,96)
    direct=radial(validation,d_nodes,d_measure)
    interpolation_error=float(np.max(abs(spline(validation)-direct)))
    mass_error=float(np.max(abs(d_measure.sum(axis=1)/measure.sum(axis=1)-1)))
    assert interpolation_error<2e-10 and mass_error<1e-7
    np.testing.assert_allclose(spline(0.)[:,0],np.ones(len(MODEL_BANDS)),rtol=0,atol=1e-14)
    np.testing.assert_array_equal(spline(0.)[:,1:],np.zeros((len(MODEL_BANDS),2)))
    angles,angular_weights=lebedev_rule(131)
    axis=unit(np.array([[1.,0.,0.],[1.,2.,3.],[-2.,.4,1.]]))
    mu=angles.T@axis.T
    max_angular=0.
    for kr in (0.,.01,2.,15.,30.,60.):
        cos=np.cos(kr*mu).T*(angular_weights/(4*np.pi))
        for ell,sgn in zip(ELLS,SIGNS,strict=True):
            expected=sgn*spherical_jn(ell,kr)*eval_legendre(ell,axis@axis.T)
            max_angular=max(max_angular,float(np.max(abs(cos@eval_legendre(ell,mu)-expected))))
    assert max_angular<2e-12
    return spline,measure.sum(axis=1),{'max_radial_error_against_independent_nodes':interpolation_error,
                                       'max_mass_relative_check':mass_error,'max_angular_error':max_angular}


def draw(seed,positions,probability,lines,spline,n):
    rng=np.random.default_rng(seed)
    ids=[rng.choice(len(p),size=n,p=w) for p,w in zip(positions,probability,strict=True)]
    a,b=[p[i] for p,i in zip(positions,ids,strict=True)]
    u,v=[n[i] for n,i in zip(lines,ids,strict=True)]
    _,control=phases(a,b,u,v)
    separation=a-b
    distance=np.linalg.norm(separation,axis=1)
    assert distance.max()<=MAX_R
    direction=np.divide(separation,distance[:,None],out=np.zeros_like(separation),where=distance[:,None]>0)
    midpoint=unit(a+b)
    cosine=np.einsum('ij,ij->i',direction,midpoint)
    angular=np.column_stack([s*eval_legendre(l,cosine) for l,s in zip(ELLS,SIGNS,strict=True)])
    return a,b,spline(distance)*angular[:,None,:],control


def reduce(batch):
    avg=batch.mean(axis=0)
    se=batch.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    critical=float(t.isf(.05/(2*avg.size),GROUPS-1))
    limits=np.stack((avg-critical*se,avg+critical*se),axis=-1)
    return {'means':avg.tolist(),'standard_errors':se.tolist(),
            'joint_interval_multiplier':critical,'joint_95_intervals':limits.tolist()}


def evaluate(catalogue,angular,directory,output):
    template_raw=(directory/'kaiser-template.json').read_bytes()
    assert sha256(template_raw).hexdigest()==TEMPLATE_HASH
    model=json.loads(template_raw)
    spline,masses,kernel_checks=kernels(model)
    print('Validated CLASS-weighted band integrals and angular kernels through ell=4',flush=True)
    anchor,native,positions,weights,peaks=setup(catalogue,angular)
    references,hashes=reference_data(directory,anchor,peaks)
    assert tuple(hashes[-2:])==EXTRA_HASHES
    scale=weights[0].sum()*weights[1].sum()/native['normalization']/peaks[1]
    source_control=(references[:,1]+references[:,2]*(peaks[2]/peaks[1]))/2
    probability=[w/w.sum() for w in weights]
    lines=[unit(p) for p in positions]
    seeds=np.random.SeedSequence(SEED).spawn(GROUPS+1)
    p=draw(seeds[0],positions,probability,lines,spline,PILOT_SIZE)
    samples=[draw(s,positions,probability,lines,spline,BATCH_SIZE) for s in seeds[1:]]
    stencil=FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids,anchor['output_k'],rtol=1e-12)
    checks,bins,coefficients=[],[],[]
    for index in BINS_USED:
        lookup=OutputLookup(index,stencil)
        checks.append(preflight(lookup,stencil,index))
        a,b,target,ctl=p
        q=lookup_many(lookup,a,b)[:,[0,2]]
        x=ctl*q[:,0,None]
        y=(target[:,:,:,None]*q[:,None,None,:]).reshape(len(a),-1)
        beta,_,rank,_=np.linalg.lstsq(x-x.mean(axis=0),y-y.mean(axis=0),rcond=1e-9)
        assert rank==ctl.shape[1] and np.all(np.isfinite(beta))
        coefficients.append(beta.tolist())
        rows=[]
        for a,b,target,ctl in samples:
            q=lookup_many(lookup,a,b)[:,[0,2]]
            predicted=np.einsum('nbl,ng->blg',target,q)/len(a)*scale
            centered=ctl.T@q[:,0]/len(a)*scale-source_control[:,index]
            rows.append(predicted-(centered@beta).reshape(len(MODEL_BANDS),len(ELLS),len(OUTPUTS)))
        bins.append(rows)
        print(f'Completed CLASS-weighted multipoles for output bin {index+1}/9',flush=True)
    component=np.moveaxis(np.array(bins),0,-1)
    relative=model['relative_coefficients']
    contributions=component*np.array(relative)[None,None,:,None,None]
    by_band=contributions.sum(axis=2)
    fractions=masses[COARSE_BANDS]/masses[COARSE_BANDS].sum()
    broad_components=np.einsum('b,nbmgo->nmgo',fractions,contributions[:,COARSE_BANDS])
    broad=broad_components.sum(axis=1)
    primary=np.take(by_band,REGISTERED_BANDS,axis=1)[...,1]
    assert primary.shape==(GROUPS,len(REGISTERED_BANDS),len(OUTPUTS))
    record={'scope':'fixed-redshift cross-Kaiser response on one development mask within input k <=0.020',
            'template_sha256':TEMPLATE_HASH,'input_bands':MODEL_BANDS.tolist(),'multipoles':ELLS,
            'output_geometry':OUTPUTS,'out_indices':BINS_USED,
            'output_k':[anchor['output_k'][i] for i in BINS_USED],'mesh':MESH,'seed':SEED,
            'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,'batch_count':GROUPS,
            'relative_kaiser_coefficients':relative,'input_mass_k2_pm':masses.tolist(),'broad_mass_fractions':fractions.tolist(),
            'control_hashes':hashes,'kernel_checks':kernel_checks,'lookup_checks':checks,
            'frozen_beta_by_output_bin':coefficients,
            'component_order':['input band','input multipole','output geometry','output bin'],
            'shared_response_batches':component.tolist(),
            'kaiser_band_responses':reduce(by_band),'kaiser_broadband':reduce(broad),
            'registered_narrow_band':reduce(primary),
            'kaiser_band_component_means':contributions.mean(axis=0).tolist(),
            'kaiser_broad_component_means':broad_components.mean(axis=0).tolist()}
    with output.open('x') as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue',type=Path)
    p.add_argument('angular',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    evaluate(a.catalogue,a.angular,a.directory,a.output)
