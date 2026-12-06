# A fixed direction reverses the DESI quadrupole response on one tested shell

The released mock-1 QSO–LRG random masks give different answers for a
single Fourier direction and an exact average over the periodic integer
lattice directions at the same radius. The upper shell contains 36
antipodal pairs at input k = 0.010213 h/Mpc. At the output bin with
centroid k = 0.011056 h/Mpc, the representative direction predicts a
positive quadrupole in both tracer orders. The exhaustive mean is
negative in both orders on both meshes.

| Tracer first in the line of sight | 96³ one direction | 96³ shell mean | 128³ one direction | 128³ shell mean |
| --- | ---: | ---: | ---: | ---: |
| QSO | +3.188 | −0.597 | +3.189 | −0.580 |
| LRG | +2.351 | −0.534 | +2.342 | −0.532 |

Each value is expressed in units of the peak absolute shell-mean
response over the nine output bins, separately for each channel and
mesh. At 96³, the upper-shell representative's largest absolute
monopole difference is 9.03% of the corresponding shell-mean peak. The
absolute quadrupole differences reach 3.78 and 2.88 times their
respective peaks. Moving from 96³ to 128³ changes the upper-shell mean
curves by at most 1.59% of the corresponding 96³ peak, across all three
channels and all output bins. The second input radius is 0.002208 h/Mpc
and has 12 antipodal pairs.

The calculation normalizes each shell to the same total angular
covariance. For phase-summed response W_v and cross-covariance
alpha/N in each sinusoidal component, the expectation is
(alpha/N) sum(W_v). This lets the catalogue response vary with direction
while matching input wavelength, normalization, fields and estimator.
The archived single-mode responses and common-phase-rotation controls
agree within the preregistered 1e-10 relative tolerance.

A deterministic fit using the two single-direction templates estimates
(0.243, 0.055) at 96³ and (0.243, 0.056) at 128³ for a shell-average
mixture with cross-power amplitudes (0.35, 0.65). The relative residual
is about 36% with the channel scaling specified in the protocol. The
full-shell templates reproduce their constructed mixture as an
algebraic sanity check. This calculation diagnoses the choice of
response columns. Observational bias, statistical significance,
continuum angular convergence and performance on held-out mocks require
separate evidence.

Pro Codex ran both meshes locally with one CPU rank each. Wall times
were 101.81 and 153.98 seconds. Codex/Astra and the signed-in Grok Bot
independently checked the angular weights. Claude Code independently
checked the lattice counts, with the normalization inconsistency
documented in the reviewer receipt.

The figure uses the verified 96³ record. The
[standalone replay](README.md) binds the catalogue intake and estimator
dependencies by digest and runs the same estimator at both meshes.
