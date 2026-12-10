# Does moving the incoming boundary into the high-frequency past stabilize the cubic?

In the smooth sheared DHOST example at wavenumber ratio 0.8, we hold fixed a normalized axial tensor phase pair at scalar clock −5.10. At each earlier starting clock we set the four dynamical higher-order coordinates to zero and retain all subsequent forcing through the output. The matched linear state is the same across starts. The lapse and shift are reconstructed from their constraints. This is a finite retarded calculation with a specified start.

The canonical exterior spans the six sampled starts between −5.50 and −8.00. The axial physical wavenumber divided by the fourth root of the Kretschmann scalar rises from 137.4 to 2,502.1 across the sampled starts. The magnitude of the principal-frequency drift falls from 8.59 × 10⁻⁴ to 4.72 × 10⁻⁵. These are local diagnostics. They do not determine the higher-order state. The principal phase integral from the earliest start to the match is 2,479 radians.

Zhu et al. studied several linear initial-state families for this class of bounce models. The present calculation holds a classical matched linear wave fixed while testing higher-order data in a specific sheared exterior. [Scalar and Tensor Perturbations in DHOST Bounce Cosmology](https://arxiv.org/abs/2108.01339)

| Starting clock | Physical wavenumber / curvature | Normalized cubic discriminant | Phase roots |
| ---: | ---: | ---: | ---: |
| −5.50 | 137.4 | −0.029744 | 1 |
| −6.00 | 245.5 | +4.128361 | 3 |
| −6.50 | 438.7 | +1.307238 | 3 |
| −7.00 | 783.8 | +0.424515 | 3 |
| −7.50 | 1,400.4 | +0.688101 | 3 |
| −8.00 | 2,502.1 | +0.036683 | 3 |

![Counts by preparation clock and three cubic maps on a common scale](cubic-incoming-cutoff.png)

The five earlier cutoffs retain three roots at the sampled wavelength. The final two maps differ by 12,891 in maximum absolute coefficient over a half turn, evaluated at the stationary phases of the fitted cubic difference. This is 79.1% of the latest map's peak of 16,306. The crossing angles move from 50.98°, 87.40°, and 178.20° at −7.50 to 13.95°, 94.12°, and 102.68° at −8.00. The reference map at −5.50 reproduces the earlier result to a maximum cubic-coefficient error below 2 × 10⁻¹⁰ after scaling by the largest reference coefficient.

This ladder shows no plateau in the phase map over the modeled finite interval. It leaves convergence in an extended past and other preparation prescriptions open. The next discriminating calculation would derive the higher-order particular state driven by the matched linear wave in the adiabatic exterior, prescribe its free homogeneous part, and test that same preparation on multiple starting surfaces.

## Independent transport checks

Subtracting the higher-order states at the common match cancels the common forcing during the rest of the trajectory. Propagating only that difference with LSODA reproduced all 20 changes from the five adjacent intervals and four calibration phases. The largest absolute discrepancy was 1.64 × 10⁻⁵ in the exit coefficient.

A separate LSODA transport that solved the entire six-state problem missed the matched-pair tolerance at the −8.00 start and phase π/2. Its normalized displacement error was 1.18 × 10⁻⁸ against the 8 × 10⁻⁹ absolute tolerance. The corresponding −5.50 and −7.50 probe errors were below 8.4 × 10⁻¹⁰. The run that failed matching supplies no second-solver root count at −8.00.

## Replay

On the Pro, use the same Python, NumPy and SciPy environment as the preceding bracket study. The first command regenerates the forward ladder. The second replays the source-free difference check directly from the combined archive.

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_incoming_cutoff.py > incoming-forward.json
OPENBLAS_NUM_THREADS=1 python -B cubic_incoming_cutoff.py --source-tails cubic-incoming-cutoff.json
python -B plot_cubic_incoming_cutoff.py cubic-incoming-cutoff.json cubic-incoming-cutoff.png
```

[Prior reset controls](CUBIC_WAVENUMBER_ROBUSTNESS.md) · [Numerical archive](cubic-incoming-cutoff.json) · [Solver and check](cubic_incoming_cutoff.py)
