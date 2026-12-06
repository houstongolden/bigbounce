"""Evaluate selected Fourier modes at published DESI box and mesh geometry."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np

from direct_pairs import TILE
from kaiser_cutoff import tail_kernels
from kaiser_monopole import MonopoleLookup, sparse_check
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, PILOT_SIZE, SEED,
    TEMPLATE_HASH, draw, kernels, reduce, reference_data, setup, unit,
)
from test_weighted_interlace import BINS, tsc

BOX = 6000.
MESH = 1000
EDGES = ((.009,.010),(.011,.012),(.013,.014))
OFFSETS = np.array([-1,0,1])
BLOCK = 224


def modes(box, edges):
    limit = int(np.ceil(edges[1]*box/(2*np.pi)))
    integer = np.array(list(product(range(-limit,limit+1),range(-limit,limit+1),range(limit+1))))
    k=2*np.pi/box*np.linalg.norm(integer,axis=1)
    active=(k>=edges[0])&(k<edges[1])
    return integer[active]


class SparseModePower:
    def __init__(self, box, mesh, waves, center=None, multiplicity=None):
        self.step = box/mesh
        self.center = np.zeros(3) if center is None else center
        self.waves = waves
        self.mode_factors = 2*np.pi*waves/mesh
        self.sequence = np.arange(waves.min(),waves.max()+1)
        self.address = waves-self.sequence[0]
        self.frequencies = (2*np.pi/mesh)*self.sequence
        self.window = np.prod(np.sinc(waves/mesh),axis=1)**3
        if multiplicity is None:
            assert np.all(waves[:,2]>=0)
            multiplicity = np.where(waves[:,2]==0,1.,2.)
        self.multiplicity = multiplicity
        assert np.max(abs(waves))<mesh/2
        self.weight = self.multiplicity/self.multiplicity.sum()/self.window**2

    def fields(self, positions):
        coordinate = (positions-self.center)/self.step
        result = np.zeros((len(positions),len(self.waves)),dtype=complex)
        for phase in (0.,-.5):
            centers = np.floor(coordinate-phase+.5)+phase
            distance = coordinate-centers
            terms = tsc(distance[:,:,None]-OFFSETS)
            local_phase = np.exp(-1j*OFFSETS[:,None]*self.frequencies)
            local = (terms@local_phase)*np.exp(-1j*centers[:,:,None]*self.frequencies)
            result += (local[:,0,self.address[:,0]]*local[:,1,self.address[:,1]]*
                       local[:,2,self.address[:,2]])/2
        return result

    def evaluate(self, a, b):
        output=[]
        for i in range(0,len(a),BLOCK):
            left=self.fields(a[i:i+BLOCK])
            right=self.fields(b[i:i+BLOCK])
            output.append(np.einsum('nk,k->n',(left*right.conj()).real,self.weight))
        return np.concatenate(output)


def dense_oracle():
    from pypower import CatalogMesh
    count = 40
    box = 400.
    center = np.array([13.5,-25.,51.])
    a = center+np.array([[11.2,-19.3,20.1],[-63.9,.5,2.],[-11.7,67.8,83.]])
    w = np.array([.78,1.3,.53])
    waves = modes(box,(.025,.085))
    sparse = SparseModePower(box,count,waves,center)
    exact = w@sparse.fields(a)
    total = []
    for offset in (0.,-.5):
        grid = CatalogMesh(data_positions=a,data_weights=w,position_type='pos',boxsize=box,
                           boxcenter=center+offset*box/count,nmesh=count,resampler='tsc',
                           interlacing=0).to_mesh().value
        native=np.fft.rfftn(grid,axes=(0,1,2))[tuple((waves%count).T)]
        # The density array begins at -L/2 in each grid-centered coordinate.
        correction=np.exp(-1j*np.sum(waves,axis=1)*(2*np.pi/count)*(offset-count/2))
        total.append(native*correction)
    error=float(np.max(abs(np.mean(total,axis=0)-exact)))
    assert error<5e-13,error
    return error


def main(catalogue, angular, directory, output):
    template_raw=(directory/'kaiser-template.json').read_bytes()
    original_raw=(directory/'kaiser-monopole.json').read_bytes()
    assert sha256(template_raw).hexdigest()==TEMPLATE_HASH
    model,original=map(json.loads,(template_raw,original_raw))
    assert original['template_sha256']==TEMPLATE_HASH and original['mesh_sizes'][0]==96
    spectrum=directory/'kaiser-class/run_00_pk.dat'
    assert sha256(spectrum.read_bytes()).hexdigest()==model['class_pk_sha256']
    base,mass,_=kernels(model)
    tail,tail_mass,_=tail_kernels(np.loadtxt(spectrum))
    denominator=mass[:9].sum()
    relative=np.asarray(model['relative_coefficients'])[1:]
    anchor,native,positions,weights,peaks=setup(catalogue,angular)
    reference,hashes=reference_data(directory,anchor,peaks)
    assert list(hashes)==original['control_hashes'] and tuple(hashes[-2:])==EXTRA_HASHES
    lower=np.min([p.min(0) for p in positions],axis=0)
    upper=np.max([p.max(0) for p in positions],axis=0)
    center=(lower+upper)/2
    minpad=BOX/2-np.max((upper-lower)/2)
    assert minpad>2*BOX/MESH,(lower,upper,minpad)
    scale=weights[0].sum()*weights[1].sum()/native['normalization']/peaks[1]
    probability=[w/w.sum() for w in weights]
    lines=[unit(p) for p in positions]
    seeds=np.random.SeedSequence(SEED).spawn(GROUPS+1)

    def sample(seed,n):
        a,b,early,control=draw(seed,positions,probability,lines,base,n)
        a2,b2,late,c2=draw(seed,positions,probability,lines,tail,n)
        for lhs,rhs in ((a,a2),(b,b2),(control,c2)):
            np.testing.assert_array_equal(lhs,rhs)
        low=np.einsum('nbl,b,l->n',early[:,:9,1:],mass[:9],relative)/denominator
        increment=np.einsum('nbl,b,l->n',late[:,:,1:],tail_mass,relative)/denominator
        return a,b,np.column_stack((low,low+increment)),control

    pilot=sample(seeds[0],PILOT_SIZE)
    groups=[sample(seed,BATCH_SIZE) for seed in seeds[1:]]
    stencil=FourierStencil(96)
    np.testing.assert_array_equal(stencil.counts*2,native['mode_counts'])
    old_batches=np.asarray(original['absolute_batches'])[:,0,:2,1:,:].sum(axis=2)
    dense_error=dense_oracle()
    print('Sparse selected modes reproduced a native TSC FFT on a manufactured catalogue.',flush=True)
    counts,centroids,checks,batches=[],[],[],[]
    for o,(index,edge) in enumerate(zip(BINS_USED,EDGES,strict=True)):
        old=MonopoleLookup(index,stencil,96)
        sparse_check(old,stencil,index)
        waves=modes(BOX,edge)
        new=SparseModePower(BOX,MESH,waves,center)
        old_waves=np.rint(stencil.k[BINS==index]*9000/(2*np.pi)).astype(int)
        old_set = set(map(tuple,old_waves))
        # The original oracle keeps one representative per antipodal pair,
        # including the transverse half of the zero-k_z plane.
        assert len(old_set)==len(old_waves)
        assert all(tuple(-wave) not in old_set for wave in old_waves)
        sparse_old=SparseModePower(9000.,96,old_waves,multiplicity=np.full(len(old_waves),2.))
        a,b,target,ctl=pilot
        sparse_error=float(np.max(abs(sparse_old.evaluate(a[:96],b[:96])-old.evaluate(a[:96],b[:96]))))
        assert sparse_error<5e-13,sparse_error
        counts.append(int(new.multiplicity.sum()))
        centroids.append(float(np.average(np.linalg.norm(waves,axis=1)*2*np.pi/BOX,weights=new.multiplicity)))
        q=old.many(a,b)
        dq=new.evaluate(a,b)-q
        x=ctl*q[:,None]
        y=(target[:,:,None]*np.column_stack((q,dq))[:,None,:]).reshape(len(a),-1)
        beta,_,rank,_=np.linalg.lstsq(x-x.mean(0),y-y.mean(0),rcond=1e-9)
        assert rank==ctl.shape[1] and np.all(np.isfinite(beta))
        current=[]
        for a,b,target,ctl in groups:
            q=old.many(a,b)
            dq=new.evaluate(a,b)-q
            control=ctl.T@q/len(q)*scale-reference[:,0,index]
            values=target.T@np.column_stack((q,dq))/len(q)*scale-(control@beta).reshape(2,2)
            current.append(values)
        values=np.asarray(current)
        bridge=float(np.max(abs(values[:,:,0]-old_batches[...,o])))
        assert bridge<1e-12,bridge
        checks.append({'prior_geometry_max_absolute_error':sparse_error,'paired_bridge_max_absolute_error':bridge})
        batches.append(values)
        print(f'Completed geometry-matched 1e-3 output shell {edge}.',flush=True)
    raw=np.asarray(batches).transpose(1,3,2,0)
    full=raw[:,0]+raw[:,1]
    payload={'scope':'Same development mask, exact published box and cell size, selected published-width output shells.',
             'source_monopole_sha256':sha256(original_raw).hexdigest(),'template_sha256':TEMPLATE_HASH,
             'new_geometry':{'box':BOX,'mesh':MESH,'center':center.tolist(),'min_pad':float(minpad)},
             'original_output_k':original['output_k'],'output_edges':EDGES,'new_output_k':centroids,
             'mode_counts':counts,'pilot_pairs':PILOT_SIZE,'validation_pairs':GROUPS*BATCH_SIZE,
             'seed':SEED,'fft_oracle_max_absolute_error':dense_error,'checks':checks,
             'paired_batches':raw.tolist(),'absolute_leakage':reduce(full),'geometry_change':reduce(raw[:,1])}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
