"""Replay the pinned receipt and independently integrate the reduced 2x2 generator."""
import hashlib
import json
import math
import os
import platform
from pathlib import Path
import subprocess
import sys

import numpy as np
import scipy
from scipy.integrate import simpson, solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, GAMMA, COEFFICIENTS, density, integrate, matter

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SHA = "219f8ab74431bd48f064563f0faeb42e515a1984"
RECEIPT = "research/stewards_validation/bianchi-dhost-axial/regular-transfer-results.json"
SCREEN_RECEIPT = str(Path(RECEIPT).with_name("result.json"))
LEVELS = (1024, 2048, 4096)
IDENTITY = np.eye(2)


def dump(name, payload):
    (DATA / name).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


def trajectory(shear, left, right):
    """Reuse the source background and independently reconstruct a_parallel."""
    solution = integrate(shear, rtol=5e-13)

    def dlog_axis(phi, _):
        h, y, s, *_ = solution(phi)
        return [(h + 2 * s) / y]

    branches = [
        solve_ivp(dlog_axis, (0, edge), [0], method="DOP853",
                  rtol=5e-13, atol=1e-14, dense_output=True)
        for edge in (left, right)
    ]
    if not all(branch.success for branch in branches):
        raise RuntimeError("Independent axis reconstruction failed")

    def axis(phi):
        return float(branches[int(phi >= 0)].sol(phi)[0])

    return solution, axis


def sample(solution, axis, grid, left, poly, ratio):
    """Assemble the generator directly, without evolving lapse or shift."""
    h0, _, _, _, a0 = solution(left)
    momentum_unit = math.exp(3 * a0) * abs(h0)
    k = ratio * abs(h0) * math.exp(axis(left))
    h, y, s, _, logmean = [np.array(arr) for arr in zip(*(solution(phi) for phi in grid))]
    x = y**2 / 2
    g = np.array([matter(phi)[0] for phi in grid])
    b = GAMMA * y**3
    d = h - s - b / 2
    delta = 3 * s
    p_x = 1 - g + 2 * BETA * x
    c = x * p_x + 4 * BETA * x**2 + 3 * h * b + 3 * b**2 / 4
    a2, a3 = poly
    f = 1 + a2 * x**2 + a3 * x**3
    grad = 1 - 3 * a2 * x**2 - 5 * a3 * x**3
    q = k**2 * np.exp(-2 * np.array([axis(phi) for phi in grid]))
    j = (h + 2 * s - b / 2) * delta + grad * q
    w = momentum_unit * np.exp(-3 * logmean)
    diagonal = delta - d * j / c
    upper = w * d**2 / c
    lower = (f * q - delta**2 - j**2 / c) / w
    generator = np.array([[diagonal / y, upper / y], [lower / y, -diagonal / y]])
    return np.moveaxis(generator, -1, 0), d, c, y


def rk4(generator, step, stride):
    """Use exact coefficient samples at each RK4 endpoint and midpoint."""
    value = IDENTITY.copy()
    half = stride // 2
    for i in range(0, len(generator) - stride, stride):
        k1 = generator[i] @ value
        k2 = generator[i + half] @ (value + step * k1 / 2)
        k3 = generator[i + half] @ (value + step * k2 / 2)
        k4 = generator[i + stride] @ (value + step * k3)
        value += step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return value


def relative_change(coarse, fine):
    return float(np.max(abs(coarse - fine)) / np.max(abs(fine - IDENTITY)))


def replay_check(script, receipt, output, environment):
    replay = subprocess.check_output([sys.executable, "-B", script], cwd=HERE, env=environment)
    committed = subprocess.check_output(["git", "show", f"{SHA}:{receipt}"], cwd=HERE)
    (DATA / output).write_bytes(replay)
    byte_exact = replay == committed
    return json.loads(replay), {
        "pass": byte_exact, "byte_exact": byte_exact, "bytes": len(replay),
        "committed_sha256": hashlib.sha256(committed).hexdigest(),
        "replayed_sha256": hashlib.sha256(replay).hexdigest(),
    }


def main():
    environment = os.environ | {
        "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1",
        "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    source, transfer_replay = replay_check("regular_axial.py", RECEIPT, "replay.json", environment)
    screen, screen_replay = replay_check("axial_dhost.py", SCREEN_RECEIPT, "screen_replay.json", environment)
    rows = source["results"]
    left = rows["isotropic_mixed"][0]["entry_phi"]
    right = rows["isotropic_mixed"][0]["exit_phi"]

    def incoming(shear):
        h, y, s, *_ = integrate(shear)(left)
        return 3 * s**2 / density(left, h, y)

    shear = brentq(lambda trial: incoming(trial) - 0.01, 0, 1e-5, xtol=5e-17)
    grid = np.linspace(left, right, 4 * LEVELS[-1] + 1)
    backgrounds = {
        "isotropic": trajectory(0, left, right),
        "one_percent_shear": trajectory(shear, left, right),
    }
    checks = []
    run_parameters = {}
    for name, records in rows.items():
        branch, poly = name.rsplit("_", 1)
        solution, axis = backgrounds[branch]
        for row in records:
            ratio = row["entry_K_over_abs_H"]
            generator, d, c, y = sample(solution, axis, grid, left, COEFFICIENTS[poly], ratio)
            matrices = [rk4(generator, (right - left) / n, (len(grid) - 1) // n)
                        for n in LEVELS]
            refined = matrices[-1]
            original = np.array(row["regular_transfer_matrix"])
            checks.append({
                "case": name,
                "entry_K_over_abs_H": ratio,
                "rk4_matrices": dict(zip(map(str, LEVELS), [m.tolist() for m in matrices])),
                "relative_change_1024_to_2048": relative_change(*matrices[:2]),
                "relative_change_2048_to_4096": relative_change(*matrices[1:]),
                "relative_difference_from_replay": relative_change(refined, original),
                "determinant_defect": abs(float(np.linalg.det(refined)) - 1),
            })
        h, y0, s0, *_ = solution(0)
        run_parameters[branch] = {
            "sampled_minimum_C": float(c.min()),
            "sampled_minimum_phi_dot": float(y.min()),
            "sampled_D_sign_changes": int(np.count_nonzero(d[1:] * d[:-1] < 0)),
            "bounce_H": float(h),
            "bounce_phi_dot": float(y0),
            "bounce_s": float(s0),
            "entry_H": float(solution(left)[0]),
            "exit_H": float(solution(right)[0]),
        }
    generator, _, _, _ = sample(*backgrounds["isotropic"], grid, left, COEFFICIENTS["mixed"], 0)
    expected = IDENTITY.copy()
    expected[0, 1] = simpson(generator[:, 0, 1], x=grid)
    null_matrix = rk4(generator, (right - left) / LEVELS[-1], (len(grid) - 1) // LEVELS[-1])
    upper_relative = float(abs(null_matrix[0, 1] - expected[0, 1]) / abs(expected[0, 1]))
    max_coarse = max(check["relative_change_1024_to_2048"] for check in checks)
    max_fine = max(check["relative_change_2048_to_4096"] for check in checks)
    max_agreement = max(check["relative_difference_from_replay"] for check in checks)
    max_det = max(check["determinant_defect"] for check in checks)
    zero_remainder = float(np.max(abs((null_matrix - expected)[[0, 1, 1], [0, 0, 1]])))
    finite_path = all(p["sampled_minimum_C"] > 0 and p["sampled_minimum_phi_dot"] > 0
                      and p["sampled_D_sign_changes"] == 1 for p in run_parameters.values())
    verification = {
        "source_commit": SHA,
        "method": "Fixed-step RK4 on a directly assembled traceless Hamiltonian generator. "
                  "The background integrator is shared with the source replay.",
        "convergence_metric": "max(abs(T_coarse - T_fine)) / max(abs(T_fine - I))",
        "rk4_steps": LEVELS,
        "checks": {
            "full_committed_json_replay": transfer_replay,
            "full_committed_principal_screen_replay": screen_replay,
            "rk4_refinement": {"pass": max_fine < min(max_coarse, 1e-5),
                               "max_1024_to_2048": max_coarse, "max_2048_to_4096": max_fine},
            "independent_generator_agreement": {"pass": max_agreement < 1e-5,
                                                "max_relative_difference": max_agreement},
            "analytic_isotropic_zero_k_null": {
                "pass": zero_remainder < 1e-13 and upper_relative < 1e-5,
                "quadrature_matrix": expected.tolist(), "rk4_matrix": null_matrix.tolist(),
                "non_mixing_remainder": zero_remainder,
                "upper_right_relative_error": upper_relative,
            },
            "unit_determinant": {"pass": max_det < 1e-12, "max_absolute_defect": max_det},
            "sampled_crossing": {"pass": finite_path, "points_per_background": len(grid),
                                 "backgrounds": run_parameters},
        },
        "transfer_cases": checks,
    }
    all_rows = [row for records in rows.values() for row in records]
    headline = {
        "sample_count": len(all_rows),
        "sheared_mixed_curvature_gain_ppm": [
            1e6 * (row["regular_transfer_matrix"][0][0] - 1)
            for row in rows["one_percent_shear_mixed"]
        ],
        "max_absolute_determinant_defect": max(abs(row["determinant"] - 1) for row in all_rows),
        "max_absolute_off_pole_reduced_replay_delta": max(
            row["reduced_replay_max_absolute_delta"] for row in all_rows),
        "max_absolute_dop853_refinement_delta": max(
            row["max_absolute_delta_at_tighter_tolerances"] for row in all_rows),
        "isotropic_zero_k": source["isotropic_zero_wavenumber_limit"],
        "on_shell_checks": source["on_shell_checks"],
        "sign_convention_control": screen["sign_convention_control"] | {
            "g_at_phi_zero_positive_profile": matter(0)[0],
        },
    }
    results = {
        "provenance": {"source_commit": SHA,
                       "source_ref": "origin/codex/dhost-cubic-exterior-bridge",
                       "upstream_receipt": RECEIPT, "upstream_screen_receipt": SCREEN_RECEIPT,
                       "upstream_script": str(Path(RECEIPT).with_name("regular_axial.py")),
                       "script": "code/verify_transfer.py", "raw_replay": "data/replay.json",
                       "python": platform.python_version(), "numpy": np.__version__,
                       "scipy": scipy.__version__},
        "parameters": {"beta": BETA, "gamma": GAMMA, "planck_mass": 1,
                       "entry_phi": left, "exit_phi": right, "entry_and_exit_g": 1,
                       "incoming_shear_fraction": source["incoming_shear_fraction"],
                       "entry_K_over_abs_H": [r["entry_K_over_abs_H"] for r in rows["isotropic_mixed"]],
                       "f_polynomial_coefficients_X2_X3": {
                           name: COEFFICIENTS[name] for name in ("mixed", "x3")
                       },
                       "a_parallel_at_phi_zero": 1, "mean_scale_at_phi_zero": 1,
                       "source_background_rtol": [2e-11, 5e-13],
                       "source_transfer_rtol": [2e-10, 5e-13],
                       "source_transfer_atol": 1e-16,
                       "state": ["zeta", "P/(V_entry*abs(H_entry))"],
                       "backgrounds": run_parameters},
        "headline": headline,
        "transfer_cases": {name: [
            {key: value for key, value in row.items() if not key.startswith("plot_")}
            for row in records
        ] for name, records in rows.items()},
    }
    dump("verification.json", verification)
    dump("results.json", results)
    if not all(check["pass"] for check in verification["checks"].values()):
        raise SystemExit("Verification failed. See verification.json.")


if __name__ == "__main__":
    main()
