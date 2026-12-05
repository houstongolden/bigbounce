"""Compute a paired Fourier control from the released development QSO catalog."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fit-dev"))
from catalog_reduction import GRID, CHI

EDGES = np.arange(.006, .0201, .002)
BOX = 9000
ZERO = np.zeros((1, 3))
SEED = 641093


def modes():
    limit = int(np.ceil(EDGES[-1] * BOX / (2 * np.pi)))
    n = np.indices((2 * limit + 1,) * 3).reshape(3, -1).T - limit
    # Keep one integer vector from each real-field conjugate pair.
    first_half = (n[:, 0] > 0) | ((n[:, 0] == 0) & (n[:, 1] > 0)) | (
        (n[:, 0] == n[:, 1]) & (n[:, 0] == 0) & (n[:, 2] > 0))
    vectors = n[first_half]
    radius = np.linalg.norm(vectors, axis=1) * (2 * np.pi / BOX)
    rng = np.random.default_rng(SEED)
    return np.vstack([vectors[rng.choice(np.flatnonzero((left <= radius) & (radius < right)), 8, replace=False)]
                      for left, right in zip(EDGES[:-1], EDGES[1:])])


def bind_inputs(root):
    manifest_file = HERE.parent / "manifest-estimator/mock1.manifest.json"
    manifest = json.loads(manifest_file.read_text())
    assert manifest["realization"] == "mock1"
    result = {}
    for cap, entries in manifest["caps"].items():
        result[cap] = {}
        for role, entry in entries.items():
            target = root / entry["path"]
            assert target.parent == root and target.resolve() == target
            with target.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            if digest != entry["sha256"]:
                raise ValueError("Catalog differs from the committed released mock-1 input")
            result[cap][role] = target
    return manifest, result


def catalog_fields(path, wavevectors):
    # Leading modes are zero, one conjugate partner, then the sampled vectors.
    fields = np.zeros((2, 3, len(wavevectors)), dtype=complex)
    counts = np.zeros((2, 3), dtype=np.int64)
    squared = np.zeros((2, 3))
    with fits.open(path, memmap=True) as hdu:
        table = hdu[1].data
        for start in range(0, len(table), 32768):
            part = table[start:start+32768]
            z = part["Z"]
            good = (z > .8) & (z < 2.1)
            z = z[good]
            sky = SkyCoord(part["RA"][good], part["DEC"][good], unit="deg")
            pos = np.interp(z, GRID, CHI)[:, None] * sky.cartesian.xyz.value.T
            weights = part["WEIGHT"][good].astype(float) * part["WEIGHT_FKP"][good].astype(float)
            assert np.isfinite(weights).all()
            high = np.abs(sky.galactic.b.degree) > 40
            near = z < 1.1
            phasors = np.exp(1j * (pos @ wavevectors.T))
            weighted = weights[:, None] * phasors
            for i, lat in enumerate((~high, high)):
                for j, keep in enumerate((lat & near, lat & ~near, lat)):
                    counts[i, j] += keep.sum()
                    squared[i, j] += np.square(weights[keep]).sum()
                    fields[i, j] += weighted[keep].sum(axis=0)
    np.testing.assert_equal(counts[:, :2].sum(axis=1), counts[:, 2])
    np.testing.assert_allclose(fields[:, :2].sum(axis=1), fields[:, 2], atol=1e-6, rtol=1e-10)
    np.testing.assert_allclose(fields[:, :, 1], fields[:, :, 2].conj(), atol=1e-10, rtol=0)
    return fields, counts, squared


def info(count, field, squared):
    w = float(field[0].real)
    return {"objects": int(count), "sum_weights": w, "effective_objects": w**2 / float(squared)}


def coherence(a, b):
    return float(np.vdot(b, a).real / (np.linalg.norm(a) * np.linalg.norm(b)))


def run(root):
    manifest, files = bind_inputs(root)
    integers = modes()
    vectors = 2 * np.pi / BOX * np.vstack((ZERO, -integers[0], integers))
    receipts = {}
    for cap, paths in files.items():
        data, d_count, d_sq = catalog_fields(paths["tracer"], vectors)
        random, r_count, r_sq = catalog_fields(paths["random"], vectors)
        # Each band subtracts its own normalized random selection.
        fields = data / data[:, :, :1] - random / random[:, :, :1]
        np.testing.assert_allclose(fields[:, :, 0], 0, atol=1e-14, rtol=0)
        np.testing.assert_allclose(fields[:, :, 1], fields[:, :, 2].conj(), atol=1e-13, rtol=0)
        for i, side in enumerate(("low", "high")):
            # Subtracting separately normalized randoms generally does not
            # commute with combining the two redshift blocks.
            f_d = data[i, 0, 0].real / data[i, 2, 0].real
            f_r = random[i, 0, 0].real / random[i, 2, 0].real
            correction = (f_d-f_r) * (random[i, 0]/random[i, 0, 0] - random[i, 1]/random[i, 1, 0])
            reconstructed = f_d * fields[i, 0] + (1-f_d) * fields[i, 1] + correction
            np.testing.assert_allclose(fields[i, 2], reconstructed, atol=1e-12, rtol=0)
            a, b = fields[i, :2, 2:].reshape(2, -1, 8)
            correlations = [coherence(x, y) for x, y in zip(a, b)]
            np.testing.assert_allclose(correlations, [coherence(y, x) for x, y in zip(a, b)], atol=1e-14, rtol=0)
            np.testing.assert_allclose([coherence(x, x) for x in a], 1, atol=1e-14, rtol=0)
            assert max(map(abs, correlations)) <= 1 + 1e-14
            receipts[f"{cap}_{side}"] = {
                "data_weight_fraction_in_overlap": f_d,
                "random_weight_fraction_in_overlap": f_r,
                "near_and_far_tracer": [info(d_count[i, j], data[i, j], d_sq[i, j]) for j in range(2)],
                "near_and_far_random": [info(r_count[i, j], random[i, j], r_sq[i, j]) for j in range(2)],
                "near_far_real_coherence": correlations,
                "largest_full_redshift_reconstruction_residual": float(np.max(np.abs(fields[i, 2]-reconstructed))),
            }
    return {"realization": manifest["realization"], "input_digests": manifest["caps"],
            "integer_modes": integers.tolist(), "k_edges": EDGES.tolist(), "receipts": receipts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve()), indent=2, allow_nan=False))
