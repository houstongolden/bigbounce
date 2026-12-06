"""Split the archived southern QSO placement response by original tile coverage."""
import argparse
import json
from pathlib import Path

import numpy as np

from attribution import SEED, group_quantiles
from pair_shell import PairShell
import coupling
import mesh_replay as mesh
import radial_reference as radial

GROUPS = ("one tile", "two tiles", "three or more tiles")
TERMS = ("fixed LRG", "native LRG", "LRG random offset")


def tile_rows(path, sides):
    chunks = {side: [] for side in mesh.SIDES}
    with mesh.fits.open(path, memmap=True) as hdus:
        table = hdus[1].data
        for start in range(0, len(table), 200_000):
            block = table[start:start + 200_000]
            selection = (block["Z"] > .8) & (block["Z"] < 1.1)
            rows = block[selection]
            sky = mesh.SkyCoord(rows["RA"], rows["DEC"], unit="deg")
            high = abs(sky.galactic.b.deg) > 40
            for side, selected in zip(mesh.SIDES, (~high, high), strict=True):
                chunks[side].append(np.rec.fromarrays((rows["PHOTSYS"][selected], rows["NTILE"][selected]),
                                                      names=["phot", "tiles"]))
    output = {}
    for side, rows in chunks.items():
        labels = np.concatenate(rows)
        _, code = np.unique(labels, return_inverse=True)
        np.testing.assert_array_equal(code, sides[side].strata)
        np.testing.assert_array_equal(labels["tiles"] >= 1, True)
        output[side] = np.minimum(labels["tiles"], 3)
    return output


def painted(unit, z, weights):
    positions = unit * np.interp(z, mesh.GRID, mesh.CHI)[:, None]
    return mesh.forward(mesh.field_values(mesh.mesh_at_objects(positions, weights, 96)))


def quantiles_for(catalogue, groups, cap, side, draw, tracer):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, cap, side, draw, tracer]))
    quantiles = np.full(len(catalogue.z), np.nan)
    for indices, _ in groups["mock"]:
        quantiles[indices] = group_quantiles(catalogue.weights[indices], rng)
    assert np.isfinite(quantiles).all()
    return quantiles, radial.digest(quantiles.astype("<f8", copy=False).tobytes())


def measure(randoms, coverage, lrg_rows, assignments, targets, archived, baseline, side):
    qso, lrg = randoms
    compensation, shell, counts, wave = mesh.monopole_geometry(96)
    np.testing.assert_array_equal(counts, baseline["mode_counts"])
    np.testing.assert_allclose(wave, archived["k"], rtol=0, atol=1e-14)
    primary_k = (0.007090285099937927, 0.005082925882647117)[side]
    matches, = np.where(np.isclose(wave, primary_k, rtol=0, atol=1e-14))
    [shell_index] = matches
    pair_shell = PairShell(96, mesh.BOX, mesh.EDGES, shell_index, counts[shell_index])
    qweight, lweight = [sample.weights * alpha for sample, alpha in
                        zip(randoms, baseline["alpha"], strict=True)]
    sky = mesh.SkyCoord(lrg_rows.coordinates[:, 0], lrg_rows.coordinates[:, 1], unit="deg")
    lrg_native_random = painted(lrg.unit, lrg.z, lweight)
    lrg_native = painted(sky.cartesian.xyz.value.T, lrg_rows.coordinates[:, 2], lrg_rows.weights) - lrg_native_random
    rows = [coverage == tile for tile in range(1, 4)]
    np.testing.assert_array_equal(np.sum(rows, axis=0), 1)
    scale = archived["baseline_peak"]

    def cross(q, l):
        return shell(q * l.conj() * compensation) / scale

    draw_rows = []
    for draw, receipt in enumerate(archived["draws"]):
        quantiles, hashes = zip(*(quantiles_for(catalogue, groups, 1, side, draw, tracer)
                                  for tracer, (catalogue, groups) in enumerate(zip(randoms, assignments, strict=True))),
                                strict=True)
        assert list(hashes) == receipt["quantile_sha256"]
        q, l = quantiles
        responses = []
        for name in coupling.TARGETS:
            q_factorized = radial.inverse_cdf(targets[0][name], q)
            q_conditioned = np.full(len(q), np.nan)
            for group, curve in assignments[0][name]:
                q_conditioned[group] = radial.inverse_cdf(curve, q[group])
            assert np.isfinite(q_conditioned).all()
            l_factorized = painted(lrg.unit, radial.inverse_cdf(targets[1][name], l), lweight)
            l_offset = lrg_native_random - l_factorized
            l_fixed = lrg_native + l_offset
            whole = painted(qso.unit, q_factorized, qweight) - painted(qso.unit, q_conditioned, qweight)
            split = [painted(qso.unit[group], q_factorized[group], qweight[group]) -
                     painted(qso.unit[group], q_conditioned[group], qweight[group]) for group in rows]
            field_error = np.max(abs(sum(split) - whole)) / np.max(abs(whole))
            terms = np.asarray([[cross(piece, reference) for piece in split]
                                for reference in (l_fixed, lrg_native, l_offset)])
            pairs = np.asarray([pair_shell.contributions(piece * l_fixed.conj() * compensation / scale)
                                for piece in split])
            np.testing.assert_allclose(pairs.sum(axis=1), terms[0, :, shell_index], rtol=0, atol=1e-10)
            expected = (np.asarray(receipt["cells"][name]["10"]) - receipt["cells"][name]["00"]) / scale
            shell_error = max(np.max(abs(terms[0].sum(axis=0) - expected)),
                              np.max(abs(cross(whole, l_fixed) - expected)),
                              np.max(abs(terms[0] - terms[1] - terms[2])))
            assert field_error < 1e-10 and shell_error < 1e-10
            responses.append(dict(target=name, terms=terms.tolist(), archived=expected.tolist(),
                                  field_error=float(field_error), shell_error=float(shell_error),
                                  pairs=pairs.tolist()))
        draw_rows.append(dict(quantile_sha256=list(hashes), responses=responses))
        print(f"{mesh.SIDES[side]} draw {draw + 1}/{len(archived['draws'])}", flush=True)
    return dict(k=wave.tolist(), shell_index=int(shell_index), pairs=pair_shell.pairs.tolist(),
                mode_count=int(counts[shell_index]), weight_fraction=[float(qweight[row].sum() / qweight.sum()) for row in rows],
                row_counts=[int(row.sum()) for row in rows], draws=draw_rows)


def run(root, manifest, baseline_path, archive_path):
    assert mesh.MPI.COMM_WORLD.size == 1
    _, qpaths = mesh.bind_inputs(root)
    _, lpaths = mesh.bind_lrg(root, manifest)
    qsrc, lsrc = qpaths["SGC"], lpaths["SGC"]
    qso, lrg = [mesh.read_randoms(path["random"]) for path in (qsrc, lsrc)]
    coverage = tile_rows(qsrc["random"], qso)
    lrg_data = mesh.read_selection(lsrc["tracer"])
    archive = json.loads(archive_path.read_text())
    baseline = json.loads(baseline_path.read_text())["regions"]
    assert archive["seed"] == SEED
    targets = [{name: np.array(plan["fits"][name]["target"]) for name in coupling.TARGETS}
               for plan in archive["model"]["SGC"]]
    plans = [coupling.model([catalogue[side] for side in mesh.SIDES], target)
             for catalogue, target in zip((qso, lrg), targets, strict=True)]
    assert [receipt for _, receipt in plans] == archive["model"]["SGC"]
    regions = {}
    for index, side in enumerate(mesh.SIDES):
        region = "SGC_" + side
        regions[region] = measure([qso[side], lrg[side]], coverage[side], lrg_data[side],
                                  [table[index] for table, _ in plans], targets,
                                  archive["regions"][region], baseline[region]["96"], index)
    return dict(seed=SEED, groups=GROUPS, terms=TERMS, regions=regions,
                parent_sha256=radial.digest(archive_path.read_bytes()),
                baseline_sha256=radial.digest(baseline_path.read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "baseline", "archive", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    receipt = run(args.root.resolve(), args.manifest, args.baseline, args.archive)
    args.output.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
