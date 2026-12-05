"""Check rounded manuscript numbers against the committed numerical receipts."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
tex = (ROOT/"a3m-review.tex").read_text()
def read(folder):
    return json.loads((ROOT.parent/folder/"results.json").read_text())["cases"]
smooth = read("smooth-history")
row = next(v for v in smooth if v["width_y"] == .2)
sharp = read("smoothing")[-1]
uv = read("junction-uv")[-1]
potential = next(v for v in read("canonical-matter") if v["width_y"] == .2)
def check(value, token, precision):
    assert abs(value-float(token)) <= precision and token in tex, token
check(sharp["rho_unreduced"],"0.2996",.00005)
check(sharp["preparation_to_switch_efolds"],"109.0",.05)
check(sharp["stiff_efolds"],"2.303",.0005)
check(sharp["initial_shear_for_one_percent_at_switch"]*1e145,"3.57",.005)
check(uv["occupation_coefficient_per_log_k_over_rho_c"],"1.35",.005)
check(uv["sqrt_U_before_over_aB_in_unreduced_Planck_masses"],"3.88",.005)
check(row["rho_c_unreduced_planck4"],"0.3321",.00005)
check(row["max_initial_shear_fraction"]*1e145,"4.19",.005)
check(smooth[-1]["rho_c_unreduced_planck4"],"0.29975",.000005)
check(100*abs(smooth[-1]["rho_c_unreduced_planck4"]/sharp["rho_unreduced"]-1),"0.051",.0005)
check(potential["Vphiphi_bounce_in_rhoc_over_M2"],"-41.33",.005)
check(potential["sqrt_abs_Vphiphi_over_mPlanck"],"18.57",.005)
metric = json.loads((ROOT.parent/"metric-constraints/results.json").read_text())
assert len(metric) == 5 and max(r["max_reference_error"] for r in metric) <= 2.60e-11
assert "2.60" in tex and "fig:adiabatic-paths" in tex
# FPV (3),(19),(20) in their G=1 units. Differentiate the potential independently.
from math import acosh, cosh, pi, sqrt, tanh
eps, fraction = .0029, 2.1e-15
alpha = sqrt(6*pi*(1-eps))
value = fraction/(1+fraction)
psi = acosh(sqrt((1-eps)/(2*value)))/alpha
def potential_over_rhoc(x):
    return (1-eps)/(2*cosh(alpha*x)**2)
slope = -2*alpha*tanh(alpha*psi)*value
step = 1e-5
finite = (potential_over_rhoc(psi+step)-potential_over_rhoc(psi-step))/(2*step)
assert abs(finite/slope-1)<2e-8
check(-slope*1e14,"1.82",.005)
calibration = json.loads((ROOT.parent/"phase-response/calibration.json").read_text())
for model, tokens in [
    ("dust_at_same_rate", ("20.33887", "-0.32052", "-2.37381")),
    ("resolved", ("26.95917", "-0.87282", "0.21396")),
    ("linear_matched_dust", ("26.95917", "-0.87381", "0.21662")),
]:
    for field, token in zip(("N1", "f_local", "g_local"), tokens):
        check(calibration[model][field], token, .000005)
abundance = json.loads((ROOT.parent/"phase-response/abundance.json").read_text())
check(abundance["predicted_ratio"], "0.166713", .0000005)
check(abundance["fitted_ratio"], "0.166300", .0000005)
inherited = json.loads((ROOT.parent/"finite-wavelength-decay/phase-match/inherited-results.json").read_text())
mode = next(row for row in inherited["rows"] if row["q"] == .0003)
for (_, imaginary), token in zip(mode["zeta_complex"], ("126.52781", "5.85515", "-0.20453")):
    check(imaginary, token, .000005)
for name, expected in json.loads((ROOT/"render-receipt.json").read_text())["sha256"].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected, name
print("Candidate numbers and artifact SHA-256 values verified.")
