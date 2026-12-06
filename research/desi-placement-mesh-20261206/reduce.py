"""Compare the archived raw mesh responses in common 96-grid peak units."""
import argparse
import itertools
import json
import math
from pathlib import Path

SIZES = ("96", "128", "192")
LABELS = ("128-96", "192-128", "192-96")
PAIRS = (("128", "96"), ("192", "128"), ("192", "96"))
TERMS = ("qso_only", "lrg_only", "interaction", "both")
TOLERANCE = .005


def validate_lattice(row):
    # Enumerate complete physical +/- Fourier modes without an FFT grid.
    edges = [x / 1000 for x in range(2, 21, 2)]
    assert edges[-1] < math.pi * 96 / 9000
    k_factor = 2 * math.pi / 9000
    bound = math.floor(edges[-1] / k_factor)
    for low, high, expected_count, expected_mean in zip(
            edges[:-1], edges[1:], row["mode_counts"], row["k"], strict=True):
        radii = [k_factor * math.sqrt(i*i + j*j + k*k)
                 for i, j, k in itertools.product(range(-bound, bound+1), repeat=3)
                 if low <= k_factor * math.sqrt(i*i+j*j+k*k) < high]
        assert len(radii) == expected_count
        assert abs(math.fsum(radii) / len(radii) - expected_mean) < 5e-15


def rms(values):
    return math.sqrt(math.fsum(x*x for x in values) / len(values))


def metric(draws, tolerance=None):
    peaks = [max(map(abs, values)) for values in zip(*draws, strict=True)]
    rms_by_bin = [rms(values) for values in zip(*draws, strict=True)]
    flat = [abs(value) for sweep in draws for value in sweep]
    result = dict(maximum=max(peaks), peak_rms=max(rms_by_bin), rms_by_bin=rms_by_bin,
                  maxima_by_bin=peaks, cells=len(flat))
    if tolerance is not None:
        result["within_tolerance"] = sum(x <= tolerance for x in flat)
    return result


def scaled(mesh, term, scale):
    return [[item / scale for item in record[term]] for record in mesh["draws"]]


def summarize(document):
    output = {}
    assert document["mesh_sizes"] == [96, 128, 192] and document["draws"] == 8
    assert len(document["regions"]) == 4
    validate_lattice(next(iter(document["regions"].values()))["96"])
    for label, meshes in document["regions"].items():
        assert set(meshes) == set(SIZES)
        base = meshes["96"]
        scale = base["baseline_peak"]
        assert scale > 0
        absolute, relative = {}, {}
        for size, mesh in meshes.items():
            assert mesh["mode_counts"] == base["mode_counts"]
            assert all(abs(x-y) < 5e-15 for x, y in zip(mesh["k"], base["k"], strict=True))
            assert mesh["alpha"] == base["alpha"]
            assert len(mesh["draws"]) == 8
            assert mesh["baseline_peak_normalized_error"] < 1e-9
            for sample, original in zip(mesh["draws"], base["draws"], strict=True):
                assert sample["permutation_sha256"] == original["permutation_sha256"]
                for qso, lrg, both, value in zip(*(sample[x] for x in TERMS), strict=True):
                    assert abs((qso + lrg + both - value) / scale) < 1e-10
            absolute[size] = {term: metric(scaled(mesh, term, scale)) for term in TERMS}
        for name, (a, b) in zip(LABELS, PAIRS, strict=True):
            relative[name] = {
                term: metric([[x-y for x,y in zip(high,low,strict=True)]
                              for high,low in zip(scaled(meshes[a],term,scale),
                                                  scaled(meshes[b],term,scale),strict=True)], TOLERANCE)
                for term in TERMS
            }
            relative[name]["unperturbed_maximum"] = max(
                abs((hi-lo) / scale) for hi,lo in zip(
                    meshes[a]["baseline_raw"],meshes[b]["baseline_raw"],strict=True)
            )
        output[label] = dict(k=base["k"], original_peak=scale, amplitude=absolute, paired=relative)
    aggregate = {}
    for label in LABELS:
        values = [region["paired"][label]["both"] for region in output.values()]
        aggregate[label] = dict(maximum=max(x["maximum"] for x in values),
                                within_tolerance=sum(x["within_tolerance"] for x in values),
                                cells=sum(x["cells"] for x in values))
    return dict(tolerance=TOLERANCE, regions=output, aggregate=aggregate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summary = summarize(json.loads(args.input.read_text()))
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
