"""Export the measured four-cell development matrices as standalone NumPy arrays."""
from pathlib import Path
import hashlib
import json

import numpy as np
from pypower import PowerSpectrumSmoothWindowMatrix

ROOT = Path(__file__).resolve().parent


def export(stamp):
    matrix = PowerSpectrumSmoothWindowMatrix.load(str(ROOT/(stamp+"-matrix.npy")))
    manifest = json.loads((ROOT/(stamp+".json")).read_text())
    kin, kout = np.stack(matrix.xin), np.stack(matrix.xout)
    rng = np.random.default_rng(13821)
    probe = rng.normal(size=kin.shape)
    native = np.stack(matrix.dot(probe,unpack=True))
    outfile = ROOT/(stamp+"-portable.npz")
    # The measured kernel is dense. Store all coefficients losslessly.
    np.savez_compressed(outfile,matrix_in_by_out=matrix.value,kin=kin,kout=kout,
        input_ell=[p.ell for p in matrix.projsin],output_ell=[p.ell for p in matrix.projsout],
        output_nmodes=np.stack(matrix.weightsout),metadata_json=json.dumps(manifest))
    with np.load(outfile,allow_pickle=False) as archive:
        np.testing.assert_array_equal(archive["kin"],kin)
        np.testing.assert_array_equal(archive["kout"],kout)
        np.testing.assert_array_equal(archive["input_ell"],manifest["ordered_input_ells"])
        np.testing.assert_array_equal(archive["output_ell"],manifest["ordered_output_ells"])
        np.testing.assert_array_equal(archive["output_nmodes"],matrix.weightsout)
        assert json.loads(archive["metadata_json"].item())==manifest
        np.testing.assert_array_equal(archive["matrix_in_by_out"],matrix.value)
        flattened = probe.ravel() @ archive["matrix_in_by_out"]
        np.testing.assert_allclose(flattened.reshape(kout.shape),native,rtol=2e-14,atol=1e-15)
    return dict(file=outfile.name,sha256=hashlib.sha256(outfile.read_bytes()).hexdigest(),
                bytes=outfile.stat().st_size,max_abs_dot_error=float(np.abs(flattened-native.ravel()).max()),
                elapsed_window_seconds=manifest["wall_seconds"],shape=matrix.value.shape)


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample",choices=("observed","mock1"),default="observed")
    args = parser.parse_args()
    sides = ("low","high","full") if args.sample == "mock1" else ("low","high")
    result = [export(f"window-{args.sample}-{cap}-{side}") for cap in ("NGC","SGC") for side in sides]
    filename = "windows-portable.json" if args.sample == "observed" else "windows-mock1-portable.json"
    (ROOT/filename).write_text(json.dumps(result,indent=2)+"\n")
