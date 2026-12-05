"""Hold each fitted PNG response product fixed and re-evaluate the 72 native bandpowers."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"calibration"))
from compress_model import P, load_model, predict


def run():
    fixture = HERE.parent/"synthetic-fixture"
    fitfile = fixture/"receipt.json"
    receipt = json.loads(fitfile.read_bytes())
    covfile = fixture/"covariance.json"
    assert hashlib.sha256(covfile.read_bytes()).hexdigest() == receipt["artifact_sha256"]
    cov = np.array(json.loads(covfile.read_bytes())["covariance"])
    tables, observed, grid, windows = load_model()
    assert len(grid) == len(observed) == 72 and P == 1.6
    result = {}
    for label, covariance in [
        ("joint",cov), ("block_diagonal",block_diag(cov[:36,:36],cov[36:,36:])),
        ("identity",np.eye(72)*1e8),
    ]:
        fit = receipt[label]
        b = np.array([fit[side]["b"] for side in ("low","high")])
        f = np.array([fit[side]["fnl"] for side in ("low","high")])
        u = f*(b-P)
        original = np.concatenate([predict(table,bi,fi) for table,bi,fi in zip(tables,b,f)])
        worst = 0.
        check_cases = []
        shift = (u[1]*(b[0]-P) - u[0]*(b[1]-P))/(u[0]+u[1])
        for p1,p2 in [(P+shift,P-shift),*((p,p) for p in (1.,1.4,1.6)),*itertools.product((1.5,1.7),repeat=2)]:
            new_f = u/(b-[p1,p2])
            new_u = new_f*(b-[p1,p2])
            spectrum = np.concatenate([np.array([bi**2,bi*v,v*v,bi,v,1.])@table
                                       for table,bi,v in zip(tables,b,new_u)])
            np.testing.assert_allclose(spectrum,original,rtol=1e-13,atol=1e-8)
            residual = observed-spectrum
            chi2 = float(residual@np.linalg.solve(covariance,residual))
            np.testing.assert_allclose(chi2,fit["joint_chi2"],atol=1e-7,rtol=0)
            worst = max(worst, float(np.max(np.abs(spectrum-original))))
            check_cases.append(dict(p_low=p1,p_high=p2,f_low=new_f[0],f_high=new_f[1],
                                    contrast=new_f[1]-new_f[0],chi2=chi2))
        equal_f = u/(b-np.array([P+shift,P-shift]))
        np.testing.assert_allclose(equal_f[0],equal_f[1],rtol=1e-12)
        result[label] = dict(b=b.tolist(),u=u.tolist(),scenarios=check_cases,
            symmetric_shift_at_zero=float(shift),common_amplitude_at_zero=equal_f[0],
            max_absolute_bandpower_change=worst)
    return dict(fit_sha256=hashlib.sha256(fitfile.read_bytes()).hexdigest(),windows=windows,
                bands=72,training_kind=receipt['training_kind'],cases=result)


if __name__ == '__main__':
    r = run()
    (HERE/'results.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    print([(k,v['symmetric_shift_at_zero'],v['max_absolute_bandpower_change']) for k,v in r['cases'].items()])
