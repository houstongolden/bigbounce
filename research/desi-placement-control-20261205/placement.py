"""Measure a fixed-geometry cross-monopole response to random tuple placement."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path

from astropy.coordinates import SkyCoord
from astropy.io import fits
from mpi4py import MPI
import numpy as np

from lrg_qso_catalog_injection import field_values, mesh_at_objects
from lrg_qso_gaussian_injection import forward, geometry
from paired_fits_intake import CHI, GRID, bind_lrg, read_selection
from qso_overlap import bind_inputs

TRACERS = ("QSO", "LRG")
CAPS = ("NGC", "SGC")
SIDES = ("low", "high")
SEED = 20261206
DRAWS = 8
SIZE = 96


@dataclass
class Randoms:
    unit: np.ndarray
    z: np.ndarray
    weights: np.ndarray
    strata: np.ndarray

    def permute(self, rng):
        order = np.arange(len(self.z))
        for code in np.unique(self.strata):
            group = np.flatnonzero(self.strata == code)
            order[group] = rng.permutation(group)
        assert np.array_equal(self.strata[order], self.strata)
        assert np.array_equal(np.sort(order), np.arange(len(order)))
        return order

    def paint(self, order, alpha):
        positions = self.unit * np.interp(self.z[order], GRID, CHI)[:, None]
        return field_values(mesh_at_objects(positions, self.weights[order] * alpha, SIZE))


def read_randoms(path):
    pieces = {side: [] for side in SIDES}
    with fits.open(path, memmap=True) as hdus:
        table = hdus[1].data
        for start in range(0, len(table), 200_000):
            block = table[start:start+200_000]
            use = (block["Z"] > .8) & (block["Z"] < 1.1)
            z = block["Z"][use]
            sky = SkyCoord(block["RA"][use], block["DEC"][use], unit="deg")
            unit = sky.cartesian.xyz.value.T.copy()
            high = np.abs(sky.galactic.b.deg) > 40
            weights = block["WEIGHT"][use].astype(float) * block["WEIGHT_FKP"][use].astype(float)
            phot = block["PHOTSYS"][use]
            tiles = block["NTILE"][use].astype(np.int64)
            strata = np.rec.fromarrays([phot, tiles], names=["phot", "tiles"])
            assert np.isfinite(weights).all() and (weights >= 0).all()
            for side, which in (("low", ~high), ("high", high)):
                pieces[side].append((unit[which], z[which], weights[which], strata[which]))
    result = {}
    for side, chunks in pieces.items():
        unit, z, weights, strata = (np.concatenate(x) for x in zip(*chunks))
        result[side] = Randoms(unit, z, weights, np.unique(strata, return_inverse=True)[1])
    return result


def measure(data_rows, all_randoms, reference, cap_index, side_index):
    _, compensation, _, _, shell, modes, k = geometry(SIZE)
    np.testing.assert_array_equal(modes, reference["mode_counts"])
    np.testing.assert_allclose(k, reference["k"], rtol=1e-13)
    norm = reference["normalization"]
    wanted = np.array(reference["raw_real"][0])
    scale = np.max(np.abs(wanted))
    data_modes = []
    baseline_random_modes = []
    alphas = []
    for data, randoms in zip(data_rows, all_randoms):
        coords = data.coordinates
        sky = SkyCoord(coords[:, 0], coords[:, 1], unit="deg")
        xyz = sky.cartesian.xyz.value.T * np.interp(coords[:, 2], GRID, CHI)[:, None]
        alpha = data.weights.sum() / randoms.weights.sum()
        alphas.append(alpha)
        data_modes.append(forward(field_values(mesh_at_objects(xyz, data.weights, SIZE))))
        baseline_random_modes.append(forward(randoms.paint(np.arange(len(randoms.z)), alpha)))

    def cross(qso, lrg):
        return shell(qso * lrg.conj() * compensation)

    base_qso, base_lrg = [x - y for x, y in zip(data_modes, baseline_random_modes)]
    baseline = cross(base_qso, base_lrg)
    error = float(np.max(np.abs(baseline - wanted)) / scale)
    assert error < 1e-9, (baseline.tolist(), wanted.tolist(), error)
    results = []
    for draw in range(DRAWS):
        offsets = []
        unchanged = []
        for tracer_index, (randoms, alpha, random_base) in enumerate(
                zip(all_randoms, alphas, baseline_random_modes)):
            rng = np.random.default_rng(np.random.SeedSequence([SEED, cap_index, side_index, draw, tracer_index]))
            order = randoms.permute(rng)
            changed = int(np.count_nonzero(order != np.arange(len(order))))
            offsets.append(random_base - forward(randoms.paint(order, alpha)))
            unchanged.append(len(order) - changed)
        dq, dl = offsets
        q_change = cross(dq, base_lrg)
        l_change = cross(base_qso, dl)
        joint = cross(dq, dl)
        both_direct = cross(base_qso + dq, base_lrg + dl)
        closure = float(np.max(np.abs(both_direct - baseline - q_change - l_change - joint)) / scale)
        assert closure < 1e-10
        results.append(dict(qso_only=q_change.tolist(), lrg_only=l_change.tolist(), interaction=joint.tolist(),
                            both=(both_direct - baseline).tolist(), closure_relative_to_baseline_peak=closure,
                            unchanged_tuple_permutation_positions=unchanged))
    shifts = np.array([entry["both"] for entry in results]) / scale
    interactions = np.array([entry["interaction"] for entry in results]) / scale
    return dict(k=k.tolist(), mode_counts=modes.tolist(), native_normalization=norm,
                baseline_raw=baseline.tolist(), baseline_peak=float(scale), baseline_peak_normalized_error=error,
                alpha=alphas, random_counts=[len(x.z) for x in all_randoms], draws=results,
                both_rms_relative_to_baseline_peak=np.sqrt(np.mean(shifts**2, axis=0)).tolist(),
                both_max_relative_to_baseline_peak=np.max(np.abs(shifts), axis=0).tolist(),
                interaction_rms_relative_to_baseline_peak=np.sqrt(np.mean(interactions**2, axis=0)).tolist())


def run(root, manifest, archive):
    assert MPI.COMM_WORLD.size == 1
    qso, qpaths = bind_inputs(root)
    lrg, lpaths = bind_lrg(root, manifest)
    native = json.loads(archive.read_text())
    results = {}
    for cap_index, cap in enumerate(CAPS):
        paths = [p[cap] for p in (qpaths, lpaths)]
        data = [read_selection(p["tracer"]) for p in paths]
        randoms = [read_randoms(p["random"]) for p in paths]
        for side_index, side in enumerate(SIDES):
            name = f"{cap}_{side}_{SIZE}"
            results[name] = measure([x[side] for x in data], [x[side] for x in randoms],
                                    native["regions"][name]["spectra"]["qso_lrg"], cap_index, side_index)
            print(f"Verified {name}", flush=True)
    return dict(realization="public EZmock dark v1 FFA mock1", seed=SEED, draws=DRAWS, tracers=TRACERS,
                qso_inputs=qso["caps"], lrg_inputs=lrg, regions=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("lrg_manifest", type=Path)
    parser.add_argument("native_archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = run(args.root.resolve(), args.lrg_manifest, args.native_archive)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
