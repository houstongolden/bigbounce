"""Cross independent seed streams for the fixed SGC high radial contrast."""
import argparse
import json
from pathlib import Path

import numpy as np

import mesh_replay as mesh
import radial_reference as radial

CAP = "SGC"
SIDE = "high"
SIZE = 96
DRAWS = 16
ARMS = ("dr1_counts", "dr1_fkp")
TERMS = ("qso_only", "lrg_only", "interaction", "both")


def draw_fields(data, randoms, tracer, tracer_index, model_path, expected_alpha):
    coords = data.coordinates
    sky = mesh.SkyCoord(coords[:, 0], coords[:, 1], unit="deg")
    xyz = sky.cartesian.xyz.value.T * np.interp(coords[:, 2], mesh.GRID, mesh.CHI)[:, None]
    alpha = data.weights.sum() / randoms.weights.sum()
    assert alpha == expected_alpha
    data_fft = mesh.forward(mesh.field_values(mesh.mesh_at_objects(xyz, data.weights, SIZE)))
    fixed = alpha * randoms.weights

    def paint(z):
        points = randoms.unit * np.interp(z, mesh.GRID, mesh.CHI)[:, None]
        return mesh.forward(mesh.field_values(mesh.mesh_at_objects(points, fixed, SIZE)))

    models = radial.observational_curves(model_path, tracer)
    original = paint(randoms.z)
    offsets = {arm: [] for arm in ARMS}
    fingerprints = []
    for draw in range(DRAWS):
        rng = np.random.default_rng(np.random.SeedSequence([radial.SEED, 1, 1, draw, tracer_index]))
        u = rng.random(len(randoms.z))
        fingerprints.append(radial.digest(u.astype("<f8", copy=False).tobytes()))
        for arm in ARMS:
            offsets[arm].append(original - paint(radial.inverse_cdf(models[arm], u)))
    print(f"Painted {DRAWS} {tracer} draws per arm", flush=True)
    return data_fft - original, offsets, fingerprints


def run(root, manifest, prior, parent):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    reference = json.loads(prior.read_text())["regions"]["SGC_high"]["96"]
    published = json.loads((parent / "result.json").read_text())["regions"]["SGC_high"]
    assert len(published["draws"]) == 8 and DRAWS >= 8
    compensation, shell, counts, k = mesh.monopole_geometry(SIZE)
    np.testing.assert_array_equal(counts, reference["mode_counts"])
    np.testing.assert_allclose(k, reference["k"], atol=1e-14, rtol=0)
    paths = [p[CAP] for p in (qpaths, lpaths)]
    models = [parent / "dr1-v1.5" / f"{tracer}_{CAP}_nz.txt" for tracer in mesh.TRACERS]
    fields = [draw_fields(mesh.read_selection(path["tracer"])[SIDE], mesh.read_randoms(path["random"])[SIDE],
                          tracer, idx, model, reference["alpha"][idx])
              for idx, (path, tracer, model) in enumerate(zip(paths, mesh.TRACERS, models, strict=True))]
    (qbase, qdelta, qhash), (lbase, ldelta, lhash) = fields
    assert len(set(qhash + lhash)) == 2 * DRAWS

    def cross(q, l):
        return shell(q * l.conj() * compensation)

    baseline = cross(qbase, lbase)
    peak = reference["baseline_peak"]
    baseline_error = float(np.max(np.abs(baseline-reference["baseline_raw"]))/peak)
    assert baseline_error < 1e-9
    diagonal_error = 0.
    closure_error = 0.
    bilinear_error = 0.
    surfaces = {}
    for arm in ARMS:
        q = np.array([cross(x, lbase) for x in qdelta[arm]])
        l = np.array([cross(qbase, x) for x in ldelta[arm]])
        interaction = np.array([[cross(x, y) for y in ldelta[arm]] for x in qdelta[arm]])
        total = q[:, None, :] + l[None, :, :] + interaction
        mean_q = np.mean(qdelta[arm], axis=0)
        mean_l = np.mean(ldelta[arm], axis=0)
        direct_mean = cross(qbase+mean_q, lbase+mean_l)-baseline
        bilinear_error = max(bilinear_error, float(np.max(np.abs(direct_mean-total.mean(axis=(0,1))))/peak))
        for i, dq in enumerate(qdelta[arm]):
            for j, dl in enumerate(ldelta[arm]):
                direct = cross(qbase+dq, lbase+dl)-baseline
                closure_error = max(closure_error, float(np.max(np.abs(direct-total[i,j]))/peak))
            if i < 8:
                saved = published["draws"][i]
                assert saved["uniform_sha256"] == [qhash[i], lhash[i]]
                for term, value in zip(TERMS, (q[i], l[i], interaction[i,i], total[i,i]), strict=True):
                    err = np.max(np.abs(value-saved["arm"][arm][term]))/peak
                    diagonal_error = max(diagonal_error, float(err))
        surfaces[arm] = np.array([np.broadcast_to(q[:,None,:],total.shape),
                                   np.broadcast_to(l[None,:,:],total.shape), interaction, total])
    assert max(diagonal_error, closure_error, bilinear_error) < 1e-9
    observed = (surfaces[ARMS[0]]-surfaces[ARMS[1]]) * (100/peak)
    return {"region": "SGC_high", "seed": radial.SEED, "draws_per_tracer": DRAWS,
            "input_density_sha256": {p.name: radial.digest(p.read_bytes()) for p in models},
            "fingerprints": [qhash,lhash], "k_h_mpc": k.tolist(), "modes": counts.tolist(),
            "terms": list(TERMS), "baseline_peak": peak,
            "baseline_error": baseline_error, "diagonal_error": diagonal_error,
            "closure_error": closure_error, "bilinear_error": bilinear_error,
            "crossed_percent_native_peak": observed.tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "prior", "parent", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    data = run(args.root.resolve(), args.manifest, args.prior, args.parent)
    args.output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
