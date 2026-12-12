# A nonuniform scalar clock tests both curvature terms

The [uniform clock](GOWDY-GR.md) left the transverse area constant. Here the scalar itself has a standing wave, so uniform field slices tilt in areal coordinates. This changes both the tensor harmonic and the area sampled along the slice. The test uses the same GR limit and orientations as the uniform control.

## From spacetime to the slice

Write x for areal time and t for the positive label of the slice φ = c log t. Keep the metric, T, A, c, n and θ of the first test. Choose

    d(x) = 0.23 J₀(2kx)
    φ(x,z) = c [log x − ε² d(x) cos 2θ].

Both fields satisfy the cylindrical wave equation. The [symbolic check](gowdy_metric.py) verifies the full Einstein and scalar equations for general waves using

    λ_x = −1/(4x) + x [T_x² + T_z² + (φ_x² + φ_z²)/2]
    λ_z = x (2 T_x T_z + φ_x φ_z).

In λ the scalar adds −ε² c² d cos 2θ to the original expression plus an order-four wave energy term. For any Bessel solution f of frequency m, put W(f) = [x²(f′² + m²f²) + x f f′]/2. Differentiation gives W′ = x(f′² + m²f²)/2. The fourth-order addition is ε⁴ c² [W(d) + x d d′ cos(4θ)/2]/2. An additive spatial constant cancels in proper phase.

To second order x = t(1 + ε² d cos 2θ). The length element is proportional to exp(λ) sqrt(1 − x_z²) dz. Its mode-two coefficient after normalization is M = L + (n − c²)d. Therefore

    Z = d/2,    u = θ + ε² M sin(2θ)/2 + O(ε⁴)
    a₃ = t A′d/2 − A M/4,    R₃ = 9a₃ + A d.

The coefficient a₃ receives a time shift and a phase shift. A prime below denotes the areal derivative evaluated at t. The lapse and shift divergence coefficients are α = M + d + t d′ and ξ = −Ṁ + 4k² σ t^(1−n) d. The scalar momentum is V[ξ − ḋ/2 + (p+ℓ)α]. The normal flux density σ x (T_x + x_z T_z) dθ/du gives p₃ = −3σ t² k² A d/2 − 3VvM/4. These are initial values for the [evolution test](gowdy_gr.py). The code reconstructs the lapse and shift from constraints at each sample.

## Independent projection

[Direct quadrature](gowdy_tilt.py) solves the implicit slice equation at each angle and integrates the full induced length. Project −(x T_u)_u / x onto cos 3u, integrating by parts. The two integrands against dθ/π are −3 T_u sin(3u) u′ and −T_u cos(3u) x′/x, where primes here mean angular derivatives. Dividing by ε³ and extrapolating each separately checks 9a₃ and 2AZ. This calculation imports no evolution code.

[Three slices](gowdy-tilt.txt) use ε from 0.16 down to 0.02 with 4096 and 8192 intervals. The last two amplitudes give a Richardson estimate (4 small − large)/3. Maximum absolute discrepancies are 3.46e−8 and 3.40e−9 respectively. At t = 0.72 the area contribution is 0.109631 against 0.164433 from the tensor alone. Initially omitting the scalar cross term in λ gave a discrepancy near −0.0617. The retained negative control fails by more than 0.01 at every slice.

[Two solvers](gowdy-clock.txt) on the same 12 backgrounds and 41 times give maximum absolute discrepancies below 2.04e−10 for states, 9.69e−11 for auxiliary quantities and 8.57e−12 for R₃. This comparison shares initial data conventions. It checks the nonzero area coupling in GR on scalar slices. It establishes neither slicing independence nor finite-amplitude accuracy of the modified-gravity calculation.

Run in the same environment as the uniform control.

    python -B gowdy_metric.py
    python -B gowdy_tilt.py
    bash gowdy_gr.sh "$HOME/Code/gowdy-clock-fresh" .23
