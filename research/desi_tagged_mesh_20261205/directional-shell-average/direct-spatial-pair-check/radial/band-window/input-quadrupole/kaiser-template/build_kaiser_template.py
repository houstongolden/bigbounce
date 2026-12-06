"""Reduce the archived CLASS run to fixed inputs for a cross-Kaiser window test."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import eval_legendre,roots_legendre

Z = .956
BIASES = ((.237,.771),(.209,1.415))
CLASS_BINARY_DIGEST = '9d5142313ba523d5e465f067f56ca44b593e92ef3b2ecedb4b726f97b30331fc'


def multipoles(bq,bl,f):
    total=f*(bq+bl)
    return np.array((bq*bl+total/3+f*f/5,2*total/3+4*f*f/7,8*f*f/35))


def main(directory,output):
    p=directory/'run_00_pk.dat'
    b=directory/'run_00_background.dat'
    header=p.read_text().splitlines()[:5]
    assert any('redshift z=0.956' in line for line in header)
    assert any('h/Mpc' in line and '(Mpc/h)^3' in line for line in header)
    z, d, f=np.loadtxt(b,usecols=(0,19,20)).T[:,::-1]
    keep=(z>.6)&(z<1.3)
    z,d,f=z[keep],d[keep],f[keep]
    growth=float(CubicSpline(z,f)(Z))
    derivative=float(-(1+Z)*CubicSpline(z,np.log(d)).derivative()(Z))
    assert abs(growth-derivative)<5e-6 and .7<growth<1
    biases=[a*(1+Z)**2+c for a,c in BIASES]
    coefficients=multipoles(*biases,growth)
    u,w=roots_legendre(16)
    direct=(biases[0]+growth*u*u)*(biases[1]+growth*u*u)
    calculated=np.array([(2*l+1)/2*np.sum(w*direct*eval_legendre(l,u)) for l in (0,2,4)])
    np.testing.assert_allclose(coefficients,calculated,rtol=1e-12,atol=1e-13)
    endpoints=np.array([0.,1.])
    np.testing.assert_allclose(sum(v*eval_legendre(l,endpoints) for l,v in zip((0,2,4),coefficients,strict=True)),
                                (biases[0]+growth*endpoints**2)*(biases[1]+growth*endpoints**2))
    assert np.all(multipoles(*biases,0.)[1:]==0.)
    spectra=np.loadtxt(p)
    assert (spectra[0,0]<.002 and spectra[-1,0]>.02 and
            np.all(np.diff(spectra[:,0])>0) and np.all(spectra[:,1]>0))
    selected=(spectra[:,0]>=.0017)&(spectra[:,0]<=.024)
    record={'scope':'fixed-redshift fiducial linear cross-Kaiser template',
            'z_eff':Z,'bias_order':['QSO','LRG'],'bias_alpha_beta':BIASES,
            'bias_value':biases,'growth_f':growth,'growth_f_numerical_check':derivative,
            'kaiser_coefficients':coefficients.tolist(),
            'relative_coefficients':(coefficients/coefficients[0]).tolist(),
            'linear_matter_pk_units':['h/Mpc','(Mpc/h)^3'],
            'matter_pk_subset':spectra[selected].tolist(),
            'class_source_revision':'3ad9caf3f9425cc7d6e17298e82c5b7b61f7bee3',
            'class_binary_sha256':CLASS_BINARY_DIGEST,
            'class_pk_sha256':sha256(p.read_bytes()).hexdigest(),
            'class_background_sha256':sha256(b.read_bytes()).hexdigest(),
            'class_calculation_ini':(directory/'parameters.ini').read_text(),
            'bias_source':'https://arxiv.org/abs/2604.05213'}
    with output.open('x') as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('class_directory',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    main(a.class_directory,a.output)
