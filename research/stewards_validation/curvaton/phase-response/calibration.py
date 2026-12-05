"""Compare dust and oscillating-field conversion at fixed rate and matched linear transfer."""
import json
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq

from contour import response, resolved


@lru_cache(None)
def measured(turn, rate_ratio):
    return response(.0015, 16, turn, resolved.D*rate_ratio)


def zero(turn, key, bracket):
    return brentq(lambda rate: measured(turn, rate)[key], *bracket, xtol=3e-7)


def main():
    turn = 100
    baseline = measured(turn, 1.)
    rate = brentq(lambda x: measured(0, x)['N1'] - baseline['N1'], .1, .2, xtol=1e-11)
    matched = measured(0, rate)
    np.testing.assert_allclose(matched['N1'], baseline['N1'], rtol=2e-10)
    zeros = {str(n): {key:zero(n,key,bracket) for key,bracket in
                     [('f_local',(8.,16.)),('g_local',(1.,2.))]} for n in (20,100)}
    assert all(abs(zeros['100'][key]/x-1)<.001 for key,x in zeros['20'].items())
    return dict(resolved=baseline, dust_at_same_rate=measured(0,1.),
                linear_matched_dust_rate_ratio=rate, linear_matched_dust=matched,
                resolved_minus_linear_matched_dust={key:baseline[key]-matched[key]
                                                    for key in ('f_local','g_local')},
                resolved_zero_rate_over_reference_by_match_turn=zeros)


if __name__=='__main__':
    print(json.dumps(main(), indent=2, allow_nan=False))
