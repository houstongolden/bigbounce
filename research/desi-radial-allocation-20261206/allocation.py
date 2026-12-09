"""Paint fresh crossed tracer seeds and compare two prospective allocations."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
import mesh_replay as mesh
import radial_reference as radial

SEED = 2026120671
CAP = "SGC"
SIDE = "high"
SIZE = 96
COUNTS = (56, 32)
ARMS = ("dr1_counts", "dr1_fkp")
ALLOCATIONS = {"balanced": (32, 32), "qso_heavy": (56, 8)}


def draw_fields(data, randoms, tracer, idx, model_path, expected_alpha, *, seed=None, counts=None):
    seed = SEED if seed is None else seed
    counts = COUNTS if counts is None else counts
    coords = data.coordinates
    unit = mesh.SkyCoord(coords[:, 0], coords[:, 1], unit="deg").cartesian.xyz.value.T
    xyz = unit * np.interp(coords[:, 2], mesh.GRID, mesh.CHI)[:,None]
    alpha = data.weights.sum() / randoms.weights.sum()
    assert alpha == expected_alpha
    data_fft = mesh.forward(mesh.field_values(mesh.mesh_at_objects(xyz, data.weights, SIZE)))
    fixed = alpha * randoms.weights

    def paint(z):
        points = randoms.unit * np.interp(z, mesh.GRID, mesh.CHI)[:,None]
        return mesh.forward(mesh.field_values(mesh.mesh_at_objects(points, fixed, SIZE)))

    models = radial.observational_curves(model_path, tracer)
    original = paint(randoms.z)
    offsets = {arm: [] for arm in ARMS}
    samples, seconds = [], []
    for i in range(counts[idx]):
        start = time.perf_counter()
        rng = np.random.default_rng(np.random.SeedSequence([seed, idx, i]))
        u = rng.random(len(randoms.z))
        samples.append(radial.digest(u.astype("<f8", copy=False).tobytes()))
        for arm in ARMS:
            offsets[arm].append(original - paint(radial.inverse_cdf(models[arm], u)))
        seconds.append(time.perf_counter()-start)
    print(f"{tracer}: {len(samples)} fresh draws", flush=True)
    return data_fft-original, offsets, samples, seconds


def run(root, manifest, prior, reference, pilot):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    saved = json.loads(prior.read_text())["regions"]["SGC_high"]["96"]
    historical = json.loads((reference/"result.json").read_text())["regions"]["SGC_high"]
    paths = [p[CAP] for p in (qpaths, lpaths)]
    models = [reference / "dr1-v1.5" / f"{t}_{CAP}_nz.txt" for t in mesh.TRACERS]
    return run_bound(paths, models, saved, pilot, cap=CAP, seed=SEED,
                     counts=COUNTS, allocations=ALLOCATIONS, historical=historical)


def run_bound(paths, models, saved, pilot, *, cap, seed, counts, allocations, historical=None):
    """Paint a verified cap against its own independently frozen baseline."""
    assert mesh.MPI.COMM_WORLD.size == 1
    peak = saved["baseline_peak"]
    compensation, shell, modes, k = mesh.monopole_geometry(SIZE)
    np.testing.assert_array_equal(modes, saved["mode_counts"])
    np.testing.assert_allclose(k, saved["k"], rtol=0, atol=1e-14)
    fields = [draw_fields(mesh.read_selection(p["tracer"])[SIDE], mesh.read_randoms(p["random"])[SIDE],
                          tracer, idx, model, saved["alpha"][idx], seed=seed, counts=counts)
              for idx,(p,tracer,model) in enumerate(zip(paths,mesh.TRACERS,models,strict=True))]
    (qbase, qd, qhash, qt), (lbase, ld, lhash, lt) = fields
    assert len(set(qhash+lhash)) == sum(counts)
    previous = {v for draw in (historical or {}).get("draws", []) for v in draw["uniform_sha256"]}
    previous.update(v for column in pilot["fingerprints"] for v in column)
    assert not set(qhash+lhash) & previous

    def cross(q,l):
        return shell(q * l.conj() * compensation)

    base = cross(qbase,lbase)
    error = float(np.max(np.abs(base-np.asarray(saved["baseline_raw"])))/peak)
    assert error < 1e-9
    arrays = {}
    closure = 0.
    for arm in ARMS:
        q = np.array([cross(x,lbase) for x in qd[arm]])
        l = np.array([cross(qbase,y) for y in ld[arm]])
        cross_term = np.array([[cross(x,y) for y in ld[arm]] for x in qd[arm]])
        total = q[:,None,:]+l[None,:,:]+cross_term
        for u,v in allocations.values():
            want = cross(qbase+np.mean(qd[arm][:u],axis=0),lbase+np.mean(ld[arm][:v],axis=0))-base
            closure = max(closure,float(np.max(np.abs(want-total[:u,:v].mean(axis=(0,1))))/peak))
        arrays[arm] = total
    assert closure < 1e-9
    return {"region": f"{cap}_{SIDE}", "seed": seed, "allocations": allocations,
            "tracers": list(mesh.TRACERS), "k_h_mpc": k.tolist(), "baseline_peak": peak, "native_error":error,
            "closure_error":closure, "fingerprints":[qhash,lhash], "per_draw_seconds":[qt,lt],
            "input_density_sha256": {p.name:radial.digest(p.read_bytes()) for p in models},
            "counts_minus_fkp_points": ((arrays[ARMS[0]]-arrays[ARMS[1]])*100/peak).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","manifest","prior","reference","pilot","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    data=run(args.root.resolve(),args.manifest,args.prior,args.reference,json.loads(args.pilot.read_text()))
    args.output.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
