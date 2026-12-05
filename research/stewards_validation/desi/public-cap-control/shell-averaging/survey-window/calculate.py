"""Compare mean-radius and exact multiplicity averages after the measured window."""
import json
import sys
from pathlib import Path

import numpy as np
from pypower import PowerSpectrumSmoothWindow, PowerSpectrumSmoothWindowMatrix
from pypower.wide_angle import PowerSpectrumOddWideAngleMatrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from physical_response import model
from reproduce import grid_modes


def window_matrix(window, radii):
    even = [(0,0),(2,0),(4,0)]
    inputs = even + PowerSpectrumOddWideAngleMatrix.propose_out(even, wa_orders=1)
    matrix = PowerSpectrumSmoothWindowMatrix(kout=radii, projsin=inputs, projsout=[(0,None),(2,None)],
        window=window, sep=np.geomspace(.01,20000,2048), kin_lim=(.0001,.20), default_zero=False)
    matrix.resum_input_odd_wide_angle(los="firstpoint")
    return matrix


def project_window(geometry, archive, kin, kout, modes, rate):
    with np.load(geometry, allow_pickle=False) as f:
        fields = {k:f[k] for k in ("power_nonorm","power_zero_nonorm","power_direct_nonorm","nmodes","wnorm","wnorm_ref","shotnoise_nonorm")}
        q = PowerSpectrumSmoothWindow(edges=[f["edges"]], modes=[f["modes"]],
            projs=[tuple(x) for x in f["projs"].tolist()], attrs={"boxsize":f["boxsize"]}, **fields)
    centers = kout[0]
    np.testing.assert_allclose(centers, [m.mean() for m in modes], rtol=0, atol=1e-12)
    baseline = window_matrix(q, centers)
    np.testing.assert_array_equal(baseline.xin, kin)
    relative = np.linalg.norm(baseline.value-archive)/np.linalg.norm(archive)
    assert relative < 1e-9
    coarse = model.forward_basis(kin, archive, rate)
    groups = [np.unique(m,return_counts=True) for m in modes]
    radii = np.concatenate([r for r,w in groups])
    fine = window_matrix(q, radii)
    np.testing.assert_array_equal(fine.xin,kin)
    projected = model.forward_basis(kin, fine.value, rate).reshape(6,2,len(radii))
    averaged = []
    start = 0
    for r,w in groups:
        averaged.append(np.average(projected[:,:,start:start+len(r)], axis=2, weights=w))
        start += len(r)
    exact = np.stack(averaged,axis=2).reshape(6,-1)
    return coarse, exact, relative, groups


def run_mask(label, modes, rate, fit_basis=None):
    archive, kin, kout, digest = model.kernel(label)
    coarse, exact, relative, groups = project_window(HERE/(label+".npz"), archive, kin, kout, modes, rate)
    if fit_basis is not None:
        fit_basis[label] = {"centered":coarse, "averaged":exact}
    def derivative(coeff):
        return (model.predict(coeff,model.B,1.) - model.predict(coeff,model.B,-1.))/2
    da,db = [derivative(c).reshape(2,-1) for c in (exact,coarse)]
    fits=[]
    for fnl in (-10.,0.,10.):
        target=model.predict(exact,model.B,fnl)
        for cut in (0,1):
            keep=np.tile(np.arange(len(modes))>=cut,2)
            self_fit=model.fit(exact,target,keep)
            np.testing.assert_allclose([self_fit["b"],self_fit["fnl"]],[model.B,fnl],atol=1e-7,rtol=0)
            fits.append(dict(input_fnl=fnl,excluded=cut,matched=self_fit,mean_k=model.fit(coarse,target,keep)))
    return dict(archived_window_sha256=digest, coarse_matrix_relative_difference=float(relative),
                distinct_radii_per_shell=[len(r) for r,w in groups], mode_counts=[len(m) for m in modes],
                averaged_derivative=da.tolist(), centered_derivative=db.tolist(),
                first_bin_fractional_difference=(db[:,0]/da[:,0]-1).tolist(), fits=fits)


if __name__=="__main__":
    edges=np.array(json.loads((model.ROOT/"fft-full.json").read_text())["edges"])
    modes=grid_modes(9000,edges)
    _,rate=model.background()
    rows={}
    for cap in ("NGC","SGC"):
        for side in ("low","high"):
            rows[cap+"_"+side]=run_mask("window-mock1-"+cap+"-"+side,modes,rate)
    contrast={}
    for cap in ("NGC","SGC"):
        hi,lo=(rows[cap+"_"+side]["fits"] for side in ("high","low"))
        contrast[cap]=[dict(input_fnl=h["input_fnl"],excluded=h["excluded"],
                            high_minus_low=h["mean_k"]["fnl"]-l["mean_k"]["fnl"]) for h,l in zip(hi,lo,strict=True)]
    print(json.dumps(dict(masks=rows, artificial_contrasts=contrast),indent=2,allow_nan=False))
