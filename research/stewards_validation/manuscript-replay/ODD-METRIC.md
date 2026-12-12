# Which amplitude stays bounded at long wavelengths?

The [shifted energy](ODD.md) controls a derivative mixed with the metric, and loses direct control of the metric at low frequency. The following estimate retains the ordinary metric velocity and a strictly positive metric weight. It still includes the spatial gradient.

For the same cubic interval, seed box and odd polarization write q = ψ, w = ψ̇. Choose a constant μ in [10⁻⁶, 10⁻²] in model units. Define

    R² = (μ² + Fk²)|q|² + |w|².

For every nonzero state and nonzero comoving wave, **0.52 < R(later)/R(earlier) < 1.92** for any ordered time pair between the two surfaces. The estimate implies |q(later)| < 1.92 R(earlier)/μ and |w(later)| < 1.92 R(earlier). These are bounds relative to initial data in R. They do not bound the ratio of metric components when the initial component vanishes or is tiny. The choice of μ matters.

## Direct derivation

Using the odd equation and k̇/k = −ℓ gives

    R Ṙ = (A+r) Fk²|q|² − 3H|w|² + (μ²−M) Re(q* w).

Here A = Ḟ/(2F) − H − 2s, r = 3sz and M = 9s² z(2−3z). The first two terms divided by R² are a convex combination of A+r, −3H and zero. Since |z(2−3z)| ≤ 1, 2μ|qw| ≤ R² and 0 ≤ r ≤ 3s, the logarithmic slope belongs to the previous four-slope hull enlarged on either side by

    ε = 3 s_max + (μ_max + 9 s_max² / μ_min)/2 = 0.005024.

The same enclosure holds after extending by zero outside a subinterval. The [directed code](odd_mpfr.cpp) checks positive shear below 2 × 10⁻⁶ on every Picard tube and encloses the total proper duration by summing |Δφ|/y with y ranging over each tube. Adding ±ε times the full duration to the previous logarithmic interval, then exponentiating, gives [0.52243268, 1.91376559] rounded outward. See the [output](odd-mpfr.txt) and run the [build](odd_mpfr.sh) as in ODD.md. The chosen μ interval is sufficient. No optimality or observational interpretation is claimed.

## Why dropping the gradient fails

Fix μ > 0 and measure instead N² = μ²|q|² + |w|². At entry take q = 1 and w = 0. Increase the initial physical wave number K at fixed direction and set τ = K(t − t_entry). On any fixed bounded τ interval, k/K tends uniformly to one, the friction coefficient becomes 3H/K and the mass contributes M/K². Smooth background coefficients and continuous dependence of linear systems imply convergence in q and its τ derivative to the oscillator with constant squared frequency F_entry. At τ = π/(2√F_entry), w/K tends to −√F_entry. Thus N(later)/N(entry) grows like K√F_entry/μ. No constant works across all waves and all subintervals in this fixed norm. By finite-dimensional norm equivalence this also excludes any fixed positive definite norm of (q,w) independent of K. This argument uses arbitrarily high frequencies in the mathematical model. It does not infer a physical instability or extrapolate a measured spectrum.

[Symbolic and numerical check](odd_metric.py) · [Output](odd-metric.txt). Run `python -B odd_metric.py` with the dependencies of [the proper-time replay](PROPER-REPLAY.md). For a perpendicular wave on the central seed with K = 10,000 and μ = 0.01 the same initial data give a fixed-norm ratio near one million and a regular ratio near one. The comparison times shrink as K increases.

## Review and units

A Claude Code Sonnet 5.5 text review checked the inequality and the short-time argument. It did not execute the code. For a particular μ one can use 3 s_max + (μ + 9 s_max²/μ)/2 instead of the common ε. The μ, k and shear scales have units of inverse proper time. The background [state layout](../axial-expansion-bracket/mpfr_check.cpp) is H, y, s with y = dφ/dt, so box[1] is the field speed. The printed duration interval is [1.19532, 1.20319] rounded outward in those same time units. The fourth candidate slope in the [subinterval argument](ODD.md#second-enclosure-and-transient-growth) includes zero. The extra −3H + 3s candidate only enlarges the admissible hull. No sharpness is asserted.
