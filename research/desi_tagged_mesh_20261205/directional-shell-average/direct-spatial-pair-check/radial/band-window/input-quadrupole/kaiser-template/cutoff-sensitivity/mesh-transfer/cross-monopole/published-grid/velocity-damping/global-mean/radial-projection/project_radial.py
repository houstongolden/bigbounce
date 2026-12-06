"""Compare independently projected radial-bin means in the DESI development cross-monopole."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from paired_fits_intake import CHI, GRID

from fog_bridge import ELLS, kernels
from kaiser_monopole import MonopoleLookup
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, MAX_R, PILOT_SIZE,
    SEED, TEMPLATE_HASH, eval_legendre, phases, reduce, reference_data, setup, unit,
)
from observable_geometry import BOX, EDGES, MESH, SparseModePower, modes
from project_mean import GEOMETRY_SHA, SELECTION, catalogue_mean, pinned

MEAN_SHA="292eded12a5776368b78fa24f5aa23c9e2756da1aa70c4df93cfa8f213607a3b"
REDSHIFTS=np.arange(80,111,5)/100
N_ATOMS=len(REDSHIFTS)-1


def radial_bin(positions):
    radius=np.linalg.norm(positions,axis=1)
    edges=np.interp(REDSHIFTS,GRID,CHI)
    ids=np.searchsorted(edges[1:-1],radius,side="right")
    assert radius.min() > edges[0] and radius.max() < edges[-1]
    distance_to_edge=float(np.min(abs(radius[:,None]-edges[None,:])))
    assert distance_to_edge>5e-11,distance_to_edge
    return ids,distance_to_edge


def nested_means(x, w, atom, operator, box, mesh):
    individual=[]
    masses=np.bincount(atom,weights=w,minlength=N_ATOMS)
    assert np.all(masses>0)
    for i in range(N_ATOMS):
        chosen=atom==i
        individual.append(catalogue_mean(x[chosen],w[chosen],operator.waves,box,mesh,operator.center))
    individual=np.array(individual)
    paired_mass=masses.reshape(3,2).sum(axis=1)
    coarse=(individual*masses[:,None]).reshape(3,2,-1).sum(axis=1)/paired_mass[:,None]
    global_mean=(masses@individual)/masses.sum()
    direct_mean=catalogue_mean(x,w,operator.waves,box,mesh,operator.center)
    error=float(np.max(abs(global_mean-direct_mean)))
    assert error<1e-12, error
    return global_mean,coarse,individual,error


def estimators(op, a, b, bin_a, bin_b, means):
    output=[]
    for start in range(0,len(a),224):
        sl=slice(start,start+224)
        left=op.fields(a[sl])-means[0][0]
        right=op.fields(b[sl])-means[1][0]
        value=left*right.conj()
        q=[value.real@op.weight]
        for bin_a_value,bin_b_value,level in ((bin_a[sl]//2,bin_b[sl]//2,1),(bin_a[sl],bin_b[sl],2)):
            da=means[0][level][bin_a_value]-means[0][0]
            db=means[1][level][bin_b_value]-means[1][0]
            difference=-(left*db.conj()+da*right.conj())+da*db.conj()
            q.append(difference.real@op.weight)
        output.append(np.column_stack(q))
    return np.concatenate(output)


def dense_control():
    from pypower import CatalogMesh
    rng=np.random.default_rng(5015)
    box,mesh=400.,40
    center=np.array([17.,34.,88.])
    waves=np.vstack((np.zeros(3,dtype=int),modes(box,(.036,.076))))
    op=SparseModePower(box,mesh,waves,center)
    atom=[np.tile(np.arange(N_ATOMS),2),np.tile(np.arange(N_ATOMS),3)]
    xyz=[center+rng.uniform(-120,110,size=(len(bins),3)) for bins in atom]
    weights=[rng.uniform(.4,1.4,size=len(bins)) for bins in atom]
    strength=[rng.uniform(.4,1.8,size=len(bins)) for bins in atom]
    means=[nested_means(x,w,b,op,box,mesh) for x,w,b in zip(xyz,weights,atom,strict=True)]
    a,b=np.repeat(xyz[0],len(atom[1]),axis=0),np.tile(xyz[1],(len(atom[0]),1))
    ia,ib=np.repeat(atom[0],len(atom[1])),np.tile(atom[1],len(atom[0]))
    raw=estimators(op,a,b,ia,ib,means)
    power=np.column_stack((raw[:,0],raw[:,0]+raw[:,1],raw[:,0]+raw[:,2]))
    expected=[]
    for divisor in (6,2,1):
        fields=[]
        for x,w,ids,s in zip(xyz,weights,atom,strength,strict=True):
            grouped=ids//divisor
            ratio=np.bincount(grouped,weights=s*w)/np.bincount(grouped,weights=w)
            residual=w*(s-ratio[grouped])
            assert np.max(abs(np.bincount(grouped,weights=residual)))<1e-13
            # Direct native assignment and phase correction in both full 3D fixture meshes.
            planes=[]
            for phase in (0.,-.5):
                grid=CatalogMesh(data_positions=x,data_weights=residual,boxsize=box,
                    boxcenter=center+phase*box/mesh,nmesh=mesh,resampler="tsc",interlacing=0,
                    position_type="pos").to_mesh().value
                correction=np.exp(-2j*np.pi*np.sum(waves,axis=1)*(phase-mesh/2)/mesh)
                planes.append(np.fft.fftn(grid)[tuple((waves%mesh).T)]*correction)
            result=np.mean(planes,axis=0)
            assert abs(result[0])<1e-13
            fields.append(result)
        expected.append((fields[0]*fields[1].conj()).real@op.weight)
    measured=np.outer(weights[0]*strength[0],weights[1]*strength[1]).ravel()@power
    error=float(np.max(abs(measured-expected)))
    assert error<1e-12,error
    # A tracer whose fluctuation is constant inside each chosen shell contributes no cross-signal.
    for j,divisor in enumerate((6,2,1)):
        constant=(atom[0]//divisor+1.)*weights[0]
        null=np.outer(constant,weights[1]*strength[1]).ravel()@power[:,j]
        assert abs(null)<1e-11,null
    return error


def main(catalogue, angular, base, fog, global_means, output):
    geometry=pinned(base/"observable-geometry.json",GEOMETRY_SHA)
    global_archive=pinned(global_means/"cross-mean.json",MEAN_SHA)
    model=pinned(base/"kaiser-template.json",TEMPLATE_HASH)
    pk=base/"kaiser-class/run_00_pk.dat"
    assert sha256(pk.read_bytes()).hexdigest()==model["class_pk_sha256"]
    check=dense_control()
    print(f"All three projections agree with native FFT: {check:.3e}. Radial-only field nulls pass.",flush=True)
    anchor,native,x,w,peaks=setup(catalogue,angular)
    ref,hashes=reference_data(base,anchor,peaks)
    assert tuple(hashes[-2:])==EXTRA_HASHES
    a_bins,b_bins=map(radial_bin,x)
    atoms=[a_bins[0],b_bins[0]]
    counts=[np.bincount(a,minlength=N_ATOMS).tolist() for a in atoms]
    print(f"Public development radial-bin counts: {counts}",flush=True)
    probability=[ww/ww.sum() for ww in w]
    lines=[unit(p) for p in x]
    scale=w[0].sum()*w[1].sum()/native["normalization"]/peaks[1]
    bound=np.maximum(x[0].max(0)-x[1].min(0),x[1].max(0)-x[0].min(0))
    radius=float(np.ceil(np.linalg.norm(bound)))
    assert radius<=MAX_R
    spectra,checks=kernels(model,np.loadtxt(pk),radius)

    def sample(seed,size):
        rng=np.random.default_rng(seed)
        ia,ib=[rng.choice(len(p),size=size,p=v) for p,v in zip(x,probability,strict=True)]
        a,b=x[0][ia],x[1][ib]
        _,ctl=phases(a,b,lines[0][ia],lines[1][ib])
        distance=np.linalg.norm(a-b,axis=1)
        direction=np.divide(a-b,distance[:,None],out=np.zeros_like(a),where=distance[:,None]>0)
        cosine=np.einsum("ni,ni->n",direction,unit(a+b))
        angular=np.column_stack([(-1)**int(ell//2)*eval_legendre(ell,cosine) for ell in ELLS])
        lower=spectra[0](distance)[:,SELECTION,:]*angular[:,None,:]
        upper=lower+spectra[1](distance)[:,SELECTION,:]*angular[:,None,:]
        pair=np.stack((lower,upper),axis=2)
        target=np.stack((pair[...,1:].sum(axis=-1),pair.sum(axis=-1)),axis=-1)
        return a,b,atoms[0][ia],atoms[1][ib],ctl,target

    seeds=np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot=sample(seeds[0],PILOT_SIZE)
    groups=[sample(s,BATCH_SIZE) for s in seeds[1:]]
    prior=np.asarray(global_archive["paired_batches"]).sum(axis=4)
    center=np.asarray(geometry["new_geometry"]["center"])
    prior_grid=FourierStencil(96)
    checks.update(native_cross_power_error=check, global_replay_max_abs=[], weighted_mean_check=[])
    output_batches=[]
    for j,(bin_id,edges) in enumerate(zip(BINS_USED,EDGES,strict=True)):
        op=SparseModePower(BOX,MESH,modes(BOX,edges),center)
        means=[nested_means(p,v,g,op,BOX,MESH) for p,v,g in zip(x,w,atoms,strict=True)]
        checks["weighted_mean_check"].append([m[-1] for m in means])
        old_q=MonopoleLookup(bin_id,prior_grid,96)
        a,b,ia,ib,ctl,target=pilot
        design=ctl*old_q.many(a,b)[:,None]
        q=estimators(op,a,b,ia,ib,means)
        shape=(*target.shape[1:],3)
        response=(target[...,None]*q[:,None,None,None,:]).reshape(len(a),-1)
        beta,_,rank,_=np.linalg.lstsq(design-design.mean(0), response-response.mean(0),rcond=1e-9)
        assert rank==ctl.shape[1]
        batches=[]
        for a,b,ia,ib,ctl,target in groups:
            q=estimators(op,a,b,ia,ib,means)
            offset=ctl.T@old_q.many(a,b)/len(a)*scale-ref[:,0,bin_id]
            batches.append(np.einsum("nscg,nq->scgq",target,q)/len(a)*scale-(offset@beta).reshape(shape))
        batch=np.asarray(batches)
        error=float(np.max(abs(batch[...,0]-prior[...,j])))
        assert error<1e-8,error
        checks["global_replay_max_abs"].append(error)
        output_batches.append(batch)
        print(f"Completed {edges}; recovered archived global-baseline batches to {error:.2e}.",flush=True)
    raw=np.stack(output_batches,axis=-1)
    correction=raw[...,1:,:]
    refinement=correction[...,1,:]-correction[...,0,:]
    projected=raw[...,:1,:]+correction
    broad_total=projected[:,:,1,1]
    damping=broad_total[:,1:]-broad_total[:,:1]
    concatenated=np.concatenate([y.reshape(GROUPS,-1) for y in (correction,refinement,damping)],axis=1)
    record={
        "global_mean_source_sha256":MEAN_SHA,"radial_edges":REDSHIFTS.tolist(),
        "radial_counts_QSO_LRG":counts,"partition_sizes":[3,6],
        "nearest_boundary_hinv_mpc":[a_bins[1],b_bins[1]],"checks":checks,
        "pilot_pairs":PILOT_SIZE,"validation_pairs":GROUPS*BATCH_SIZE,
        "sigmas_QSO_LRG_Mpc_per_h":global_archive["sigmas_QSO_LRG_Mpc_per_h"],
        "input_k_max":[.020,.080],"output_k":global_archive["output_k"],
        "batch_axes":["batch","dispersion","input cutoff","anisotropy or total","global baseline or radial-minus-global (3,6)","shell"],
        "joint_reduction_order":["radial minus global (3,6)","six minus three","broadband total damping change (3,6)"],
        "paired_batches":raw.tolist(),"simultaneous":reduce(concatenated),
    }
    with output.open("x") as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write("\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
