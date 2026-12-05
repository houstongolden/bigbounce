"""Map the measured transfer and final radiation entropy onto today's scale factor."""
import json
import sys

import numpy as np

from nonlinear import HERE, RADIATION, resolved
sys.path.insert(0, str(HERE.parent/'scale-mapping'))
from scale_mapping import (MPL_GEV, G_STAR_HOT, G_STAR_S_TODAY, T_GAMMA_GEV,
                           HBARC_GEV_M, K_PIVOT_PER_MPC, MPC_M, C_M_PER_SECOND)


def run():
    horizon = json.loads((HERE.parent/'phase-resolved-decay/horizon.json').read_text())
    decay = json.loads((HERE.parent/'phase-resolved-decay/results.json').read_text())
    tb = horizon['MtB']/MPL_GEV
    mass = horizon['m_tB']/tb
    comoving_R = np.exp(4*decay['fine_N'])
    dilution = (comoving_R/RADIATION)**.75
    T0osc = (90*MPL_GEV**2*mass**2*RADIATION/(np.pi**2*G_STAR_HOT))**.25
    aosc = T_GAMMA_GEV/T0osc*(G_STAR_S_TODAY/(G_STAR_HOT*dilution))**(1/3)
    ab = aosc/horizon['aosc_over_aB']
    # A second construction uses the final thermal radiation density at fixed expansion.
    Tfinal = (90*MPL_GEV**2*mass**2*comoving_R/(np.pi**2*G_STAR_HOT))**.25*np.exp(-resolved.N_END)
    afinal = T_GAMMA_GEV/Tfinal*(G_STAR_S_TODAY/G_STAR_HOT)**(1/3)
    np.testing.assert_allclose(afinal/np.exp(resolved.N_END)/aosc, 1., rtol=1e-12)
    q = K_PIVOT_PER_MPC*HBARC_GEV_M/MPC_M * tb/ab
    hz = np.array([.0003,.03])*ab/tb*C_M_PER_SECOND/(2*np.pi*HBARC_GEV_M)
    np.testing.assert_allclose(hz[0]*q/.0003, K_PIVOT_PER_MPC*C_M_PER_SECOND/(MPC_M*2*np.pi))
    return dict(thermalization='one Standard Model bath through decay, subsequent conserved comoving entropy',
                entropy_growth=dilution, hot_g_rho_and_g_s=G_STAR_HOT,
                aosc_today_one=aosc,aB_today_one=ab, osc_temperature_GeV=T0osc,
                final_temperature_GeV=Tfinal, pivot_q=q,
                pivot_k_over_aH_at_decay=q/horizon['aH_tB_over_aB'],
                protocol_band_equivalent_frequencies_Hz=hz.tolist())


if __name__=='__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
