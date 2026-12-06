"""Repeat the DESI 2×2 interaction using weighted stratified quantiles."""
import argparse
import json
from pathlib import Path

import numpy as np

import coupling as previous
import mesh_replay as mesh
import radial_reference as radial

SEED = 2026120617
FACTORS = ("factorized", "conditioned")


def group_quantiles(weights, rng):
    order = rng.permutation(len(weights))
    ordered = weights[order]
    total = float(ordered.sum())
    jitter = rng.random(len(weights))
    if not total:
        return jitter
    cumulative = np.cumsum(ordered, dtype=float)
    left = np.r_[0., cumulative[:-1]]
    quantiles = np.empty(len(weights))
    quantiles[order] = np.clip((left + ordered * jitter) / cumulative[-1], 0., 1.)
    return quantiles


def measure(data, randoms, assignments, models_by_tracer, primary, baseline, cap, side):
    compensation, shell, modes, wave = mesh.monopole_geometry(96)
    np.testing.assert_array_equal(modes, baseline["mode_counts"])
    np.testing.assert_allclose(wave, primary["k"], atol=1e-14, rtol=0)

    def cross(qso, lrg):
        return shell(qso * lrg.conj() * compensation)

    fields = []
    for sample, catalogue, alpha in zip(data, randoms, baseline["alpha"], strict=True):
        coords = sample.coordinates
        sky = mesh.SkyCoord(coords[:, 0], coords[:, 1], unit="deg")
        xyz = sky.cartesian.xyz.value.T * np.interp(coords[:, 2], mesh.GRID, mesh.CHI)[:, None]
        assert sample.weights.sum() / catalogue.weights.sum() == alpha
        observed = mesh.forward(mesh.field_values(mesh.mesh_at_objects(xyz, sample.weights, 96)))

        def paint(z, unit=catalogue.unit, weights=alpha * catalogue.weights):
            positions = unit * np.interp(z, mesh.GRID, mesh.CHI)[:, None]
            return mesh.forward(mesh.field_values(mesh.mesh_at_objects(positions, weights, 96)))

        original = paint(catalogue.z)
        fields.append((observed - original, original, paint))

    qso, lrg = [field[0] for field in fields]
    native = cross(qso, lrg)
    scale = primary["baseline_peak"]
    np.testing.assert_allclose(native, baseline["baseline_raw"], atol=scale*1e-9, rtol=0)
    np.testing.assert_array_equal([len(x.z) for x in randoms], primary["random_counts"])

    arms = [(factor, name) for factor in FACTORS for name in previous.TARGETS]
    bounds = []
    for catalogue, groups in zip(randoms, assignments, strict=True):
        maxima = [float(catalogue.weights[idx].max()) for idx, _ in groups["mock"]]
        bounds.append({"sum_group_maxima": sum(maxima), "weight": float(catalogue.weights.sum())})
    output = []
    for draw in range(radial.DRAWS):
        offsets = {arm: [] for arm in arms}
        masses = {arm: [] for arm in arms}
        fingerprints = []
        for tracer, (catalogue, (_, original, paint), groups, targets) in enumerate(
                zip(randoms, fields, assignments, models_by_tracer, strict=True)):
            rng = np.random.default_rng(np.random.SeedSequence([SEED, cap, side, draw, tracer]))
            quantiles = np.full(len(catalogue.z), np.nan)
            for idx, _ in groups["mock"]:
                quantiles[idx] = group_quantiles(catalogue.weights[idx], rng)
            assert np.isfinite(quantiles).all()
            fingerprints.append(radial.digest(quantiles.astype("<f8", copy=False).tobytes()))
            for factor, name in arms:
                z = np.full(len(quantiles), np.nan)
                expected = np.zeros(len(radial.EDGES) - 1)
                for idx, conditional in groups[name]:
                    target = conditional if factor == "conditioned" else targets[name]
                    z[idx] = radial.inverse_cdf(target, quantiles[idx])
                    expected += target * catalogue.weights[idx].sum()
                assert np.isfinite(z).all()
                offsets[factor, name].append(original - paint(z))
                observed_mass = np.histogram(z, bins=radial.EDGES, weights=catalogue.weights)[0]
                np.testing.assert_allclose(observed_mass.sum(), catalogue.weights.sum(), rtol=2e-11)
                total = bounds[tracer]["weight"]
                bound = bounds[tracer]["sum_group_maxima"] / total
                deviation = float(np.max(abs(np.cumsum((observed_mass - expected) / total))))
                assert deviation <= bound + 2e-11
                masses[factor, name].append((observed_mass / observed_mass.sum()).tolist())
        spectra = {factor: {} for factor in FACTORS}
        for (factor, name), (dq, dl) in offsets.items():
            parts = (cross(qso+dq, lrg+dl)-native, cross(dq,lrg), cross(qso,dl), cross(dq,dl))
            error = float(np.max(abs(parts[0] - sum(parts[1:]))) / scale)
            assert error < 1e-10
            spectrum = {key: part.tolist() for key, part in zip(previous.FIELDS, parts, strict=True)}
            spectrum.update(closure=error, weighted_redshift_mass=masses[factor, name])
            spectra[factor][name] = spectrum
        output.append({"quantile_sha256": fingerprints, **spectra})
    return dict(k=wave.tolist(), baseline_peak=scale, random_counts=primary["random_counts"],
                bounds=bounds, draws=output)


def run(root, manifest, baseline_file, previous_file):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    paired = json.loads(previous_file.read_text())
    native = json.loads(baseline_file.read_text())["regions"]
    result = {"model": {}, "regions": {}, "seed": SEED, "shrinkage": previous.SHRINKAGE,
              "baseline_sha256": radial.digest(baseline_file.read_bytes()),
              "previous_sha256": radial.digest(previous_file.read_bytes()),
              "edges": radial.EDGES.tolist(), "tracers": mesh.TRACERS}
    assert paired["edges"] == result["edges"] and paired["shrinkage"] == result["shrinkage"]
    for cap, name in enumerate(mesh.CAPS):
        paths = [qpaths[name], lpaths[name]]
        data = [mesh.read_selection(source["tracer"]) for source in paths]
        randoms = [mesh.read_randoms(source["random"]) for source in paths]
        targets = [{arm: np.array(item["fits"][arm]["target"]) for arm in previous.TARGETS}
                   for item in paired["model"][name]]
        plans = [previous.model([catalogue[side] for side in mesh.SIDES], target)
                 for catalogue, target in zip(randoms, targets, strict=True)]
        result["model"][name] = [receipt for _, receipt in plans]
        assert result["model"][name] == paired["model"][name]
        for side, suffix in enumerate(mesh.SIDES):
            region = f"{name}_{suffix}"
            result["regions"][region] = measure([x[suffix] for x in data], [x[suffix] for x in randoms],
                                                 [plan[side] for plan, _ in plans], targets,
                                                 paired["regions"][region], native[region]["96"], cap, side)
            print(f"Verified {region}", flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("root", "manifest", "baseline", "previous", "output"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    result = run(args.root.resolve(), args.manifest, args.baseline, args.previous)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
