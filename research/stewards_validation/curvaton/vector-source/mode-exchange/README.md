# Scalar-pair exchange in a contracting-universe vector source

In the uniform-field gauge of Zhu & Chen (v3), evaluating both Gaussian contractions changes the vector-energy/background diagnostic from **0.86124 to 0.43062** at the authors' benchmark duration ratio g = 10,000 and scalar sound speed 0.002. Their Table 2 reports approximately 0.85. A separate calculation from their constant-curvature real-space tensor still reaches the limit of perturbation theory at the same parameters. The two quantities refer to different choices of time slicing; they cannot be combined into a physical confidence interval. [Original calculation](https://arxiv.org/html/2409.09458v3) · [Real-space tensor test and energy integral](../constant-curvature-source)

[Four-page illustrated reproduction note](note.pdf)

![Numerical predictions in the two gauges](vector-exchange.png)

## Why exchanging the two momenta matters

Let q = k − p, and let e be transverse to nonzero k. The kernel multiplying the product of the same scalar field at p and q in Eq. 65 has the form K(p) = (k·p)(e·p)f(p,q), up to a common normalization. The integral includes both orderings of every pair. In our uniform-field calculation f is the symmetric first expression in Eq. 90, integrated with the retarded weight. For a homogeneous real Gaussian scalar, the connected power is

    ∫ [|K(p)|² + K(p)K(q)*] P(p)P(q) d³p
      = (1/2) ∫ |K(p)+K(q)|² P(p)P(q) d³p.

The domain and scalar power weights are symmetric under exchange. Replacing the exchange contraction by another direct contraction as in Eq. 71 adds (1/2)∫|K(p)−K(q)|² P(p)P(q) d³p to this power. In particular, e·q = −e·p. With the paper's s,t variables, the angular factor (1+2st)² in Eq. 81 becomes (2st)² for this symmetric f. The two orderings of an equal-length pair cancel. For the unequal-length Gaussian pair in the [mode check](results.json), the exact power is 256 in the test's units, while doubling the direct contraction gives 1280.

## Time, cutoffs and normalization

We used the first line of Eq. 90 as specified in the [protocol](protocol.md), the top-hat scalar spectrum with amplitude 2.1×10⁻⁹, kmin/kmax = 1/g and finite initial conformal time. The growing-mode prescription and the choice of gauge are inherited assumptions. We integrated the finite time kernel using sine and cosine integrals and a moment recurrence. A separate quadrature evaluated the unsimplified complex time integrand at four points; maximum relative error was below 7×10⁻¹⁵. Independent full-domain (s,t) integration reproduced both angular results at three benchmarks to within 4.2×10⁻¹³. These are numerical tests of the specified prescription.

For g = 10,000 and unit sound speed, the doubled-direct dimensionless spectrum at k/kmax = 0.1, 0.3, 1 is 1.654×10⁻¹⁰, 1.654×10⁻¹⁰, 8.267×10⁻¹¹. Including exchange gives 8.268×10⁻¹¹, 8.268×10⁻¹¹, 4.133×10⁻¹¹. The last point is at the sharp scalar band edge. Integrating the computed spectra gives energy fractions 1.378×10⁻¹¹ and 6.890×10⁻¹²; the fitted Table 2 value is approximately 1.3×10⁻¹¹. Output modes above kmax and below 2kmax add about 0.0075% to either numerical energy integral. At fixed r = k/kmax and g, c_s z_end = −2r. The explicit time-integral prefactor gives power proportional to c_s⁻² and Eq. 131 gives energy proportional to c_s⁻⁴. The unit-energy thresholds are 0.00192669 and 0.00162014 respectively. Values near unity require a nonlinear treatment. [Energy and refinements](energy.json) · [Angular integration check](angular.json)

## A distinct infrared limit in the constant-curvature gauge

The [separate lattice check](../constant-curvature-source) starts from the tensor in Eq. 114. On the ordered half-domain define y = p/k, μ = khat·phat, x = q/k, a = yμ and d = yμ−y². The summed pair kernel after stripping the transverse momentum is (2a−1)[21/4−9d(x⁻²+y⁻²)/(4c_s²)]. For a soft scalar leg its leading square is 81μ²/(16 c_s⁴ y²). The measure dx dy (y²−a²)/(xy)² becomes y(1−μ²) dμ dy/x³. Multiplying by half the squared pair amplitude and integrating μ from −1 to 1 gives the logarithmic slope of the dimensionless power at fixed 0 < r < 1:

    dP_G/d ln g → A_s² [27/(40 c_s⁴)] |(2r/c_s) ∫₁^∞ exp(2iru) du/u²|².

Exactly at r = 1, the hard upper band edge leaves half the angular range in this limit. At fixed 1 < r < 2, both scalar legs stay bounded away from zero. We tested the three regimes by independent polar integration. At r = 0.3 and unit sound speed the predicted coefficient is 4.17572×10⁻¹⁹. The numerical slope over g = 10⁵ to 10⁶ agrees within 0.0009%; the tested edge coefficient agrees within 0.006%. This logarithm concerns a fixed external mode in the Eq. 114 calculation. Transferring this asymptotic to an integrated observable would require control uniform in r. [Soft-limit data](soft-limit.json)

**Scientific scope.** The calculation tests two steps inside an existing single-field perturbation analysis. A separate integral of the real-space constant-curvature source gives a formal energy ratio above unity at c_s = 0.002 and a unit threshold at 0.00539972. A large formal ratio signals breakdown of this approximation. A gauge-independent observer's expansion or shear, computed on the same physical hypersurface including quadratic scalar terms and an independently normalized two-field perturbation, remains the deciding test for the BigBounce scenario. The [observer-frame continuation](../magnetic-divergence) now evaluates this curvature on one constrained slice and adds a stationary spectator with independent canonical vacuum normalization.

**Provenance.** Codex on the Pro derived the exchange factor and performed the numerical integrations. A separate Codex worker evaluated the real-space tensor on two three-dimensional grids and integrated its spectrum. First-party Claude Code (claude-opus-5-5) independently derived the angular replacement. Grok Bot on the Pro, labeled You Bot (you.md) with its underlying model undisclosed, supplied a distinct two-mode counterexample with 0.09 exact power and 0.34 doubled-direct. Claude's first review of the soft limit counted the inverse radial factor twice and predicted power-law growth. On a requested measure-by-measure recheck Claude recovered the logarithm and coefficient 27/40. The explicit measure and the numerical decade tests above supply independent checks.

Run exchange.py, angular_check.py, energy.py and soft_limit.py with Python, NumPy and SciPy. plot.py consumes the checked JSONs and requires Matplotlib. No sky data or GPU compute enter this study.
