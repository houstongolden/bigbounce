"""Replay the entire committed receipt and test isolated cubic-mode transport."""
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq

from axial_dhost import density, integrate
from check_boundary_gain import independent_boundary_gain
from tensor_state_transport import ATOL, run

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCE_BRANCH = "origin/codex/dhost-cubic-exterior-bridge"
SOURCE_SHA = "219f8ab74431bd48f064563f0faeb42e515a1984"
STUDY_SHA = "f30845d5bb1c9c5309428f4bb851b02ff5b6abeb"
SOURCE_PATH = "research/stewards_validation/bianchi-dhost-axial"
METRICS = ("curvature", "reset_curvature", "gain_per_initial_a3", "cancelling_initial_a3")


def json_text(data):
    return json.dumps(data, indent=2, allow_nan=False) + "\n"


def compare_all(expected, actual):
    """Check shapes, identifiers and every numeric leaf, including both 14-vectors."""
    if isinstance(expected, dict):
        assert type(actual) is dict and expected.keys() == actual.keys()
        for key, value in expected.items():
            yield from compare_all(value, actual[key])
    elif isinstance(expected, list):
        assert type(actual) is list and len(expected) == len(actual)
        for item, observed in zip(expected, actual, strict=True):
            yield from compare_all(item, observed)
    elif type(expected) in (float, int):
        assert type(actual) in (float, int)
        difference = abs(actual - expected)
        yield difference, difference / (1e-13 + 1e-9 * abs(expected))
    else:
        assert expected == actual


def main():
    input_file = DATA / "tensor-entry-slice-scan.json"
    original = DATA / "tensor-state-transport.json"
    scan = json.loads(input_file.read_text())
    reference = scan["reference_clock"]

    def shear_error(seed):
        h, y, s, _, _ = integrate(seed)(reference)
        return 3 * s * s / density(reference, h, y) - 0.01

    seed = brentq(shear_error, 0, 1e-5, xtol=5e-17)
    levels = (
        (7e-12, 10.0, run(7e-12, 10.0)),
        (7e-13, 1.0, run()),
        (7e-14, 0.1, run(7e-14, 0.1)),
    )
    baseline = levels[1][2]
    replay = json_text(baseline)
    (DATA / "transport-replay.json").write_text(replay)
    differences = list(compare_all(json.loads(original.read_text()), json.loads(replay)))
    max_abs, max_scaled = map(max, zip(*differences, strict=True))
    convergence = []
    for (coarse, coarse_atol, out1), (fine, fine_atol, out2) in zip(levels[:-1], levels[1:], strict=True):
        comparisons = {}
        for method, current in out2["methods"].items():
            previous = out1["methods"][method]
            comparisons[method] = {
                name: abs(current[name] - previous[name]) / abs(current[name])
                for name in METRICS
            }
        convergence.append({
            "coarse_rtol": coarse, "fine_rtol": fine,
            "coarse_atol_scale": coarse_atol, "fine_atol_scale": fine_atol,
            "relative_change": comparisons,
        })

    methods = baseline["methods"]
    null_limit = 1e-11
    relative_limit = 1e-8
    max_restart = max(cut["error"] for row in methods.values() for cut in row["cuts"])
    max_null = max(abs(row["cancelled_curvature"]) for _, _, out in levels for row in out["methods"].values())
    max_change = max(
        value for pair in convergence
        for row in pair["relative_change"].values() for value in row.values()
    )
    clock = (baseline["early_phi"], baseline["exit_phi"], reference)
    k = baseline["fixed_k"]
    cell_counts = (512, 2048)
    gains = {cells: independent_boundary_gain(*clock, k, cells) for cells in cell_counts}
    coarse_gain, gain = gains.values()
    relative_grid_change = abs(gain - coarse_gain) / abs(gain)
    zero_k_gain = independent_boundary_gain(*clock, 0.0)
    free = {
        method: {
            "full_system_gain": row["gain_per_initial_a3"],
            "relative_gain_error": abs(gain / row["gain_per_initial_a3"] - 1),
            "null_at_full_system_root": row["curvature"] + gain * row["cancelling_initial_a3"],
        }
        for method, row in methods.items()
    }
    max_free_difference = max(record["relative_gain_error"] for record in free.values())
    max_free_null = max(abs(record["null_at_full_system_root"]) for record in free.values())
    cross_method = abs(methods["DOP853"]["curvature"] - methods["Radau"]["curvature"])
    replay_identical = original.read_bytes() == replay.encode()

    checks = [
        {"name": "Full committed receipt replay", "pass": replay_identical or max_scaled <= 1,
         "evidence": f"{len(differences)} numeric leaves, byte identical = {replay_identical}, "
                     f"max absolute difference {max_abs:.3g}, mixed-tolerance fraction {max_scaled:.3g}"},
        {"name": "Complete-state restart", "pass": max_restart < null_limit,
         "evidence": f"14 entries checked at both cuts by each solver, max absolute Ricci change {max_restart:.3g}"},
        {"name": "Independent solver agreement", "pass": cross_method < null_limit,
         "evidence": f"DOP853 versus Radau, absolute terminal Ricci change {cross_method:.3g}"},
        {"name": "Tolerance refinement", "pass": max_change < relative_limit,
         "evidence": f"3 levels per solver, max relative headline change {max_change:.3g} (limit {relative_limit:.0e})"},
        {"name": "Fresh tuned full-system integrations", "pass": max_null < null_limit,
         "evidence": f"Max absolute cancelled Ricci {max_null:.3g} across six runs (limit {null_limit:.0e})"},
        {"name": "Isolated third-mode propagation", "pass": max_free_difference < relative_limit and max_free_null < null_limit
         and relative_grid_change < relative_limit and zero_k_gain == 9,
         "evidence": f"Max relative gain difference {max_free_difference:.3g}, "
                     f"max absolute Ricci at full-system root {max_free_null:.3g}, "
                     f"512 → 2048 relative gain change {relative_grid_change:.3g}, zero-k gain {zero_k_gain:g}"},
    ]
    for item in checks:
        item["pass"] = bool(item["pass"])

    verification = {
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "source_ref": SOURCE_BRANCH,
        "source_commit": SOURCE_SHA,
        "original_sha256": hashlib.sha256(original.read_bytes()).hexdigest(),
        "replay_sha256": hashlib.sha256(replay.encode()).hexdigest(),
        "all_receipt_fields": {"byte_identical": replay_identical,
                               "numeric_leaves": len(differences),
                               "maximum_absolute_difference": max_abs,
                               "maximum_fraction_of_mixed_tolerance": max_scaled},
        "tolerance_levels": [{"rtol": rtol, "atol_scale": scale, "methods": out["methods"]}
                             for rtol, scale, out in levels],
        "relative_convergence": convergence,
        "independent_free_mode": {
            "method": "piecewise exact midpoint 2x2 homogeneous propagator",
            "gain_by_cell_count": gains,
            "relative_grid_change": relative_grid_change,
            "zero_k_gain": zero_k_gain,
            "comparisons_to_forced_solvers": free,
        },
        "checks": checks,
    }
    results = {
        "source_ref": SOURCE_BRANCH,
        "source_commit": SOURCE_SHA,
        "study_commit": STUDY_SHA,
        "source_script": f"{SOURCE_PATH}/tensor_state_transport.py",
        "replay_script": "code/tensor_state_transport.py",
        "verification_script": "code/verify_transport.py",
        "source_inputs": {
            "entry_slice_scan": {"path": f"{SOURCE_PATH}/{input_file.name}",
                                 "sha256": hashlib.sha256(input_file.read_bytes()).hexdigest()},
            "transport_receipt": {"path": f"{SOURCE_PATH}/{original.name}",
                                  "sha256": verification["original_sha256"]},
        },
        "parameters": {
            "beta": 5.0, "gamma": 0.003, "f_x3_coefficient": 2e6,
            "g_0": 1.1, "V_0": 1e-8, "p": 0.01, "q": 0.1, "b_g": 0.5, "b_V": 100.0,
            "reference_shear_fraction": 0.01, "bounce_shear": seed,
            "reference_proper_k_over_abs_h": 0.5,
            "scalar_clock_background_domain": [-0.16, 0.16], "bounce_phi": 0.0,
            "background_rtol": 5e-13, "shear_calibration_background_rtol": 2e-11,
            "integration_rtol": 7e-13, "absolute_integration_tolerances": ATOL.tolist(),
            "initial_higher_order_state": [0.0] * 12, "initial_a3_probe": 1e-4,
            "initial_linear_pair": next(
                row["initial_linear_pair"] for row in scan["cases"]
                if row["cut_phi"] == baseline["early_phi"]
                and row["reference_phase_over_pi"] == baseline["reference_phase_over_pi"]
            ),
        },
        "headline": {
            "direct_over_reset": {method: row["curvature"] / row["reset_curvature"]
                                  for method, row in methods.items()},
            "maximum_absolute_ricci_restart_error": max_restart,
            "direct_absolute_solver_difference": cross_method,
            "baseline_maximum_cancelled_ricci": max(abs(row["cancelled_curvature"]) for row in methods.values()),
        },
        "transport": baseline,
    }
    (DATA / "results.json").write_text(json_text(results))
    (DATA / "verification.json").write_text(json_text(verification))

    report = [
        "# Verification", "",
        "| Check | Status | Evidence |", "| --- | --- | --- |",
        *[f"| {item['name']} | {'PASS' if item['pass'] else 'FAIL'} | {item['evidence']} |" for item in checks],
        "",
        "The relative change is \x60abs(fine - coarse) / abs(fine)\x60. The absolute-tolerance",
        "vector scales alongside the relative tolerance. The background and input vector are",
        "held fixed. Clean replay comparison covers every nested field of the original #40",
        "receipt. The fallback numeric criterion is \x60abs(new - original) <= 1e-13 + 1e-9 * abs(original)\x60.",
        "The entry-slice scan is an immutable upstream input.", "",
        "| Refinement | Solver | Direct Ricci | Reset Ricci | Gain | Root |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for pair in convergence:
        label = f"{pair['coarse_rtol']:.0e} → {pair['fine_rtol']:.0e}"
        for method, values in pair["relative_change"].items():
            report.append(f"| {label} | {method} | " + " | ".join(f"{v:.3g}" for v in values.values()) + " |")
    (DATA.parent / "VERIFICATION.md").write_text("\n".join(report) + "\n")
    return 0 if all(item["pass"] for item in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
