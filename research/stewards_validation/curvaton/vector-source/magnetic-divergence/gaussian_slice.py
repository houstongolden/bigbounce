"""Magnetic Weyl helicity-one variance on one constrained, field-normal slice."""
import json
from pathlib import Path
import numpy as np
from scipy.special import roots_legendre

AS = 2.1e-9

def shift_transfer(v):
    # tau=-1, x=c_s p=2v. The real growing Eq. 8 solution is proportional to
    # (x sin x + cos x)/(x tau^2). Its final time logarithmic derivative is L.
    x=2*v
    L=3-x*x*np.cos(x)/(x*np.sin(x)+np.cos(x))
    return 0.5-1.5*L/x**2

def flat_spectrum(v):
    return 1.0


def gaussian_power(g,cs,order,transfer=shift_transfer,spectrum=flat_spectrum):
    nodes,weights=roots_legendre(order)
    mu=nodes
    # w=q/kmax, v=p/kmax, p≤q. Both orderings of each Gaussian pair are included.
    band=np.log(g)
    logq=band*(nodes-1)/2
    result=0.
    for L,wq in zip(logq,weights*band/2):
        q=np.exp(L)
        span=L+band
        p=np.exp(-band+span*(1+nodes[:,None])/2)
        weight_p=weights[:,None]*span/2
        # This spelling keeps the triangle denominator positive near opposite legs.
        k2=(p-q)**2+2*p*q*(1+mu)
        angular=mu**2*(1-mu**2)/k2
        diff=transfer(p)-transfer(q)
        result+=wq*np.sum(weight_p*(weights/2)*p**4*q**4*abs(diff)**2*angular*spectrum(p)*spectrum(q))
    # kmax = 2/cs, a = 1, H = -2. H^4 normalizes curvature squared.
    return result*(2/cs)**6*AS**2/16

def two_wave():
    p,q=np.array([1,1,0]),np.array([0,1,2])
    def beta_over_zeta(vec):
        w=np.linalg.norm(vec)
        slope=2-1j*w+1j/(w+1j)
        return .5-1.5*slope/w**2
    pref=(p@q)**2*np.linalg.norm(np.cross(p,q))**2/np.linalg.norm(p+q)**2
    det=(beta_over_zeta(p)-beta_over_zeta(q))*.7*np.exp(.4j)/4
    prediction=pref*abs(det)**2
    target=Path(__file__).parents[1]/'magnetic-weyl/constrained-results.json'
    measured=json.loads(target.read_text())['leading']['total']
    assert abs(measured-prediction)<5e-10
    return dict(prediction=prediction,constrained_4d_checked=measured,
                absolute_difference=abs(measured-prediction))

if __name__=='__main__':
    values={}
    for g in [32,128,1000,10000,100000,1000000]:
        estimates=[gaussian_power(g,1,n) for n in [36,64,112]]
        assert abs(estimates[-2]/estimates[-1]-1)<1e-6
        values[g]=dict(unit_sound_speed=estimates[-1],at_cs_0_002=estimates[-1]/.002**6,
                       by_order=estimates)
    slope=(values[1000000]['unit_sound_speed']-values[100000]['unit_sound_speed'])/np.log(10)
    expected=27/80*AS**2
    assert abs(slope/expected-1)<1e-6
    out=dict(As=AS,orders=[36,64,112],two_wave=two_wave(),band=values,
             infrared_log_coefficient=expected,last_decade_slope=slope)
    Path(__file__).with_name('gaussian-slice.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
