# Does resolving the first oscillations give a distinct sky signal?

At the same microscopic decay rate, following the quadratic curvaton through its first oscillations reverses the sign of the local trispectrum coefficient in this benchmark. If the rate can vary, a dust calculation reproduces the bispectrum and trispectrum to high precision. The rate required to do that can be predicted from the unperturbed background before evaluating a single perturbed trajectory.

| Conversion on the same initial flat slice | Linear transfer | Local bispectrum $f_{\rm NL}$ | Local trispectrum $g_{\rm NL}$ |
|---|---:|---:|---:|
| Dust starting at $H=m$, benchmark rate | 20.33887 | −0.32052 | −2.37381 |
| First 100 oscillations resolved, benchmark rate | 26.95917 | −0.87282 | +0.21396 |
| Dust with rate fitted to the same linear transfer | 26.95917 | −0.87381 | +0.21662 |

![Bispectrum and trispectrum versus decay rate, with the abundance-corrected dust curves nearly coincident with phase-resolved points](transfer.png)

## Why the difference nearly disappears

Let $A=(\rho_\sigma a^3)/(\rho_r a^4)^{3/4}$ on the early dust slice, with the scale factor normalized to unity at $H=m$ and both densities in units of $3M^2m^2$. In the decaying-fluid equations, rescale the scale factor by $\sqrt{\Gamma/m}/(\rho_r a^4)^{1/4}$. The dust loading in the rescaled radiation equation depends on $A/\sqrt{\Gamma/m}$. This is the familiar curvaton phase-space parameter. The prior work follows nonlinear curvaton conversion through noninstantaneous decay and explains the uncertainty introduced by treating the onset of oscillations as instantaneous. [Fonseca and Wands](https://arxiv.org/abs/1101.1254) · [Sasaki, Väliviita and Wands](https://doi.org/10.1103/PhysRevD.74.103003)

Here, resolving the canonically normalized field with its inherited velocity gives $A=0.000161714$ at the 100th positive maximum. Assigning dust on the initial slice gives $A=0.0000660284$. The background alone predicts a dust rate multiplier of $(A_{\rm dust}/A_{\rm resolved})^2=0.166713$. The rate fitted independently to the linear response is 0.166300, a 0.25% difference. Holding the background multiplier fixed at six rates between 0.5 and 16 times the reference, the absolute errors were below 0.00087 in $f_{\rm NL}$ and 0.0020 in $g_{\rm NL}$. For a fixed physical rate the signs still matter. In the resolved calculation $g_{\rm NL}$ crosses zero at 1.24483 times the reference rate, and $f_{\rm NL}$ at 10.9301. [Held-out rate samples](abundance.json) · [Fitted rate and zero crossings](calibration.json)

## What the numerical checks measure

We hold the radiation density, homogeneous field, initial scale factor and Gaussian perturbation direction fixed as specified by the [phase-resolved benchmark](../phase-resolved-decay/README.md). The homogeneous local Hubble rate responds to the perturbed density by the Friedmann equation. After decay $N=\ln(\rho_r a^4)/4+\mathrm{const}$. Its derivatives along one Gaussian plateau amplitude give $f_{\rm NL}=5N''/(6N'^2)$, $g_{\rm NL}=25N'''/(54N'^3)$ and $\tau_{\rm NL}=N''^2/N'^4$. These are the superhorizon, tree-level conversion terms for a single source. Multiple sources and intrinsic non-Gaussianity require their own correlations. The initial scale factor is fixed across patches.

The real calculation finds each positive field maximum in proper time and uses three seven-point finite-difference stencils. An independent implementation evolves log amplitude, comoving radiation and expansion using oscillator phase as its clock, then obtains derivatives by Cauchy integration around two contours in the complex initial amplitude. Its cubic coefficients agree to better than $2\times10^{-9}$ between contours. Moving the match from 50 to 100 positive maxima changes the real $g_{\rm NL}$ by less than $10^{-5}$. [Real evolution and stencils](nonlinear.py) · [Contour verification](contour.json)

## Which wavelengths can use these coefficients?

In a single thermalized Standard Model bath the measured comoving entropy increases by 4.6927 during this decay. With subsequent entropy conservation, the observed angular pivot $0.05\,\mathrm{Mpc}^{-1}$ maps to $k_*t_B/a_B=3.0004\times10^{-24}$ and $k_*/(aH)=1.1530\times10^{-18}$ at $H=\Gamma$. Entropy matching on the initial and final radiation slices independently gives the same present scale factor. The finite curl-study band corresponds to wavelengths with free-wave frequencies 7.73–773 kHz today. This conversion labels wavelengths. It does not predict observable radiation. Those modes reenter before conversion completes and require the [finite-wavelength transfer](../finite-wavelength-decay/README.md). The exact-dust model also has a scale-invariant spectator plateau; fitting the central scalar amplitude alone leaves the observed red tilt unexplained. [Thermal calculation](thermal.py) · [Thermal inputs](../scale-mapping/README.md) · [Numerical values](thermal.json)

Run `nonlinear.py`, `contour.py`, `calibration.py`, `abundance.py` and `thermal.py` in that order with NumPy and SciPy, redirecting their JSON output to the corresponding checked-in files (nonlinear.py produces results.json). Run `figure.py` with Matplotlib to render the graph.
