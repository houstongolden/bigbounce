"""One-Dirac-species U(1) transport coefficients and sampled wave numbers."""
import numpy as np

QS = [.0003,.009486832980505141,.03]
DEGREES_U1 = 5.5


def eta_over_s(charge,nll=True):
    logarithm = np.log((5.007*np.sqrt(3) if nll else 1)/charge)
    return 188.38/(charge**4*logarithm)/(2*np.pi**2*DEGREES_U1/45)
