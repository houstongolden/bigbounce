"""Apply the two output quadratures to the previously opened development mock only."""
import json
import numpy as np
from calculate import model, grid_modes, run_mask
from development_fit import profile_check

def main():
    mock_path = model.ROOT/"fft-full.json"
    mock = json.loads(mock_path.read_text())
    assert mock["mock"] == 1
    archived = json.loads((model.ROOT/"mock1-development-fit.json").read_text())
    modes = grid_modes(mock["boxsize"], mock["edges"])
    _, rate = model.background()
    inputs = {}
    results = []
    for side in ("low","high"):
        basis = {}
        powers = []
        labels = []
        for cap in ("NGC","SGC"):
            label = "window-mock1-"+cap+"-"+side
            metadata = json.loads((model.ROOT/(label+".json")).read_text())
            assert all(mock["checksum_sha256"][k]==v for k,v in metadata["source_sha256"].items())
            verified = run_mask(label,modes,rate,basis)
            inputs[label] = verified["archived_window_sha256"]
            band = mock["splits"][cap+"_"+side]
            np.testing.assert_array_equal(band["nmodes"],verified["mode_counts"])
            powers.extend([band["P0"],band["P2"]])
            labels.append(label)
        target = np.asarray(powers).ravel()
        for cut in (0,1):
            keep = np.tile(np.arange(len(modes)) >= cut, 4)
            row = {}
            for method in ("centered","averaged"):
                joint = np.concatenate([basis[label][method] for label in labels], axis=1)
                best = model.fit(joint,target,keep)
                profile = profile_check(joint[:,keep],target[keep])
                np.testing.assert_allclose(best["fnl"],profile["fnl"],rtol=0,atol=.003)
                np.testing.assert_allclose(best["rms_power_residual"],profile["rms_power_residual"],rtol=1e-9)
                row[method] = dict(**best,independent_profile=profile)
            ref = next(r for r in archived["results"] if r["latitude"]==side and r["window"]==side and r["excluded_low_bins"]==cut)
            np.testing.assert_allclose(row["centered"]["fnl"],ref["fnl"],atol=.0001,rtol=0)
            results.append(dict(latitude=side,excluded=cut,**row))
    contrasts=[]
    for cut in (0,1):
        lo,hi=[r for r in results if r["excluded"]==cut]
        delta = {m:hi[m]["fnl"]-lo[m]["fnl"] for m in ("centered","averaged")}
        contrasts.append(dict(excluded=cut,average_minus_center=delta["averaged"]-delta["centered"],**delta))
    return dict(mock=1, spectrum_sha256=model.sha(mock_path), windows=inputs, fits=results, high_minus_low=contrasts)

if __name__=="__main__":
    print(json.dumps(main(),indent=2,allow_nan=False))
