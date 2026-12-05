"""Leading equilibrium order parameter with a screened elastic current."""

from math import exp, log, sqrt

from vector_portal import CHANNELS, Current, G_H_SQUARED, G_V_SQUARED, REFERENCE_GEV


class ThermalPhase:
    """Smooth only the derivative at the mean-field curvature crossing."""

    def __init__(self, vacuum_mass, transition_temperature, smoothing=.02, screening=1.):
        self.vacuum_mass = vacuum_mass
        self.transition_temperature = transition_temperature
        self.smoothing = smoothing
        self.screening = screening
        limit = sqrt(3)*vacuum_mass/sqrt(G_V_SQUARED)
        if not 0 < smoothing < 1:
            raise ValueError("Smoothing interval must lie between zero and one")
        if screening < 0 or (transition_temperature > 0 and screening == 0):
            raise ValueError("A restored phase requires positive elastic screening")
        if not 0 <= transition_temperature < limit:
            raise ValueError("Thermal-curvature scale outside the charge-one model")

    def mass_squared(self, visible):
        """Return mass squared and its logarithmic temperature derivative."""
        vacuum_squared = self.vacuum_mass**2
        if self.transition_temperature == 0.:
            return vacuum_squared, 0.
        x = (visible/self.transition_temperature)**2
        u = 1-x
        band = self.smoothing
        if u >= band:
            return vacuum_squared*u, -2*vacuum_squared*x
        if u <= -band:
            return 0., 0.
        t = (u+band)/(2*band)
        return vacuum_squared*band*t*t, -2*vacuum_squared*x*t

    def quartic(self):
        vacuum_vev = self.vacuum_mass/sqrt(G_V_SQUARED)
        return G_V_SQUARED/(4*((vacuum_vev/self.transition_temperature)**2-1/3))


class ScreenedCurrent(Current):
    """Use the Higgs mass in the timelike pole and static screening for spacelike exchange."""

    def __init__(self, phase, samples, *, excluded_widths=0):
        super().__init__(phase.vacuum_mass, samples, excluded_widths=excluded_widths)
        self.phase = phase

    def __call__(self, visible, hidden):
        tv, th = visible*REFERENCE_GEV, hidden*REFERENCE_GEV
        m2, _ = self.phase.mass_squared(tv)
        if m2 == 0.:
            annihilation = visible**5-hidden**5
        else:
            m = sqrt(m2)
            annihilation = (
                visible**5*exp(self.ann(log(max(1e-9,m/tv)))) -
                hidden**5*exp(self.ann(log(max(1e-9,m/th))))
            )
        debye_squared = (CHANNELS*G_V_SQUARED*tv**2+G_H_SQUARED*th**2)/3
        m_screen = sqrt(m2+self.phase.screening**2*debye_squared)
        mean = sqrt(visible*hidden)
        elastic = exp(self.scatter(log(m_screen/(mean*REFERENCE_GEV))))
        return annihilation + (visible-hidden)*mean**4*elastic/4
