"""Cross propagator of two massless currents linked through a massive vector."""

import json
from math import log, pi, sqrt

import numpy as np
from scipy.integrate import quad

from mev import E_SQUARED, G_DARK
from vector_portal import G_H_SQUARED, G_V_SQUARED

M_VECTOR = 3e8
M_MUON = .1056583755
M_TAU = 1.77686
G_Y_REFERENCE = .35


def cross_propagator(momentum, visible_mix, dark_mix, direct_mix=0.):
    q2 = momentum**2
    # Write the two massless fields first; the mediator is entry 2.
    matrix = np.array([
        [1.,direct_mix,visible_mix],
        [direct_mix,1.,dark_mix],
        [visible_mix,dark_mix,1.+M_VECTOR**2/q2],
    ])
    return np.linalg.inv(matrix)[0,1]/q2


def muon_tau_threshold(momentum):
    gv = sqrt(G_V_SQUARED)
    integrand = lambda x: x*(1-x)*np.log1p(
        (M_TAU**2-M_MUON**2)/(M_MUON**2+x*(1-x)*momentum**2)
    )
    return sqrt(E_SQUARED)*gv/(2*pi*pi)*quad(integrand,0,1,epsabs=1e-30)[0]


def result():
    visible,dark = .01,.01  # Deliberately oversized illustrative adjacent terms.
    gh,gv = sqrt(G_H_SQUARED),sqrt(G_V_SQUARED)
    rows = []
    for momentum in (.0023, .010, 1.,1e7):
        expected = visible*dark/(M_VECTOR**2+(1-visible**2-dark**2)*momentum**2)
        checked = cross_propagator(momentum,visible,dark)
        np.testing.assert_allclose(checked,expected,rtol=1e-13,atol=0)
        effective_charge = checked*momentum**2*G_DARK/sqrt(E_SQUARED)
        rows.append(dict(momentum_GeV=momentum,effective_charge_over_e=effective_charge))
    direct = 2e-10
    # The massless pole residue is the off-diagonal inverse of the massless kinetic matrix.
    residue = .0023**2*cross_propagator(.0023,visible,dark,direct)
    np.testing.assert_allclose(residue,-direct/(1-direct**2),rtol=1e-13,atol=0)
    low = muon_tau_threshold(0.)
    np.testing.assert_allclose(
        low,sqrt(E_SQUARED)*gv/(6*pi*pi)*log(M_TAU/M_MUON),rtol=1e-12,
    )
    naive_counting = G_Y_REFERENCE*G_DARK*(gv*gh)**3/(16*pi*pi)**4
    return dict(
        visible_adjacent_mix=visible, dark_adjacent_mix=dark, rows=rows,
        relative_contact_amplitude_to_original_vector=sqrt(E_SQUARED)*G_DARK*visible*dark/(gv*gh),
        photon_vector_muon_tau_threshold_magnitude=low,
        dark_vector_one_log_coefficient=G_DARK*gh/(6*pi*pi),
        gauge_only_four_loop_coupling_counting=naive_counting,
    )


if __name__ == "__main__":
    print(json.dumps(result(),indent=2,allow_nan=False))
