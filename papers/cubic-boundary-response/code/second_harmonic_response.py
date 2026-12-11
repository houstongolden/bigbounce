"""Regular scalar response at twice the axial standing-wave wavenumber."""


def auxiliary_sources(A, v, K, F, G):
    """Derivatives of the spatially averaged mixed Hamiltonian at fixed modes."""
    gradient = (K*A)**2
    return -(v*v+F*gradient)/2, (v*v-G*gradient)/4, -v*A/4


def regular_scalar(zeta, u, parameters, source):
    """Field-clock-independent canonical forcing, before dividing by phidot."""
    D,C,B,delta,F,G,q = parameters
    hz,ha,hxi = source
    J=(B-D)*delta+G*q
    lapse_linear = (D*u-J*zeta)/C
    lapse_driven = (ha-(B-D)*hxi)/C
    lapse = lapse_linear+lapse_driven
    rate = delta*zeta+D*lapse+hxi
    shift_div = u+rate-B*lapse
    momentum_rate = F*q*zeta+G*q*lapse-delta*shift_div-hz
    contact = (hxi*hxi+C*lapse_driven*lapse_driven)/2
    return rate,momentum_rate,lapse,shift_div,contact
