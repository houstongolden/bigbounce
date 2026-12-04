"""Check radial displacement results and report fixed-weight matched comparisons."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_text())


def odd(case, control=False):
    p = np.asarray(case["power_native"])
    norms = np.asarray(case["norms"])
    fixed = p*(norms/norms[0])[:,None,None]
    i = 3 if control else 1
    result = (fixed[i]-fixed[i+1])/2
    np.testing.assert_allclose(result,case["control_odd" if control else "fixed_odd"])
    return result


def report(x):
    x = np.asarray(x)
    return dict(mean=x.mean(axis=0).tolist(), se=(x.std(axis=0,ddof=1)/len(x)**.5).tolist())


def project(x, t):
    return np.sum(x*t,axis=-1)/np.sum(t*t,axis=-1)


def main():
    real, radial, fine = [read(f) for f in ("results.json","radial.json","radial-128.json")]
    assert radial["growth_rate"]>0 and fine["estimator_mesh"]==128
    assert radial["catalog_sha256"]==real["catalog_sha256"]==fine["catalog_sha256"]
    assert real["window_sha256"]==radial["window_sha256"]==fine["window_sha256"]
    assert [c["seed"] for c in real["cases"]]==[c["seed"] for c in radial["cases"]]
    assert radial["cases"][0]["seed"]==fine["cases"][0]["seed"]
    np.testing.assert_array_equal(radial["nmodes"],fine["nmodes"])
    np.testing.assert_allclose(radial["k"],fine["k"],atol=1e-14)
    t = np.array(radial["template_per_unit"])
    t0 = np.array(real["template_per_unit"])
    y = np.array([odd(c) for c in radial["cases"]])
    baseline = np.array([odd(c) for c in real["cases"]])
    null = np.array([odd(c,True) for c in radial["cases"]])
    correction = odd(fine["cases"][0])-y[0]
    return dict(radial_amplitude_by_ell=report(project(y,t)),null_by_ell=report(project(null,t)),
                velocity_only_by_ell=report(project(y-baseline,t-t0)),
                velocity_bandpower=report(y-baseline), velocity_theory=(100*(t-t0)).tolist(),
                first_seed_mesh_delta=correction.tolist(),
                mesh_relative_l2=(np.linalg.norm(correction,axis=1)/np.linalg.norm(y[0],axis=1)).tolist(),
                radial_rms_mpc_h=[c["radial_rms"] for c in radial["cases"]])


if __name__ == "__main__":
    print(json.dumps(main(),indent=2))
