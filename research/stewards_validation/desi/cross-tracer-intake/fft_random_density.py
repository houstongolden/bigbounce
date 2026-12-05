"""Test how thinning the same random catalog changes the two ordered cross spectra."""

import argparse
import json
from pathlib import Path

import numpy as np

from fft_closure import bind_inputs, load_catalog, measure

HERE = Path(__file__).resolve().parent


def run(catalogs):
    parent_file = HERE / "fft-closure-results.json"
    reference = json.loads(parent_file.read_text())["regions"]["NGC_low_96"]
    manifest, paths = bind_inputs(catalogs)
    p, w = load_catalog(paths["NGC"]["tracer"], "low")
    r, rw = load_catalog(paths["NGC"]["random"], "low")
    baseline_ab, baseline_ba = map(np.asarray, (reference["ordered_cross_raw"][key] for key in ("ab", "ba")))
    baseline_order = baseline_ab[1] - baseline_ba[1]
    scale = np.max(np.abs(reference["raw_parent"][1]))
    cases = []
    weighted_change = np.zeros_like(baseline_order)
    total_weight = rw.sum()
    for offset in (0, 1):
        kept, weights = r[offset::2].copy(), rw[offset::2].copy()
        a = (p[::2].copy(), w[::2].copy(), kept, weights)
        b = (p[1::2].copy(), w[1::2].copy(), kept, weights)
        forward, reverse = (measure(first, second, 96) for first, second in ((a, b), (b, a)))
        np.testing.assert_allclose(forward.k, reference["k"], rtol=0, atol=0)
        np.testing.assert_array_equal(forward.nmodes, reference["nmodes"])
        ab, ba = (f.get_power(remove_shotnoise=False, divide_wnorm=False).real for f in (forward, reverse))
        np.testing.assert_allclose(ab[0], ba[0], rtol=1e-10, atol=1e-10)
        noise = 2 * a[1].sum() * b[1].sum() * np.dot(weights, weights) / weights.sum() ** 2
        change = ab[1] - ba[1] - baseline_order
        weight_fraction = float(weights.sum() / total_weight)
        weighted_change += weight_fraction * change
        cases.append(dict(split=offset, random_count=len(kept),
                          random_weight_fraction=weight_fraction,
                          shared_random_noise_ratio=float(noise / reference["predicted_shared_random_noise"]),
                          monopole_change_raw=(ab[0] - baseline_ab[0]).tolist(),
                          ordering_change_relative_to_full_parent=(change / scale).tolist()))
    residual = float(np.max(np.abs(weighted_change)) / scale)
    assert residual < 1e-9
    return dict(mock=manifest["realization"], full_random_count=len(r), k=reference["k"], cases=cases,
                weighted_ordering_closure_relative_to_parent=residual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve()), indent=2, allow_nan=False))
