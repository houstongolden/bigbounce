"""Fixed-marginal comparison of DESI mock1 angular and radial dependence."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

import mesh_replay as mesh
import radial_reference as radial

TARGETS = ("mock", "dr1_fkp")
SHRINKAGE = 250.
TOLERANCE = 5e-13
FIELDS = ("both", "qso_only", "lrg_only", "interaction")


def fit_marginals(prior, rows, columns):
    assert (prior > 0).all() and (rows > 0).all() and (columns > 0).all()
    table = prior.copy()
    for iteration in range(1, 1001):
        table *= (rows / table.sum(axis=1))[:, None]
        table *= columns / table.sum(axis=0)
        residual = float(np.max(abs(table.sum(axis=1) - rows)))
        if residual < TOLERANCE:
            break
    else:
        raise AssertionError("Marginal scaling failed to converge")
    column_error = float(np.max(abs(table.sum(axis=0) - columns)))
    assert column_error < TOLERANCE
    log_ratio = np.log(table) - np.log(prior)
    cross_ratio_error = float(np.max(abs(
        log_ratio - log_ratio[:, :1] - log_ratio[:1, :] + log_ratio[0, 0]
    )))
    assert cross_ratio_error < 1e-10
    return table, dict(iterations=iteration, row_error=residual,
                       column_error=column_error, log_cross_ratio_error=cross_ratio_error)


def model(catalogues, targets):
    groups = []
    for side, catalogue in enumerate(catalogues):
        for code in np.unique(catalogue.strata):
            indices = np.flatnonzero(catalogue.strata == code)
            weights = catalogue.weights[indices]
            mass = np.histogram(catalogue.z[indices], bins=radial.EDGES, weights=weights)[0]
            total = float(weights.sum())
            effective_n = total**2 / float(weights @ weights) if total else 0.
            np.testing.assert_allclose(mass.sum(), total, rtol=1e-10)
            groups.append((side, int(code), indices, mass, total, effective_n))
    total = sum(group[4] for group in groups)
    np.testing.assert_allclose(radial.smooth(sum(group[3] for group in groups)),
                               targets["mock"], atol=1e-12, rtol=0)
    positive = [group for group in groups if group[4] > 0]
    rows = np.array([group[4] / total for group in positive])
    pooled = targets["mock"]
    prior = []
    for _, _, _, histogram, weight, effective_n in positive:
        smooth = gaussian_filter1d(histogram, sigma=4., mode="reflect") / weight
        shrunk = (effective_n * smooth + SHRINKAGE * pooled) / (effective_n + SHRINKAGE)
        prior.append(shrunk / shrunk.sum())
    prior = np.asarray(prior) * rows[:, None]
    assignments = [{key: [] for key in TARGETS} for _ in catalogues]
    receipt = {"groups": [{"side": mesh.SIDES[s], "code": c, "count": len(idx),
                           "weighted_fraction": mass/total, "effective_n": n}
                          for s, c, idx, _, mass, n in groups],
               "group_weight": [float(c.weights.sum()) for c in catalogues],
               "prior_joint": prior.tolist(), "fits": {}}
    for name, target in targets.items():
        table, details = fit_marginals(prior, rows, target)
        receipt["fits"][name] = dict(details, joint=table.tolist(), target=target.tolist())
        conditional = iter(table / table.sum(axis=1)[:, None])
        for side, _, idx, _, weight, _ in groups:
            assignments[side][name].append((idx, next(conditional) if weight else target))
    return assignments, receipt


def measure(data, randoms, assignments, previous, baseline, cap, side):
    compensation, shell, modes, wave = mesh.monopole_geometry(96)
    np.testing.assert_array_equal(modes, baseline["mode_counts"])
    np.testing.assert_allclose(wave, previous["k"], atol=1e-14, rtol=0)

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
    scale = previous["baseline_peak"]
    np.testing.assert_allclose(native, baseline["baseline_raw"], atol=scale*1e-9, rtol=0)
    np.testing.assert_array_equal([len(x.z) for x in randoms], previous["random_counts"])
    output = []
    for draw, saved in enumerate(previous["draws"]):
        offsets = {target: [] for target in TARGETS}
        masses = {target: [] for target in TARGETS}
        for tracer, (catalogue, (_, original, paint), models) in enumerate(
                zip(randoms, fields, assignments, strict=True)):
            seed = np.random.SeedSequence([radial.SEED, cap, side, draw, tracer])
            uniform = np.random.default_rng(seed).random(len(catalogue.z))
            assert radial.digest(uniform.astype("<f8", copy=False).tobytes()) == saved["uniform_sha256"][tracer]
            for target in TARGETS:
                z = np.full(len(uniform), np.nan)
                for indices, shape in models[target]:
                    z[indices] = radial.inverse_cdf(shape, uniform[indices])
                assert np.isfinite(z).all()
                offsets[target].append(original - paint(z))
                observed_mass = np.histogram(z, bins=radial.EDGES, weights=catalogue.weights)[0]
                np.testing.assert_allclose(observed_mass.sum(), catalogue.weights.sum(), rtol=2e-11)
                masses[target].append((observed_mass / observed_mass.sum()).tolist())
        conditioned = {}
        for name, (dq, dl) in offsets.items():
            parts = (cross(qso+dq, lrg+dl)-native, cross(dq,lrg), cross(qso,dl), cross(dq,dl))
            error = float(np.max(abs(parts[0] - sum(parts[1:]))) / scale)
            assert error < 1e-10
            conditioned[name] = {key: part.tolist() for key, part in zip(FIELDS, parts, strict=True)}
            conditioned[name].update(closure=error, weighted_redshift_mass=masses[name])
        output.append({"uniform_sha256": saved["uniform_sha256"], "conditioned": conditioned,
                       "factorized": {name: saved["arm"][name] for name in TARGETS}})
    return dict(k=wave.tolist(), baseline_peak=scale, random_counts=previous["random_counts"], draws=output)


def run(root, manifest, prior, external):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    former = json.loads(external.read_text())
    native = json.loads(prior.read_text())["regions"]
    result = {"model": {}, "regions": {}, "shrinkage": SHRINKAGE,
              "seed": radial.SEED, "prior_sha256": radial.digest(prior.read_bytes()),
              "external_sha256": radial.digest(external.read_bytes()),
              "edges": radial.EDGES.tolist(), "tracers": mesh.TRACERS}
    assert former["seed"] == radial.SEED and former["edges"] == radial.EDGES.tolist()
    for cap, name in enumerate(mesh.CAPS):
        sources = [qpaths[name], lpaths[name]]
        data = [mesh.read_selection(source["tracer"]) for source in sources]
        randoms = [mesh.read_randoms(source["random"]) for source in sources]
        plans = [model([catalogue[side] for side in mesh.SIDES],
                       {arm: np.array(targets[arm]) for arm in TARGETS})
                 for catalogue, targets in zip(randoms, former["models"][name], strict=True)]
        result["model"][name] = [receipt for _, receipt in plans]
        for side, suffix in enumerate(mesh.SIDES):
            key = f"{name}_{suffix}"
            result["regions"][key] = measure([x[suffix] for x in data], [x[suffix] for x in randoms],
                                              [plan[side] for plan, _ in plans], former["regions"][key],
                                              native[key]["96"], cap, side)
            print(f"Verified {key}", flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("root", "manifest", "prior", "external", "output"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    result = run(args.root.resolve(), args.manifest, args.prior, args.external)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
