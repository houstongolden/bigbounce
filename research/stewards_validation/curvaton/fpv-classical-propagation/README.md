# Does the mixed-mass discrepancy survive finite-wavelength evolution?

Yes, on the tested low-density expanding interval. The printed FPV matrix and the canonical GR matrix produce different field trajectories for **both** independent entropy seeds. The −18 mixed convention meets the frozen absolute agreement threshold of 10⁻⁶ at all three wavelengths and both durations.

At t*=3,635,240 unreduced Planck times, use the [fiducial fields and velocities](../fpv-constrained-limit/result.json) and evolve ordinary GR on its expanding branch. The density falls from 3.77×10⁻¹⁵ to 1.67×10⁻¹⁵ times the critical density. Using the same GR history isolates the mass convention. We do not integrate any high-density epoch.

| Interval | k/(a*H*) | Printed error, displacement / velocity seed | −18 error, larger of the two |
|---|---:|---:|---:|
| t* to 1.25t* | 1/16 | .05229 / .002405 | 8.3×10⁻¹² |
| | 1/4 | .05228 / .002405 | 9.7×10⁻¹² |
| | 1 | .05212 / .002401 | 3.5×10⁻¹² |
| t* to 2t* | 1/16 | .09258 / .01323 | 1.6×10⁻¹¹ |
| | 1/4 | .09235 / .01321 | 2.6×10⁻¹¹ |
| | 1 | .08882 / .01294 | 2.3×10⁻¹¹ |

Errors are maxima over sampled times and components of (Qφ,Qψ,Q̇φ/H*,Q̇ψ/H*) for each seed; the last column rounds upwards. They are absolute differences per input normalization, not fractional power errors. The reference evaluates
$$M_{IJ}=V_{,IJ}-\frac{8\pi G}{a^3}\frac{d}{dt}\left(\frac{a^3}{H}\dot\phi_I\dot\phi_J\right)$$
by a five-point centered time difference on dense background solutions, including padding at both endpoints. This follows from the canonical flat-field-space specialization of the [Langlois and Renaux-Petel quadratic action, Sec. 3.2](https://arxiv.org/pdf/0801.1085#page=9). The other two matrices use the momenta and trigonometric inverse-momentum prescription of [FPV Eqs. 25–30](https://arxiv.org/html/2509.06148v1#S3), changing only the magnitude of the mixed quartic coefficient from 9 to 18. All solve Q̈+3HQ̇+(k²/a²+M)Q=0. Maximum matrix-entry differences in H*² units are 0.71434 and 1.52×10⁻⁹, respectively.

With e=v/|v| and n its unit normal, the two initial (Q,Q̇) columns are (n,−e∇V·n/|v|) and (0,H*n). In flat gauge each has v·Q=0 and v·Q̇+∇V·Q=0. The classical scalar lapse and shift sourced by these columns vanish initially, as follows from the same source's Eqs. 28–29. No clock displacement is added. The columns, background, potential Hessian and solver are shared. Only the reference mass evaluation is independent. Tightening the solver and halving the derivative spacing changes any stored component by at most 1.55×10⁻⁹. Hence the small −18 differences are below this convergence scale. This test concerns classical-limit consistency of the mass matrix, not quantum-state selection, through-bounce validity or sky observables.

Run `python3 check.py > result.json` in this directory with NumPy and SciPy. The [frozen protocol](protocol.md), [summary](result.json) and [all 738 trajectory rows](trajectories.csv) retain the full field and velocity comparisons.

**Publication check, 4 December 2026.** Equation 28 of the March 2026 journal article prints −9 in the off-diagonal quartic term; Eqs. 27 and 29 print −18 in the diagonal terms. The independent INSPIRE copy identifies the version of record on its pages; Eq. 28 is on physical PDF page 13 (SHA-256 of the complete PDF: `937cdb15e93faed50c428fc7bb8961b8830bf815bb1c6741bc2709e7a66fe19b`). arXiv listed v1. The Crossref record had no update relation, and a reverse lookup on the DOI returned zero linked objects on that date. These are dated checks of the source used for the comparison. [Journal PDF mirror, Eq. 28](https://inspirehep.net/files/3857c824fc7ec5f671b9ff0922ce29c9#page=13) · [Version history](https://arxiv.org/abs/2509.06148) · [Crossref metadata](https://api.crossref.org/works/10.1088/1361-6382/ae3423)
