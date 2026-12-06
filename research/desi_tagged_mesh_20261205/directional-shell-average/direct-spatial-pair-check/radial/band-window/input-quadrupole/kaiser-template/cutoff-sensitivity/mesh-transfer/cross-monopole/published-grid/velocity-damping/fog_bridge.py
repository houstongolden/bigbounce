"""Propagate the published DESI velocity-damping model through a fixed development mask."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import spherical_jn

from kaiser_cutoff import spectral_rule
from kaiser_monopole import MonopoleLookup
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, MAX_R, PILOT_SIZE,
    SEED, TEMPLATE_HASH, CubicSpline, eval_legendre, phases, reduce, reference_data,
    roots_legendre, setup, unit, weights,
)
from observable_geometry import BOX, EDGES, MESH, SparseModePower, dense_oracle, modes

SIGMAS = np.array([(0, 0), (0, 10), (5, 5), (6, 3), (10, 10)])
ELLS = np.arange(0, 17, 2)
QUANTITIES = (
    "anisotropic contribution", "change in anisotropy", "change in monopole",
    "change in total convolved power", "ell >= 6 contribution",
)


def angular_power(k, mu, sigmas, model):
    bias = np.asarray(model["bias_value"])
    grow = model["growth_f"] * mu**2
    k_mu = np.asarray(k)[:, None] * mu
    g = np.prod(1 + (k_mu[:, :, None, None] * sigmas)**2 / 2, axis=-1)
    return ((bias[0]+grow)*(bias[1]+grow))[None, :, None] / g


def coefficients(k, sigmas, model, order):
    mu, w = roots_legendre(order)
    basis = np.column_stack([eval_legendre(ell, mu) for ell in ELLS])
    return np.einsum("kms,ml->ksl", angular_power(k, mu, sigmas, model), basis*w[:, None]) * (2*ELLS+1)/2


def integral(radius, nodes, moments):
    phase = np.outer(radius, nodes)
    return np.stack([spherical_jn(ell, phase) @ moments[:, :, ell//2] for ell in ELLS], axis=-1)


def kernels(model, pk, max_radius):
    low_k, low_w = weights(model, 64)
    low_ref, low_w_ref = weights(model, 104)
    interp = CubicSpline(np.log(pk[:, 0]), np.log(pk[:, 1]), extrapolate=False)
    tail_k, tail_w = spectral_rule(interp, 192)
    tail_ref, tail_w_ref = spectral_rule(interp, 272)
    assert np.allclose(coefficients(np.array([.002, .02, .08]), SIGMAS[:1], model, 48)[:, 0, :3],
                       model["kaiser_coefficients"], rtol=0, atol=1e-12)
    assert np.max(np.abs(coefficients(np.array([.002, .02, .08]), SIGMAS, model, 48)
                         - coefficients(np.array([.002, .02, .08]), SIGMAS[:, ::-1], model, 48))) < 1e-14
    mu = np.linspace(-1, 1, 1003)
    basis = np.stack([eval_legendre(ell, mu) for ell in ELLS])
    grid_k = np.linspace(.002, .080, 53)
    expected = angular_power(grid_k, mu, SIGMAS, model)
    reconstructed = np.einsum("ksl,lm->kms", coefficients(grid_k, SIGMAS, model, 80), basis)
    angular_error = float(np.max(abs(expected-reconstructed)))
    angular_quadrature = float(np.max(abs(coefficients(grid_k, SIGMAS, model, 40)
                                          - coefficients(grid_k, SIGMAS, model, 80))))
    assert angular_error < 5e-8 and angular_quadrature < 3e-12

    radii = np.arange(0, max_radius+.25, .25)
    checks = np.r_[0., .001, .031, np.linspace(1.33, max_radius-.21, 348)]
    denominator = low_w[:9].sum() * model["kaiser_coefficients"][0]
    splines, errors = [], []
    for nk, nw, rk, rw in ((low_k[:9], low_w[:9], low_ref[:9], low_w_ref[:9]),
                           (tail_k, tail_w, tail_ref, tail_w_ref)):
        k, w, kr, wr = map(np.ravel, (nk, nw, rk, rw))
        # The experiments compare all models at one fixed undamped normalization.
        spectral = coefficients(k, SIGMAS, model, 40) * (w/denominator)[:, None, None]
        reference = coefficients(kr, SIGMAS, model, 80) * (wr/denominator)[:, None, None]
        undamped = np.zeros(len(ELLS))
        undamped[:3] = model["kaiser_coefficients"]
        spectral[:, 0, :] = undamped * (w/denominator)[:, None]
        reference[:, 0, :] = undamped * (wr/denominator)[:, None]
        table = np.concatenate([integral(r, k, spectral) for r in np.array_split(radii, 256)])
        spline = CubicSpline(radii, table, axis=0, extrapolate=False)
        error = float(np.max(abs(spline(checks) - integral(checks, kr, reference))))
        zero = float(np.max(abs(spline(0.)[:, 1:])))
        print(f"Independent radial and zero-separation checks: {error:.3e}, {zero:.3e}", flush=True)
        assert error < 5e-8 and zero < 1e-14, (error, zero)
        splines.append(spline)
        errors.append(error)
    return splines, dict(angular_truncation=angular_error, angular_quadrature=angular_quadrature,
                         independent_radial_max_abs=errors)


def evaluate(catalogue, angular, directory, output):
    raw = (directory/"kaiser-template.json").read_bytes()
    assert sha256(raw).hexdigest() == TEMPLATE_HASH
    model = json.loads(raw)
    pk = directory/"kaiser-class/run_00_pk.dat"
    assert sha256(pk.read_bytes()).hexdigest() == model["class_pk_sha256"]
    prior_raw = (directory/"observable-geometry.json").read_bytes()
    assert sha256(prior_raw).hexdigest() == "bf72c40637e29657e97e752d13da8b3ac3a57dab7bc80f56ed8774f8ed8f3e98"
    prior = json.loads(prior_raw)
    assert prior["template_sha256"] == TEMPLATE_HASH
    np.testing.assert_array_equal(prior["output_edges"], EDGES)
    for name, expected in (("pilot_pairs", PILOT_SIZE), ("validation_pairs", GROUPS*BATCH_SIZE), ("seed", SEED)):
        assert prior[name] == expected
    anchor, native, positions, w, peaks = setup(catalogue, angular)
    separation_bound = np.maximum(positions[0].max(0)-positions[1].min(0),
                                  positions[1].max(0)-positions[0].min(0))
    radius = float(np.ceil(np.linalg.norm(separation_bound)))
    assert radius <= MAX_R
    radial, checks = kernels(model, np.loadtxt(pk), radius)
    checks["radius_bound"] = radius
    print("Angular projection, tracer symmetry and radial quadrature passed.", flush=True)
    references, hashes = reference_data(directory, anchor, peaks)
    assert tuple(hashes[-2:]) == EXTRA_HASHES
    scale = w[0].sum()*w[1].sum()/native["normalization"]/peaks[1]
    prob = [z/z.sum() for z in w]
    lines = [unit(x) for x in positions]
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)

    def sample(seed, n):
        rng = np.random.default_rng(seed)
        ai, bi = [rng.choice(len(p), size=n, p=q) for p, q in zip(positions, prob, strict=True)]
        a, b = positions[0][ai], positions[1][bi]
        _, ctl = phases(a, b, lines[0][ai], lines[1][bi])
        r = np.linalg.norm(a-b, axis=1)
        direction = np.divide(a-b, r[:, None], out=np.zeros_like(a), where=r[:, None] > 0)
        cosine = np.einsum("ni,ni->n", direction, unit(a+b))
        basis = np.column_stack([(-1)**int(ell//2)*eval_legendre(ell, cosine) for ell in ELLS])
        low = radial[0](r)*basis[:, None, :]
        full = low + radial[1](r)*basis[:, None, :]
        values = np.stack((low, full), axis=2)
        anisotropy = values[..., 1:].sum(axis=-1)
        aniso_change = anisotropy - anisotropy[:, :1]
        mono = values[..., 0]
        mono_change = mono - mono[:, :1]
        targets = np.stack((anisotropy, aniso_change, mono_change,
                            aniso_change+mono_change, values[..., 3:].sum(axis=-1)), axis=-1)
        return a, b, targets, ctl

    pilot = sample(seeds[0], PILOT_SIZE)
    batches = [sample(s, BATCH_SIZE) for s in seeds[1:]]
    old_grid = FourierStencil(96)
    center = np.asarray(prior["new_geometry"]["center"])
    expected = np.asarray(prior["paired_batches"]).sum(axis=1)
    checks["fft_oracle_max_abs"] = dense_oracle()
    checks["archived_zero_damping_max_abs"] = []
    outputs = []
    for e, (bin_index, edges) in enumerate(zip(BINS_USED, EDGES, strict=True)):
        old = MonopoleLookup(bin_index, old_grid, 96)
        new = SparseModePower(BOX, MESH, modes(BOX, edges), center)
        assert int(new.multiplicity.sum()) == prior["mode_counts"][e]
        a, b, target, ctl = pilot
        dims = target.shape[1:]
        x = ctl*old.many(a, b)[:, None]
        y = (target*new.evaluate(a, b)[:, None, None, None]).reshape(len(a), -1)
        beta, _, rank, _ = np.linalg.lstsq(x-x.mean(0), y-y.mean(0), rcond=1e-9)
        assert rank == ctl.shape[1] and np.all(np.isfinite(beta))
        results = []
        for a, b, target, ctl in batches:
            q = old.many(a, b)
            contrasts = ctl.T@q/len(q)*scale-references[:, 0, bin_index]
            prediction = np.einsum("nsca,n->sca", target, new.evaluate(a,b))/len(a)*scale
            results.append(prediction-(contrasts@beta).reshape(dims))
        batch = np.asarray(results)
        error = float(np.max(abs(batch[:, 0, :, 0]-expected[:, :, e])))
        assert error < 1e-8, error
        checks["archived_zero_damping_max_abs"].append(error)
        outputs.append(batch)
        print(f"Completed {edges}; undamped batch replay {error:.2e}.", flush=True)
    batch = np.stack(outputs, axis=-1)
    payload = {
        "template_sha256": TEMPLATE_HASH, "geometry_source_sha256": sha256(prior_raw).hexdigest(),
        "control_hashes": hashes, "seed": SEED, "pilot_pairs": PILOT_SIZE,
        "validation_pairs": GROUPS*BATCH_SIZE, "sigmas_QSO_LRG_Mpc_per_h": SIGMAS.tolist(),
        "input_k_max": [.020, .080], "quantities": QUANTITIES, "output_edges": EDGES,
        "output_centroids": prior["new_output_k"], "checks": checks,
        "paired_batches": batch.tolist(), "simultaneous": reduce(batch),
    }
    with output.open("x") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    evaluate(*map(Path, sys.argv[1:]))
