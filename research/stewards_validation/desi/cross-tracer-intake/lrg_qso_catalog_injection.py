"""Compare catalog and grid injection using the same DESI random point sets."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from mpi4py import MPI
from pypower import CatalogMesh, MeshFFTPower

from fft_closure import EDGES
from lrg_qso_gaussian_injection import BOX, FFT_AXES, ORDERS, forward, geometry, measure_grid
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs

WAVES = ((3, 1, 0), (8, 4, 3), (13, 6, 3), (21, 9, 7))
PHASES = (np.cos, np.sin)


def mesh_at_objects(positions, weights, size):
    return CatalogMesh(data_positions=positions, data_weights=weights, position_type="pos",
                       boxcenter=np.zeros(3), boxsize=BOX, nmesh=size, resampler="tsc", interlacing=2)


def field_values(mesh):
    return mesh.to_mesh().value.copy()


def grid_signal(size, wave, phase):
    coordinates = np.ix_(*([np.arange(size)/size-.5]*3))
    theta = 2*np.pi*sum(axis*index for axis,index in zip(coordinates,wave))
    return phase(theta)


def native_cross(meshes, reference, independent):
    maximum_error = 0.
    for i in range(2):
        result = MeshFFTPower(mesh1=meshes[i], mesh2=meshes[1-i], edges=EDGES,
                              los="firstpoint", ells=(0,2), wnorm=reference[i]["normalization"],
                              shotnoise_nonorm=0.).poles
        np.testing.assert_array_equal(result.nmodes, reference[i]["mode_counts"])
        np.testing.assert_allclose(result.k, reference[i]["k"], rtol=1e-13)
        error = relative_error(independent[i], result.power.real)
        assert np.all(error < 1e-10), error.tolist()
        maximum_error = max(maximum_error, float(error.max()))
    return maximum_error


def relative_error(baseline, comparison):
    return np.max(np.abs(baseline-comparison),axis=-1)/np.max(np.abs(baseline),axis=-1)


def case(qso, lrg, reference, size, run_native_control):
    _, compensation, valid_los, angular, shell, counts, k = geometry(size)
    for ref in reference:
        np.testing.assert_array_equal(counts, ref["mode_counts"])
        np.testing.assert_allclose(k, ref["k"], rtol=1e-13)
    norm = reference[0]["normalization"]
    assert norm == reference[1]["normalization"]

    def compensate(field):
        return np.fft.irfftn(forward(field)*compensation, s=(size,)*3, axes=FFT_AXES)

    catalogs = [fft_catalog(sample) for sample in (qso,lrg)]
    positions = [sample[2] for sample in catalogs]
    weights = [sample[3]*(sample[1].sum()/sample[3].sum()) for sample in catalogs]
    masks = [field_values(mesh_at_objects(pos,w,size)) for pos,w in zip(positions,weights)]
    compensated_masks = [compensate(mask) for mask in masks]

    def ordered(first, second):
        return np.array([measure_grid(first[i], second[1-i], valid_los, angular, shell, norm)
                         for i in range(2)])

    results = []
    for wave in WAVES:
        k_in = 2*np.pi*np.array(wave)/BOX
        arguments = [pos @ k_in for pos in positions]
        catalog, grid, window = (np.zeros((2,2,len(k))) for _ in range(3))
        controls = []
        for phase in PHASES:
            objects = [mesh_at_objects(pos,w*phase(theta),size)
                       for pos,w,theta in zip(positions,weights,arguments)]
            fields = [field_values(obj) for obj in objects]
            measured = ordered(fields, [compensate(field) for field in fields])
            catalog += measured
            if run_native_control and wave == WAVES[0]:
                controls.append(native_cross(objects, reference, measured))
            sampled = grid_signal(size,wave,phase)
            grid_fields = [mask*sampled for mask in masks]
            grid += ordered(grid_fields,[compensate(field) for field in grid_fields])
            window += ordered(grid_fields,[mask*sampled for mask in compensated_masks])
        p0_gap = relative_error(catalog[0,:1],catalog[1,:1])[0]
        assert p0_gap < 1e-10
        results.append(dict(
            wave=wave, k_in=float(np.linalg.norm(k_in)),
            catalog=catalog.tolist(), grid=grid.tolist(), window=window.tolist(),
            grid_relative_error=relative_error(catalog,grid).tolist(),
            window_relative_error=relative_error(catalog,window).tolist(),
            catalog_p0_relative_order_gap=float(p0_gap),
            native_reference_max_relative_error=max(controls) if controls else None,
        ))
    return dict(k=k.tolist(), mode_counts=counts.tolist(), normalization=norm, waves=results)


def run(root, manifest, native):
    assert MPI.COMM_WORLD.size == 1
    _, qso_files = bind_inputs(root)
    _, lrg_files = bind_lrg(root, manifest)
    results = {}
    for cap in qso_files:
        qso = {role: read_selection(qso_files[cap][role]) for role in ROLES}
        lrg = {role: read_selection(lrg_files[cap][role]) for role in ROLES}
        for side in SIDES:
            qso_region = {role: qso[role][side] for role in ROLES}
            lrg_region = {role: lrg[role][side] for role in ROLES}
            for size in ((96,128) if (cap,side)==("NGC","low") else (96,)):
                key = f"{cap}_{side}_{size}"
                spectra = native["regions"][key]["spectra"]
                reference = [spectra[order] for order in ORDERS]
                results[key] = case(qso_region,lrg_region,reference,size,key=="NGC_low_96")
                print(f"Verified object-level injections {key}",file=sys.stderr,flush=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("native_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    reference = args.native_receipt.read_bytes()
    values = run(args.catalog_dir.resolve(),args.manifest,json.loads(reference))
    receipt = dict(realization="mock1", orders=ORDERS, phases="sum of cos and sin",
                   native_receipt_sha256=hashlib.sha256(reference).hexdigest(), regions=values)
    args.output.write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
