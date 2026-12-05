"""Natural-unit radiation sound amplitude damping, constant eta/s and g*."""
import json,math,sys
from pathlib import Path
from scipy.integrate import quad
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'scale-mapping'))
from scale_mapping import MPL_GEV as M,T_GAMMA_GEV,G_STAR_S_TODAY,HBARC_GEV_M,C_M_PER_SECOND
read=lambda path: json.loads((root/path).read_text())
thermal=read('phase-response/thermal.json')
hor=read('phase-resolved-decay/horizon.json')
D=read('phase-resolved-decay/results.json')['rate']
rate_ratio=read('phase-response/calibration.json')['linear_matched_dust_rate_ratio']
g=106.75
pi=math.pi
B=math.sqrt(pi*pi*g/90)/M
T0=T_GAMMA_GEV*(G_STAR_S_TODAY/g)**(1/3)
Tf=1.e3
Ti=thermal['final_temperature_GeV']
m=hor['m_tB']*M/hor['MtB']
rows=[]
for f,q in zip(thermal['protocol_band_equivalent_frequencies_Hz'],(.0003,.03)):
    k=2*pi*f*HBARC_GEV_M/C_M_PER_SECOND
    u=k/T0
    assert math.isclose(k,q*thermal['aB_today_one']*M/hor['MtB'],rel_tol=1e-12)
    def coefficient(t):return (2/3)*u*u/B*(1/Tf-1/t)
    J=coefficient(Ti)
    # Integrate over proper cosmic time with T(t) inferred from Friedmann.
    lo=1/(2*B*Ti**2); hi=1/(2*B*Tf**2)
    def integrand(logt):
        t=math.exp(logt); T=1/math.sqrt(2*B*t)
        a=T0/T
        return (2/3)*(k/a)**2/T*t
    check=quad(integrand,math.log(lo),math.log(hi))[0]
    assert math.isclose(J,check,rel_tol=1e-12)
    eta=1/(4*pi)
    starts=[math.sqrt(.02*D*fac*m/B) for fac in (1,rate_ratio)]
    rows.append(dict(free_wave_Hz=f,k_phys_over_T=u,coefficient=J,
                     proper_time_quadrature=check,eta_s_one_efold=1/J,
                     eta_s_half_amplitude=math.log(2)/J,example_optical_depth=eta*J,
                     example_log10_amplitude_ratio=-eta*J/math.log(10),
                     sound_over_H_at_start=u/(math.sqrt(3)*B*Ti),
                     sound_over_H_at_end=u/(math.sqrt(3)*B*Tf),
                     example_damping_rate_over_sound=2/math.sqrt(3)*eta*u,
                     envelope_temperatures_GeV=starts,
                     extra_depth_before_common_start=[eta*(coefficient(t)-J) for t in starts]))
print(json.dumps(dict(start_GeV=Ti,end_GeV=Tf,rows=rows),indent=2))
