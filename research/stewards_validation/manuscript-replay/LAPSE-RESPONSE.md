# What can be reconstructed with noisy data?

[Section II.D](axial-readout.pdf#page=2) uses the metric amplitude ζ and the perturbation E of normal expansion on a uniform-field slice. The intrinsic scalar curvature perturbation R is a different input. A small wave number makes extracting ζ from R difficult, even if the two-variable determinant for (ζ,E) is near one.

## Exact error propagation

Use a single real axial Fourier coefficient, q = k²/a_parallel² > 0, and the paper's half-momentum per volume u. In this gauge the linear spatial Ricci scalar is −4 times the second proper longitudinal derivative of ζ, so R = 4qζ. Write Δ = 3s, L = 1 + 3bD/(2C) and

    a₀ = Δ [1 + 3b(D + Δ)/(2C)],     a₁ = 3bG/(2C).
    L u = (a₀ + a₁q)ζ − E = (a₀/q + a₁)R/4 − E.

Fix the background, the wave and the clock. For additive errors bounded separately by e_R and e_E, the exact worst absolute error over the rectangular set is

    (|a₀/q + a₁| e_R/4 + e_E)/|L|.

Choosing the signs to align the two errors attains the bound. For direct ζ errors substitute |a₀ + a₁q| e_ζ for the first term. Correlated errors need a different admissible set. A clock displacement T contributes (3Ḣ − q)T to the expansion formula in Section V. Even a fixed displacement uncertainty can therefore spoil a short-wave error budget based on constant e_E. Shifting the surface for both measurements would also require transforming the other datum.

At exact isotropy a₀ vanishes. On the calibrated positive-shear trajectory at crossing D = 0 and a₀ = 3s[1 + 9bs/(2C)] > 0. The fixed-R coefficient then grows as 1/q toward long wavelengths. In particular, at the central crossing and entry ratios 0.05 and 0.50, the absolute derivative of u with respect to R at fixed E is about 1.676 million and 16,758 respectively in model units. Both polynomial choices give these rounded values. The equality |a₀| = |a₁|q occurs at entry ratios around 785 and 3,207 respectively for the cubic and mixed cases, well above the four sampled ratios. These are dimensional sensitivities for a chosen canonical convention. No measurement precision or physical gain is inferred.

## A zero of the kinetic response

Eliminate u from the lapse constraint. Since 2D − B = −Δ,

    C L α = −(Δ² + Gq)ζ − DE.

In particular at the axial D zero the lapse vanishes for every linear scalar state when q = −Δ²/G and G < 0. On this slice the scalar kinetic perturbation is δX = −2Xα, so it vanishes too. This cancellation concerns one instant, one wave magnitude and the linear scalar sector. It does not erase the full state or imply an instability. At zero shear the corresponding root is q = 0, excluded from the finite-wave claim.

| Polynomial | Central G | Central q at cancellation | Incoming physical wave number / absolute incoming H |
| --- | ---: | ---: | ---: |
| Cubic | −2.72113 | 1.03913 × 10⁻¹¹ | 0.180963 |
| Mixed | −0.162899 | 1.73581 × 10⁻¹⁰ | 0.739615 |

The cubic ratio lies between two samples. The mixed ratio exceeds the largest of the four. Neither is one of the six clock roots. These are numerical conversions on the central trajectory, with q evaluated at crossing.

[Symbolic and probe test](lapse_response.py) · [Output](lapse-response.txt). Run `python -B lapse_response.py /path/to/bianchi-dhost-axial` with the [pinned dependencies](ADM-CHECK.md#comparison-with-the-transfer-code). The original numerical matrix gives residual lapse coefficients around 3.53 × 10⁻¹² at the predicted zeros and opposite signs at half and twice the squared wave number. The exact cancellation follows from the identity. The numerical residual is a check of the implementation.

## Continuous enclosure and review history

[Guard](lapse_guard.cpp) · [Harness](lapse_guard.sh) · [Receipt](lapse-guard.txt). Run `bash lapse_guard.sh lapse-build` with the [MPFR dependencies](ANGLE-CERTIFICATE.md). Over all accepted Picard tubes, 192-bit directed arithmetic verifies |a₁/(4L)| < 0.05 for both corrections. This bounds the complete R coefficient only on the isotropic path. In the sheared case the a₀/q term must be retained. The calculation covers the isotropic seed and the calibrated shear box separately. The expansion determinant check supplies L > 0.99. Endpoint signs and positive Ḋ wherever a tube can contain a D zero give one crossing per trajectory. At those crossings both G values are negative. For positive shear the code encloses q within (1.0, 1.1) × 10⁻¹¹ for cubic and (1.7, 1.8) × 10⁻¹⁰ for mixed. The first exploratory common upper bound of 10⁻¹⁰ failed for mixed. The separate brackets were selected after exploration. The final run used 2,994 isotropic and 3,029 sheared steps.

A Claude Code Sonnet 5.5 text critique checked the initial error formula, requested an explicit coefficient bound, highlighted slicing errors and asked where the two sensitivity terms balance. It did not review the subsequent cancellation proof or run the code. The present calculation shares project equations and authorship. Independent replication and novelty assessment remain open.

[Alignment and finite-window test](LAPSE-WINDOW.md) gives the angular obstruction, timing response and conditional continuation of the zero for short symmetric averages.

[Acoustic preparation check](AXIAL-PHASE.md) bounds how little principal phase the tuned waves accumulate inside the calculated interval.
