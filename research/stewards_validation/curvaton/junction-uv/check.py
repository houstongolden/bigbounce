"""One-field ultraviolet occupation at the two idealized jumps; natural units."""
import hashlib
import json
from math import pi, sqrt
from pathlib import Path

here = Path(__file__).resolve().parent
path = here.parent / "smoothing/results.json"
source = json.loads(path.read_bytes())
cases = []
for row in source["cases"]:
    w_in = row["we"]
    w_out = source["w_dust"]
    rho_unreduced = row["rho_unreduced"]
    # Set a_B = M_reduced = 1. Absolute frequencies below are in reduced Planck units.
    rho = (8*pi)**2 * rho_unreduced
    before = (1+w_in)*rho/2
    after = (1+w_out)*rho/2
    jump = after-before
    coeff = jump**2/(32*pi**2*rho)
    assert abs(coeff - (w_out-w_in)**2*rho_unreduced/2) < 1e-13
    pe = 2/(3*(1+w_in))
    f = row["f"]
    ratio = f**(1-pe)*(1-2*f)
    # Match two constant-frequency normalized plane waves. This checks the
    # leading jump separately from continuous evolution and other junctions.
    tests = []
    for factor in (10, 100, 1000):
        k = factor*sqrt(before)
        left, right = sqrt(k*k-before), sqrt(k*k-after)
        # Rationalized subtraction of square roots for the exact step.
        beta = -jump / (2*(left+right)*sqrt(left*right))
        alpha = (left+right)/(2*sqrt(left*right))
        assert abs(alpha**2-beta**2-1)<1e-13
        ratio_to_limit = k**4*beta**2/(2*pi**2*rho)/coeff
        tests.append({"k_over_sqrt_U_in":factor, "occupation_energy_over_asymptote":ratio_to_limit})
    assert abs(tests[-1]["occupation_energy_over_asymptote"]-1) < 2e-6
    cases.append({"switch_density_ratio":f, "matched_density_unreduced":rho_unreduced,
                  "bounce_jump_over_aB2_in_reduced_Planck_units":jump,
                  "occupation_coefficient_per_log_k_over_rho_c":coeff,
                  "sqrt_U_before_over_aB_in_unreduced_Planck_masses":sqrt(before/(8*pi)),
                  "incoming_switch_jump_over_bounce_jump":ratio, "local_step_checks":tests})
print(json.dumps({"case_source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                  "field":"one real massless minimally coupled scalar",
                  "coefficient":"isolated bounce jump, redshifted back to a_B", "cases":cases},indent=2))
