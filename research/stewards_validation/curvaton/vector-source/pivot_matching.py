"""Evaluate necessary pivot matching conditions; no bounce transfer is fitted."""
from math import exp, pi, sqrt
from pathlib import Path
import importlib.util
import json

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('continuous_decay', here.parent/'continuous_decay.py')
decay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decay)

A = exp(3.044)*1e-10
efficiency, fnl, _ = decay.check(9600,.002,13)
nsig = 2*efficiency/(3*decay.s0)
nss = 6*fnl*nsig**2/5
needed = sqrt(A)/nsig
for s in (.0001,.001,.02):
    assert decay.expansion(s,2400,12.5) == decay.expansion(-s,2400,12.5)
rows = []
for x in (.01,.5,1.,2.):
    # Diagnostic inversions with f_sigma=1, no other scalar, linear field transfer T.
    raw = sqrt(1+x*x)/(2*pi*1e5)
    rows.append(dict(x=x,free_delta_s_at_MplL0_1e5=raw,required_abs_T=needed/raw,
                     MplL0_over_abs_T=nsig*sqrt(1+x*x)/(2*pi*sqrt(A)),
                     free_scalar_tilt_minus_one=2*x*x/(1+x*x)))
out = dict(planck_As=A,pivot_Mpc_inverse=.05,s_osc=decay.s0,N_s=nsig,N_ss=nss,
           required_delta_s_osc_rms_per_log_k=needed,
           required_fractional_field_fluctuation=needed/decay.s0,
           homogeneous_zero_N_s=0.,conditional_matching_diagnostics=rows)
(here/'pivot-matching-results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
