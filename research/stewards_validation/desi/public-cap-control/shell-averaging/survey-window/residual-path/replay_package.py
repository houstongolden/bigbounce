"""Replay the frozen covariance diagnostic from a checksum-pinned local package."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from covariance_influence import ESTIMATOR, METHODS, SIDES, compare, grid_modes, model, np
from calculate import project_window
from covariance_package import ORDER, load, read_bound, vector_hash
from estimate import POLICY, publish, unique
from native_rows import ACQUISITION, ROW

CAPS = ("NGC", "SGC")
KINDS = ("development", "custody")


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def bound_inputs(manifest, raw):
    spec = decode(raw)
    cells = [f"{cap}_{side}" for side in SIDES for cap in CAPS]
    if (set(spec) != {"version", "purpose", "bandpowers", "covariance", "windows"}
        or spec["version"] != "desi-shell-replay/v1" or spec["purpose"] not in KINDS
        or set(spec["windows"]) != set(cells)):
        raise ValueError("unexpected shell replay manifest")
    root = manifest.parent
    row = decode(read_bound(root, spec["bandpowers"]))
    values = np.asarray(row["values"], dtype=float)
    if (row["version"] != ROW or row["acquisition_sha256"] != ACQUISITION
        or row["measurement_policy_sha256"] != POLICY or row["coordinates"] != ORDER
        or values.shape != (len(ORDER),) or not np.isfinite(values).all()
        or row["vector_sha256"] != vector_hash(values)):
        raise ValueError("bandpower order, acquisition or hash mismatch")
    cov_meta = decode(read_bound(root, spec["covariance"]))
    if spec["purpose"] == "custody" and (
        cov_meta["training_kind"] != "development-mocks" or "native_training_rows" not in cov_meta
    ):
        raise ValueError("custody replay requires native independent covariance provenance")
    catalogs = row["catalog_sha256"]
    covariance, hashes = load(root, spec["covariance"], row["realization"],
                              [catalogs[cap]["tracer"] for cap in CAPS])
    if row["vector_sha256"] in hashes:
        raise ValueError("fit vector overlaps covariance training")
    acquisition = (ESTIMATOR / "native-acquisition.json").read_bytes()
    if hashlib.sha256(acquisition).hexdigest() != ACQUISITION:
        raise ValueError("native acquisition definition changed")
    windows = {}
    for side in SIDES:
        for cap in CAPS:
            cell = f"{cap}_{side}"
            refs = spec["windows"][cell]
            if set(refs) != {"geometry", "operator"}:
                raise ValueError("each window requires geometry and reference operator")
            geometry = read_bound(root, refs["geometry"])
            with np.load(io.BytesIO(read_bound(root, refs["operator"])), allow_pickle=False) as data:
                metadata = decode(data["metadata_json"].item())
                prefix = f"QSO_ffa_{cap}"
                expected = {prefix+"_clustering.dat.fits": catalogs[cap]["tracer"],
                            prefix+"_0_clustering.ran.fits": catalogs[cap]["random"]}
                expected_label = f"window-{row['realization']}-{cap}-{side}"
                if metadata["label"] != expected_label or metadata["source_sha256"] != expected:
                    raise ValueError(f"{cell} window label or source catalogs do not match")
                if (not np.array_equal(data["input_ell"], [0, 2, 4])
                    or not np.array_equal(data["output_ell"], [0, 2])):
                    raise ValueError(f"{cell} multipole order differs")
                arrays = tuple(data[k] for k in ("matrix_in_by_out", "kin", "kout", "output_nmodes"))
                if any(not np.isfinite(a).all() for a in arrays):
                    raise ValueError(f"{cell} includes nonfinite window data")
                windows[cell] = (geometry, *arrays)
    return spec, row, values, covariance, decode(acquisition), windows


def replay(manifest, raw, *, include_competing_minima=False):
    spec, row, values, covariance, policy, windows = bound_inputs(manifest, raw)
    # The original nine shell edges match catalog_reduction.py's scalar step.
    edges = policy["edge_start"] + policy["edge_step"] * np.arange(10)
    modes = grid_modes(policy["cube_side_Mpc_h"], edges)
    _, rate = model.background()
    full = {method: [] for method in METHODS}
    for side in SIDES:
        side_bases = []
        for cap in CAPS:
            q, archive, kin, kout, nmodes = windows[f"{cap}_{side}"]
            np.testing.assert_array_equal(nmodes, np.tile([len(m) for m in modes], (2, 1)))
            np.testing.assert_array_equal(kout[0], kout[1])
            coarse, exact, _, _ = project_window(io.BytesIO(q), archive, kin, kout, modes, rate)
            side_bases.append(dict(centered=coarse, averaged=exact))
        for method in METHODS:
            full[method].append(np.concatenate([v[method] for v in side_bases], axis=1))
    fits = []
    for cut in (0, 1):
        keep = np.tile(np.arange(len(modes)) >= cut, 4)
        joint = np.tile(keep, 2)
        bases = {method: [v[:, keep] for v in full[method]] for method in METHODS}
        result = compare(bases, values[joint], covariance[np.ix_(joint, joint)], np.asarray(ORDER)[joint],
                         include_competing_minima=include_competing_minima)
        fits.append(dict(excluded=cut, **result))
    return dict(purpose=spec["purpose"], realization=row["realization"], manifest_sha256=hashlib.sha256(raw).hexdigest(),
                covariance_sha256=spec["covariance"]["sha256"], fits=fits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--competing-minima", action="store_true")
    args = parser.parse_args()
    receipt = replay(args.manifest, args.manifest.read_bytes(), include_competing_minima=args.competing_minima)
    publish(args.output, (json.dumps(receipt, indent=2, allow_nan=False)+"\n").encode())
