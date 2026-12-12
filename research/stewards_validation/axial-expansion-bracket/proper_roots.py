"""Independent double-precision search via spatial velocity and both columns."""
from scipy.optimize import brentq
from proper_check import run
from proper_band import CASES


def check():
    for a, c, r0, r1, shift in CASES:
        for offset, guess in [(0., r0), (float(shift), r1)]:
            r = brentq(lambda x: run(a, c, x, offset)[1], .001, 1., xtol=1e-11)
            assert abs(r-float(guess)) < 1e-8
            print('root', a, c, offset, r)


if __name__ == '__main__':
    check()
