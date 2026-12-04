# Identical injected mode, different latitude responses

Using the development pilot's random catalog 0 in both Galactic caps, we multiplied each object's selection weight by 1 + ε cos(kx), with k = 0.002 h/Mpc. We measured the change in the normalized complex Fourier amplitude per unit ε. The same coordinates, physical wavevectors, redshift cuts and base weights enter each split. The analytic derivative is the weighted covariance between the measured complex phase and the injected cosine. A direct rerun with ε = ±0.001 checks it.

| Random-catalog footprint | Self-response magnitude | Leakage into the y direction at the same k |
|---|---:|---:|
| Low latitude | 0.460560 | 0.152353 |
| High latitude | 0.518077 | 0.068840 |
| Combined | 0.503511 | 0.043909 |

Dividing each self-response by the combined value would recover 91.47% and 102.89% of the injected amplitude respectively. This demonstrates that one scalar calibration fails even for this particular mode and geometry. The test does not measure a percentage bias in fNL. Varying redshift, direction, scale and window multipoles, and then refitting injected mocks, is needed to quantify parameter response.

After running the [input pilot](../README.md), run `../pilot/.venv/bin/python inject.py` from this directory. The recorded JSON includes complex outputs and numerical derivative checks for each footprint.
