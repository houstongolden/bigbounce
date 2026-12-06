"""Paired, fixed-weight radial selection stress on released DESI mock1."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

import mesh_replay as mesh

EDGES = np.linspace(.8, 1.1, 61)
SEED = 2026120615
DRAWS = 8
P0 = {"QSO": 6000, "LRG": 10000}
ARMS = ("mock", "dr1_fkp", "dr1_counts")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def smooth(masses):
    result = gaussian_filter1d(masses, sigma=4., mode="reflect")
    assert result.shape == (len(EDGES) - 1,) and np.isfinite(result).all() and (result > 0).all()
    assert abs(result.sum() / masses.sum() - 1) < 1e-12
    return result / result.sum()


def observational_curves(path, tracer):
    zmid, low, high, nbar, count, volume = np.loadtxt(path, unpack=True)
    np.testing.assert_allclose(zmid, (low + high)/2, atol=1e-12)
    np.testing.assert_allclose(nbar*volume, count, rtol=1e-12, atol=1e-12)
    assert (high > low).all() and (count >= 0).all() and (nbar >= 0).all()
    overlap = np.maximum(0, np.minimum(high[:, None], EDGES[1:]) - np.maximum(low[:, None], EDGES[:-1]))
    np.testing.assert_allclose(overlap.sum(axis=0), np.diff(EDGES), atol=1e-12, rtol=0)
    fraction = overlap / (high - low)[:, None]
    return {"dr1_fkp": smooth((count / (1 + P0[tracer]*nbar)) @ fraction),
            "dr1_counts": smooth(count @ fraction)}


def inverse_cdf(mass, u):
    cdf = np.r_[0., np.cumsum(mass)]
    cdf[-1] = 1.
    assert (np.diff(cdf) > 0).all()
    out = np.interp(u, cdf, EDGES)
    assert ((EDGES[0] <= out) & (out <= EDGES[-1])).all()
    return out


def measure(data_rows, randoms, curves, saved, cap_index, side_index):
    compensation, shell, counts, k = mesh.monopole_geometry(96)
    np.testing.assert_array_equal(counts, saved["mode_counts"])
    np.testing.assert_allclose(k, saved["k"], atol=1e-14, rtol=0)

    def cross(qso, lrg):
        return shell(qso * lrg.conj() * compensation)

    fields = []
    for data, catalogue, expected_alpha in zip(data_rows, randoms, saved["alpha"], strict=True):
        coords = data.coordinates
        sky = mesh.SkyCoord(coords[:, 0], coords[:, 1], unit="deg")
        xyz = sky.cartesian.xyz.value.T * np.interp(coords[:, 2], mesh.GRID, mesh.CHI)[:, None]
        alpha = data.weights.sum() / catalogue.weights.sum()
        assert alpha == expected_alpha
        data_fft = mesh.forward(mesh.field_values(mesh.mesh_at_objects(xyz, data.weights, 96)))
        fixed = alpha * catalogue.weights

        def paint(redshift, unit=catalogue.unit, weights=fixed):
            points = unit * np.interp(redshift, mesh.GRID, mesh.CHI)[:, None]
            return mesh.forward(mesh.field_values(mesh.mesh_at_objects(points, weights, 96)))

        original = paint(catalogue.z)
        fields.append((data_fft - original, original, paint, len(catalogue.z)))

    qso, lrg = [item[0] for item in fields]
    baseline = cross(qso, lrg)
    peak = saved["baseline_peak"]
    baseline_error = float(np.max(np.abs(baseline - saved["baseline_raw"]))/peak)
    assert baseline_error < 1e-9
    records = []
    for draw in range(DRAWS):
        offsets = {arm: [] for arm in ARMS}
        histograms = {arm: [] for arm in ARMS}
        fingerprints = []
        for tracer_index, (catalogue, (_, original, paint, size), models) in enumerate(
            zip(randoms, fields, curves, strict=True)
        ):
            generator = np.random.default_rng(np.random.SeedSequence(
                [SEED,cap_index,side_index,draw,tracer_index]
            ))
            u = generator.random(size)
            fingerprints.append(digest(u.astype("<f8", copy=False).tobytes()))
            for arm in ARMS:
                z = inverse_cdf(models[arm], u)
                observed_mass = np.histogram(z, bins=EDGES, weights=catalogue.weights)[0]
                np.testing.assert_allclose(observed_mass.sum(), catalogue.weights.sum(), rtol=2e-11)
                histograms[arm].append((observed_mass/observed_mass.sum()).tolist())
                offsets[arm].append(original - paint(z))
        arms = {}
        for arm, (dq,dl) in offsets.items():
            q = cross(dq,lrg)
            l = cross(qso,dl)
            interaction = cross(dq,dl)
            total = cross(qso+dq,lrg+dl) - baseline
            closure = float(np.max(np.abs(total-q-l-interaction))/peak)
            assert closure < 1e-10
            arms[arm] = {"both":total.tolist(), "qso_only":q.tolist(), "lrg_only":l.tolist(),
                         "interaction":interaction.tolist(), "closure":closure,
                         "weighted_redshift_mass":histograms[arm]}
        records.append({"arm":arms,"uniform_sha256":fingerprints})
    return {"k":k.tolist(),"baseline_peak":peak,"baseline_error":baseline_error,
            "random_counts":[len(x.z) for x in randoms],"draws":records}


def run(root, manifest, prior, density_dir):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root,manifest)
    recorded = json.loads(prior.read_text())["regions"]
    regions, models, observational_inputs = {}, {}, {}
    for cap_index, cap in enumerate(mesh.CAPS):
        paths = [p[cap] for p in (qpaths,lpaths)]
        data = [mesh.read_selection(p["tracer"]) for p in paths]
        randoms = [mesh.read_randoms(p["random"]) for p in paths]
        model_array = []
        for tracer, catalogue in zip(mesh.TRACERS, randoms, strict=True):
            filename = f"{tracer}_{cap}_nz.txt"
            path = density_dir / filename
            item = observational_curves(path,tracer)
            mass = sum(np.histogram(catalogue[s].z,bins=EDGES,weights=catalogue[s].weights)[0]
                       for s in mesh.SIDES)
            item["mock"] = smooth(mass)
            observational_inputs[filename] = digest(path.read_bytes())
            model_array.append(item)
        models[cap] = [{key:values.tolist() for key,values in item.items()} for item in model_array]
        for side_index, side in enumerate(mesh.SIDES):
            name = f"{cap}_{side}"
            regions[name] = measure([x[side] for x in data], [x[side] for x in randoms], model_array,
                                    recorded[name]["96"],cap_index,side_index)
            print(f"Verified {name}",flush=True)
    return {"tracers":mesh.TRACERS,"dr1_observational_inputs":observational_inputs,
            "edges":EDGES.tolist(),"seed":SEED,"models":models,"regions":regions}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root","manifest","prior","density_dir","output"):
        p.add_argument(name,type=Path)
    args = p.parse_args()
    result = run(args.root.resolve(),args.manifest,args.prior,args.density_dir)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
