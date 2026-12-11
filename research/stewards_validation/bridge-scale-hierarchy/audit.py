"""Sample scale hierarchies in the archived axial bridge and its fixed-metric scalar truncation."""
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

EARLIEST_FIELD = -7.0


def parse_archive(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("archive", type=Path, help="Path to the pinned bianchi-dhost-axial directory")
    return parser.parse_args().archive


def bridge_background(source, method, width):
    sys.path.insert(0, str(source))
    try:
        from canonical_exterior_screen import RESCALED_CUT
        from smooth_exterior_bridge import axial_log_scale, legs, make_bridge
    finally:
        sys.path.pop(0)
    archive = json.loads((source / "tensor-state-transport.json").read_text())
    end = archive["exit_phi"]
    seed, exterior, interior, axial = legs(method, early=EARLIEST_FIELD)
    left, right = RESCALED_CUT - width, RESCALED_CUT + width
    background, _ = make_bridge(seed, exterior, interior, left, right, method)
    axis = axial_log_scale(background, axial(right), right, EARLIEST_FIELD, end, method)
    return background, axis, left, right, RESCALED_CUT, end, archive["fixed_k"]


def curvature_scale(H, shear, H_dot, shear_dot):
    parallel = H + 2 * shear
    perpendicular = H - shear
    tidal_parallel = H_dot + 2 * shear_dot + parallel**2
    tidal_perpendicular = H_dot - shear_dot + perpendicular**2
    return (4 * (tidal_parallel**2 + 2 * tidal_perpendicular**2
                 + 2 * (parallel * perpendicular)**2 + perpendicular**4))**0.25


def isolate_scalar(sample, K, curvature):
    X = sample["y"]**2 / 2
    P_X = sample["A"] + 2 * sample["B"] * X
    Z = P_X + 4 * sample["B"] * X
    if P_X <= 0 or Z <= 0:
        return {"status": "no oscillatory fixed-metric scalar"}
    if sample["B"] <= 0:
        return {"status": "isolated quartic absent"}
    speed = math.sqrt(P_X / Z)
    threshold = (30 * math.pi * speed**3 * Z**2 / sample["B"])**0.25
    energy = speed * threshold
    return {"status": "isolated tree estimate", "threshold_momentum": threshold,
            "threshold_energy": energy, "threshold_energy_over_curvature": energy / curvature,
            "k_over_threshold": K / threshold, "third_harmonic_over_threshold": 3 * K / threshold}


def run(source, method, width, resolution):
    background, axis, left, right, cut, end, k = bridge_background(source, method, width)

    def point(phi):
        data = background(phi)
        K = k * math.exp(-axis(phi))
        curvature = curvature_scale(data["H"], data["shear"], data["dH"], data["ds"])
        if not (data["F"] > 0 and curvature > 0 and data["y"] > 0):
            raise ValueError(f"Invalid archived background at {phi}")
        omega = math.sqrt(data["F"]) * K
        fractional_drift = abs((-data["dG"])/(10 * data["F"])
                               - data["H"] - 2 * data["shear"]) / omega
        return {"phi": float(phi), "k_physical": K, "third_harmonic_physical": 3 * K,
                "curvature_scale": curvature, "omega_over_curvature": omega / curvature,
                "third_omega_over_curvature": 3 * omega / curvature,
                "principal_drift_at_k": fractional_drift,
                "principal_drift_at_third_harmonic": fractional_drift / 3,
                "isolated_scalar": isolate_scalar(data, K, curvature)}

    def scalar_px(phi):
        state = background(phi)
        return state["A"] + state["B"] * state["y"]**2

    # Locate the failure of the frozen scalar's oscillatory regime without
    # interpreting a finite sample maximum as a uniform momentum bound.
    scan = np.unique(np.r_[np.linspace(left, right, resolution), np.linspace(right, end, resolution)])
    boundaries = []
    for a, b in zip(scan[:-1], scan[1:]):
        px_a, px_b = scalar_px(a), scalar_px(b)
        if px_a * px_b >= 0:
            continue
        root = brentq(scalar_px, a, b, xtol=1e-14)
        state = background(root)
        positive_side = -1 if px_a > 0 else 1
        row = {"phi_px_zero": root, "positive_side": positive_side,
               "Z": scalar_px(root)+2*state["B"]*state["y"]**2, "B": state["B"]}
        if row["B"] > 0 and row["Z"] > 0:
            def energy_gap(phi):
                result = point(phi)["isolated_scalar"]
                return result.get("threshold_energy_over_curvature", 0.)-1.
            positive_far = root + positive_side * .001
            if energy_gap(positive_far) > 0:
                stop = brentq(energy_gap, min(root,positive_far), max(root,positive_far), xtol=1e-14)
                row["curvature_scale_crossing"] = point(stop)
        boundaries.append(row)

    tracks = {
        "exterior": [point(phi) for phi in np.linspace(EARLIEST_FIELD, left, resolution)],
        "bridge": [point(phi) for phi in np.linspace(left, right, resolution)],
        "interior": [point(phi) for phi in np.linspace(right, end, resolution)],
    }
    summary = {}
    for region, points in tracks.items():
        rows = [row["isolated_scalar"] for row in points]
        numerical = [row for row in rows if row["status"] == "isolated tree estimate"]
        summary[region] = {
            "observed_omega_curvature_min": min(row["omega_over_curvature"] for row in points),
            "observed_omega_curvature_max": max(row["omega_over_curvature"] for row in points),
            "max_principal_drift": max(row["principal_drift_at_k"] for row in points),
            "isolated_scalar_status_counts": {label: sum(row["status"] == label for row in rows)
                                               for label in sorted({row["status"] for row in rows})},
            "sampled_max_third_harmonic_over_isolated_threshold": max(
                (row["third_harmonic_over_threshold"] for row in numerical), default=None),
            "sampled_min_isolated_threshold_energy_over_curvature": min(
                (row["threshold_energy_over_curvature"] for row in numerical), default=None),
        }
    figure_data = None
    if method == "DOP853" and width == .01 and resolution == 2001:
        figure_data = {
            "tensor": [[row["phi"], row["omega_over_curvature"],
                        row["third_omega_over_curvature"]]
                       for points in tracks.values() for row in points],
            "scalar": [
                [[float(distance), point(root["phi_px_zero"] + root["positive_side"] * distance)
                  ["isolated_scalar"]["threshold_energy_over_curvature"]]
                 for distance in np.geomspace(1e-8, .01, 121)]
                for root in boundaries
            ],
        }
    return {"method": method, "width": width, "resolution": resolution,
            "checkpoints": [point(phi) for phi in (EARLIEST_FIELD, -6., -5.1, left, cut, right, 0., end)],
            "summary": summary, "fixed_metric_scalar_boundaries": boundaries, "figure_data": figure_data}


if __name__ == "__main__":
    assert math.isclose(curvature_scale(.7, 0, -.2, 0),
                        (12 * ((-.2 + .7**2)**2 + .7**4))**.25)
    source = parse_archive(__doc__)
    print(json.dumps([run(source,m,w,n) for m in ("DOP853","Radau") for w in (.01,.02)
                      for n in (1001,2001)], indent=2, allow_nan=False))
