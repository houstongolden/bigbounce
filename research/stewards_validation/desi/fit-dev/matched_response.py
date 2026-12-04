"""Known-input CAMB model calibration in measured one-realization DESI windows."""
from pathlib import Path
import hashlib
import json
import sys

import camb
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2]/"desi_png_reproduction"))
import camb_transfer as ct

Z = 1.491
P = 1.6
B = 0.237*(1+Z)**2 + 0.771


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def background():
    results = ct._RESULTS
    redshifts = np.asarray(results.Params.Transfer.PK_redshifts)
    index = int(np.flatnonzero(np.isclose(redshifts, Z))[0])
    today = int(np.flatnonzero(redshifts == 0)[0])
    sig = results.get_sigma8()
    return float(sig[index]/sig[today]), float(results.get_fsigma8()[index]/sig[index])


def kernel(stem):
    path = ROOT/(stem+"-portable.npz")
    with np.load(path, allow_pickle=False) as a:
        np.testing.assert_array_equal(a["input_ell"], [0,2,4])
        np.testing.assert_array_equal(a["output_ell"], [0,2])
        return a["matrix_in_by_out"], a["kin"], a["kout"], sha(path)


PM_H = ct._RESULTS.get_matter_power_interpolator(nonlinear=False, hubble_units=True, k_hunit=True)
PM_MPC = ct._RESULTS.get_matter_power_interpolator(nonlinear=False, hubble_units=False, k_hunit=False)
H = ct.H0/100


def physical_transfer(k, z):
    """DESI Eq. 3, Phi=3R/5. k in h/Mpc, both input powers in (Mpc/h)^3."""
    params = ct._RESULTS.Params.InitPower
    primordial = (9/25)*(2*np.pi**2/k**3)*params.As*(H*k/params.pivot_scalar)**(params.ns-1)
    matter = PM_H.P(z,k)
    return matter, np.sqrt(matter/primordial)


def check_transfer(kgrid, growth):
    # Compare absolute normalization with signed native CAMB delta_tot/R at its
    # own physical-k knots (CAMB divides its transfer output by k_phys^2).
    data = ct._RESULTS.get_matter_transfer_data()
    use = (data.q >= H*kgrid.min()) & (data.q <= H*kgrid.max())
    q = data.q[use]
    errors = {}
    for i,z in enumerate(ct._RESULTS.Params.Transfer.PK_redshifts):
        _, transfer = physical_transfer(q/H,z)
        native = (5/3)*q**2*data.transfer_z("delta_tot",i)[use]
        assert np.all(native>0)
        np.testing.assert_allclose(transfer,native,rtol=2e-6)
        errors[str(z)] = float(np.max(abs(transfer/native-1)))
    _, new = physical_transfer(kgrid,Z)
    om = sum(ct._RESULTS.get_Omega(species) for species in ("baryon","cdm","nu"))
    old = (2/3)*(299792.458*kgrid/100)**2*ct.Tk_camb(kgrid)*growth/om
    return dict(native_knot_count=int(use.sum()),native_relative_errors_by_redshift=errors,
                new_over_old_range=[float(np.min(new/old)),float(np.max(new/old))],
                new_over_old_at_k003=float(np.interp(.003,kgrid,new/old)))


def forward_basis(kgrid, matrix, growthrate):
    # Project the six coefficients once. For u=fNL*(b-p), the spectrum
    # is a polynomial in (b,u). All projections use the same physical units.
    operators = []
    for ell,k in zip((0,2,4), kgrid):
        pk, transfer = physical_transfer(k,Z)
        scale = 2*1.686/transfer
        a, c, d = {0:(1.,2*growthrate/3,growthrate**2/5),
                   2:(0.,4*growthrate/3,4*growthrate**2/7),4:(0.,0.,8*growthrate**2/35)}[ell]
        operators.append(np.stack([a*pk,2*a*pk*scale,a*pk*scale**2,c*pk,c*pk*scale,d*pk]))
    return np.concatenate(operators,axis=1) @ matrix


def predict(coeff, b, fnl):
    u = fnl*(b-P)
    return np.array([b*b,b*u,u*u,b,u,1.]) @ coeff


def check_projected_model(kin, matrix, coeff, rate):
    """Independent projection from the angular spectrum into Legendre multipoles."""
    mus, weights = np.polynomial.legendre.leggauss(12)
    largest = 0.
    for b, fnl in ((B,0.),(2.7,10.),(2.1,-10.)):
        multipoles = []
        for ell, k in zip((0,2,4),kin):
            # Independent units and primordial-power API: physical k, power in Mpc³.
            q = H*k
            matter_mpc = PM_MPC.P(Z,q)
            phi_mpc = (9/25)*2*np.pi**2/q**3*ct._RESULTS.Params.scalar_power(q)
            response = 2*1.686*np.sqrt(phi_mpc/matter_mpc)
            bias = b + fnl*(b-P)*response
            angular = (bias[:,None] + rate*mus**2)**2
            legendre = np.polynomial.legendre.Legendre.basis(ell)(mus)
            multipoles.append((2*ell+1)*.5*(angular @ (weights*legendre))*(H**3*matter_mpc))
        direct = np.concatenate(multipoles) @ matrix
        analytic = predict(coeff,b,fnl)
        np.testing.assert_allclose(analytic,direct,rtol=1.e-11,atol=1.e-7)
        largest = max(largest,float(np.max(np.abs(analytic-direct))))
    return largest


def fit(coeff, target, keep):
    def residual(x):
        return (predict(coeff,*x)[keep]-target[keep])/1.e4
    fits = [least_squares(residual,[B,seed],bounds=([1.,-1000.],[5.,1000.]),
                          ftol=1e-13,gtol=1e-13,xtol=1e-13)
            for seed in (-100.,0.,100.)]
    best = min(fits,key=lambda r:r.cost)
    if not all(r.success for r in fits) or np.any(best.active_mask):
        raise ValueError("optimizer failure or boundary solution")
    return dict(b=float(best.x[0]),fnl=float(best.x[1]),
                rms_power_residual=float(1.e4*np.sqrt(np.mean(best.fun**2))))


def main():
    growth, f = background()
    coeff, hashes = {}, {}
    angular_error = {}
    kout_ref = None
    for sample in ("mock1","observed"):
        for cap in ("NGC","SGC"):
            sides = ("low","high","full") if sample == "mock1" else ("low","high")
            for side in sides:
                stem = f"window-{sample}-{cap}-{side}"
                matrix, kin, kout, digest = kernel(stem)
                if kout_ref is None:
                    kout_ref = kout
                np.testing.assert_allclose(kout, kout_ref, rtol=0, atol=1e-14)
                coeff[sample,cap,side] = forward_basis(kin,matrix,f)
                angular_error[stem] = check_projected_model(kin,matrix,coeff[sample,cap,side],f)
                hashes[stem] = digest
    normalization = check_transfer(np.unique(kin), growth)
    rows = []
    for cap in ("NGC","SGC"):
        for side, other in (("low","high"),("high","low")):
            own = coeff["mock1",cap,side]
            for value in (-10.,0.,10.):
                target = predict(own,B,value)
                for cut in (0,1):
                    keep = np.tile(np.arange(kout_ref.shape[1])>=cut,2)
                    for label,model in [("matched",own),("full_cap",coeff["mock1",cap,"full"]),
                                        ("opposite_latitude",coeff["mock1",cap,other]),
                                        ("observed_same_latitude",coeff["observed",cap,side])]:
                        result = fit(model,target,keep)
                        if label=="matched":
                            np.testing.assert_allclose([result["b"],result["fnl"]],[B,value],atol=1e-7)
                        rows.append(dict(cap=cap,side=side,input_fnl=value,excluded_low_bins=cut,window=label,**result))
    out = dict(scope="Noiseless template-space development test; FKP catalog injection is separate.",
               transfer_checks=normalization, direct_angular_projection_max_abs_errors=angular_error, input_sha256=hashes, camb_transfer_sha256=sha(Path(ct.__file__)),camb_version=camb.__version__,
               z=Z,p=P,b=B,D_sigma8=growth,f_fsigma8_over_sigma8=f,k=kout_ref[0].tolist(),
               loss="equal weight per retained P0 and P2 bin in power units",results=rows)
    (ROOT/"matched-response.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__ == "__main__":
    main()
