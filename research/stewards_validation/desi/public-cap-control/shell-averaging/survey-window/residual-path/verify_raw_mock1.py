"""Compare a rebuilt public mock 1 package with the frozen development outputs."""
import argparse
import io
import json
from pathlib import Path

from replay_package import CAPS, ESTIMATOR, SIDES, decode, model, np
from covariance_package import read_bound

HERE = Path(__file__).resolve().parent


def verify(package, result_path):
    manifest_file = package / "manifest.json"
    manifest = decode(manifest_file.read_bytes())
    result = decode(result_path.read_bytes())
    assert (result["realization"], result["purpose"]) == ("mock1", "development")
    assert result["manifest_sha256"] == model.sha(manifest_file)
    assert result["covariance_sha256"] == manifest["covariance"]["sha256"]
    bandpowers = read_bound(package, manifest["bandpowers"])
    assert bandpowers == (ESTIMATOR / "mock1-native-bandpowers.json").read_bytes()
    reference = decode((HERE / "covariance-influence.json").read_bytes())
    assert result["covariance_sha256"] == reference["covariance_sha256"]
    cells = {}
    for cap in CAPS:
        for side in SIDES:
            cell = f"{cap}_{side}"
            label = f"window-mock1-{cap}-{side}"
            refs = manifest["windows"][cell]
            saved_matrix, kin, kout, digest = model.kernel(label)
            with np.load(io.BytesIO(read_bound(package, refs["operator"])), allow_pickle=False) as op:
                np.testing.assert_array_equal(kin, op["kin"])
                np.testing.assert_array_equal(kout, op["kout"])
                matrix_error = np.linalg.norm(op["matrix_in_by_out"] - saved_matrix) / np.linalg.norm(saved_matrix)
                assert matrix_error < 1e-9
            with (
                np.load(HERE.parent / (label + ".npz"), allow_pickle=False) as frozen,
                np.load(io.BytesIO(read_bound(package, refs["geometry"])), allow_pickle=False) as generated,
            ):
                assert set(frozen.files) == set(generated.files)
                for key in frozen.files:
                    np.testing.assert_allclose(generated[key], frozen[key], atol=1e-9, rtol=1e-9)
            cells[cell] = dict(reference_sha256=digest, generated_sha256=refs["operator"]["sha256"],
                               relative_frobenius_error=float(matrix_error))
    rows = []
    for fit in result["fits"]:
        frozen = next(r for r in reference["fits"] if r["weighting"] == "synthetic" and r["excluded"] == fit["excluded"])
        diffs = [abs(fit["contrasts"][method][state] - frozen["contrasts"][method][state])
                 for method in ("centered", "averaged") for state in ("noiseless", "measured")]
        coordinate_delta = max(abs(fit["per_coordinate"][k] - v) for k, v in frozen["per_coordinate"].items())
        assert max(diffs) < 1e-4 and coordinate_delta < 1e-4
        rows.append(dict(excluded=fit["excluded"], max_abs_fit_difference=max(diffs),
                         max_abs_coordinate_difference=coordinate_delta, derivative=fit["derivative"]))
    assert [r["excluded"] for r in rows] == [0, 1]
    return dict(status="verified public mock 1", native_powers_equal=72,
                manifest_sha256=result["manifest_sha256"], windows=cells, covariance_fits=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("replay_result", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.package, args.replay_result), indent=2, allow_nan=False))
