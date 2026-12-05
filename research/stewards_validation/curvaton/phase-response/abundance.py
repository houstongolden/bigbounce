"""Predict the dust rate correction from the independently evolved comoving abundance."""
import json

import numpy as np

from contour import HERE, final_expansion, response, resolved


def run():
    empty = np.zeros(1)
    def abundance(turn):
        matter, radiation, _ = final_expansion(empty, turn, resolved.D, return_handoff=True)
        return float((matter/radiation**.75).item())
    bare = abundance(0)
    coherent = abundance(100)
    predicted = (bare/coherent)**2
    fitted = json.loads((HERE/'calibration.json').read_text())['linear_matched_dust_rate_ratio']
    rows = []
    for rate in (.5,1.,2.,4.,8.,16.):
        full = response(.0015,16,100,rate*resolved.D)
        dust = response(.0015,16,0,rate*resolved.D)
        shifted = response(.0015,16,0,predicted*rate*resolved.D)
        rows.append(dict(rate=rate, resolved=full, uncalibrated=dust, predicted=shifted))
    return dict(bare_abundance=bare, coherent_abundance=coherent, predicted_ratio=predicted,
                fitted_ratio=fitted, fractional_rate_error=predicted/fitted-1, samples=rows)


if __name__=='__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
