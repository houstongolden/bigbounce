"""Numerical checks of the massless Weyl determinant routing diagnostic."""
import json
from math import asin, cos, log, pi, sin, sqrt

import numpy as np
from scipy.integrate import quad

MEASURE = 1/(8*pi*pi)
RADII = (0., .02, .1, .5, .9, .999999, 1., 1.000001, 1.2, 2., 5.)
TOLERANCE = 2e-10


def sharp_ball(r):
    """Per-Weyl log determinant difference at cutoff Λ=1."""
    if r <= 1:
        return MEASURE * (r*r/4 - r**4/24)
    return MEASURE * (log(r)/2 + 1/8 + 1/(12*r*r))


def angular_quadrature(r):
    if r == 0:
        return 0.
    def radial(p):
        def integrand(theta):
            # Compute the norm with an explicit transverse component to avoid
            # cancellation near p=r, theta=pi.
            longitudinal = (p+r*cos(theta))/p
            transverse = r*sin(theta)/p
            return (2/pi)*sin(theta)**2*log(longitudinal**2+transverse**2)
        return p**3 * quad(integrand, 0, pi, epsabs=1e-11, epsrel=1e-10)[0]
    splits = [r] if r < 1 else None
    return MEASURE * quad(radial, 0, 1, points=splits, epsabs=1e-10, epsrel=1e-10)[0]


def radial_log_primitive(t):
    return (t**4/4)*(2*log(t)-.5) if t > 0 else 0.


def displaced_quadrature(r):
    """Subtract centered ball from a translated ball in kinetic coordinates."""
    angle = pi if r <= 1 else asin(1/r)
    def integral(theta):
        radial_width = sqrt(max(0,1-(r*sin(theta))**2))
        center = r*cos(theta)
        hi, lo = center+radial_width, max(0,center-radial_width)
        return (2/pi)*sin(theta)**2*(radial_log_primitive(hi)-radial_log_primitive(lo))
    return MEASURE * (quad(integral,0,angle,epsabs=1e-11,epsrel=1e-10)[0] - radial_log_primitive(1))


pauli = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])


def spin_matrix(k):
    return k[3]*np.eye(2) + 1j*np.einsum("i,ijk->jk",k[:3],pauli)


def determinant_fixture():
    rng = np.random.Generator(np.random.PCG64(2026121216))
    largest = 0.
    for labels in (1, 2):
        for _ in range(64):
            p = rng.normal(size=4)
            left = rng.normal(size=(labels,4))
            right = rng.normal(size=(labels,4))
            def block(shifts):
                diag = np.zeros((labels*2, labels*2), dtype=np.complex128)
                for i,a in enumerate(shifts):
                    diag[i*2:i*2+2,i*2:i*2+2] = spin_matrix(p+a)
                q = np.linalg.qr(rng.normal(size=(labels,labels))+
                                 1j*rng.normal(size=(labels,labels)))[0]
                transform = np.kron(q,np.eye(2))
                return transform @ diag @ transform.conj().T
            zero = np.zeros((2*labels,2*labels))
            matrix = np.block([[zero, block(left)], [block(right), zero]])
            product = np.prod(np.sum((p+left)**2,axis=1)*np.sum((p+right)**2,axis=1))
            error = abs(np.linalg.det(matrix)-product)/product
            largest = max(largest,float(error))
    assert largest < 1e-12
    return largest


def main():
    comparison = []
    for r in RADII:
        analytic = sharp_ball(r)
        angular, displaced = angular_quadrature(r), displaced_quadrature(r)
        assert abs(analytic-angular) < TOLERANCE
        assert abs(analytic-displaced) < TOLERANCE
        comparison.append({"r_over_cutoff":r,"formula":analytic,"angular":angular,"displaced":displaced})
    r = .002
    surface = (2*2*pi*pi/4)/(2*pi)**4
    numerical = 2*displaced_quadrature(r)/r**2
    assert abs(numerical/surface-1) < 1e-6
    print(json.dumps({
        "scope":"Massless Weyl determinant, real commuting shifts, flat Euclidean four-ball",
        "cutoff":1,
        "determinant_matrix_checks":128,
        "max_relative_determinant_error":determinant_fixture(),
        "absolute_quadrature_tolerance":TOLERANCE,
        "comparisons":comparison,
        "hessian_surface_coefficient":surface,
        "hessian_small_shift_numerical":numerical,
        "kinetic_centered_difference":MEASURE*(radial_log_primitive(1)-radial_log_primitive(1)),
    },indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
