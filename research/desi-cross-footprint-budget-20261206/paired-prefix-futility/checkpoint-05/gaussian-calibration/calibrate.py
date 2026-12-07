"""Evaluate nested-prefix gate probabilities in the two single-axis Gaussian limits."""
import json
import math
from scipy.integrate import quad
from scipy.special import betainc, betaln

def cdf(a, b, x):
    def density(t):
        return math.exp((a-1)*math.log(t) + (b-1)*math.log1p(-t) - betaln(a,b))
    result = betainc(a,b,x)
    independently_integrated, _ = quad(density, 0, x, epsabs=2e-13)
    assert abs(result-independently_integrated) < 2e-12
    return result

thresholds = (.95, 1.05)
qso_factor = (32/48)*(31/47)
lrg_factor = (32/24)*(31/23)
results = {
    "qso_only_true_se_ratio": math.sqrt(32/48),
    "lrg_only_true_se_ratio": math.sqrt(32/24),
    "thresholds": [{
        "threshold": threshold,
        "qso_only_probability_measured_exceeds_threshold": cdf(31/2,16/2,qso_factor/threshold**2),
        "lrg_only_probability_measured_passes_threshold": cdf(23/2,8/2,threshold**2/lrg_factor),
    } for threshold in thresholds],
}
print(json.dumps(results,indent=2,allow_nan=False))
