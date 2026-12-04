# Mean removal for a finite incident wave in the first-point monopole and quadrupole

At incident q = 0.001 h/Mpc along equatorial x, subtracting only the mean-template *power* overestimates the first-bin monopole of the sampled mock1 NGC low-latitude footprint by **7.1%**. It makes the quadrupole **58.4% more negative**, changing −0.005528 to −0.008757. Farther into the measured band the monopole discrepancy changes sign. A scalar rank-one power subtraction therefore fails to reproduce field-level mean removal for either multipole in this finite weighted sample. The size and even the sign of the first-bin discrepancy vary across sample halves.

| Output k range, h/Mpc | Modes | Exact P0 | Rank-one P0 | Exact P2 | Rank-one P2 |
|---|---:|---:|---:|---:|---:|
| .002–.004 | 658 | .033886 | .036282 | −.005528 | −.008757 |
| .004–.006 | 1,850 | .019348 | .020097 | −.023824 | −.027898 |
| .006–.008 | 3,754 | .012270 | .013073 | −.020456 | −.022991 |
| .008–.010 | 5,938 | .008988 | .010138 | −.015978 | −.019125 |
| .010–.012 | 8,954 | .007906 | .007654 | −.014422 | −.014794 |
| .012–.014 | 12,586 | .007074 | .006400 | −.013916 | −.012914 |
| .014–.016 | 16,708 | .007094 | .005741 | −.014630 | −.012021 |
| .016–.018 | 21,170 | .006296 | .005271 | −.013232 | −.011357 |
| .018–.020 | 26,674 | .005140 | .004489 | −.010774 | −.009722 |

## Estimator and independent injection

For sample weights w summing to one, let sᵢ=exp(iq·rᵢ), μ=Σwᵢsᵢ, and Kℓᵢ=(2ℓ+1)Lℓ(k̂·r̂ᵢ)exp(−ik·rᵢ). Write Aℓ=ΣwᵢKℓᵢsᵢ, Bℓ=μΣwᵢKℓᵢ. The projected **field** is Aℓ−Bℓ. The exact **power multipole** is Re[(Aℓ−Bℓ)(A₀−B₀)*], averaged over both incident directions and all signed output modes in a bin. The rank-one comparator is Re[Aℓ A₀*−Bℓ B₀*]. The difference involves two field cross terms; a quadrupole is a signed first-point cross product. The receipt separately records raw, cross and mean-square terms. The shell average includes each vector once and matches all nine native mode counts. [Archived estimator settings](../fit-dev/fft-full.py) · [pypower first-point estimator](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/fft_power.py#L2185-L2196)

As an independent construction, reweight the randoms by 1±0.02 cos(qx+φ), fit their weighted normalization anew, and difference the two catalog fields (perturbed minus fitted baseline). Four equally spaced phases integrate this quadratic response exactly. Dividing by the incident phase-average variance 0.02²/2 reproduces the complex-wave result across the full sample to 4.3×10⁻¹⁵ per output mode. Opposite amplitude signs agree to 4.1×10⁻¹⁴. A spatial constant cancels identically up to floating-point roundoff. No random-phase Monte Carlo uncertainty enters the four-phase quadrature.

## Self pairs, scale and sampling limits

The table uses deterministic point quadrature including self pairs. For the exact response a self pair contributes Σwᵢ²(2ℓ+1)Lℓ(k̂·r̂ᵢ)|sᵢ−μ|². Subtract the stored self term to obtain the distinct-pair result. For the rank-one comparator the corresponding diagonal uses 1−|μ|² instead. The first-bin distinct-pair exact monopole is 0.033516. In these complete cubic shells the quadrupole diagonal averages to zero by angular symmetry. Explicit double sums restricted to i≠j on one representative per bin agree with the diagonal subtraction to 2.8×10⁻¹⁶ or better across all three samples. This self treatment concerns a deterministic injected field; a galaxy Poisson model or pypower's default catalog shot subtraction adds different assumptions.

All table entries are dimensionless fractions of an incident variance expressed in normalized Fourier sums. In an unnormalized catalog convention multiply by the squared total effective field weight divided by the adopted power normalization for power in (Mpc/h)³. No full-catalog normalization was inferred. Only 375,936 bytes of one public mock1 random FITS were read; 896 of 3,072 sampled rows qualified, with effective weighted count 847.3. The even/odd block halves retain 512/384 rows. Their first-bin exact quadrupoles are −0.008650/−0.034922; the rank-one minus exact discrepancies are +0.004214/−0.006714. This sign disagreement prevents extrapolation of the pooled 58.4% discrepancy to the full native footprint. The earlier six-direction, full-catalog meshed first-shell monopole uses a different angular average. The present sum isolates one input direction, omits mesh assignment and interlacing, and measures neither the full survey window nor an fNL shift. [Earlier long-wave test](../discrete-global-ic/long-wave/README.md)

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python response.py` in the fit-dev environment. The stored rows let the calculation run offline. To reconstruct them use `python sample.py`; the receipt gives the exact byte ranges, their SHA-256s, the sample checksum and the archived full-file checksum. The run did not reread the full FITS. [Frozen protocol](protocol.md) · [Results](results.json) · [Input provenance](provenance.json)
