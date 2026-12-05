"""Exercise both latitude fits on measured mock-1 spectra, without inference on observed data."""
import json
import numpy as np
from scipy.optimize import minimize_scalar
from matched_response import ROOT, background, fit, forward_basis, kernel, predict, sha


def profile_check(coeff, target):
    # At fixed fNL the power is quadratic in b. Find every stationary
    # bias in the allowed interval and evaluate both endpoints explicitly.
    def best(fnl):
        c = predict(coeff,0.,fnl)-target
        plus = predict(coeff,1.,fnl)-target
        minus = predict(coeff,-1.,fnl)-target
        a = (plus+minus)/2-c
        d = (plus-minus)/2
        roots = np.roots([2*(a@a),3*(a@d),(d@d)+2*(a@c),d@c])
        biases = [1.,5.] + [float(v.real) for v in roots if abs(v.imag)<1e-7 and 1.<v.real<5.]
        return min((np.linalg.norm(a*b*b+d*b+c),b) for b in biases)
    grid = np.arange(-1000.,1001.)
    losses = np.array([best(v)[0] for v in grid])
    candidates = [grid[0],grid[-1]]
    for i in np.flatnonzero((losses[1:-1]<=losses[:-2]) & (losses[1:-1]<=losses[2:]))+1:
        result = minimize_scalar(lambda x:best(x)[0],bounds=grid[[i-1,i+1]],method="bounded")
        candidates.append(result.x)
    score, fnl, b = min((best(v)[0],v,best(v)[1]) for v in candidates)
    return dict(b=float(b),fnl=float(fnl),rms_power_residual=float(score/np.sqrt(len(target))),
                interior_basins=len(candidates)-2)


def main():
    source = ROOT/"fft-full.json"
    mock = json.loads(source.read_text())
    if mock["mock"] != 1:
        raise ValueError("dev mock mismatch")
    _, rate = background()
    rows = []
    for side in ("low","high"):
        for selector in (side,"full"):
            operators, data, hashes = [], [], {}
            for cap in ("NGC","SGC"):
                stem = f"window-mock1-{cap}-{selector}"
                matrix,kin,kout,digest = kernel(stem)
                metadata = json.loads((ROOT/(stem+".json")).read_text())
                if any(mock["checksum_sha256"].get(k)!=v for k,v in metadata["source_sha256"].items()):
                    raise ValueError("window/measurement input mismatch")
                band = mock["splits"][cap+"_"+side]
                for output in kout:
                    np.testing.assert_allclose(output,band["k"],atol=1e-14)
                operators.append(forward_basis(kin,matrix,rate))
                data.extend([band["P0"],band["P2"]])
                hashes[stem] = digest
            bands = np.array(data)
            for skip in (0,1):
                mask = np.tile(np.arange(bands.shape[1])>=skip,bands.shape[0])
                joint = np.concatenate(operators,axis=1)
                row = fit(joint,bands.ravel(),mask)
                profile = profile_check(joint[:,mask],bands.ravel()[mask])
                np.testing.assert_allclose(row["rms_power_residual"],profile["rms_power_residual"],rtol=1e-9)
                np.testing.assert_allclose(row["fnl"],profile["fnl"],atol=3e-3)
                row["independent_profile"] = profile
                rows.append(dict(latitude=side,window=selector,excluded_low_bins=skip,
                                 bandpowers=int(mask.sum()),matrices=hashes,**row))
    out=dict(transfer="DESI Eq. 3, positive sqrt(P_m(k,z)/P_Phi(k)), Phi=3R/5; k in h/Mpc",scope="Single measured development realization; no observed latitude fit or significance.",
             spectra_sha256=sha(source), noise="catalog estimator auto shotnoise removed; no residual shot term",
             covariance="none; equal absolute power residual weights across caps, bins and multipoles",
             integral_constraints="no calibrated global, radial or angular correction",
             parameters="common b and fNL for both caps within each latitude fit; p=1.6 and fixed growth at z=1.491",
             results=rows)
    (ROOT/"mock1-development-fit.json").write_text(json.dumps(out,indent=2)+"\n")
    for row in rows:
        print(row["latitude"],row["window"],row["excluded_low_bins"],round(row["b"],3),round(row["fnl"],3))


if __name__ == "__main__":
    main()
