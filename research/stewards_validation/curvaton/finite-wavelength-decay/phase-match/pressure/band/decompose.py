"""Localize a previously measured departure from a power-law acoustic envelope."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from envelope import initial, measure, onset


def run():
    archived = json.loads((HERE / "results.json").read_text())
    samples = archived["samples"]
    selected = [samples[0], samples[archived["largest_residual_index"]], samples[-1]]
    qs = [row["q"] for row in selected]
    anchor_q = qs[0]
    anchor = initial(anchor_q)
    anchor_out = onset(anchor_q, anchor)
    anchor_norm = np.linalg.norm(anchor)
    traces = {}
    phase_change = None
    for index, q in enumerate(qs):
        state = initial(q)
        full_out = onset(q, state)
        amplitude = measure(q, 200, 1e-8, state=full_out)["envelope"]
        factor = anchor_norm / np.linalg.norm(state)
        if q == anchor_q:
            normalized = inherited_fixed = ramp_fixed = amplitude
        else:
            normalized = amplitude * factor
            inherited_fixed = measure(q, 200, 1e-8, state=onset(q, anchor))["envelope"]
            ramp_fixed = measure(q, 200, 1e-8, state=anchor_out)["envelope"]
        if index == 1:
            explicit = measure(q, 200, 1e-8, state=factor * full_out)["envelope"]
            np.testing.assert_allclose(explicit, normalized, rtol=1e-7, atol=0)
            rotated = measure(q, 200, 1e-8, state=full_out * np.exp(.43j))["envelope"]
            np.testing.assert_allclose(rotated, amplitude, rtol=3e-5, atol=0)
            phase_change = float(rotated / amplitude - 1)
        traces[str(q)] = [amplitude, float(normalized), inherited_fixed, ramp_fixed]
    amplitudes = np.array(list(traces.values()))
    np.testing.assert_allclose(amplitudes[:, 0], [row["envelope"] for row in selected],
                               rtol=1e-7, atol=0)
    np.testing.assert_array_equal(amplitudes[0], [amplitudes[0, 0]] * 4)
    log_q = np.log10(qs)
    weight = (log_q[1] - log_q[0]) / (log_q[2] - log_q[0])
    log_e = np.log10(amplitudes)
    residual = log_e[1] - ((1 - weight) * log_e[0] + weight * log_e[2])
    contributions = residual - np.append(residual[1:], 0)
    np.testing.assert_allclose(sum(contributions), residual[0], rtol=0, atol=1e-14)
    return dict(q=qs, traces=["full", "fixed_inherited_norm", "fixed_inherited_state",
                               "fixed_post_ramp_state"], amplitudes=traces,
                residuals_dex=residual.tolist(),
                contributions_dex=dict(zip(["inherited_norm", "inherited_direction",
                                            "mass_ramp", "subsequent_evolution"],
                                           contributions.tolist(), strict=True)),
                relative_change_under_phase_rotation=phase_change)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
