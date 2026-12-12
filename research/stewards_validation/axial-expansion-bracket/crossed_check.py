"""Floating two-column check for both crossed endpoint prescriptions."""
import numpy as np
from scipy.optimize import brentq
from common_check import columns, exit_field
from crossed import CASES

if __name__ == '__main__':
    for a, c, lo, hi, incoming in CASES:
        def residual(r):
            entry, exit_rows = columns('mixed' if a else 'x3', exit_field, r,
                                       return_rows=True)
            return np.linalg.det([entry[int(incoming)], exit_rows[int(not incoming)]])
        root = brentq(residual, .001, 1., xtol=1.e-10)
        print(a, c, 'X to field' if incoming else 'field to X', root, flush=True)
        assert float(lo) < root < float(hi)
