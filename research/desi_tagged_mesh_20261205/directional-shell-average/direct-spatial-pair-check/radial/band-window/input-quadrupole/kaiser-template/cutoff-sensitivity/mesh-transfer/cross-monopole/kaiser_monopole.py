"""Measure how physical input anisotropy couples into the output monopole."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.fft import irfftn

from kaiser_cutoff import tail_kernels
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, PILOT_SIZE,
    SEED, TEMPLATE_HASH, draw, kernels, reduce, reference_data, setup, unit,
)
from direct_pairs import PairLookup, TILE
from dense_wave import BOX
from test_weighted_interlace import BINS

MESHES = (96, 256)
INPUTS = ('through 0.020','through 0.080','lower registered band','upper registered band')


class MonopoleLookup(PairLookup):
    """Return the normalized Fourier sum for both interlaced fields."""

    def __init__(self, bin_index, stencil, mesh):
        self.extent = 2 * mesh
        self.step = BOX / self.extent
        chosen = BINS == bin_index
        wave = np.rint(stencil.k[chosen]*BOX/(2*np.pi)).astype(int)
        np.testing.assert_allclose(stencil.k[chosen],wave*2*np.pi/BOX,atol=1e-15,rtol=1e-14)
        full = np.concatenate((wave,-wave))
        keep = full[:,2]>=0
        weights = 1/(2*len(wave)*stencil.compensation[chosen])
        frequency = np.zeros((self.extent,self.extent,self.extent//2+1))
        frequency[tuple((full[keep]%self.extent).T)] = np.tile(weights,2)[keep]
        grid = irfftn(frequency,s=(self.extent,)*3,axes=(0,1,2))
        grid *= self.extent**3
        self.kernel = grid.ravel()

    def evaluate(self, first, second):
        a,w,_ = self.stencil(first)
        b,v,_ = self.stencil(second)
        dx,dy,dz = [(a[:,:,None,i]-b[:,None,:,i])%self.extent for i in range(3)]
        address = (dx*self.extent+dy)*self.extent+dz
        return np.einsum('nab,na,nb->n',self.kernel[address],w,v)

    def many(self, a, b):
        return np.concatenate([self.evaluate(a[i:i+TILE],b[i:i+TILE])
                               for i in range(0,len(a),TILE)])


def sparse_check(lookup, stencil, event):
    a = np.array([[150.,220.,280.],[-2400.,1700.,1150.],[480.2,-236.6,1390.6]])
    b = np.array([[220.,320.,440.],[2150.,-2100.,860.],[-350.1,600.2,1400.3]])
    exact = np.array([stencil.powers(x,y)[0,event] for x,y in zip(a,b,strict=True)])
    forward = lookup.evaluate(a,b)
    reverse = lookup.evaluate(b,a)
    diffs = [float(np.max(abs(x-exact))) for x in (forward,reverse)]
    assert max(diffs)<1e-12
    return diffs


def main(catalogue, angular, directory, output):
    model_raw = (directory/'kaiser-template.json').read_bytes()
    assert sha256(model_raw).hexdigest()==TEMPLATE_HASH
    model=json.loads(model_raw)
    spectrum=directory/'kaiser-class/run_00_pk.dat'
    assert sha256(spectrum.read_bytes()).hexdigest()==model['class_pk_sha256']
    base_spline, mass, base_checks = kernels(model)
    tail_spline, tail_mass, tail_checks = tail_kernels(np.loadtxt(spectrum))
    norm = mass[:9].sum()
    relative = np.asarray(model['relative_coefficients'])
    anchor,native,positions,weights,peaks=setup(catalogue,angular)
    reference,hashes=reference_data(directory,anchor,peaks)
    assert tuple(hashes[-2:])==EXTRA_HASHES
    scale=weights[0].sum()*weights[1].sum()/native['normalization']/peaks[1]
    probability=[w/w.sum() for w in weights]
    lines=[unit(p) for p in positions]
    seeds=np.random.SeedSequence(SEED).spawn(GROUPS+1)

    def sample(seed, n):
        a,b,base,ctl=draw(seed,positions,probability,lines,base_spline,n)
        a2,b2,tail,ctl2=draw(seed,positions,probability,lines,tail_spline,n)
        for x,y in ((a,a2),(b,b2),(ctl,ctl2)):
            np.testing.assert_array_equal(x,y)
        low=np.einsum('nbl,b->nl',base[:,:9],mass[:9])/norm
        high=low+np.einsum('nbl,b->nl',tail,tail_mass)/norm
        prediction=np.concatenate((np.stack((low,high),axis=1),base[:,9:]),axis=1)*relative
        return a,b,prediction,ctl

    pilot=sample(seeds[0],PILOT_SIZE)
    samples=[sample(seed,BATCH_SIZE) for seed in seeds[1:]]
    stencils={m:FourierStencil(m) for m in MESHES}
    checks,bins=[],[]
    for mesh,stencil in stencils.items():
        np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
        np.testing.assert_allclose(stencil.centroids,anchor['output_k'],rtol=1e-12)
    for index in BINS_USED:
        coarse=MonopoleLookup(index,stencils[96],96)
        checks.append([96,index,sparse_check(coarse,stencils[96],index)])
        fine=MonopoleLookup(index,stencils[256],256)
        checks.append([256,index,sparse_check(fine,stencils[256],index)])
        a,b,pred,ctl=pilot
        q=coarse.many(a,b)
        dq=fine.many(a,b)-q
        x=ctl*q[:,None]
        y=(pred[...,None]*np.column_stack((q,dq))[:,None,None,:]).reshape(len(a),-1)
        beta,_,rank,_=np.linalg.lstsq(x-x.mean(axis=0),y-y.mean(axis=0),rcond=1e-9)
        assert rank==ctl.shape[1] and np.all(np.isfinite(beta))
        observed=[]
        for a,b,pred,ctl in samples:
            q=coarse.many(a,b)
            dq=fine.many(a,b)-q
            centered=ctl.T@q/len(a)*scale-reference[:,0,index]
            values=(np.einsum('nbl,nc->blc',pred,np.column_stack((q,dq)))/len(a)*scale
                    -(centered@beta).reshape(len(INPUTS),3,2))
            observed.append(values)
        bins.append(observed)
        del coarse,fine
        print(f'Completed cross-monopole output bin {index+1}/9 on both meshes.',flush=True)
    raw=np.asarray(bins).transpose(1,4,2,3,0)
    absolute=np.cumsum(raw,axis=1)
    leak=absolute[:,:,:,1:,:].sum(axis=3)
    record={
        'template_sha256':TEMPLATE_HASH,'input_constructions':INPUTS,
        'mesh_sizes':MESHES,'output_k':[anchor['output_k'][k] for k in BINS_USED],
        'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,'batch_count':GROUPS,
        'seed':SEED,'radial_checks':[base_checks,tail_checks],'lookup_checks':checks,
        'control_hashes':hashes,'absolute_batches':absolute.tolist(),
        'coarse_and_mesh_delta_batches':raw.tolist(),
        'leakage':reduce(leak),'full':reduce(absolute.sum(axis=3)),
        'monopole_input_only':reduce(absolute[:,:,:,0,:]),'paired_leakage_change':reduce(raw[:,1,:,1:,:].sum(axis=2)),
    }
    with output.open('x') as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
