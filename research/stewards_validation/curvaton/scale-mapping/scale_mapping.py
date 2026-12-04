"""Map the dust benchmark to an adiabatic thermal history and its long-wave shear."""
import json
import math
import sys
from pathlib import Path

CURVATON = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CURVATON))
from continuous_decay import expansion, radiation, s0

PI = math.pi
# Natural units unless a conversion is specified. Reduced M_Pl throughout.
MPL_GEV = 2.435e18
HBARC_GEV_M = 1.973269804e-16
MPC_M = 3.085677581491367e22
KELVIN_GEV = 8.617333262145e-14
K_PIVOT_PER_MPC = 0.05
T_GAMMA_GEV = 2.72548 * KELVIN_GEV
G_STAR_S_TODAY = 2.0 + (7.0 / 8) * 6 * (4.0 / 11)
G_STAR_HOT = 106.75
C_M_PER_SECOND = 299792458


def simpson(function, lower, upper, intervals):
    if lower >= upper:
        return 0.0
    step = (upper - lower) / intervals
    sums = math.fsum((4 if i % 2 else 2) * function(lower + i * step)
                     for i in range(1, intervals))
    return step * (function(lower) + sums + function(upper)) / 3


def shear_coefficient(k, lower, upper, mass_length, intervals):
    """Return (d(shear^2/H^2)/d ln k)/k^3 with k, p measured in units 1/L0."""
    def radial(p):
        def bound(edge):
            return (p - edge) * (p + edge) / (2 * p * k) + k / (2 * p)

        def angular(mu):
            q = math.sqrt((p - k)**2 + 2 * k * p * (1 - mu))
            # Algebraic difference (q-p)/k stays well conditioned down to the CMB pivot.
            separation = (k - 2 * p * mu) / (q + p)
            return (p**3 / q) * (1 - mu**2) * separation**2 * (1 + (1/p + 1/q)**2)

        return simpson(angular, max(-1.0, bound(upper)), min(1.0, bound(lower)), intervals)

    edges = sorted({lower, upper, *(v for v in (lower+k, upper-k) if lower < v < upper)})
    result = math.fsum(simpson(radial, a, b, intervals) for a, b in zip(edges, edges[1:]))
    return result / (128 * PI**4 * mass_length**4)


def limiting_coefficient(lower, upper, mass_length):
    return ((upper**3-lower**3)/3 + 4*(upper-lower)) / (480*PI**4*mass_length**4)


def thermal_map(mass_length, entropy_ratio, radiation_fraction, net_efolds):
    length_m = mass_length * HBARC_GEV_M / MPL_GEV
    h_end_gev = 2 * MPL_GEV / mass_length
    t_rad = (90*radiation_fraction/(PI**2*G_STAR_HOT))**0.25 * math.sqrt(h_end_gev*MPL_GEV)
    a_rad = T_GAMMA_GEV / t_rad * (G_STAR_S_TODAY / (G_STAR_HOT*entropy_ratio))**(1/3)
    a_end = a_rad * math.exp(-net_efolds)
    x = K_PIVOT_PER_MPC * length_m / (MPC_M*a_end)
    one_hz = C_M_PER_SECOND * a_end / (2*PI*length_m)
    assert math.isclose(x*one_hz, K_PIVOT_PER_MPC*C_M_PER_SECOND/(2*PI*MPC_M), rel_tol=1e-14)
    return dict(temperature_radiation_GeV=t_rad, scale_factor_radiation=a_rad,
                scale_factor_endpoint=a_end, cmb_pivot_times_L0=x, x_one_equivalent_Hz_today=one_hz,
                net_efolds_for_x_one=net_efolds-math.log(x))


def main():
    baseline = json.loads((CURVATON/'vector-source/metric-results.json').read_text())
    lower, upper = baseline['band_p_times_L0']
    mass_length = baseline['Mpl_times_L0']
    n1, residual = expansion(s0, 4800, 12.5)
    n2, _ = expansion(s0, 9600, 13.0)
    # Comoving entropy is (rho_r a^4)^(3/4) for a fixed relativistic content.
    entropy = (math.exp(4*n2) / radiation)**0.75
    assert abs(n1-n2) < 1e-09 and residual < 1e-10
    anchors = {str(f): thermal_map(mass_length, entropy, f, 0) for f in (1., 1e-4, 1e-12)}
    x = anchors['1.0']['cmb_pivot_times_L0']
    coefficient = limiting_coefficient(lower, upper, mass_length)
    rows = []
    for k in (.1, .03, .01, .003, .001, 1e-5, 1e-8):
        coarse = shear_coefficient(k, lower, upper, mass_length, 128)
        fine = shear_coefficient(k, lower, upper, mass_length, 256)
        assert abs(coarse/fine-1) < 5e-7
        rows.append(dict(kL0=k, numerical_coefficient=fine, ratio_to_limit=fine/coefficient,
                         coarse_to_fine_relative_change=coarse/fine-1))
    historical = next(r for r in baseline['spectra'] if r['kL0']==0.1)
    ratio = rows[0]['numerical_coefficient'] * .1**3 / historical['normal_shear_squared_over_H_squared_per_logk']
    assert abs(ratio-1) < 2e-7 and abs(rows[-1]['ratio_to_limit']-1) < 1e-7
    x_one_test = thermal_map(mass_length, entropy, 1., anchors['1.0']['net_efolds_for_x_one'])
    assert abs(x_one_test['cmb_pivot_times_L0']-1) < 1e-13
    result = dict(mpl_L0=mass_length, scalar_leg_band=[lower,upper], k_pivot_per_Mpc=K_PIVOT_PER_MPC,
                  radiation_entropy_after_over_before=entropy, thermal_anchors_at_zero_net_efolds=anchors,
                  shear_over_H2_per_logk_leading_coefficient=coefficient,
                  pivot_band_shear_over_H2_per_logk_at_unit_radiation_anchor=coefficient*x**3,
                  historical_k_0p1_ratio=ratio, integrations=rows)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
