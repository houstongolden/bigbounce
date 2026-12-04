"""Constrained GR response of one band-limited free spectator in dust contraction."""
import json
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss

LO, HI = .5, 2.
INITIAL, FINAL = -6., -1.
MPL_L0 = 1e5


def mode(p, eta):
    # Units L0=1; a=eta². v=a*u is the positive-frequency canonical mode.
    a = eta**2
    phase = np.exp(-1j*p*eta)/np.sqrt(2*p)
    v = phase*(1-1j/(p*eta))
    vp = -1j*p*v+phase*1j/(p*eta**2)
    return v/a, (vp-2*v/eta)/a


def current(p, q, eta, perp):
    up, dp = mode(p, eta)
    uq, dq = mode(q, eta)
    return .5j*perp*(up*dq-uq*dp)


def spectrum(k, order, time_order):
    # k, p and q are dimensionless comoving wavenumbers times L0.
    if k >= 2*HI:
        return np.zeros(3)
    nodes, weights = leggauss(order)
    tn, tw = leggauss(time_order)
    time = INITIAL+(tn+1)*(FINAL-INITIAL)/2
    breaks = sorted({LO, HI} | {x for edge in [LO,HI] for x in [k-edge,k+edge,edge-k] if LO<x<HI})
    moments = np.zeros(3)
    for left,right in zip(breaks[:-1],breaks[1:]):
        p = (left+(nodes+1)*(right-left)/2)[:,None]
        qlo,qhi = np.maximum(LO,abs(k-p)),np.minimum(HI,k+p)
        width = np.maximum(0,qhi-qlo)
        q = qlo+(nodes[None,:]+1)*width/2
        pz = (k**2+p**2-q**2)/(2*k)
        perp = np.sqrt(np.maximum(0,p**2-pz**2))
        initial = current(p,q,INITIAL,perp)*INITIAL**4
        final = current(p,q,FINAL,perp)
        drive = np.zeros_like(final)
        for eta,w in zip(time,tw):
            up,_ = mode(p,eta); uq,_ = mode(q,eta)
            drive += w*eta**4*.5j*perp*(p**2-q**2)*up*uq
        drive *= (FINAL-INITIAL)/2
        # Two Wick pairings, azimuth integrated and both transverse polarizations summed.
        measure = 2*p*q/(4*np.pi**2*k)*weights[:,None]*weights[None,:]*width*(right-left)/4
        for i,coefficient in enumerate([final,(initial+drive)/FINAL**4,drive/FINAL**4]):
            moments[i] += np.sum(measure*abs(coefficient)**2)
    return moments*(2/(MPL_L0**2*k**2))**2*k**3/(2*np.pi**2)


def main():
    results = []
    for k in [.1,.5,1.,2.,3.5,4.]:
        fine = spectrum(k,40,48)
        coarse = spectrum(k,24,32)
        if k<4:
            np.testing.assert_allclose(fine[:2],coarse[:2],rtol=1e-8,atol=0)
            np.testing.assert_allclose(fine[0],fine[1],rtol=1e-11,atol=0)
        else:
            assert np.all(fine==0)
        # sigma_ij sigma^ij/H² per log k; double tensor index sum, H_f=-2/L0.
        results.append(dict(kL0=k,shift_power_per_logk=float(fine[0]),
                            evolution_power_per_logk=float(fine[1]),
                            stress_only_zero_initial_shift=float(fine[2]),
                            normal_shear_squared_over_H_squared_per_logk=float(k**2*fine[0]/8)))
    u,du=mode(.75,-2.)
    np.testing.assert_allclose((-2.)**4*(u*du.conjugate()-du*u.conjugate()),1j,atol=2e-14)
    assert current(1.,1.,-1.,.5)==0
    p,q=.7,1.4
    asymptotic=[]
    for eta in (-.01,-.005):
        u,du=mode(p,eta); v,dv=mode(q,eta)
        residual=abs(dv/v-du/u)/abs(3/eta)
        expected=abs((q*q-p*p)*eta**2/3)
        np.testing.assert_allclose(residual,expected,rtol=2e-4)
        asymptotic.append(dict(eta=eta,residual_vs_common_growth=float(residual),leading_estimate=expected))
    out=dict(Mpl_times_L0=MPL_L0,band_p_times_L0=[LO,HI],eta_times_inverse_L0=[INITIAL,FINAL],
             spectra=results,superhorizon_cancellation=asymptotic)
    Path(__file__).with_name('metric-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(results[2],indent=2))


if __name__=='__main__':
    main()
