# A noiseless numerical correction does not transfer unchanged to this mock

On all nine bins, the change in the joint-cap high-minus-low latitude contrast caused by switching from one output wave number per shell to a radial mode average is **+0.071** on a noiseless null, **+3.332** on noiseless spectra evaluated at the mock's own fitted parameters, and **+8.960** on the released mock. Restoring the actual residual accounts for **+5.627** of the last shift. The analogous contribution without the first bin is **+8.730**. These values are in fNL units and concern one deliberately opened development realization.

| Fraction of the measured residual restored | All nine bins | Lowest bin omitted |
|---:|---:|---:|
| 0% | +3.332 | +3.875 |
| 25% | +4.952 | +6.012 |
| 50% | +6.414 | +8.169 |
| 75% | +7.745 | +10.362 |
| 100% | +8.960 | +12.605 |

Within each latitude and cut, we construct T at the optimum of the radially averaged theory and interpolate to the measured vector D using T+t(D−T). The least-squares normal equations make that optimum stationary for every t. The global profile and multistart fits retained it to within 0.00001 in fNL. Single-center theory changes its fitted parameters along the same path. The zero-residual spectra in the table therefore isolate model shape at the fitted parameters, and the difference to 100% quantifies the contribution of restoring this residual. Model inadequacy, shot noise, sample variance and other contributions to that residual were not separated. This construction provides no estimate of an ensemble mean or uncertainty.

A separate joint-cap zero-injection check holds bias fixed at the same fiducial value in both latitude bands. Its centered-versus-averaged shifts are +0.071 and +0.101 for the two cuts. The Gaussian baseline varies across a shell even at zero PNG amplitude.

**Independent review on the Pro.** Before receiving numerical results, the signed-in Grok Bot app (displayed author You Bot/you.md, underlying model undisclosed) identified the positive-weight Jensen inequality and proposed a noiseless fit followed by paired mock fits. Its suggestion that a realization's shift should match the noiseless offset fails this matched example. First-party Claude Code OAuth, model `claude-opus-5-5`, independently derived the low-k physical power response proportional to k^(ns−2) and advised against transferring an unwindowed correction. Neither reviewer generated the DESI measurements. Antigravity displayed a quota limit for Gemini 4 Hydrogen Extra High and contributed no review here.

Run `python evaluate.py` in the parent fit environment. [Protocol](protocol.md) · [Full results](results.json) · [Measured comparison](../README.md)

## Which measurements drive the local change?

The quadrupole dominates the initial response to this mock's residual. For the nine-bin fit its signed contribution is +9.517 in fNL units, partly offset by −2.670 from the monopole. Without the lowest bin the quadrupole contributes +8.156 and the monopole adds +0.369. The lowest retained bin contributes +4.489 and +4.291 respectively, summed over both multipoles and caps.

| Bins retained | North contribution | South contribution | Linearized shift | Full residual shift |
|---|---:|---:|---:|---:|
| All nine | +5.073 | +1.774 | +6.847 | +5.627 |
| Lowest omitted | +3.119 | +5.407 | +8.526 | +8.730 |

These are signed derivative contributions evaluated at the zero-residual baseline. The regional ordering changes when the lowest bin is removed. With all nine bins, extrapolating the local derivative to the full residual overstates the shift by 1.219. This makes the first retained quadrupole bins a diagnostic to record in the blind run. It leaves their ensemble influence and the effect of covariance weighting open.

The exact Hessian includes the residual term of the nonlinear least-squares objective. All four fit pairs had positive local curvature. Refitting at residual fractions ±0.001 matched each derivative within 0.00009 fNL. Run `python influence.py` in the same environment used for `evaluate.py`. [Frozen protocol](influence-protocol.md) · [Full signed contributions](influence.json)

Pro Codex ran the calculation twice and reproduced the JSON byte for byte. First-party Claude Code OAuth (`claude-opus-5-5`) independently derived the implicit derivative from the general least-squares objective before seeing numerical results. It identified the same full-Hessian term, coordinate decomposition and limits on extrapolation.

[Joint covariance replay](covariance-influence.md) extends the same diagnostic to correlated residuals, including a synthetic covariance stress test and a scaled-identity control.
