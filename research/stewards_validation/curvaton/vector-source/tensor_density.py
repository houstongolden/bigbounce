"""Joint amplitude test for the canonical tensor extension of the dust background."""
import json
from math import isclose, pi, sqrt
from pathlib import Path

root = Path(__file__).resolve().parent
pivot = json.loads((root/'pivot-matching-results.json').read_text())
bounce = json.loads((root/'dust-bounce-transfer.json').read_text())
scalar_power = pivot['planck_As']
ns = pivot['N_s']
r_limit = 0.036  # BK18 at k=0.05/Mpc, 95% upper limit
# Delta_T^2 = 8 Delta_sigma^2 / M^2; Delta_sigma^2 = 1/(36 t_B^2).
# t_B^2 = 4 M^2/(3 rho_c) and m_Pl^4=(8 pi)^2 M^4.
reduced_to_unreduced = (8*pi)**2
rho_cap = 6 * scalar_power * r_limit / reduced_to_unreduced
scalar_match = bounce['required_rho_c_unreduced_planck4']
r_from_density = scalar_match * reduced_to_unreduced / (6*scalar_power)
r_from_conversion = 8/ns**2
assert isclose(r_from_density, r_from_conversion, rel_tol=1e-12)
assert isclose(8/(1/sqrt(3))**2, 24, rel_tol=1e-14)  # canonical single-field dust control
max_tensor_gain = sqrt(rho_cap/bounce['example_rho_c_unreduced_planck4'])
max_relative_gain = ns*sqrt(r_limit/8)
assert isclose(max_tensor_gain/bounce['required_post_plateau_gain_at_example'],max_relative_gain,rel_tol=1e-12)
print(json.dumps(dict(k_pivot_per_Mpc=pivot['pivot_Mpc_inverse'], A_s=scalar_power,
    r_BK18_95_upper=r_limit, N_s=ns, scalar_matched_density_unreduced=scalar_match,
    r_at_unit_gains=r_from_conversion, density_times_tensor_gain_squared_max_unreduced=rho_cap,
    example_density_unreduced=bounce['example_rho_c_unreduced_planck4'],
    max_abs_tensor_gain_at_example=max_tensor_gain,
    max_tensor_to_scalar_gain_single_source=max_relative_gain),indent=2))
