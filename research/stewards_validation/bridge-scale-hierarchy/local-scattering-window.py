"""Evaluate the coupled principal-frequency scale at the scalar crossings."""
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

from audit import bridge_background, curvature_scale, parse_archive


def evaluate(source, method, width, crossings, principal):
    sample, axis, _, _, _, _, k = bridge_background(source, method, width)
    theta = np.linspace(0, np.pi/2, 181)
    directions = [np.array((np.sin(a), 0., np.cos(a))) for a in theta]
    output = []
    for branch in crossings:
        center = branch["phi_spin_0"]
        tracks = []
        for phi in np.linspace(center - .001, center + .001, 41):
            state = sample(phi)
            curvature = curvature_scale(state["H"], state["shear"], state["dH"], state["ds"])
            speeds_squared = np.array([principal(state, direction)[1] for direction in directions])
            if not np.all(np.isfinite(speeds_squared)):
                raise ValueError("Archived principal speed was not finite.")
            fastest = math.sqrt(max(0., float(np.max(speeds_squared))))
            K = k * math.exp(-axis(phi))
            tracks.append({
                "phi": float(phi),
                "field_offset": float(phi-center),
                "least_speed_squared": float(np.min(speeds_squared)),
                "fastest_speed_squared": fastest**2,
                "fastest_principal_frequency_over_curvature_at_k": fastest*K/curvature,
                "fastest_principal_frequency_over_curvature_at_3k": 3*fastest*K/curvature,
            })
        output.append({"center": tracks[len(tracks)//2],
                       "scan_min_speed_squared":min(p["least_speed_squared"] for p in tracks),
                       "scan_max_frequency_over_curvature_at_3k":max(
                           p["fastest_principal_frequency_over_curvature_at_3k"] for p in tracks),
                       "figure_track": tracks if method == "DOP853" and width == .01 else None})
    return {"method": method, "width": width, "angular_samples": len(theta),
            "clock_samples_per_crossing": len(tracks), "crossings": output}


if __name__ == "__main__":
    archive = parse_archive(__doc__)
    sys.path.insert(0, str(archive))
    from smooth_exterior_bridge import principal

    angular = json.loads(Path(__file__).with_name("angular-receipt.json").read_text())
    indexed = {(row["solver"], row["width"]): row["crossings"] for row in angular}
    print(json.dumps([evaluate(archive, method, width, indexed[method, width], principal)
                      for method, width in itertools.product(("DOP853", "Radau"), (.01, .02))],
                     indent=2, allow_nan=False))
