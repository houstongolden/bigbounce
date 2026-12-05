"""Check pypower top-hat kernels against direct spherical Bessel quadrature."""
import json

import numpy as np
from scipy.special import roots_legendre, spherical_jn
from pypower.fft_window import get_correlation_function_tophat_derivative

from lrg_qso_window import EDGES_IN, PROJECTIONS

nodes, weights = roots_legendre(512)
separations = np.r_[0., .01, 70.3125, 93.75, np.geomspace(100, 8000, 29)]
largest = 0.
for ell, wide_angle_order in PROJECTIONS:
    kernels = get_correlation_function_tophat_derivative(EDGES_IN, ell=ell)
    for low, high, native in zip(EDGES_IN[:-1], EDGES_IN[1:], kernels):
        k = (high + low)/2 + (high - low)/2*nodes
        direct = ((-1)**(ell//2)/(2*np.pi**2) * (high-low)/2 *
                  (spherical_jn(ell, separations[:, None]*k) @ (weights*k*k)))
        envelope = (high**3-low**3)/(6*np.pi**2)
        normalized = float(np.max(np.abs(direct-native(separations)))/envelope)
        largest = max(largest, normalized)
assert largest < 5e-8
print(json.dumps(dict(quadrature="512-node Gauss-Legendre",
                      normalization="maximum possible monopole integral in each top hat",
                      kernel_count=len(kernels)*len(PROJECTIONS),
                      separation_count=len(separations), worst_normalized_error=largest), indent=2))
