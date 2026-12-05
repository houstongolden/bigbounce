"""Decompose a paired estimator shift along the residual of the same released mock."""
import json
import sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from measured import model, grid_modes, profile_check, run_mask

def main():
    old=json.loads((HERE.parent/"measured.json").read_text())
    path=model.ROOT/"fft-full.json"
    assert model.sha(path)==old["spectrum_sha256"]
    mock=json.loads(path.read_text())
    assert mock["mock"]==1
    _,rate=model.background()
    modes=grid_modes(mock["boxsize"],mock["edges"])
    rows={}
    for side in ("low","high"):
        basis={}; powers=[]; labels=[]
        for cap in ("NGC","SGC"):
            label="window-mock1-"+cap+"-"+side
            verified=run_mask(label,modes,rate,basis)
            assert verified["archived_window_sha256"]==old["windows"][label]
            labels.append(label)
            data=mock["splits"][cap+"_"+side]
            powers.extend([data["P0"],data["P2"]])
        observed=np.asarray(powers).ravel()
        operators={m:np.concatenate([basis[n][m] for n in labels],axis=1) for m in ("centered","averaged")}
        conditions={}
        for cut in (0,1):
            keep=np.tile(np.arange(len(modes))>=cut,4)
            ref=next(r for r in old["fits"] if r["latitude"]==side and r["excluded"]==cut)
            exact_fit=ref["averaged"]
            origin=model.predict(operators["averaged"],exact_fit["b"],exact_fit["fnl"])
            targets={"null":model.predict(operators["averaged"],model.B,0.)}
            for t in (0.,.25,.5,.75,1.):
                targets[str(t)]=origin+t*(observed-origin)
            conditions[cut]={}
            for t,target in targets.items():
                fits={}
                for m,op in operators.items():
                    best=model.fit(op,target,keep)
                    independent=profile_check(op[:,keep],target[keep])
                    np.testing.assert_allclose(best["fnl"],independent["fnl"],atol=.003,rtol=0)
                    if t in ("null","0.0") and m=="averaged":
                        # The scalar search has a finite amplitude tolerance at a zero-residual cusp.
                        assert best["rms_power_residual"] < 1e-7
                        assert independent["rms_power_residual"] < 1e-3
                    else:
                        np.testing.assert_allclose(best["rms_power_residual"],independent["rms_power_residual"],rtol=1e-9,atol=1e-6)
                    fits[m]=dict(**best,profile_fnl=independent["fnl"],basins=independent["interior_basins"])
                if t=="1.0":
                    for m in operators: np.testing.assert_allclose(fits[m]["fnl"],ref[m]["fnl"],atol=.0002,rtol=0)
                conditions[cut][t]=fits
        rows[side]=conditions
    contrast={}
    for cut in (0,1):
        contrast[cut]={}
        for t in rows["high"][cut]:
            delta={m:rows["high"][cut][t][m]["fnl"]-rows["low"][cut][t][m]["fnl"] for m in ("centered","averaged")}
            contrast[cut][t]=dict(**delta,averaged_minus_centered=delta["averaged"]-delta["centered"])
    return dict(contrast=contrast, fits=rows)

if __name__=="__main__":
    print(json.dumps(main(),indent=2,allow_nan=False))
