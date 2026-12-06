"""Couple local and broad donor draws in a fixed released realization."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import mesh_replay as mesh


def refine_order(order, strata, radial):
    """Filter the broad ordered donors into their original angular/radial cells."""
    width = int(radial.max()) + 1
    labels = strata.astype(np.int64) * width + radial
    recipients = np.argsort(labels, kind="stable")
    donors = order[np.argsort(labels[order], kind="stable")]
    refined = np.empty_like(order)
    refined[recipients] = donors
    np.testing.assert_array_equal(labels[refined], labels)
    np.testing.assert_array_equal(np.sort(refined), np.arange(len(order)))
    return refined


def measure(data_rows, randoms, saved, cap_index, side_index):
    compensation, shell, counts, k = mesh.monopole_geometry(96)
    np.testing.assert_array_equal(counts, saved["mode_counts"])
    np.testing.assert_allclose(k, saved["k"], atol=1e-14, rtol=0)

    def cross(qso, lrg):
        return shell(qso * lrg.conj() * compensation)

    selected = []
    for data, catalogue, expected_alpha in zip(data_rows, randoms, saved["alpha"], strict=True):
        coords = data.coordinates
        sky = mesh.SkyCoord(coords[:, 0], coords[:, 1], unit="deg")
        xyz = sky.cartesian.xyz.value.T * np.interp(coords[:, 2], mesh.GRID, mesh.CHI)[:, None]
        alpha = data.weights.sum() / catalogue.weights.sum()
        assert alpha == expected_alpha
        data_modes = mesh.forward(mesh.field_values(mesh.mesh_at_objects(xyz, data.weights, 96)))
        radial = np.searchsorted(np.arange(25, dtype=float) / 80 + .8, catalogue.z, side="right") - 1
        assert np.all((radial >= 0) & (radial < 24))
        chi = np.interp(catalogue.z, mesh.GRID, mesh.CHI)
        nominal = mesh.forward(catalogue.paint(np.arange(len(radial)), alpha, 96))
        selected.append((catalogue, alpha, radial, chi, nominal, data_modes - nominal))

    qso, lrg = [x[-1] for x in selected]
    baseline = cross(qso, lrg)
    peak = saved["baseline_peak"]
    np.testing.assert_allclose(baseline, saved["baseline_raw"], atol=1e-9 * peak, rtol=0)
    draws = []
    for draw_index, broad_receipt in enumerate(saved["draws"]):
        offsets = {"0.0125": [], "0.05": []}
        moves = {arm: [] for arm in ("broad", *offsets)}
        fingerprints = {arm: [] for arm in offsets}
        for tracer_index, (catalogue, alpha, radial, chi, nominal, _) in enumerate(selected):
            rng = np.random.default_rng(np.random.SeedSequence(
                [mesh.SEED, cap_index, side_index, draw_index, tracer_index]
            ))
            broad = catalogue.permute(rng)
            digest = hashlib.sha256(broad.astype("<i8", copy=False).tobytes()).hexdigest()
            assert digest == broad_receipt["permutation_sha256"][tracer_index]
            orders = {
                "broad": broad,
                "0.0125": refine_order(broad, catalogue.strata, radial),
                "0.05": refine_order(broad, catalogue.strata, radial // 4),
            }
            for arm, order in orders.items():
                distance = np.abs(chi - chi[order])
                moves[arm].append(np.quantile(distance, [.5, .95, 1]).tolist())
                if arm != "broad":
                    offsets[arm].append(nominal - mesh.forward(catalogue.paint(order, alpha, 96)))
                    fingerprints[arm].append(hashlib.sha256(order.astype("<i8", copy=False).tobytes()).hexdigest())
        arms = {"broad": dict(both=broad_receipt["both"], moves=moves["broad"])}
        for arm, (dq, dl) in offsets.items():
            q_term, l_term, interaction = cross(dq, lrg), cross(qso, dl), cross(dq, dl)
            both = cross(qso + dq, lrg + dl) - baseline
            closure = float(np.max(np.abs(both - q_term - l_term - interaction)) / peak)
            assert closure < 1e-10
            arms[arm] = dict(both=both.tolist(), qso_only=q_term.tolist(), lrg_only=l_term.tolist(),
                             interaction=interaction.tolist(), closure=closure,
                             moves=moves[arm], fingerprints=fingerprints[arm])
        draws.append(arms)
    return dict(baseline_peak=peak, k=k.tolist(), draws=draws)


def run(root, manifest, prior):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    source = json.loads(prior.read_text())["regions"]
    out = {}
    for cap_index, cap in enumerate(mesh.CAPS):
        paths = [p[cap] for p in (qpaths, lpaths)]
        data = [mesh.read_selection(p["tracer"]) for p in paths]
        randoms = [mesh.read_randoms(p["random"]) for p in paths]
        for side_index, side in enumerate(mesh.SIDES):
            key = f"{cap}_{side}"
            out[key] = measure([x[side] for x in data], [x[side] for x in randoms],
                               source[key]["96"], cap_index, side_index)
            print(f"Verified {key}", flush=True)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "prior", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    result = run(args.root.resolve(), args.manifest, args.prior)
    args.output.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
