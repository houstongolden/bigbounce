"""Maximize the Riemann-square scalar for the dust-plus-radiation bounce."""
import argparse
import json
from math import isclose, sqrt
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq

RADIATION = (0., .01, .1, .33, 1.)
CUTOFFS = (1.25, 1.5, 2., 4.)


def volume_minimum(fraction, radiation):
    deficit = 1 - fraction
    root = brentq(lambda z: z**3 + radiation*z*z - deficit, 0, 1, xtol=1e-15)
    return root**3


def maximum_curvature(fraction, radiation):
    volume = volume_minimum(fraction, radiation)
    deficit = 1 - fraction
    shear_norm = 2*fraction
    radius = Polynomial([1, 1])
    dust = volume*radius**3
    rad = radiation*volume**(2/3)*radius**2
    expanding = dust + rad - deficit
    # Construction with constant term set analytically at the turning point.
    expanding.coef[0] = 0
    h_squared = expanding/3
    mean_acceleration = (-dust - 2*rad + 4*deficit)/6
    symmetric = (3*(mean_acceleration**2 + h_squared**2)
                 + (2*mean_acceleration + h_squared)*shear_norm
                 + .75*shear_norm**2)
    cubic = 4*shear_norm**1.5/sqrt(18)
    smooth_derivative = radius*symmetric.deriv() - 12*symmetric
    root_derivative = radius*expanding.deriv() - 24*expanding
    stationary = smooth_derivative if cubic == 0 else (
        4*expanding*smooth_derivative**2 - cubic**2*root_derivative**2
    )

    candidates = [0.]
    for root in stationary.roots():
        if abs(root.imag) > 1e-9 or root.real <= 0:
            continue
        offset = float(root.real)
        if cubic:
            left = 2*sqrt(expanding(offset))*smooth_derivative(offset)
            right = cubic*root_derivative(offset)
            if abs(left + right) > 1e-7*(abs(left) + abs(right)):
                continue
        candidates.append(offset)

    def value(offset):
        return (4*(symmetric(offset) + cubic*sqrt(expanding(offset)))
                / (volume**4*(1+offset)**12))

    peak_offset = max(candidates, key=value)
    return value(peak_offset), value(0.), float(peak_offset)


def grid_peak(fraction, radiation):
    # Direct tensor contraction over time-branch and angular grids.
    minimum = volume_minimum(fraction, radiation)
    radial_offset = np.r_[0., np.geomspace(1e-10, 5, 2100)]
    volume = minimum*(1 + radial_offset[:, None, None])**3
    deficit = 1-fraction
    dust = 1/volume
    rad = radiation/volume**(4/3)
    stiff = deficit/volume**2
    abs_h = np.sqrt(np.maximum((dust + rad - stiff)/3, 0))
    abs_h[0] = 0
    h_dot = (-dust - 4*rad/3 + 2*stiff)/2
    phi = np.linspace(0, 2*np.pi, 121)[None, :, None]
    s = sqrt(2*fraction)*(np.cos(phi)*np.array([1.,-1.,0.])/sqrt(2)
                          + np.sin(phi)*np.array([1.,1.,-2.])/sqrt(6))
    peak = 0.
    for h in (-abs_h, abs_h):
        directions = h + s/volume
        temporal = h_dot - 3*h*s/volume + directions**2
        spatial = sum((directions[..., i]*directions[..., j])**2
                      for i,j in ((0,1),(0,2),(1,2)))
        peak = max(peak, float((4*(np.sum(temporal**2, axis=-1) + spatial)).max()))
    return peak


def shear_limit(radiation, raw_cutoff, isotropic):
    if isotropic > raw_cutoff:
        return None
    return brentq(lambda f: maximum_curvature(f,radiation)[0] - raw_cutoff, 0, .99)


def run():
    dust_reference = 3.
    rows = []
    discrepancy = 0.
    for radiation in RADIATION:
        isotropic = maximum_curvature(0., radiation)[0]
        assert isclose(isotropic, grid_peak(0., radiation), rel_tol=1e-12)
        peaks = [maximum_curvature(f, radiation)[0] for f in np.linspace(0, .99, 161)]
        assert all(a < b for a,b in zip(peaks, peaks[1:]))
        cuts = []
        for name, reference in (("fixed_dust_reference", dust_reference),
                                ("same_radiation_reference", isotropic)):
            for factor in CUTOFFS:
                raw_cutoff = reference*factor**4
                limit = shear_limit(radiation, raw_cutoff, isotropic)
                if limit is None:
                    cuts.append(dict(reference=name, factor=factor, shear_limit=None))
                    continue
                peak, turning, offset = maximum_curvature(limit,radiation)
                direct = grid_peak(limit,radiation)
                grid_gap = abs(peak-direct)/peak
                discrepancy = max(discrepancy, grid_gap)
                assert grid_gap < 5e-4 and direct <= peak*(1+1e-10)
                cuts.append(dict(reference=name, factor=factor, shear_limit=limit,
                                 peak_over_turning=peak/turning, peak_radial_offset=offset,
                                 direct_grid_relative_gap=grid_gap))
        rows.append(dict(radiation=radiation, isotropic_curvature_scale_over_dust=(isotropic/3)**.25,
                         isotropic_radiation_to_dust_density=radiation/volume_minimum(0,radiation)**(1/3),
                         cutoffs=cuts))
    dust_source = json.loads((Path(__file__).parent.parent/'results.json').read_text())
    for row, old in zip(rows[0]["cutoffs"], dust_source["cutoffs"]):
        assert isclose(row["shear_limit"],old["max_shear_over_negative_stiff_amplitude"],rel_tol=1e-8)
    exclusions = []
    for factor in CUTOFFS:
        critical_volume = (1 + sqrt(1 + 24*factor**2))/(6*factor**2)
        critical_radiation = (1-critical_volume)/critical_volume**(2/3)
        assert isclose(maximum_curvature(0, critical_radiation)[1], 3*factor**4, rel_tol=1e-12)
        exclusions.append(dict(factor=factor, radiation_threshold=critical_radiation))
    curve = []
    for radiation in np.linspace(0, 1, 101):
        isotropic = maximum_curvature(0, radiation)[0]
        curve.append(dict(radiation=radiation,
                          fixed=shear_limit(radiation, 48., isotropic),
                          normalized=shear_limit(radiation, 16*isotropic, isotropic)))
    return {"fixed_cutoff_isotropic_turning_exclusions": exclusions,
            "factor_two_visualization_grid": curve,
            "scope": "A=B=M=1, diagonal Bianchi I, conserved fluids with no shear source",
            "peak": "global over both time branches and all shear orientations",
            "maximum_direct_grid_relative_gap": discrepancy, "runs": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.write_text(json.dumps(run(), indent=2)+"\n")
