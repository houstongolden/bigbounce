"""Extract contributions to one existing real-FFT shell average."""
import numpy as np


class PairShell:
    def __init__(self, size, box, edges, index, count):
        axes = [np.fft.fftfreq(size), np.fft.fftfreq(size), np.fft.rfftfreq(size)]
        wave = np.ix_(*(axis * 2 * np.pi * size / box for axis in axes))
        radius = np.sqrt(sum(axis**2 for axis in wave))
        indices = np.where((radius >= edges[index]) & (radius < edges[index + 1]))
        _, _, k = indices
        assert np.all(k < size // 2), "Registered shells exclude the Nyquist plane."
        coordinates = np.stack([np.rint(axes[a][at] * size).astype(int)
                                for a, at in enumerate(indices)], axis=1)
        assert np.all(np.any(coordinates, axis=1)), "Registered shells exclude zero."
        first = np.argmax(coordinates != 0, axis=1)
        signs = np.sign(coordinates[np.arange(len(first)), first])
        labels, code = np.unique(coordinates * signs[:, None], axis=0, return_inverse=True)
        multiplicity = np.where(k == 0, 1, 2)
        np.testing.assert_array_equal(np.bincount(code, weights=multiplicity), 2)
        assert int(multiplicity.sum()) == count
        self.indices = indices
        self.pairs = labels
        self.code = code
        self.weight = multiplicity / count

    def contributions(self, cross_modes):
        return np.bincount(self.code, weights=cross_modes[self.indices].real * self.weight)
