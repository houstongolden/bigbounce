"""Discrete model leakage and the corresponding rank-one global correction."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import eval_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fit-dev"))
import matched_response as model

ELLS = np.array([0,2,4])


def angular_power(k, b, fnl, rate):
    matter, transfer = model.physical_transfer(k, model.Z)
    bias = b + 2*1.686*fnl*(b-model.P)/transfer
    mu, weight = np.polynomial.legendre.leggauss(10)
    power = matter[None,:]*(bias[None,:] + rate*mu[:,None]**2)**2
    return np.array([.5*(2*ell+1)*((weight*eval_legendre(ell,mu))@power) for ell in ELLS])


def check_pair_sum():
    # Direct all ordered distinct pairs on 26 nonzero waves, independently
    # compared with harmonic weighting of the random Fourier sums.
    from itertools import product
    x = np.array([[.7, .2, .5],[.21,.33,.12],[.4,.51,.9],[.36,.72,.83]])
    w = np.array([.6,1.3,1.9,.8])
    los = x / np.linalg.norm(x,axis=1)[:,None]
    vol = 1.
    direct = 0.
    per_shell = {}
    self_multipole = {}
    for mode in product((-1,0,1),repeat=3):
        r = np.linalg.norm(mode)
        if not r: continue
        qhat = np.asarray(mode)/r
        phase = np.exp(2j*np.pi*(x@mode))
        ps = np.array([2+r,.36*r,.14/r])
        mu = los@qhat
        leg = eval_legendre(ELLS[:,None],mu[None,:])
        diagonal = leg @ (w*w)
        Q = (2*ELLS+1)*(np.real((leg @ (w*phase))*np.conj(w@phase))-diagonal)
        per_shell.setdefault(r,[]).append(Q)
        self_multipole.setdefault(r,[]).append(diagonal)
        for i in range(len(w)):
            for j in range(len(w)):
                if i!=j:
                    direct+= w[i]*w[j]*np.real(phase[i]*phase[j].conj())*float(ps@leg[:,i])/vol
    compressed = sum(np.sum(rows,axis=0)@(
        np.array([2+r,.36*r,.14/r])/(2*ELLS+1))/vol for r, rows in per_shell.items())
    np.testing.assert_allclose(compressed,direct,rtol=1e-12)
    return {"direct":direct,"shells":compressed,"self_q4_shell_1":float(np.mean(self_multipole[1.],axis=0)[2])}


def evaluate(record):
    native, output = record["native"],record["output"]
    k = np.array(native["k"])
    nk = np.array(native["nmodes"])
    Q = np.array(native["Q"])
    assert nk[0]==1 and k[0]==0
    b = model.B
    rate = model.background()[1]
    volume = record["box_Mpch"]**3
    ratio = np.array(output["Q"])[:2]/record["pair_volume_Mpch3"]
    cases = []
    for fnl in (-100.,0.,100.):
        theory = angular_power(k[1:],b,fnl,rate)
        # Real-space convention of the Fourier estimator, all weights dimensionless.
        integrand = theory*Q[:,1:]*nk[None,1:]/((2*ELLS+1)[:,None]*volume)
        separate = integrand.sum(axis=1)
        zero = float(separate.sum())
        corrections = ratio*zero
        cases.append({"input_fnl":fnl,"bias":b,"growth_rate":rate,"input_multipole_contributions":separate.tolist(),
                      "unconstrained_zero":zero,
                      "conservative_abs_discrete_even_anisotropic_self_bound":float(record["self_volume_Mpch3"]*(np.abs(theory[1:])*nk[None,1:]).sum()/volume),
                      "first_two_positive_shells_contribution":float(integrand[:,:2].sum()),
                      "subtraction_0_2":corrections.tolist()})
    return {"box_Mpch":record["box_Mpch"],"mesh":record["mesh"],"output_k":output["k"],
            "shell_counts":output["nmodes"],"window_ratio_0_2":ratio.tolist(),
            "retained_q0_sum_over_volume":float(Q[0]@nk/volume),"cases":cases}


if __name__=="__main__":
    estimates = {path.stem:evaluate(json.loads(path.read_bytes())) for path in sorted(HERE.glob("*-box*.json"))}
    required = {f"{cap}-{side}-box1" for cap in ("NGC","SGC") for side in ("low","high")}
    assert required<=estimates.keys()
    print(json.dumps({"protocol_commit":"2ce76631","pair_test":check_pair_sum(),"estimates":estimates},indent=2))
