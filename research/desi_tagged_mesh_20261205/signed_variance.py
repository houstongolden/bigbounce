"""Estimate sign-probe variance on the full SGC-low shared pair list."""
import argparse
import hashlib
import json
from pathlib import Path

from astropy.coordinates import SkyCoord
import numpy as np

from measure_mesh import NATIVE_SHA256, native
from paired_fits_intake import CHI, GRID, bind_lrg, read_selection
from qso_overlap import bind_inputs

SEED, DRAWS = 2026120504, 32


def report(rows, scale):
    values = np.asarray(rows) * scale[:, None]
    sd = values.std(axis=0, ddof=1)
    return {"mean_relative_to_peak": values.mean(axis=0).tolist(),
            "one_se_relative_to_peak": (sd / np.sqrt(DRAWS)).tolist(),
            "worst_quadrupole_one_se_relative_to_peak": float(sd[1].max()/np.sqrt(DRAWS)),
            "estimated_draws_for_worst_quadrupole_one_se_below_0p01_percentage_points":
                int(np.ceil((sd[1].max()/0.0001)**2))}


def run(root, manifest, native_receipt):
    raw = native_receipt.read_bytes()
    if hashlib.sha256(raw).hexdigest() != NATIVE_SHA256:
        raise ValueError("Native reference differs")
    reference = json.loads(raw)
    identity = reference["intake"]["SGC"]["low"]
    spectra = reference["regions"]["SGC_low_96"]["spectra"]
    _, qso_paths = bind_inputs(root)
    _, lrg_paths = bind_lrg(root, manifest)
    qso, lrg = [read_selection(paths["SGC"]["random"])["low"] for paths in (qso_paths,lrg_paths)]
    _, i, j = np.intersect1d(qso.ids, lrg.ids, assume_unique=True, return_indices=True)
    a, b = qso.coordinates[i], lrg.coordinates[j]
    assert np.array_equal(a[:, :2], b[:, :2]) and (a[:,2] != b[:,2]).all()
    assert len(i) == identity["random"]["same_angle_shifted_redshift"]
    wa, wb = qso.weights[i], lrg.weights[j]
    np.testing.assert_allclose(np.dot(wa,wb),identity["random"]["weight_product_shifted_redshift"],rtol=1e-13)
    dirs = SkyCoord(a[:,0],a[:,1],unit="deg").cartesian.xyz.value.T
    x, y = [dirs * np.interp(rows[:,2],GRID,CHI)[:,None] for rows in (a,b)]
    rng = np.random.default_rng(SEED)
    ab, ba = [], []
    for _ in range(DRAWS):
        sign = 2*rng.integers(0,2,size=len(x),dtype=np.int8)-1
        for first, second, wf, ws, key, output in (
            (x,y,wa,wb,"qso_lrg",ab), (y,x,wb,wa,"lrg_qso",ba),
        ):
            power, modes, counts = native(first, second, wf*sign, ws*sign)
            np.testing.assert_array_equal(counts,spectra[key]["mode_counts"])
            np.testing.assert_allclose(modes,spectra[key]["k"],rtol=1e-12)
            output.append(power)
    peak = np.max(np.abs([spectra[k]["raw_real"] for k in ("qso_lrg","lrg_qso")]),axis=(0,2))
    scaling = np.prod(identity["alpha"])/peak
    return {"region":"SGC_low_96","pairs":len(x),"draws":DRAWS,"seed":SEED,
            "qso_lrg":report(ab,scaling),"lrg_qso":report(ba,scaling),
            "order_difference":report(np.asarray(ab)-np.asarray(ba),scaling)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalog", "lrg_manifest", "native_receipt", "output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    result = run(args.catalog,args.lrg_manifest,args.native_receipt)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
