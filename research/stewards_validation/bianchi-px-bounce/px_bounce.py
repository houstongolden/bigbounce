"""Reconstruct a single P(X,phi) Bianchi I bounce and test its principal symbol."""
import json
import math

from scipy.integrate import quad
from scipy.optimize import brentq

W_ASYMPTOTIC = -0.0029
P = 1 / (3 * (1 + W_ASYMPTOTIC))
INCOMING = -10.0
INCOMING_SHEAR = 0.01
KINETIC_FLOOR = .05
Q = (-1.0, -1.0, 2.0)


def background(t, sigma_b_sq):
    a = (1 + t*t)**P
    h = 2*P*t/(1+t*t)
    dh = 2*P*(1-t*t)/(1+t*t)**2
    ddh = 4*P*t*(t*t-3)/(1+t*t)**3
    shear = sigma_b_sq * a**-6
    rho = 3*h*h-shear
    pressure = -2*dh-3*h*h-shear
    return a, h, dh, ddh, shear, rho, pressure


def reconstruct(t, sigma_b_sq, kinetic_floor):
    a, h, dh, ddh, shear, rho, pressure = background(t, sigma_b_sq)
    gradient = -2*(dh+shear)
    kinetic = 2*math.hypot(dh+shear, kinetic_floor*2*P/(1+t*t)**2)
    # Along phi=t at X=1/2, time derivatives are ordinary phi derivatives.
    gradient_prime = -2*ddh+12*h*shear
    pressure_prime = -2*ddh-6*h*dh+6*h*shear
    kg = gradient_prime-pressure_prime+3*h*gradient
    return {
        "a": a, "H": h, "Hdot": dh, "shear_squared": shear,
        "rho": rho, "pressure": pressure, "P_X": gradient,
        "P_XX": kinetic-gradient, "kinetic": kinetic, "c_s_squared": gradient/kinetic,
        "scalar_eom_residual": kg,
    }


def diagnostics(sigma_b_sq, kinetic_floor):
    edge = brentq(lambda t: reconstruct(t, sigma_b_sq, kinetic_floor)["P_X"], 0, 10)
    rows = [reconstruct(INCOMING + i/4096 * (-2*INCOMING), sigma_b_sq, kinetic_floor)
            for i in range(4097)]
    max_kg = max(abs(row["scalar_eom_residual"]) for row in rows)
    assert max_kg < 2e-14 and min(row["kinetic"] for row in rows) > 0
    assert all((row["P_X"] < 0) == (row["c_s_squared"] < 0) for row in rows)

    def beta_integral(t):
        value, _ = quad(lambda s: (1+s*s)**(-3*P), 0, t, epsabs=1e-13, epsrel=1e-13)
        return math.sqrt(sigma_b_sq/3)*value

    def angular_integral(m, accuracy, derivative=False):
        def integrand(t):
            row = reconstruct(t, sigma_b_sq, kinetic_floor)
            f = beta_integral(t)
            transverse = math.exp(-2*Q[0]*f)
            axial = math.exp(-2*Q[2]*f)
            norm = math.sqrt((1-m)*transverse + m*axial)
            weight = math.sqrt(max(0., -row["c_s_squared"]))/row["a"]
            return weight * (axial-transverse)/(2*norm) if derivative else weight*norm
        return quad(integrand, -edge, edge, epsrel=accuracy,
                    epsabs=accuracy, points=[0.0], limit=140)[0]

    diagnostics = {}
    for label, m in (("transverse", 0), ("axial", 1), ("oblique_45_deg", .5)):
        integral = angular_integral(m, 2e-11)
        coarse = angular_integral(m, 2e-8)
        assert math.isclose(coarse, integral, rel_tol=1e-7, abs_tol=1e-10)
        diagnostics[label] = integral

    optimum = None
    if sigma_b_sq > 0:
        slopes = tuple(angular_integral(m, 2e-11, True) for m in (0, 1))
        assert slopes[0] > 0 and slopes[1] < 0
        m_peak = brentq(lambda m: angular_integral(m, 2e-11, True), 0, 1)
        peak = angular_integral(m_peak, 2e-11)
        curve = [angular_integral(m/128, 2e-8) for m in range(129)]
        dense = max(curve)
        assert dense <= peak+1e-9 and peak-dense < 1e-4
        optimum = {"cos_squared": m_peak, "angle_from_axis_degrees": math.degrees(math.acos(math.sqrt(m_peak))),
                   "leading_exponent_per_K_b_T": peak, "derivative_at_endpoints": slopes,
                   "maximum_on_129_point_grid": dense,
                   "grid_uniform_in_cos_squared": curve}

    return {
        "unstable_interval": [-edge, edge], "at_bounce": reconstruct(0, sigma_b_sq, kinetic_floor),
        "kinetic_floor_parameter": kinetic_floor, "kinetic_min_on_sampled_window": min(r["kinetic"] for r in rows),
        "background_eom_max_absolute_residual": max_kg,
        "leading_short_wavelength_exponent_per_K_b_T": diagnostics,
        "maximum_over_directions": optimum,
    }


def main():
    a, h, *_ = background(INCOMING, 0)
    shear_b = 3*h*h * INCOMING_SHEAR/(1 + INCOMING_SHEAR) * a**6
    incoming = reconstruct(INCOMING, shear_b, KINETIC_FLOOR)
    assert math.isclose(incoming["shear_squared"]/incoming["rho"], INCOMING_SHEAR, rel_tol=1e-13)
    baseline = diagnostics(shear_b, KINETIC_FLOOR)
    isotropic = diagnostics(0.0, KINETIC_FLOOR)
    assert baseline["unstable_interval"][1] > isotropic["unstable_interval"][1]
    times = [-2.5+5*i/450 for i in range(451)]
    plot_data = {
        "t_over_T": times,
        "isotropic_c_s_squared": [reconstruct(t, 0, KINETIC_FLOOR)["c_s_squared"] for t in times],
        "anisotropic_c_s_squared": [reconstruct(t, shear_b, KINETIC_FLOOR)["c_s_squared"] for t in times],
    }
    weak_shear_angles = {}
    for r in (1e-6, 1e-5, 1e-4):
        weak = diagnostics(3*h*h*r/(1+r)*a**6, KINETIC_FLOOR)["maximum_over_directions"]
        weak_shear_angles[str(r)] = weak["angle_from_axis_degrees"]
    weak_limit = math.degrees(math.acos(math.sqrt(2/3)))
    assert abs(weak_shear_angles["1e-06"]-weak_limit) < .01
    print(json.dumps({
        "units": "reduced Planck mass and bounce time equal to one",
        "w_asymptotic": W_ASYMPTOTIC, "p": P, "q": Q,
        "incoming_time": INCOMING, "incoming_shear_to_density": INCOMING_SHEAR,
        "incoming_pressure_to_density": incoming["pressure"]/incoming["rho"],
        "shear_squared_at_bounce": shear_b,
        "with_shear": baseline, "isotropic": isotropic, "time_curve": plot_data,
        "weak_shear_angle_limit_degrees": weak_limit, "weak_shear_checks_degrees": weak_shear_angles,
        "kinetic_choice_checks": {str(eps): diagnostics(shear_b, eps)
                                  for eps in (.02, .1)},
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
