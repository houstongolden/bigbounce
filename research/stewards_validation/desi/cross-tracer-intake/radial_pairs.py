"""Separate a tagged, same-angle DESI random pair term from zero-lag noise."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre, spherical_jn

from qso_overlap import bind_inputs
from catalog_reduction import EDGES, load_catalog

BOX = 9000
SAMPLE = 1024
SEED = 319850


def modes():
    fundamental = 2 * np.pi / BOX
    half_width = int(np.ceil(EDGES[-1] / fundamental))
    side = np.arange(-half_width, half_width + 1)
    xyz = np.stack(np.meshgrid(side, side, side, indexing="ij"), axis=-1).reshape(-1, 3)
    norms_squared = (xyz ** 2).sum(axis=1)
    lengths = fundamental * np.sqrt(norms_squared)
    bins = np.searchsorted(EDGES, lengths, side="right") - 1
    # Both even multipoles are invariant under k -> -k.
    half = (xyz[:, 0] > 0) | ((xyz[:, 0] == 0) & (xyz[:, 1] > 0)) | (
        (xyz[:, 0] == 0) & (xyz[:, 1] == 0) & (xyz[:, 2] > 0))
    keep = (bins >= 0) & (bins < len(EDGES) - 1) & half
    vectors = fundamental * xyz[keep]
    return vectors, lengths[keep], norms_squared[keep], bins[keep]


def continuum(lengths, distances, weights):
    kd = lengths[:, None] * distances
    return np.column_stack((spherical_jn(0, kd) @ weights, -5 * spherical_jn(2, kd) @ weights))


def quadrature_check(k_means, distances, weights):
    nodes, quadrature_weights = roots_legendre(96)
    legendre_two = (3 * nodes ** 2 - 1) / 2
    values = []
    for k in k_means:
        integral = weights @ np.cos(k * distances[:, None] * nodes)
        values.append([integral @ quadrature_weights / 2, 5 * integral @ (quadrature_weights * legendre_two) / 2])
    error = float(np.max(np.abs(np.array(values) - continuum(k_means, distances, weights))))
    assert error < 1e-11
    return error


def lattice_pair_sum(vectors, lengths, bins, count, a, b, directions_a, directions_b, weights):
    totals = np.zeros((3, len(count)))
    for start in range(0, len(vectors), 512):
        batch = slice(start, start + 512)
        k = vectors[batch]
        unit_k = k / lengths[batch, None]
        forward_mu = unit_k @ directions_a.T
        reverse_mu = unit_k @ directions_b.T
        weighted_phase = np.cos(k @ (b - a).T) * weights
        samples = (weighted_phase.sum(axis=1),
                   (weighted_phase * (3 * forward_mu ** 2 - 1)).sum(axis=1) * 2.5,
                   (weighted_phase * (3 * reverse_mu ** 2 - 1)).sum(axis=1) * 2.5)
        for target, sample in zip(totals, samples):
            target += np.bincount(bins[batch], sample, minlength=len(count))
    return (totals / count).T


def run(directory):
    manifest, files = bind_inputs(directory)
    position, weight = load_catalog(files["NGC"]["random"], "low")
    shared_class = np.arange(1, len(weight), 4)
    chosen = np.sort(np.random.default_rng(SEED).choice(shared_class, SAMPLE, replace=False))
    a = position[chosen]
    radius = np.linalg.norm(a, axis=1)
    direction = a / radius[:, None]
    products = weight[chosen] ** 2 * (0.8 + 0.1 * (chosen % 5))
    weights = products / products.sum()

    vectors, lengths, norms_squared, bins = modes()
    count = np.bincount(bins)
    k_means = np.bincount(bins, lengths) / count
    unique_squared, first_indices, inverse, multiplicity = np.unique(
        norms_squared, return_index=True, return_inverse=True, return_counts=True)
    unique_lengths = (2 * np.pi / BOX) * np.sqrt(unique_squared)
    unique_bins = bins[first_indices]
    assert np.array_equal(unique_bins[inverse], bins)

    cases = {}
    for name, radii in (("coincident", radius), ("offset_50", radius + 50), ("offset_150", radius + 150),
                        ("cyclic_reassignment", np.roll(radius, 1))):
        b = direction * radii[:, None]
        if name == "coincident":
            b = a.copy()
        distances = np.abs(radii - radius)
        theoretical = continuum(unique_lengths, distances, weights)
        shell = np.column_stack([
            np.bincount(unique_bins, theoretical[:, l] * multiplicity, minlength=len(count)) / count
            for l in range(2)
        ])
        exact = lattice_pair_sum(vectors, lengths, bins, count, a, b, direction,
                                 b / np.linalg.norm(b, axis=1)[:, None], weights)
        ordered_error = float(np.max(np.abs(exact[:, 1] - exact[:, 2])))
        assert ordered_error < 1e-11
        if name == "coincident":
            np.testing.assert_allclose(exact[:, 0], 1, rtol=0, atol=1e-11)
            np.testing.assert_allclose(exact[:, 1:], 0, rtol=0, atol=1e-11)

        cases[name] = dict(
            distance_quantiles=np.percentile(distances, [0, 25, 50, 75, 100]).tolist(),
            lattice_multipoles_ab=exact[:, :2].tolist(), continuum_bin_average=shell.tolist(),
            quadrature_max_absolute_difference=quadrature_check(k_means, distances, weights),
            max_ordering_difference=ordered_error,
            max_monopole_departure_from_white=float(np.max(np.abs(exact[:, 0] - 1))),
            max_abs_quadrupole=float(np.max(np.abs(exact[:, 1]))),
            max_lattice_vs_continuum_difference=np.max(np.abs(exact[:, :2] - shell), axis=0).tolist(),
        )

    return dict(mock=manifest["realization"], inputs=manifest["caps"]["NGC"],
                selection="NGC_low", sampled_pairs=SAMPLE, selection_seed=SEED,
                zero_lag_weight_sum=float(products.sum()), box_hinv_mpc=BOX, edges=EDGES.tolist(),
                k=k_means.tolist(), full_lattice_modes=(2 * count).tolist(), cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve()), indent=2, allow_nan=False))
