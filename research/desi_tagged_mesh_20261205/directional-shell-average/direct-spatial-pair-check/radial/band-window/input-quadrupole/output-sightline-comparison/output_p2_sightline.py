"""Compare physical output sight lines against the existing gridded estimator."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

from band_mesh import bind_anchor
from band_profile import BATCH_SIZE,PILOT_SIZE,band_kernel
from direct_pairs import COMPONENTS,GROUPS,MESH,TILE,FourierStencil,PairLookup
from input_p2_control import legendre,unit
from input_p2_profile import BAND_EDGES,INPUT_BAND_IDS,phases,radial_j2,reference_data,verify_integrals
from input_p2_sightline import EXTRA_HASHES,verify_geometry
from radial_baseline import setup
from test_weighted_interlace import BINS

SEED = 20261205683
OUTPUT_IDS = [3,4,5]
OUTPUT_GEOMETRY = ['assignment-cell endpoint average','physical endpoint average','midpoint','angular bisector']
CONTRASTS = ['physical minus assignment-cell endpoints','midpoint minus physical endpoints','bisector minus midpoint']
PRIOR = 'cf67d33b814848f73fb530a63e7908b018e734479b3a0091faf6236c8f212c88'


def pair_sightlines(a,b):
    u,v = unit(a),unit(b)
    return u,v,unit(a+b),unit(u+v)


class OutputLookup(PairLookup):
    """Contract a shared interlaced Fourier bin with alternative output LOS vectors."""
    def evaluate(self,first,second):
        a,w,au = self.stencil(first)
        b,v,bu = self.stencil(second)
        dx,dy,dz = [(a[:,:,None,i]-b[:,None,:,i])%self.extent for i in range(3)]
        index = (dx*self.extent+dy)*self.extent+dz
        weight = w[:,:,None]*v[:,None,:]
        monopole = np.sum(self.kernels[0][index]*weight,axis=(1,2))
        cell_sym = np.zeros(len(a))
        directions = np.stack(pair_sightlines(first,second),axis=1)
        tensor_sums = []
        for kernel,(i,j) in zip(self.kernels[1:],COMPONENTS,strict=True):
            sums = kernel[index]*weight
            endpoint1 = np.sum(sums.sum(axis=2)*au[:,:,i]*au[:,:,j],axis=1)
            endpoint2 = np.sum(sums.sum(axis=1)*bu[:,:,i]*bu[:,:,j],axis=1)
            cell_sym += (endpoint1+endpoint2)/2
            tensor_sums.append(sums.sum(axis=(1,2)))
        quadratic = np.stack([directions[:,:,i]*directions[:,:,j] for i,j in COMPONENTS],axis=2)
        exact = np.einsum('nm,nsm->ns',np.stack(tensor_sums,axis=1),quadratic)
        merged = np.column_stack((cell_sym,exact[:,:2].mean(axis=1),exact[:,2:]))
        return 2.5*(3*merged-monopole[:,None])


def lookup_many(lookup,first,second):
    return np.concatenate([lookup.evaluate(first[begin:begin+TILE],second[begin:begin+TILE])
                           for begin in range(0,len(first),TILE)])


def sparse_quadrupoles(stencil,index,a,b):
    a0,a2=stencil.fields(a,(0,0,0))
    b0,b2=stencil.fields(b,(0,0,0))
    selected=BINS==index
    quad=np.real(a2*b0.conj()+b2*a0.conj())/2/stencil.compensation
    old=quad[selected].mean()
    mono=np.real(a0*b0.conj())/stencil.compensation
    direction=np.stack(pair_sightlines(a[None],b[None]))[:,0]
    projected=(5*legendre(stencil.khat[selected]@direction.T)).T@mono[selected]/selected.sum()
    return np.array([old,projected[:2].mean(),projected[2],projected[3]])


def preflight(lookup,stencil,index):
    a=np.array([[150.,220.,280.],[-2400.,1700.,1150.],[300.,400.,500.],[370.,110.,600.]])
    b=np.array([[260.,210.,480.],[2150.,-2100.,860.],[600.,800.,1000.],[370.,110.,600.]])
    sparse=np.stack([sparse_quadrupoles(stencil,index,x,y) for x,y in zip(a,b,strict=True)])
    actual=lookup.evaluate(a,b)
    swap=lookup.evaluate(b,a)
    np.testing.assert_allclose(sparse,actual,atol=1e-12,rtol=1e-10)
    np.testing.assert_allclose(swap,actual,atol=1e-12,rtol=1e-10)
    np.testing.assert_allclose(actual[2:,1:],np.repeat(actual[2:,1:2],3,axis=1),atol=1e-12,rtol=1e-10)
    return {'max_sparse_absolute_error':float(np.max(abs(sparse-actual))),
            'max_pair_swap_absolute_error':float(np.max(abs(swap-actual)))}


def draw(seed,positions,probability,sight,n):
    rng=np.random.default_rng(seed)
    ids=[rng.choice(len(x),size=n,p=w) for x,w in zip(positions,probability,strict=True)]
    a,b=[x[q] for x,q in zip(positions,ids,strict=True)]
    u,v=[x[q] for x,q in zip(sight,ids,strict=True)]
    _,controls=phases(a,b,u,v)
    sep=a-b
    distance=np.linalg.norm(sep,axis=1)
    s=np.divide(sep,distance[:,None],out=np.zeros_like(sep),where=distance[:,None]>0)
    mid=unit(a+b)
    l2=legendre(np.einsum('ij,ij->i',s,mid))
    p0=band_kernel(distance,BAND_EDGES)
    p2=-radial_j2(distance,BAND_EDGES)*l2[:,None]
    return a,b,np.stack((p0,p2),axis=-1),controls


def summarize(batch):
    means=batch.mean(axis=0)
    errors=batch.std(axis=0,ddof=1)/np.sqrt(GROUPS)
    critical=float(t.isf(.05/(2*means.size),GROUPS-1))
    intervals=np.stack((means-critical*errors,means+critical*errors),axis=-1)
    return {'means':means.tolist(),'standard_errors':errors.tolist(),
            'simultaneous_95_intervals':intervals.tolist(),'multiplier':critical}


def evaluate(catalogue,angular,directory,output):
    source=bind_anchor(directory/'band-profile.json')
    old=(directory/'input-p2-sightline.json').read_bytes()
    assert sha256(old).hexdigest()==PRIOR
    geometry=verify_geometry()
    anchor,native,positions,weights,peaks=setup(catalogue,angular)
    ref,hashes=reference_data(directory,anchor,peaks)
    assert tuple(hashes[-2:])==EXTRA_HASHES
    scale=weights[0].sum()*weights[1].sum()/native['normalization']/peaks[1]
    sym_ref=(ref[:,1]+ref[:,2]*(peaks[2]/peaks[1]))/2
    probabilities=[w/w.sum() for w in weights]
    sight=[unit(p) for p in positions]
    seeds=np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot=draw(seeds[0],positions,probabilities,sight,PILOT_SIZE)
    runs=[draw(seed,positions,probabilities,sight,BATCH_SIZE) for seed in seeds[1:]]
    stencil=FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids,source['output_k'],rtol=1e-12)
    samples,controls,coefficients=[],[],[]
    for index in OUTPUT_IDS:
        lookup=OutputLookup(index,stencil)
        controls.append(preflight(lookup,stencil,index))
        a,b,target,ctl=pilot
        weights_pilot=lookup_many(lookup,a,b)
        changes=np.column_stack((weights_pilot[:,0],np.diff(weights_pilot,axis=1)))
        pilot_target=np.einsum('nbi,ng->nbig',target,changes).reshape(len(a),-1)
        pilot_control=ctl*weights_pilot[:,0,None]
        x=pilot_control-pilot_control.mean(axis=0)
        y=pilot_target-pilot_target.mean(axis=0)
        beta,_,rank,_=np.linalg.lstsq(x,y,rcond=1e-9)
        assert rank==ctl.shape[1] and np.all(np.isfinite(beta))
        coefficients.append(beta.tolist())
        batch=[]
        for a,b,target,ctl in runs:
            q=lookup_many(lookup,a,b)
            weights_change=np.column_stack((q[:,0],np.diff(q,axis=1)))
            estimate=np.einsum('nbi,ng->big',target,weights_change)/len(a)*scale
            known=(ctl.T@q[:,0])/len(a)*scale
            adjustment=((known-sym_ref[:,index])@beta).reshape(2,2,4)
            batch.append(estimate-adjustment)
        samples.append(batch)
        print(f'Finished four output sight lines for output bin {index+1}/9',flush=True)
    components=np.moveaxis(np.array(samples),0,-1)
    absolute=np.cumsum(components,axis=3)
    paired=components[:,:,:,1:,:]
    covariance=np.cov(absolute.reshape(GROUPS,-1),rowvar=False,ddof=1)/GROUPS
    record={'scope':'symmetric output estimator LOS geometry on one fixed released mask',
            'input_bands':BAND_EDGES.tolist(),'input_band_ids':INPUT_BAND_IDS,
            'input_columns':['monopole','midpoint quadrupole'],'output_geometry':OUTPUT_GEOMETRY,
            'paired_contrasts':CONTRASTS,'out_indices':OUTPUT_IDS,
            'output_k':[source['output_k'][i] for i in OUTPUT_IDS],
            'mesh':MESH,'seed':SEED,'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,
            'fixed_common_peak':float(peaks[1]),'batch_count':GROUPS,'control_hashes':hashes,
            'prior_input_sightline_sha256':PRIOR,'kernel_checks':geometry,
            'lookup_checks':controls,'control_coefficients':coefficients,
            'axis_order':['input band','input multipole','output geometry','output bin'],
            'absolute':summarize(absolute),'paired':summarize(paired),
            'shared_component_batches':components.tolist(),'absolute_mean_covariance':covariance.tolist()}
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
