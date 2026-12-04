"""Time and perturbative homogeneous shear requirements for the pinned thermal pivot."""
from pathlib import Path
from math import exp, expm1, log, log1p
import json

ROOT = Path(__file__).resolve().parent
X_END = 10.
F_END = .01


def run():
    inputs = json.loads((ROOT/'thermal-pivot-results.json').read_text())
    w = inputs['w']
    kappa = inputs['transitions']['1000']['kappa']
    p = 2/(3*(1+w))
    ln10 = log(10.)
    def log_ratio(log_x):
        # Exact k/(a|H|); stable for |t| many orders above the bounce scale.
        return log(kappa/p)+(1-p)*log_x+(1-p/2)*log1p(exp(-2*log_x))
    rows = []
    for ratio in (1,10,100):
        low, high = log(X_END), 512.
        assert log_ratio(low) < log(ratio) < log_ratio(high)
        for _ in range(100):
            mid = (low+high)/2
            if log_ratio(mid) < log(ratio):
                low = mid
            else:
                high = mid
        log_x = (low+high)/2
        assert abs(expm1(log_ratio(log_x)-log(ratio))) < 1e-13
        # Independent far-branch power-law inversion.
        assert abs(log_x-log(ratio*p/kappa)/(1-p)) < 1e-12
        log_a = p*(log_x+.5*log1p(exp(-2*log_x)))
        n = log_a - (p/2)*log1p(X_END**2)
        growth = 3*(1-w)*n
        # Cross-check directly from rho/rho_c=1/(1+x^2) and shear proportional to a^-6.
        density_growth = 2*log_x+log1p(exp(-2*log_x))-log1p(X_END**2)
        assert abs(growth-(6*n-density_growth)) < 1e-12
        rows.append(dict(initial_k_over_a_absH=ratio,log10_abs_t_over_tB=log_x/ln10,
                         contraction_efolds_to_minus_10tB=n,log10_shear_fraction_growth=growth/ln10,
                         max_initial_shear_fraction=F_END*exp(-growth),
                         log10_max_initial_shear_fraction=(log(F_END)-growth)/ln10))
    for i in range(2):
        assert abs(rows[i+1]['contraction_efolds_to_minus_10tB']-
                   rows[i]['contraction_efolds_to_minus_10tB']-p*ln10/(1-p))<1e-11
    return dict(w=w,kappa=kappa,thermal_transition_t_over_tB=1000,
                endpoint_t_over_tB=-X_END,endpoint_rho_over_rho_c=1/(1+X_END**2),
                max_endpoint_shear_fraction=F_END,rows=rows)


if __name__=='__main__':
    (ROOT/'contraction-shear-results.json').write_text(json.dumps(run(),indent=2)+'\n')
