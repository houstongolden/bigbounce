"""Measure the conversion bispectrum and trispectrum on a Gaussian plateau direction."""
import importlib.util
import json
from functools import lru_cache
from math import factorial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("resolved", HERE.parent / "phase-resolved-decay/resolve.py")
resolved = importlib.util.module_from_spec(spec)
spec.loader.exec_module(resolved)
RADIATION = 1 - resolved.INITIAL @ resolved.INITIAL / 6
TURNS = (20, 50, 100)
NODES = np.arange(-3, 4)


def weights(order):
    # Reproduce the derivative of every polynomial through degree six.
    moments = np.array([NODES**power for power in range(len(NODES))])
    target = np.eye(len(NODES))[order] * factorial(order)
    return np.linalg.solve(moments, target)


@lru_cache(None)
def expansion(index):
    x = resolved.INITIAL + index * .0001 * resolved.DIRECTION
    averaged = resolved.average(0., RADIATION, x @ x / 6)
    history = resolved.propagate(x, RADIATION, 2e-12, TURNS)
    return np.r_[averaged, history[:, 0]]


def response(stride):
    delta = stride * .0001
    # Removing the common offset suppresses roundoff in higher derivatives.
    responses = np.stack([expansion(int(n * stride)) - expansion(0) for n in NODES])
    d1, d2, d3 = [weights(j) @ responses / delta**j for j in (1, 2, 3)]
    return dict(N1=d1.tolist(), N2=d2.tolist(), N3=d3.tolist(),
                f_local=(5*d2/(6*d1**2)).tolist(),
                g_local=(25*d3/(54*d1**3)).tolist(),
                tau_local=(d2**2/d1**4).tolist())


def run():
    coarse, mid, fine = [response(stride) for stride in (4, 2, 1)]
    for field, limit in [('N1', 2e-6), ('f_local', 2e-5), ('g_local', 4e-4)]:
        np.testing.assert_allclose(fine[field], mid[field], atol=limit, rtol=limit)
        np.testing.assert_allclose(mid[field], coarse[field], atol=limit, rtol=limit)
    previous = json.loads((HERE.parent/'phase-resolved-decay/results.json').read_text())
    np.testing.assert_allclose(fine['N1'][-1], previous['rows'][-1]['plateau_derivative'], rtol=1e-6)
    return dict(rate_over_m=resolved.D, positive_maxima=[0, *TURNS],
                direction=resolved.DIRECTION.tolist(), radiation=RADIATION,
                step_0004=coarse, step_0002=mid, step_0001=fine)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
