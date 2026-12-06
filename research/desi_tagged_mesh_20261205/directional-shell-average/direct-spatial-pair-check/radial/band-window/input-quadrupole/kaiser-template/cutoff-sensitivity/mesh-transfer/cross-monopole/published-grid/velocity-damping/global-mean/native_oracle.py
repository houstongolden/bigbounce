"""Validate selected-mode mean projection against two separately painted FFTs."""
import numpy as np
from pypower import CatalogMesh

from project_mean import catalogue_mean, cross_terms
from observable_geometry import SparseModePower, modes


def native_field(positions, coefficients, waves, box, mesh, center):
    grids=[]
    for phase in (0.,-.5):
        density=CatalogMesh(data_positions=positions,data_weights=coefficients,
                            position_type="pos",boxsize=box,boxcenter=center+phase*box/mesh,
                            nmesh=mesh,resampler="tsc",interlacing=0).to_mesh().value
        bins=tuple((waves%mesh).T)
        correction=np.exp(-2j*np.pi*np.sum(waves,axis=1)*(phase-mesh/2)/mesh)
        grids.append(np.fft.fftn(density)[bins]*correction)
    return np.mean(grids,axis=0)


def main():
    rng=np.random.default_rng(3025)
    box,mesh=400.,40
    center=np.array([13.5,37.,92.])
    waves=np.vstack((np.zeros(3,dtype=int),modes(box,(.021,.09))))
    op=SparseModePower(box,mesh,waves,center)
    positions=[rng.uniform(-120.,90.,(n,3))+center for n in (17,29)]
    w=[rng.uniform(.4,2,len(x)) for x in positions]
    strength=[rng.uniform(.6,1.6,len(x)) for x in positions]
    left,right=np.repeat(positions[0],len(w[1]),axis=0),np.tile(positions[1],(len(w[0]),1))
    means=[catalogue_mean(x,v,waves,box,mesh,center) for x,v in zip(positions,w,strict=True)]
    native=[]
    for i,(x,v,s) in enumerate(zip(positions,w,strength,strict=True)):
        sky=native_field(x,v,waves,box,mesh,center)/v.sum()
        np.testing.assert_allclose(sky,means[i],rtol=0,atol=5e-14)
        field=native_field(x,v*s,waves,box,mesh,center)-sky*(v@s)
        target=(v*s)@op.fields(x)-(v@s)*means[i]
        np.testing.assert_allclose(field,target,rtol=0,atol=5e-13)
        assert abs(field[0])<1e-13
        native.append(field)

    terms=cross_terms(op,left,right,means).sum(axis=1).reshape(len(w[0]),len(w[1]))
    matrix=np.outer(w[0],w[1])
    full=np.outer(strength[0],strength[1])
    scalar=(native[0]*native[1].conj()).real@op.weight
    baseline=np.sum(matrix*full*terms)
    np.testing.assert_allclose(baseline,scalar,rtol=0,atol=2e-12)
    altered=full+rng.normal(size=(len(w[0]),1))+rng.normal(size=(1,len(w[1])))
    np.testing.assert_allclose(np.sum(matrix*altered*terms),baseline,rtol=0,atol=2e-12)

    n=12
    periodic=(np.indices((n,n,n)).reshape(3,-1).T+.37)*box/n-box/2+center
    periodic_wave=np.array([[0,0,0],[0,-2,3],[3,4,0],[1,2,1]])
    periodic_mean=catalogue_mean(periodic,np.ones(len(periodic)),periodic_wave,box,n,center)
    np.testing.assert_allclose(periodic_mean,[1,0,0,0],rtol=0,atol=5e-14)
    print("Native TSC projections agree mode by mode and in summed cross-power. DC, additive one-tracer terms and the periodic constant limit pass.")


if __name__=="__main__":
    main()
