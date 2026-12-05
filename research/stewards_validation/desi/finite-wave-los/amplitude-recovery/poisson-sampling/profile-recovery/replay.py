"""Independently minimize all archived quartics from their stored spectra."""
from pathlib import Path
import numpy as np
from numpy.polynomial import Polynomial

here=Path(__file__).resolve().parent
saved=np.load(here/'fits.npz')
coeff=np.load(here.parents[1]/'powers.npz')['coeff'][:64]
est=saved['estimates']
error=0.
for reg in range(2):
    for method in range(2):
        train=coeff[:,reg,method].reshape(64,3,18)
        weight=1/train[:,0].std(axis=0,ddof=1)
        mean=train.mean(axis=0)*weight
        powers=saved['powers'][:,:,:,reg,method].reshape(64,2,3,18)
        for idx in np.ndindex(64,2,3):
            a,b,c=mean[0]-weight*powers[idx],mean[1],mean[2]
            loss=Polynomial([a@a,2*(a@b),b@b+2*(a@c),2*(b@c),c@c])
            roots=loss.deriv().roots()
            x=np.r_[-2.,2.,roots.real[(abs(roots.imag)<1e-8)&(abs(roots.real)<=2)]]
            best=100*x[np.argmin(loss(x))]
            error=max(error,abs(est[idx+(reg,method)]-best))
assert error<1e-8
print(f'{est.size} regional fits checked; maximum absolute difference {error:.3g}')
