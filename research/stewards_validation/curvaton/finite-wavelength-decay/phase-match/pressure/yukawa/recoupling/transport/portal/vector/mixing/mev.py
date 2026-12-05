"""Direct millicharge and separate radiation baths through the MeV epoch."""

import argparse
import json
from math import exp, log, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import kv, roots_legendre

VECTOR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VECTOR))
from vector_portal import DEGREES_U1, FRIEDMANN, RADIATION

M_E = .0005109989507  # GeV
ALPHA = 1/137.035999177
E_SQUARED = 4*pi*ALPHA
G_DARK = .303
NEUTRINO_DOF = 5.25
T_START = .020
T_SPLIT = .0023
T_STOP = 5e-6
BUDGET = .114
BASELINE = json.loads((VECTOR/"radial-results.json").read_text())["threshold_scan"][2]["late"]["delta_N_eff"]


class ElectronBath:
    """Equilibrium photons and Fermi–Dirac electrons and positrons."""

    def __init__(self, samples=1201):
        log_t = np.linspace(log(T_STOP/5), log(T_START*2), samples)
        temperature = np.exp(log_t)
        nodes, weights = roots_legendre(112)
        x, w = 24*(nodes+1), 24*weights
        energy = np.sqrt((M_E/temperature[:, None])**2+x*x)
        boltzmann = np.exp(-energy)
        distribution = boltzmann/(1+boltzmann)
        weight = 2*x*x*w/pi**2
        rho = temperature**4 * (2*RADIATION + (energy*distribution) @ weight)
        pressure = temperature**4 * (
            2*RADIATION/3 + (distribution/energy) @ (weight*x*x/3)
        )
        susceptibility = temperature**2*((distribution*(1-distribution)) @ weight)
        self.rho = PchipInterpolator(log_t,np.log(rho))
        entropy = (rho+pressure)/temperature
        self.log_entropy = PchipInterpolator(log_t,np.log(entropy))
        self.inverse_entropy = [
            PchipInterpolator(np.log(entropy),log_t),
            PchipInterpolator(np.log(entropy+4/3*RADIATION*NEUTRINO_DOF*temperature**3),log_t),
        ]
        self.log_chi = PchipInterpolator(log_t,np.log(np.maximum(susceptibility,1e-300)))

    def state(self, temperature, neutrinos=False):
        log_t = log(temperature)
        rho = exp(self.rho(log_t))
        enthalpy = temperature*exp(self.log_entropy(log_t))
        p = enthalpy-rho
        if neutrinos:
            rho_nu = RADIATION*NEUTRINO_DOF*temperature**4
            return rho+rho_nu,p+rho_nu/3
        return rho,p

    def entropy(self, temperature, neutrinos=False):
        rho,p = self.state(temperature,neutrinos)
        return (rho+p)/temperature

    def screening(self, temperature):
        return E_SQUARED*exp(self.log_chi(log(temperature)))


class Collision:
    """Transfer integrals at unit electric millicharge; multiply by q_chi^2."""

    def __init__(self, bath, nodes=56, screening=1., elastic=True, ann_scale=1.):
        self.bath = bath
        self.elastic = elastic
        self.screening = screening
        self.ann_scale = ann_scale
        u,w = roots_legendre(nodes)
        self.u,self.w = (u+1)/2,w/2

    def one_way(self, temperature, mass=M_E):
        z0 = 2*mass/temperature
        # z-z0 = u^2 tames the pair-production threshold.
        z = z0+52*self.u**2
        beta = np.sqrt(np.maximum(0,1-(z0/z)**2))
        integrand = z**3*kv(2,z)*beta*(1+.5*(z0/z)**2)
        return E_SQUARED**2*temperature**5/(48*pi**5)*(
            self.w @ (integrand*104*self.u)
        )

    def transfer_cross_section(self, s, delta, mass, screen_visible, screen_hidden):
        """t-channel transport weighting, with t=-x*(s-m_e^2)^2/s."""
        span = delta**2/s
        x = self.u
        minus_t = span[:,None]*x
        angular = 1+(1-minus_t/delta[:,None])**2-2*mass**2*x/s[:,None]
        propagator = minus_t/((minus_t+screen_visible)*(minus_t+screen_hidden))
        return E_SQUARED**2/(8*pi)*span*((angular*propagator**2*2*x) @ self.w)

    def elastic_current(self, visible, hidden, mass=M_E):
        z0 = mass/visible
        z = z0+52*self.u
        cut = (z-z0)*(z+z0)
        delta = visible*hidden*cut
        s = mass*mass+delta
        pseudo_s = (visible*z)**2
        screen_v = self.bath.screening(visible) if mass else E_SQUARED*visible**2/3
        screen_v *= self.screening**2
        screen_h = G_DARK**2*hidden**2/3*self.screening**2
        sigma = self.transfer_cross_section(s,delta,mass,screen_v,screen_h)
        # Integrating both Boltzmann energies at fixed invariant s leaves this Bessel kernel.
        # The explicit (Tv-Th) factor enforces detailed balance.
        imbalance = cut*visible*(visible-hidden)/pseudo_s
        energy = visible*delta**2/(4*s)*imbalance*(kv(0,z)+2*kv(1,z)/z)
        ds = 104*visible*hidden*z
        return 16/(32*pi**4)*(self.w @ (ds*delta*sigma*energy))

    def current(self, visible, hidden):
        annihilation = self.ann_scale*(self.one_way(visible)-self.one_way(hidden))
        return annihilation+(self.elastic_current(visible,hidden) if self.elastic else 0.)


def initial_hidden_ratio(bath, t_split=T_SPLIT):
    # Set the initial ratio by the no-transfer instantaneous-decoupling reference.
    expansion_cubed = (bath.entropy(T_START, True) / bath.entropy(t_split, True)
                       * bath.entropy(t_split) / bath.entropy(T_STOP))
    return (T_STOP/T_START)*(4/11)**(1/3)*(
        7*BASELINE/(4*DEGREES_U1)
    )**.25 * expansion_cubed**(1/3)


def thermal_history(charge, bath, collision, *, t_split=T_SPLIT):
    sv_start = bath.entropy(T_START, True)
    em_split = bath.entropy(t_split)
    ratio_start = initial_hidden_ratio(bath, t_split)
    rho_hidden_coeff = RADIATION*DEGREES_U1

    def integrate(start, stop_temperature, initial, neutrinos):
        def equations(n, state):
            tv = exp(bath.inverse_entropy[neutrinos](state[0]-3*n))
            th = exp(state[1])
            rho,p = bath.state(tv,neutrinos)
            hidden = rho_hidden_coeff*th**4
            free_nu = 0. if neutrinos else RADIATION*NEUTRINO_DOF*(t_split*exp(start-n))**4
            h = sqrt((rho+hidden+free_nu)/FRIEDMANN)
            transfer = charge**2*collision.current(tv,th)/h
            return [-transfer/(rho+p),-1+transfer/(4*hidden)]

        target_entropy = log(bath.entropy(stop_temperature,neutrinos))

        def finish(n,state):
            return state[0]-3*n-target_entropy

        finish.terminal = True
        finish.direction = -1
        result = solve_ivp(equations,(start,start+13),initial,events=finish,rtol=3e-10,
                           atol=2e-11,max_step=.09,method="Radau")
        assert result.success and len(result.t_events[0]) == 1
        return float(result.t_events[0][0]),result.y_events[0][0]

    n_split,mid = integrate(0,t_split,[log(sv_start),log(T_START*ratio_start)],True)
    n_final,final = integrate(n_split,T_STOP,[log(em_split)+3*n_split,mid[1]],False)
    th_final = exp(final[1])
    tnu_final = t_split*exp(n_split-n_final)
    inferred_standard_neutrino_temperature = T_STOP*(4/11)**(1/3)
    n_hidden = (4*DEGREES_U1/7)*(th_final/inferred_standard_neutrino_temperature)**4
    n_free = 3*(tnu_final/inferred_standard_neutrino_temperature)**4
    return dict(
        electric_charge_over_e=charge, neutrino_split_GeV=t_split,
        hidden_delta_N_eff=n_hidden, free_streaming_N_eff=n_free,
        total_N_eff=n_hidden+n_free, expansion_from_start=n_final,
        hidden_ratio_at_neutrino_split=exp(mid[1])/t_split,
    )


def checks(bath, collision):
    temperature = .008
    massless = E_SQUARED**2*temperature**5/(6*pi**5)
    np.testing.assert_allclose(collision.one_way(temperature,mass=0),massless,rtol=2e-9)
    tv,th = .010,.0075
    mean = sqrt(tv*th)
    z = 52*collision.u
    s = mean**2*z*z
    sig = collision.transfer_cross_section(
        s,s,0.,collision.screening**2*E_SQUARED*tv**2/3,
        collision.screening**2*G_DARK**2*th**2/3,
    )
    one_way_transport = 16*mean**7/(16*pi**4)*(collision.w @ (52*z**5*sig*kv(2,z)))
    check = one_way_transport*(tv-th)/(4*mean)
    direct = collision.elastic_current(tv,th,mass=0)
    np.testing.assert_allclose(direct,check,rtol=2e-9,atol=0)
    assert collision.current(temperature,temperature) == 0
    assert collision.elastic_current(.0002,.0001) > 0
    assert collision.elastic_current(.0002,.0004) < 0
    reference = thermal_history(0.,bath,collision)
    assert abs(reference["hidden_delta_N_eff"]-BASELINE) < 1e-10
    return dict(
        massless_energy_current_over_analytic=collision.one_way(temperature,mass=0)/massless,
        elastic_massless_over_geometric_temperature_analytic=direct/check,
        no_mixing=reference,
    )


def threshold(bath, collision, t_split=T_SPLIT):
    reference = thermal_history(0.,bath,collision,t_split=t_split)
    target_total = reference["total_N_eff"]+(BUDGET-BASELINE)
    target = lambda log_q: thermal_history(10**log_q,bath,collision,t_split=t_split)["total_N_eff"]-target_total
    log_q = brentq(target,-12,-6.5,xtol=1e-7)
    row = thermal_history(10**log_q,bath,collision,t_split=t_split)
    row["additional_free_streaming_radiation"] = row["free_streaming_N_eff"]-reference["free_streaming_N_eff"]
    row["excess_over_no_mixing"] = row["total_N_eff"]-reference["total_N_eff"]
    row["equivalent_direct_kinetic_mixing"] = 10**log_q*sqrt(E_SQUARED)/G_DARK
    row["diagnostic_target_total_N_eff"] = target_total
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nodes",type=int,default=56)
    parser.add_argument("--screening",type=float,default=1.)
    parser.add_argument("--annihilation-only",action="store_true")
    parser.add_argument("--annihilation-scale",type=float,default=1.)
    parser.add_argument("--neutrino-split-MeV",type=float,default=2.3)
    args = parser.parse_args()
    bath = ElectronBath()
    collision = Collision(
        bath,args.nodes,args.screening,not args.annihilation_only,args.annihilation_scale,
    )
    out = dict(
        momentum_nodes=args.nodes, input_hidden_delta_N_eff=BASELINE,
        static_screening_multiplier=args.screening, elastic=collision.elastic,
        annihilation_scale=args.annihilation_scale,
        checks=checks(bath,collision),
        diagnostic_threshold=threshold(bath,collision,t_split=args.neutrino_split_MeV/1000),
        charge_examples=[
            thermal_history(charge,bath,collision,t_split=args.neutrino_split_MeV/1000)
            for charge in (0.,1e-11,1e-10,3e-10,1e-9)
        ],
    )
    print(json.dumps(out,indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
