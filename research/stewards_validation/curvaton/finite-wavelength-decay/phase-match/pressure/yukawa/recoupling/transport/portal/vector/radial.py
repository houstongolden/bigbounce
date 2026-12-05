"""Mean-field radial excitation, Higgs threshold and virtual-vector width."""

from math import pi, sqrt

import numpy as np
from scipy.integrate import dblquad
from scipy.special import roots_legendre

from vector_portal import GAMMA_TO_MASS, G_V_SQUARED


def virtual_vector_width(vev, parent, vector, *, nodes=48, contact=False):
    """Inclusive factorized phi -> V* V* -> 4f, without exchange interference."""
    if not 0 < parent < vector:
        raise ValueError("This double off-shell calculation requires the parent below the single-vector pole")
    z, w = roots_legendre(nodes)
    u, weights = (z+1)/2, w/2
    x = u[:, None]
    ymax = (1-np.sqrt(x))**2
    y = ymax*u
    alpha = (parent/vector)**2
    kallen = np.maximum(0,(1-x-y)**2-4*x*y)
    # The two spectral factors supply x*y, canceling the longitudinal denominator.
    spin = 2*x*y+(1-x-y)**2/4
    integral = np.sqrt(kallen)*spin*ymax
    if not contact:
        integral /= ((1-alpha*x)**2+GAMMA_TO_MASS**2)*((1-alpha*y)**2+GAMMA_TO_MASS**2)
    diagonal = (2*vector**2/vev)**2/(32*pi*parent)
    return float(diagonal*(GAMMA_TO_MASS*alpha**2/pi)**2*(weights @ integral @ weights))


class Radial:
    """Leading radial curvature and effective transfer rates to the visible bath."""

    def __init__(self, phase, higgs_thermal, *, portal_quartic=1e-5, leakage_scale=1.):
        self.phase = phase
        self.higgs_thermal = higgs_thermal
        self.portal_quartic = portal_quartic
        self.leakage_scale = leakage_scale
        self.vev = phase.vacuum_mass/sqrt(G_V_SQUARED)
        self.vacuum_mass = sqrt(2*phase.quartic())*self.vev
        self.visible_width = (portal_quartic*self.vev)**2/(8*pi*self.vacuum_mass)
        self.four_body_width = virtual_vector_width(self.vev,self.vacuum_mass,phase.vacuum_mass)

    def threshold_temperature(self):
        curvature_temperature = self.phase.transition_temperature
        return self.vacuum_mass/sqrt(
            (self.vacuum_mass/curvature_temperature)**2+(2*self.higgs_thermal)**2
        )

    def mass_squared(self, temperature):
        order, slope = self.phase.mass_squared(temperature)
        v2 = self.phase.vacuum_mass**2
        u = 1-(temperature/self.phase.transition_temperature)**2
        broken = order/v2
        d_broken = slope/v2
        # Above the curvature crossing use the other real component's symmetric-phase mass.
        scale = self.vacuum_mass**2/2
        return scale*(3*broken-u), scale*(3*d_broken+2*(1-u))

    def rates(self, temperature, mass_squared):
        """Return E times vacuum-decay rates, and a lab-frame quartic proxy."""
        order, _ = self.phase.mass_squared(temperature)
        fraction = order/self.phase.vacuum_mass**2
        rad_mass = sqrt(max(mass_squared,0.))
        chemical = self.portal_quartic**2*temperature/(32*pi**3)*np.exp(-rad_mass/temperature)
        if fraction == 0.:
            return 0., 0., chemical
        # Multiply by the parent mass here to apply time dilation in the kinetic equation.
        threshold = sqrt(max(0.,1-(2*self.higgs_thermal*temperature)**2/mass_squared))
        higgs = self.visible_width*self.vacuum_mass*fraction*threshold
        # Half of the inclusive vacuum four-body energy goes into each set of equal-width currents.
        four_body = self.leakage_scale*self.four_body_width*self.vacuum_mass*fraction
        return higgs+four_body/2, four_body/2, chemical


def width_checks(radial):
    vev, parent, vector = radial.vev, radial.vacuum_mass, radial.phase.vacuum_mass
    refined = virtual_vector_width(vev,parent,vector,nodes=96)
    np.testing.assert_allclose(radial.four_body_width,refined,rtol=8e-6,atol=0)
    contact = virtual_vector_width(vev,parent/100,vector,nodes=96,contact=True)
    exact = virtual_vector_width(vev,parent/100,vector,nodes=96)
    np.testing.assert_allclose(exact,contact,rtol=1e-4,atol=0)
    alpha = (parent/vector)**2

    def independent_kernel(y, x):
        triangle = max(0.,(1-x-y)**2-4*x*y)
        spin = 2*x*y+(1-x-y)**2/4
        return sqrt(triangle)*spin/(
            ((1-alpha*x)**2+GAMMA_TO_MASS**2)*((1-alpha*y)**2+GAMMA_TO_MASS**2)
        )

    integral, _ = dblquad(independent_kernel,0,1,lambda x:0.,
                          lambda x:(1-sqrt(x))**2,epsabs=1e-11,epsrel=1e-8)
    prefactor = (2*vector**2/vev)**2/(32*pi*parent)*(GAMMA_TO_MASS*alpha**2/pi)**2
    adaptive_width = prefactor*integral
    np.testing.assert_allclose(refined,adaptive_width,rtol=8e-6,atol=0)
    return dict(
        adaptive_width_GeV=adaptive_width,
        higgs_vacuum_width_GeV=radial.visible_width,
        double_virtual_vacuum_width_GeV=radial.four_body_width,
        hidden_energy_fraction_vacuum=(
            radial.four_body_width/(2*(radial.four_body_width+radial.visible_width))
        ),
        refined_width_GeV=refined, low_mass_exact_over_contact=exact/contact,
    )
