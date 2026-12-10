"""Test background canonical matching to a Bianchi I exterior."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, GAMMA, density, integrate, matter
from branch_extension import extended, normalized_friedmann

SAMPLE_COUNT = 4097
PAST_CLOCK = -12.
RESCALED_CUT = -.04


def canonical_data(phi, background):
    hubble, velocity, shear, *_ = background(phi)
    g, _, potential, _ = matter(phi)
    # Continuity of metric and scalar momenta per common spatial volume.
    exterior_hubble = hubble - GAMMA * velocity**3 / 6
    exterior_velocity = (1 - g) * velocity + BETA * velocity**3 + 3 * GAMMA * hubble * velocity**2
    required_potential = 3 * exterior_hubble**2 - 3 * shear**2 - exterior_velocity**2 / 2
    return {
        "phi": phi,
        "source_hubble": hubble,
        "source_scalar_velocity": velocity,
        "source_shear": shear,
        "source_potential": potential,
        "exterior_hubble": exterior_hubble,
        "exterior_scalar_velocity": exterior_velocity,
        "exterior_required_potential": required_potential,
        "potential_mismatch": required_potential - potential,
    }


def trace_rescaled_exterior(initial, method):
    hubble = initial["exterior_hubble"]
    velocity = initial["exterior_scalar_velocity"]
    shear = initial["source_shear"]
    potential_factor = initial["exterior_required_potential"] / initial["source_potential"]
    assert hubble < 0 and velocity > 0 and 0 < potential_factor < 1

    def flow(phi, state):
        speed, shear_ratio, _, _ = state
        epsilon = speed**2 / 2 + 3 * shear_ratio**2
        _, _, potential, derivative = matter(phi)
        return ((3 - epsilon) * (1 - derivative / (potential * speed)),
                (3 - epsilon) * shear_ratio / speed,
                epsilon / speed, -1 / speed)

    result = solve_ivp(
        flow, (initial["phi"], PAST_CLOCK),
        (velocity / abs(hubble), shear / abs(hubble), math.log(-hubble), 0.),
        method=method, rtol=5e-13, atol=2e-14, dense_output=True,
    )
    assert result.success
    grid = np.linspace(PAST_CLOCK, initial["phi"], 2049)
    speed, shear_ratio, log_hubble, _ = result.sol(grid)
    assert min(speed) > 0 and np.isfinite(log_hubble).all()
    epsilon = speed**2 / 2 + 3 * shear_ratio**2
    scaled_potential = np.array([matter(phi)[2] for phi in grid]) * potential_factor * np.exp(-2 * log_hubble)
    assert np.max(abs(3 - epsilon - scaled_potential)) < 2e-10
    samples = []
    for phi in (initial["phi"], -1., -4., -8., PAST_CLOCK):
        speed, shear_ratio, log_hubble, expansion = result.sol(phi)
        samples.append({
            "phi": phi,
            "hubble": -math.exp(log_hubble),
            "epsilon": speed**2 / 2 + 3 * shear_ratio**2,
            "shear_fraction": shear_ratio**2,
            "contraction_efolds_to_interface": expansion,
        })
    return {
        "potential_scale": potential_factor,
        "normalized_constraint_error": float(np.max(abs(3 - epsilon - scaled_potential))),
        "snapshots": samples,
    }


def scan():
    reference = brentq(lambda phi: matter(phi)[0] - 1, -.12, 0., xtol=5e-16)

    def incoming_shear_fraction(seed):
        hubble, velocity, shear, *_ = integrate(seed, rtol=5e-13)(reference)
        return 3 * shear**2 / density(reference, hubble, velocity)

    seed = brentq(lambda s: incoming_shear_fraction(s) - .01, 0., 1e-5, xtol=5e-17)
    traces = {}
    for method in ("DOP853", "Radau"):
        _, background, _ = extended(seed, method, 5e-13)
        turnaround = brentq(lambda phi: background(phi)[0], -.5, -.25, xtol=5e-15)
        grid = np.linspace(turnaround, 0., SAMPLE_COUNT)
        sampled = [canonical_data(phi, background) for phi in grid]
        roots = [
            brentq(lambda phi: canonical_data(phi, background)["potential_mismatch"], left["phi"], right["phi"],
                   xtol=5e-16)
            for left, right in zip(sampled[:-1], sampled[1:], strict=True)
            if left["potential_mismatch"] * right["potential_mismatch"] < 0
        ]
        assert len(roots) == 1
        crossing = canonical_data(roots[0], background)
        assert crossing["exterior_scalar_velocity"] < 0 < crossing["source_scalar_velocity"]
        assert abs(crossing["potential_mismatch"]) < 1e-17
        valid_clock = [row["potential_mismatch"] for row in sampled
                       if row["exterior_hubble"] < 0 < row["exterior_scalar_velocity"]]
        assert min(valid_clock) > 1e-11
        source_residual = max(normalized_friedmann(phi, background(phi)) for phi in grid)
        assert source_residual < 4e-7
        traces[method] = {
            "source_turnaround": turnaround,
            "source_normalized_constraint_error": source_residual,
            "minimum_sampled_mismatch_with_forward_clock": min(valid_clock),
            "crossing": crossing,
            "cuts": [canonical_data(phi, background) for phi in (-.16, RESCALED_CUT, reference)],
            "rescaled_exterior": trace_rescaled_exterior(canonical_data(RESCALED_CUT, background), method),
        }

    left, right = traces.values()
    assert abs(left["crossing"]["phi"] - right["crossing"]["phi"]) < 1e-9
    for left_row, right_row in zip(left["rescaled_exterior"]["snapshots"],
                                    right["rescaled_exterior"]["snapshots"], strict=True):
        for field in ("epsilon", "shear_fraction", "contraction_efolds_to_interface"):
            assert abs(left_row[field] - right_row[field]) < 5e-8
    return {"grid_size": SAMPLE_COUNT, "reference_clock": reference, "results": traces}


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
