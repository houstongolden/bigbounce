"""Measure separately normalized tracer mean subtraction on a fixed DESI mask."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.fft import fft2

from fog_bridge import ELLS, kernels
from kaiser_monopole import MonopoleLookup
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, MAX_R, PILOT_SIZE,
    SEED, TEMPLATE_HASH, eval_legendre, phases, reduce, reference_data, setup, unit,
)
from observable_geometry import BOX, EDGES, MESH, OFFSETS, SparseModePower, modes, tsc

SELECTION = [0,3,4]
SHAPE = (len(SELECTION),2,2)
GEOMETRY_SHA = "bf72c40637e29657e97e752d13da8b3ac3a57dab7bc80f56ed8774f8ed8f3e98"
DAMPING_SHA = "31ff0d5339d8127be4f57dfe85d4e278c9e4c59d6676092eb811644b160796f0"


def pinned(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==expected,path
    return json.loads(raw)


def catalogue_mean(positions, weights, waves, box, mesh, center):
    """Collapse one longitudinal Fourier mode at a time, then apply a transverse FFT."""
    position = (positions-center)/(box/mesh)
    factor = 2*np.pi/mesh
    total = np.zeros(len(waves), dtype=complex)
    groups = [(z,np.flatnonzero(waves[:,2]==z)) for z in np.unique(waves[:,2])]
    for phase in (0.,-.5):
        pix = np.floor(position-phase+.5).astype(np.int32)
        local = tsc(position[:,:,None]-pix[:,:,None]-phase-OFFSETS)
        x,y = ((pix[:,dim,None]+OFFSETS)%mesh for dim in (0,1))
        addresses = [(x[:,i]*mesh+y[:,j], weights*local[:,0,i]*local[:,1,j])
                     for i in range(3) for j in range(3)]
        for z, idx in groups:
            az = (local[:,2]@np.exp(-1j*OFFSETS*z*factor))*np.exp(-1j*(pix[:,2]+phase)*z*factor)
            real, imag = np.zeros(mesh**2),np.zeros(mesh**2)
            for address, amplitude in addresses:
                real += np.bincount(address, weights=amplitude*az.real, minlength=mesh**2)
                imag += np.bincount(address, weights=amplitude*az.imag, minlength=mesh**2)
            field = fft2((real+1j*imag).reshape(mesh,mesh),workers=1)
            ix,iy = (waves[idx,:2]%mesh).T
            transverse_phase = np.exp(-1j*phase*factor*(waves[idx,0]+waves[idx,1]))
            total[idx] += field[ix,iy]*transverse_phase/2
    return total/weights.sum()


def cross_terms(operator, a, b, means):
    rows = []
    ml,mr = means
    for left,right in zip(np.array_split(a,max(1,int(np.ceil(len(a)/224)))),
                          np.array_split(b,max(1,int(np.ceil(len(b)/224)))),strict=True):
        lf,rf = operator.fields(left),operator.fields(right)
        original = lf*rf.conj()
        # Expand the two-tracer projection to estimate the correction directly.
        difference = -(lf*mr.conj()+ml*rf.conj())+ml*mr.conj()
        rows.append(np.stack([original.real@operator.weight,difference.real@operator.weight],axis=1))
    return np.concatenate(rows)


def manufactured():
    rng = np.random.default_rng(773)
    n,mesh,box = 17,40,400.
    center = np.array([13.5,-25.,51.])
    xyz = [center+rng.uniform(-150,150,size=(n,3)) for _ in range(2)]
    weights = [rng.uniform(.4,1.6,size=n) for _ in range(2)]
    # Include both signs in the longitudinal FFT as well as DC.
    waves = np.array([[2,-1,4],[-1,-5,-3],[0,6,0],[1,-2,3],[0,0,0]])
    op = SparseModePower(box,mesh,waves,center,multiplicity=np.ones(len(waves)))
    means = [catalogue_mean(p,w,waves,box,mesh,center) for p,w in zip(xyz,weights,strict=True)]
    oracle = [(w@op.fields(p))/w.sum() for p,w in zip(xyz,weights,strict=True)]
    ferr = max(float(np.max(abs(a-b))) for a,b in zip(means,oracle,strict=True))
    assert ferr < 5e-14 and max(abs(x[-1]-1) for x in means)<1e-14
    coef = [rng.normal(size=n)*w for w in weights]
    explicit = [d@op.fields(p)-d.sum()*(w@op.fields(p))/w.sum()
                for p,w,d in zip(xyz,weights,coef,strict=True)]
    predicted = cross_terms(op,np.repeat(xyz[0],n,axis=0),np.tile(xyz[1],(n,1)),means)
    exact = (explicit[0]*explicit[1].conj()).real@op.weight
    error = float(abs((np.outer(*coef).ravel() @ predicted.sum(axis=1))-exact))
    assert error < 5e-13
    uniform = cross_terms(op,np.repeat(xyz[0],n,axis=0),np.tile(xyz[1],(n,1)),means).sum(axis=1)
    constant = float(abs(np.outer(*weights).ravel()@uniform)/(weights[0].sum()*weights[1].sum()))
    assert constant < 5e-14
    return {"catalogue_mean_vs_direct":ferr,"exact_projected_field_cross_power":error,
            "projected_uniform_cross_response":constant}


def main(catalogue, angular, base, fog, output):
    geometry = pinned(base/"observable-geometry.json",GEOMETRY_SHA)
    old = pinned(fog/"velocity-damping.json",DAMPING_SHA)
    model = pinned(base/"kaiser-template.json",TEMPLATE_HASH)
    pk = base/"kaiser-class/run_00_pk.dat"
    assert sha256(pk.read_bytes()).hexdigest()==model["class_pk_sha256"]
    checks = manufactured()
    print(f"Catalogue-mean and field-level projection controls passed: {checks}",flush=True)
    anchor,native,x,w,peaks = setup(catalogue,angular)
    ref,hashes = reference_data(base,anchor,peaks)
    assert tuple(hashes[-2:])==EXTRA_HASHES and list(hashes)==old["control_hashes"]
    print(f"Development random counts {[len(p) for p in x]}.",flush=True)
    probabilities = [v/v.sum() for v in w]
    directions = [unit(p) for p in x]
    scale = w[0].sum()*w[1].sum()/native["normalization"]/peaks[1]
    support_bound = np.maximum(x[0].max(0)-x[1].min(0),x[1].max(0)-x[0].min(0))
    limit = float(np.ceil(np.linalg.norm(support_bound)))
    assert limit <= MAX_R
    radial,kernel_checks = kernels(model,np.loadtxt(pk),limit)
    checks["kernel_checks"] = kernel_checks

    def sample(seed,size):
        rng = np.random.default_rng(seed)
        ia,ib = [rng.choice(len(p),size=size,p=v) for p,v in zip(x,probabilities,strict=True)]
        a,b = x[0][ia],x[1][ib]
        _,control = phases(a,b,directions[0][ia],directions[1][ib])
        distance = np.linalg.norm(a-b,axis=1)
        separation = np.divide(a-b,distance[:,None],out=np.zeros_like(a),where=distance[:,None]>0)
        cosine = np.einsum("ij,ij->i",separation,unit(a+b))
        basis = np.column_stack([(-1)**int(ell//2)*eval_legendre(ell,cosine) for ell in ELLS])
        low = radial[0](distance)[:,SELECTION,:]*basis[:,None,:]
        full = low + radial[1](distance)[:,SELECTION,:]*basis[:,None,:]
        components = np.stack((low,full),axis=2)
        target = np.stack((components[...,1:].sum(axis=-1),components.sum(axis=-1)),axis=-1)
        return a,b,control,target

    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot = sample(seeds[0],PILOT_SIZE)
    groups = [sample(s,BATCH_SIZE) for s in seeds[1:]]
    center = np.asarray(geometry["new_geometry"]["center"])
    expected = np.take(np.asarray(old["paired_batches"])[:,:,:,0,:],SELECTION,axis=1)
    checks["replay_max_abs"] = []
    prior_grid = FourierStencil(96)
    out = []
    for column,(bin_id,edges) in enumerate(zip(BINS_USED,EDGES,strict=True)):
        waves = modes(BOX,edges)
        op = SparseModePower(BOX,MESH,waves,center)
        means = [catalogue_mean(p,v,waves,BOX,MESH,center) for p,v in zip(x,w,strict=True)]
        old_q = MonopoleLookup(bin_id,prior_grid,96)
        a,b,ctl,target = pilot
        design = ctl*old_q.many(a,b)[:,None]
        q = cross_terms(op,a,b,means)
        response = (target[...,None]*q[:,None,None,None,:]).reshape(len(a),-1)
        beta,_,rank,_ = np.linalg.lstsq(design-design.mean(0),response-response.mean(0),rcond=1e-9)
        assert rank==ctl.shape[1]
        batches = []
        for a,b,ctl,target in groups:
            q = cross_terms(op,a,b,means)
            nuisance = ctl.T@old_q.many(a,b)/len(a)*scale-ref[:,0,bin_id]
            result = np.einsum("nscg,nq->scgq",target,q)/len(a)*scale-(nuisance@beta).reshape(*SHAPE,2)
            batches.append(result)
        batch = np.asarray(batches)
        error = float(np.max(abs(batch[:,:,:,0,0]-expected[...,column])))
        assert error < 1e-8,error
        checks["replay_max_abs"].append(error)
        print(f"Completed shell {edges} with all weighted randoms in each mean; replay error {error:.2e}.", flush=True)
        out.append(batch)
    batches = np.stack(out,axis=-1)
    centered = batches.sum(axis=-2)
    correction = batches[:,:,:,:,1]
    damping = centered[:,1:]-centered[:,:1]
    joint = reduce(np.concatenate([z.reshape(GROUPS,-1) for z in (centered,correction,damping)],axis=1))
    record = {
        "damping_source_sha256":DAMPING_SHA,"geometry_source_sha256":GEOMETRY_SHA,
        "random_counts":[len(p) for p in x],"input_k_max":[.020,.080],
        "output_k":geometry["new_output_k"],"sigmas_QSO_LRG_Mpc_per_h":[old["sigmas_QSO_LRG_Mpc_per_h"][i] for i in SELECTION],
        "joint_reduction_order":["centered","centered minus original","centered damping change"],
        "batch_axes":["batch","dispersion","input cutoff","anisotropy or total","original or centered-minus-original","shell"],
        "checks":checks,"pilot_pairs":PILOT_SIZE,"validation_pairs":GROUPS*BATCH_SIZE,
        "paired_batches":batches.tolist(),"simultaneous":joint,
    }
    with output.open("x") as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write("\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
