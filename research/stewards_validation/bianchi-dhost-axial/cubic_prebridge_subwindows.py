"""Check how the before-bridge contribution divides among four equal clock bins."""
import json

import numpy as np

from cubic_window_attribution import ROOT, WINDOWS, prepare, replay_windowed

PREFIX = tuple(f"before_{index}" for index in range(1, 5))


def scan():
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    parent = json.loads((ROOT/"cubic-exterior-transfer.json").read_text())
    windows = json.loads((ROOT/"cubic-window-attribution.json").read_text())
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    start, end, k, unit = (bridge[key] for key in (
        "tensor_input_phi", "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    results = []
    for full_case, partition in zip(parent["results"]["DOP853"], windows["results"], strict=True):
        width = full_case["half_width"]
        material, left, right = prepare("DOP853", width, start, end)
        clocks = [*np.linspace(start, left, 5).tolist(), right, end]
        row = replay_windowed(material, clocks, h_unit, unit, k, full_case["initial_pair"],
                             windows=(*PREFIX, *WINDOWS[1:]))
        original = partition["forward"]
        segmented = row["forward"]
        np.testing.assert_allclose(sum(segmented[label] for label in PREFIX), original["before_bridge"],
                                   rtol=2e-7, atol=2e-8)
        for label in WINDOWS[1:]:
            np.testing.assert_allclose(segmented[label], original[label], rtol=3e-7, atol=3e-8)
        results.append({"half_width": width, "phase": full_case["phase"], "windows": clocks, **row})
    return {"fixed_k": k, "results": results}


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
