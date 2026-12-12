# How large is the amplification across the bounce?

**There is no single gain without a specified input and output measure.** For perpendicular propagation at incoming ratio 0.05, the same calibrated cubic evolution gives a largest amplitude ratio of **93.37** in a metric-and-rate norm, **369.63** using the boundary-adjusted momentum in a constrained norm and **18,656,549** using raw momentum in that formula. The latter two use μ = 10⁻⁴. Changing coordinates while carrying the original norm with them reproduces the original gain. Changing the norm changes which initial data count as unit amplitude.

![The raw-momentum norm is much more sensitive to long wavelengths than either comparison.](gain.png)

Perpendicular propagation, logarithmic axes. Each point maximizes over the four real even-sector initial amplitudes separately. Connecting lines guide the eye. This figure neither follows a single prepared wave nor predicts a power spectrum. [Data](gain-pole.txt) · [Plot code](gain_plot.py)

## Endpoint experiment

Use the [calibrated trajectory](ANGLE-CERTIFICATE.md) at the central seed and evolve from the contracting to the expanding g = 1 event. Let r = k_in/|H_in|. The transfer M acts on the two positions ζ, χ and their raw half-canonical momenta divided by the constant V_in |H_in|. At each endpoint, convert to momenta per volume when evaluating the [constrained energy](UNIFORM.md). For a linear frame B the amplitude is the Euclidean norm of B times the state. We compute

    gain = largest singular value of B_out M B_in⁻¹.

The metric frame returns (kζ, kχ, ζ̇, χ̇) in uniform-field transverse spatial gauge using proper-time velocities. It is used only at the endpoints where D is nonzero. The constrained frames return the square root of the energy via Cholesky factorization. They have a free reference frequency μ. In the boundary-adjusted comparison we use the momentum convention of the [earlier transfer implementation](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/oblique_dhost.py), removing the symmetric position–velocity total derivative at both endpoints, then applying the same frame formula to those redefined momenta.

| Perpendicular r | Metric and rate | Raw μ = 10⁻⁶ | Raw μ = 10⁻⁵ | Raw μ = 10⁻⁴ |
|---:|---:|---:|---:|---:|
| 0.05 | 93.37 | 365.04 | 63,902 | 18,656,549 |
| 0.5 | 24.23 | 3.63 | 274.34 | 18,648 |
| 5 | 22.50 | 4.71 | 1.30 | 18.29 |
| 50 | 24.37 | 5.02 | 3.80 | 1.72 |
| 500 | 97.05 | 17.24 | 16.93 | 16.59 |
| 5,000 | 943.88 | 165.78 | 165.75 | 165.72 |

The last row is a mathematical stress test. The effective cutoff is unknown. The frequency-independent estimate permits large gain and assumes a fixed positive lower wavenumber. This table establishes neither a large-frequency limit nor an upper bound across angles. The [angular theorem](ANGLE.md) bounds instantaneous characteristic speeds only.

## Why the raw gain grows as r decreases

At fixed incoming direction k = r κ(t). The direction is independent of r. The [canonical inverse](CANONICAL.md) is independent of k, and the gradient terms are polynomial in k². The transfer therefore has M(r) = M₀ + O(r²) by smooth dependence of the linear system. M₀ is a directional continuation. A physical zero mode would require separate treatment.

The inverse input frame in the constrained norm has only one row of order r⁻². In the notation of the energy proof it comes from

    ζ = DX/k − μ²G(Ca−δw)/(L k²).

The output frame has only one column of order r⁻¹, from the raw scalar momentum term in X. Thus the sole possible r⁻³ coefficient of the measured transfer is an outer product times (M₀)₃₁, with one-based indices. Its norm is computed independently from the continued system in [the pole calculation](gain_pole.py). At 90° and μ = 10⁻⁴ it predicts r³ gain → 2332.0793. The finite-r value at 0.0125 is 2332.0786. These coefficients are numerical estimates.

If (M₀)₁₁ is nonzero, a symplectic exit momentum change adding −(M₀)₃₁/(M₀)₁₁ times ζ to the scalar momentum removes the leading coefficient when the frame formula is reapplied. This constructed change is a diagnostic, separate from the existing boundary convention in the figure. Conversely, for old coordinates = S times new coordinates, replacing M by S_out⁻¹ M S_in and B by B S preserves the measured transfer identically. The script also checks this identity numerically. No convention is selected by maximizing the reported gain.

## Reproduction and failure checks

Use [the pinned solver extraction](ANGLE.md) with the Python dependencies listed there. Run from this directory.

    export OPENBLAS_NUM_THREADS=1
    python -B finite_gain.py angle-source > finite-gain.txt
    python -B check_finite_gain.py angle-source
    python -B gain_pole.py angle-source
    python -B gain_plot.py

* [Direct solver](finite_gain.py) · [15 reference cases](finite-gain.txt). At r = 5,000 the original floating-point assembly failed the absolute 10⁻⁹ odd-sector leakage check in an exploratory perpendicular run. Direct comparison therefore ends at 500. The structured solver uses the exact even block and analytic gradient terms, avoiding odd contamination.
* [Controls](check_finite_gain.py) · [21 cases](finite-control.txt). The two formulations agree within 2.84 × 10⁻⁹ relative to the rounded reference on their overlap. With the structured solver, DOP853 and RK45 gain ratios agree within 6.59 × 10⁻¹¹ relative. The largest symplectic defect is 1.02 × 10⁻¹⁰ or less. An initial r = 5,000 axial round trip missed the 10⁻⁵ tolerance at 4.70 × 10⁻⁵. Tightening the forward and reverse relative tolerances to 2 × 10⁻¹³ there and at the other two highest-ratio angles reduced the largest round-trip defect over all cases to 2.31 × 10⁻⁶ or less. Each maximizing singular vector is separately propagated by the computed matrix and checked against its reported gain.
* The calculations share a background, ADM action and position couplings. They test numerical consistency. A physical interpretation still needs an initial-state prescription, a justified cutoff and a specified observable.
