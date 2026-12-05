"""Reduce local DESI catalogs and produce matched window and bandpower inputs."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from replay_package import CAPS, KINDS, SIDES, bound_inputs, decode, np
from calculate import window_matrix
from anisotropic_window import measure_geometry
from catalog_reduction import reduce_catalogs
from covariance_package import load
from estimate import identity, inputs, publish
from native_rows import export, serialize

GEOMETRY_FIELDS = (
    "power_nonorm", "power_zero_nonorm", "power_direct_nonorm", "nmodes",
    "wnorm", "wnorm_ref", "shotnoise_nonorm",
)


def save(out, name, payload):
    publish(out / name, payload)
    return dict(path=name, sha256=hashlib.sha256(payload).hexdigest())


def numerical_archive(out, name, **arrays):
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return save(out, name, buffer.getvalue())


def build(catalog_manifest, root, covariance_file, purpose, output):
    raw = catalog_manifest.read_bytes()
    doc = decode(raw)
    if doc["version"] != "two-cap-local/v1":
        raise ValueError("window generation needs a covariance-free catalog manifest")
    name, files, states = inputs(catalog_manifest, root, doc)
    covariance_raw = covariance_file.read_bytes()
    covariance_doc = decode(covariance_raw)
    if purpose == "custody" and (
        covariance_doc["training_kind"] != "development-mocks" or "native_training_rows" not in covariance_doc
    ):
        raise ValueError("custody package needs native independent covariance provenance")
    covariance_ref = {
        "path": covariance_file.name,
        "sha256": hashlib.sha256(covariance_raw).hexdigest(),
    }
    load(covariance_file.parent, covariance_ref, name, [doc["caps"][cap]["tracer"]["sha256"] for cap in CAPS])
    output.mkdir()
    bands, windows = {}, {}
    for cap in CAPS:
        for side in SIDES:
            cell = f"{cap}_{side}"
            label = f"window-{name}-{cap}-{side}"

            def reduce_with_window(power, _data, _weights, randoms, random_weights):
                geometry, _, _, _ = measure_geometry(power, randoms, random_weights)
                matrix = window_matrix(geometry, power.k)
                for k in matrix.xout:
                    np.testing.assert_array_equal(k, power.k)
                metadata = {
                    "label": label,
                    "source_sha256": {files[cap, role].name: doc["caps"][cap][role]["sha256"]
                                      for role in ("tracer", "random")},
                }
                windows[cell] = {
                    "geometry": numerical_archive(
                        output, f"{cell}-geometry.npz",
                        edges=geometry.edges[0], modes=geometry.modes[0], boxsize=geometry.attrs["boxsize"],
                        projs=[(p.ell, p.wa_order) for p in geometry.projs],
                        **{key: getattr(geometry, key) for key in GEOMETRY_FIELDS},
                    ),
                    "operator": numerical_archive(
                        output, f"{cell}-operator.npz", matrix_in_by_out=matrix.value,
                        kin=np.stack(matrix.xin), kout=np.stack(matrix.xout),
                        input_ell=[p.ell for p in matrix.projsin], output_ell=[p.ell for p in matrix.projsout],
                        output_nmodes=np.tile(power.nmodes, (2, 1)), metadata_json=json.dumps(metadata),
                    ),
                }
                return {f"P{ell}": values.tolist() for ell, values in zip((0, 2), power.power.real, strict=True)}

            bands[cell] = reduce_catalogs(files[cap, "tracer"], files[cap, "random"], side,
                                          diagnostic=reduce_with_window)
    if any(identity(path) != state for path, state in states.items()):
        raise ValueError("catalog changed during reduction")
    bandpowers = save(output, "bandpowers.json", serialize(export(doc, raw, bands)))
    covariance = save(output, "covariance.json", covariance_raw)
    manifest = dict(version="desi-shell-replay/v1", purpose=purpose, bandpowers=bandpowers,
                    covariance=covariance, windows=windows)
    path = output / "manifest.json"
    receipt = serialize(manifest)
    bound_inputs(path, receipt)
    publish(path, receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_manifest", type=Path)
    parser.add_argument("catalog_root", type=Path)
    parser.add_argument("covariance_package", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--purpose", required=True, choices=KINDS)
    args = parser.parse_args()
    build(args.catalog_manifest, args.catalog_root, args.covariance_package, args.purpose,
          args.output_directory)
