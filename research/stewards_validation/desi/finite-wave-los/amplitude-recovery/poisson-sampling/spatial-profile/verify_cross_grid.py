"""Check the complete shell operator against the known uniform-box variance."""
import numpy as np

from cross_variance import COUNTS, IV, SHELL, oracle, variance


def check():
    shape = (96,)*3
    uniform = np.full(shape, 1/np.prod(shape))
    residuals = []
    for j, nmode in enumerate(COUNTS):
        mask = np.zeros(shape)
        mask[tuple((IV[SHELL==j]%96).T)] = 1.
        kernel = np.fft.ifftn(mask).real*(mask.size/nmode)
        residuals.append(abs(nmode*variance(kernel, uniform, uniform)-1))
    assert max(residuals) < 1e-12
    return float(max(residuals)), oracle()


if __name__ == '__main__':
    print('Relative error in uniform-box 1/N_modes and absolute dense nonuniform error:', check())
