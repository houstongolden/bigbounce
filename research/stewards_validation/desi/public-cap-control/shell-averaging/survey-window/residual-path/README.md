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
