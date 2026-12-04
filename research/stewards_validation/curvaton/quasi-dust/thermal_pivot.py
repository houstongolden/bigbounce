"""Solve the quasi-dust thermal pivot. Natural units, a_today = 1; no L0 input."""
from math import exp, log, pi, sqrt
from pathlib import Path
import json
import sys

from scipy.integrate import quad
from scipy.optimize import brentq

from quasi_dust import AS, NS_DERIV, equation_of_state, shape

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scale-mapping'))
from scale_mapping import (MPL_GEV as M, T_GAMMA_GEV, MPC_M, HBARC_GEV_M,
                           G_STAR_HOT as G, G_STAR_S_TODAY, K_PIVOT_PER_MPC)
from continuous_decay import expansion, s0, radiation, gamma

MASS = 1e4  # GeV; conditional sudden-onset oscillator
K = K_PIVOT_PER_MPC * HBARC_GEV_M / MPC_M
W = equation_of_state(.9649)
P, NU, J, C = shape(W)
NFINAL, residual = expansion(s0, 9600, 13)
ENTROPY = (exp(4*NFINAL)/radiation)**.75


def state(x, log_density):
    rho_c = exp(log_density)*(8*pi)**2*M**4  # input in unreduced m_Pl^4
    tB = 2*M/((1+W)*sqrt(3*rho_c))
    A = (1+x*x)**(P/2)  # a_R/a_B
    rho_R = rho_c/(1+x*x)
    H_R = P*x/((1+x*x)*tB)
    V = 3*M*M*MASS*MASS*(1-radiation)
    bath = rho_R-V
    assert bath>0
    temp = (30*bath/(pi*pi*G))**.25
    a_R = T_GAMMA_GEV/temp*(G_STAR_S_TODAY/(G*ENTROPY))**(1/3)
    a_B = a_R/A
    kappa = K*tB/a_B
    # At the fiducial oscillator slice, rho_rad = 3 M^2 m^2 * radiation.
    Y = (bath/(3*M*M*MASS*MASS*radiation))**.25
    assert Y>1
    hz = sqrt(bath/(3*M*M))
    pre = J-quad(lambda y:(1+y*y)**(-1.5*P),x,float('inf'))[0]
    # z=a_R/a: H = hz*z^2*sqrt(1+V/(bath*z^4))*sqrt(1-rho/rho_c).
    def integrand(z):
        return 1/sqrt((1+V/(bath*z**4))*(1-(bath*z**4+V)/rho_c))
    # Split near the finite lower limit, where the frozen spectator term is largest.
    split=min(1.,10/Y)
    I = quad(integrand,1/Y,split)[0] + quad(integrand,split,1)[0]
    rad_scale=1/(A**3*tB*hz)
    transfer=(pre+rad_scale*I)/J
    scalar_rms=C*kappa**(1.5-NU)*transfer/(M*tB)
    assert abs(H_R/sqrt(rho_R*(1-rho_R/rho_c)/(3*M*M))-1)<1e-12
    T_osc=(90*radiation/(pi*pi*G))**.25*sqrt(M*MASS)
    # End of the integrated decay, where relativistic degrees of freedom still equal 106.75.
    T_end=T_osc*exp(-13)*ENTROPY**(1/3)
    assert abs(temp/Y/T_osc-1)<1e-12
    return dict(rho_c_mpl4=exp(log_density),kappa=kappa,a_B=a_B,a_R=a_R,
                tB_GeV_inverse=tB,H_R_GeV=H_R,T_R_GeV=temp,k_over_aR_HR=K/(a_R*H_R),
                a_osc_over_a_R=Y,transfer_relative_to_infinite_dust_family=transfer,
                density_ratio_vs_using_infinite_quasidust_plateau_at_same_pivot=1/transfer**2,
                post_osc_residual_momentum_per_efold_relative=rad_scale/(Y*J*transfer),
                scalar_power=(NS_DERIV*scalar_rms)**2,
                frozen_component_fraction_at_transition=V/rho_R,T_osc_GeV=T_osc,
                T_at_N13_GeV=T_end,background_H_at_osc_over_m=sqrt(1-3*M*M*MASS*MASS/rho_c))


def run():
    rows={}
    for x in [100,1000,10000]:
        root=brentq(lambda l: log(state(x,l)['scalar_power']/AS),log(1e-16),log(1e-12),xtol=1e-13)
        r=state(x,root)
        assert abs(r['scalar_power']/AS-1)<1e-11 and r['k_over_aR_HR']<1e-15
        assert r['H_R_GeV']>MASS>gamma*MASS and r['T_at_N13_GeV']>160 and residual<1e-14
        rows[str(x)]=r
    def decay_balance(n):
        log_rad4, matter_ratio = expansion(s0, 4800, n)
        return 2*log_rad4 - 2*n + .5*log(1+matter_ratio) - log(gamma)
    n_decay=brentq(decay_balance, 0, 13)
    log_rad4,_=expansion(s0,4800,n_decay)
    T_decay=(90/(pi*pi*G))**.25*sqrt(M*MASS)*exp(log_rad4-n_decay)
    return dict(N_at_H_eq_Gamma=n_decay,T_at_H_eq_Gamma_GeV=T_decay,w=W,ns=.9649,pivot_inverse_Mpc=K_PIVOT_PER_MPC,pivot_GeV=K,
                entropy_ratio=ENTROPY,oscillator_mass_GeV=MASS,decay_rate_GeV=gamma*MASS,
                curvaton_to_radiation_at_N13=residual,transitions=rows)


if __name__=='__main__':
    Path(__file__).with_name('thermal-pivot-results.json').write_text(json.dumps(run(),indent=2)+'\n')
