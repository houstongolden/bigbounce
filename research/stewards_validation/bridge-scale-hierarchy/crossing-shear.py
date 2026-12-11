"""Compare the oblique response with the longitudinal shift constraint near both scalar roots."""
import itertools
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

from audit import bridge_background, parse_archive

directory = Path(__file__).resolve().parent
transfer_tools = run_path(str(directory / "finite-window-mixing.py"))
constrained_flow = transfer_tools["constrained_flow"]
transfer = transfer_tools["transfer"]


def local_rates(background, axis, phi, mode, angle, adm):
    state = background(phi)
    generator, shifted, lapse, direction = constrained_flow(background, axis, phi, mode, angle, adm)(phi)
    _, meridional, azimuthal = adm.frame(state["H"], state["shear"], direction)[0]
    expansion = np.diag([state["H"]-state["shear"]]*2 + [state["H"]+2*state["shear"]])
    meridional_rate = meridional @ expansion @ meridional
    azimuthal_rate = azimuthal @ expansion @ azimuthal
    delta = (meridional_rate - azimuthal_rate)/2
    constraint_coefficient = (meridional_rate + azimuthal_rate - state["b"])/2
    shear_rate = -delta/state["y"]
    lapse_rate = constraint_coefficient*(lapse @ shifted[:, 1])/state["y"]
    return float(generator[0] @ shifted[:, 1]), float(shear_rate), float(lapse_rate)


def scan(background, axis, center, mode, method, adm):
    angle = np.pi/4
    clocks = np.linspace(center-.001, center+.001, 41)
    rates = np.array([[local_rates(background, axis, phi, scale*mode, angle, adm)
                       for phi in clocks] for scale in (1, 3)])
    comparison = []
    extrapolation_change = []
    for offset, scale in itertools.product((-.001, 0., .001), (1, 3)):
        phi = center + offset
        exact_rate, _, _ = local_rates(background, axis, phi, scale*mode, angle, adm)
        estimates = [transfer(background, axis, phi, scale*mode, angle, method, 1, adm,
                              half_window=half)["scalar_from_unit_even_tensor"] / (2*half)
                     for half in (.000025, .0000125, .00000625)]
        # The transfer entry divided by the interval can have a linear term in width.
        coarse = 2*estimates[1]-estimates[0]
        extrapolated = 2*estimates[2]-estimates[1]
        comparison.append(abs(extrapolated-exact_rate)/abs(exact_rate))
        extrapolation_change.append(abs(extrapolated-coarse)/abs(exact_rate))
    direct = rates[0, 20, :]
    raw = transfer(background, axis, center, mode, angle, method, 1, adm,
                   shifted_momenta=False)["scalar_from_unit_even_tensor"]
    shifted = transfer(background, axis, center, mode, angle, method, 1, adm)["scalar_from_unit_even_tensor"]
    return {
        "center": center,
        "center_rate": direct[0],
        "center_shear_term": direct[1],
        "center_lapse_term": direct[2],
        "max_shift_constraint_residual": np.max(np.abs(rates[:, :, 0]-rates[:, :, 1]-rates[:, :, 2])),
        "max_fractional_momentum_dependence": np.max(np.abs(rates[1, :, 0]/rates[0, :, 0]-1)),
        "max_fractional_extrapolation_error": max(comparison),
        "max_fractional_change_between_extrapolations": max(extrapolation_change),
        "shifted_finite_window": shifted,
        "raw_finite_window": raw,
        "scan_columns": ["phi_minus_root", "rate_at_k", "shear_term", "lapse_term", "rate_at_3k"],
        "scan": np.column_stack((clocks-center, rates[0], rates[1, :, 0])).tolist(),
        "angular_rates": [
            [degrees, *local_rates(background, axis, center, mode, np.deg2rad(degrees), adm)]
            for degrees in (0, 15, 30, 45, 60, 75, 90)
        ],
    }


if __name__ == "__main__":
    archive = parse_archive(__doc__)
    sys.path.insert(0, str(archive))
    import oblique_dhost as adm

    records = json.loads((directory / "receipt.json").read_text())
    roots = {(row["method"], row["width"]): row["fixed_metric_scalar_boundaries"]
             for row in records if row["resolution"] == 2001}
    result = []
    for method, width in itertools.product(("DOP853", "Radau"), (.01, .02)):
        background, axis, _, _, _, _, k = bridge_background(archive, method, width)
        for branch, metadata in enumerate(roots[method, width]):
            result.append({"method": method, "width": width, "branch": branch,
                           **scan(background, axis, metadata["phi_px_zero"], k, method, adm)})
    print(json.dumps(result, indent=2, allow_nan=False))
