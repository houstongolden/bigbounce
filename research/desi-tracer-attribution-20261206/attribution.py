"""Audit tracer-specific placement using the previous balanced quantiles."""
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
    output = []
    max_previous_error = 0.
    max_fourier_error = 0.
    for draw in range(radial.DRAWS):
        offsets = {arm: [] for arm in arms}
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
                for idx, conditional in groups[name]:
                    target = conditional if factor == "conditioned" else targets[name]
                    z[idx] = radial.inverse_cdf(target, quantiles[idx])
                assert np.isfinite(z).all()
                offsets[factor, name].append(original - paint(z))
        reference = primary["draws"][draw]
        assert fingerprints == reference["quantile_sha256"]
        cells = {}
        direct = {}
        for target in previous.TARGETS:
            dq0, dl0 = offsets["factorized", target]
            dq1, dl1 = offsets["conditioned", target]
            q0, l0, q1, l1 = qso+dq0, lrg+dl0, qso+dq1, lrg+dl1
            c00, c10, c01, c11 = [cross(q, l) - native for q, l in
                                  ((q0,l0), (q1,l0), (q0,l1), (q1,l1))]
            for label, seen in (("factorized", c00), ("conditioned", c11)):
                error = float(np.max(abs(seen - reference[label][target]["both"])) / scale)
                assert error < 1e-10
                max_previous_error = max(max_previous_error, error)
            difference = cross(dq1-dq0, dl1-dl0)
            error = float(np.max(abs((c11-c10-c01+c00)-difference)) / scale)
            assert error < 1e-10
            max_fourier_error = max(max_fourier_error, error)
            cells[target] = {key: value.tolist() for key, value in
                             zip(("00","10","01","11"), (c00,c10,c01,c11), strict=True)}
            direct[target] = difference.tolist()
        output.append({"quantile_sha256": fingerprints, "cells": cells, "fourier_joint": direct})
    return dict(k=wave.tolist(), baseline_peak=scale, random_counts=primary["random_counts"],
                max_previous_error=max_previous_error,max_fourier_error=max_fourier_error,draws=output)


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
