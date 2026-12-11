"""Check the homogeneous lapse quartic at the isolated scalar crossings."""
import itertools
import json
from pathlib import Path
import math
import sys

from audit import bridge_background, parse_archive


def calculate(source, method, width, waves, archived):
    sample, _, _, bridge_end, _, _, _ = bridge_background(source, method, width)
    entries = []
    for branch in waves["crossings"]:
        for channel in ("spin_0", "spin_2"):
            phi = branch[f"phi_{channel}"]
            if phi < bridge_end:
                # The archived lapse solver has fixed interior coefficients.
                entries.append({"channel": channel, "phi": phi, "status": "outside fixed-coefficient interior"})
                continue
            state = sample(phi)
            h, y, shear, braid, A, U, F, G, C = (
                state[key] for key in ("H", "y", "shear", "b", "A", "U", "F", "G", "scalar_kinetic")
            )
            x = y**2/2
            f2, f3 = archived.COEFFICIENTS["x3"]
            assert math.isclose(state["B"], archived.BETA)
            assert math.isclose(F, 1 + f2*x**2 + f3*x**3, rel_tol=1e-14)
            assert math.isclose(G, 1 - 3*f2*x**2 - 5*f3*x**3, rel_tol=1e-14)
            assert C > 0
            params = (h-shear, h+2*shear, braid, x, 1-A, U, F, G, C)
            error = archived.replay(params, F, 1.)
            assert error["contact_error_over_1_over_C"] < 1e-10
            assert error["lapse_response_error_scaled_by_C"] < 1e-10
            source_over_Q, contact_over_Q2, _ = archived.analytically(
                h-shear, h+2*shear, braid, F, G, C, F, 1.
            )
            entries.append({"channel": channel, "phi": phi, "status": "checked",
                            "C": C, "lapse_source_over_Q": source_over_Q,
                            "lapse_contact_over_Q_squared": contact_over_Q2,
                            "replay_errors": error})
    return {"method": method, "width": width, "crossings": entries}


if __name__ == "__main__":
    archive = parse_archive(__doc__)
    sys.path.insert(0, str(archive))
    import homogeneous_tensor_contact as archived_contact

    angular = json.loads(Path(__file__).with_name("angular-receipt.json").read_text())
    indexed = {(row["solver"], row["width"]): row for row in angular}
    print(json.dumps([calculate(archive, method, width, indexed[method, width], archived_contact)
                      for method, width in itertools.product(("DOP853", "Radau"), (.01, .02))],
                     indent=2, allow_nan=False))
