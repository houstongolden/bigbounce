# An exact standing wave as a control for cubic response

A wave with a single Fourier mode in areal coordinates develops a third harmonic when sampled at equal proper distances. This gives a signed calibration of the intrinsic spatial curvature readout. The spacetime Ricci difference itself vanishes. This distinction matters when interpreting the observable.

The [polarized Gowdy benchmark](https://arxiv.org/abs/gr-qc/9701019) motivates this test. See also the [vacuum equations](https://arxiv.org/pdf/gr-qc/0206083#page=4). Below we derive the scalar extension and the projection used here. We make no priority claim.

## Metric and scalar clock

Use reduced Planck units, GR and a free canonical scalar. With areal time t positive and θ = kz, set

    ds² = exp(2λ)(−dt² + dz²) + t[exp(2T)dx² + exp(−2T)dy²]
    φ = c log t,   c = σ sqrt(2n + 1/2),   σ = ±1,   n > −1/4
    T = ε A cos θ,   A = J₀(kt) + b Y₀(kt)
    λ = n log t + ε²(W + L cos 2θ)
    L = t A A′/2,   W′ = t(A′² + k² A²)/2,   W(1) = 0.17

Primes differentiate in t. The Bessel equation gives A″ = −A′/t − k²A. Hence λ_t = n/t + t(T_t² + T_z²) and λ_z = 2t T_t T_z. [Direct metric test](gowdy_metric.py) constructs Christoffels and checks all 16 components of Ric = dφ ⊗ dφ, scalar wave and integrability. Reversing the spatial gradient fails the mixed equation.

## Mapping to the evolution code

Dots mean σ t^(−n) d/dt. Set V = t^(n+1), p = σ/(2V), ℓ = 2np, y = φ̇ and v = Ȧ. The scalar clock increases in both directions. The reflection plane fixes the origin of proper phase u. Write h = ε²L.

    u = 2π ∫₀^θ exp(h cos 2s) ds / ∫₀^{2π} exp(h cos 2s) ds
      = θ + h sin(2θ)/2 + h² sin(4θ)/16 + O(h³)
    T = ε A cos u + ε³ AL(cos u − cos 3u)/4 + O(ε⁵)

The transverse area t is uniform so Z = 0. Relabeling gives shift divergence −L̇ at second order. The lapse coefficients are W and L. The tensor momentum density transforms with dθ/du. Expanding cos θ dθ/du gives cos u − h(cos u + 3 cos 3u)/4. In the normalization of the [replay](gowdy_gr.py) use

    (A,P,w,e,pw,pe,Z,Pz) = (A,Vv,W,W,−Ẇ,Ẇ,0,V[(p+ℓ)L−L̇])
    (a10,p10,a12,p12,a3,p3) = (0,0,AL/4,−VvL/4,−AL/4,−3VvL/4)

The split of the fundamental is bookkeeping. Momentum conventions enter the initial data. The auxiliary outputs compared are the third element of the homogeneous triple and the last two of the second harmonic triple, in the order (W,L,−L̇). Dropping the moving shift misses the initial derivative of −AL/4 in every case.

## Checks and limits

[Replay](gowdy-gr.txt) uses n in {−0.125, 0.5, 1.25}, (k,b) in {(1,0),(3,−0.35)}, both directions and 41 logarithmic times between 0.72 and 2.4. DOP853 and Radau share analytic starts. Across 984 samples, maximum absolute errors were 1.04e−10 in state, 5.21e−11 in auxiliary values and 5.24e−12 in the cubic curvature coefficient. This last diagnostic reuses the state.

For a separate [finite amplitude check](gowdy_projection.py), project the normalized spatial Ricci difference −∂²T/∂u² directly using the full phase map. Integrating by parts gives

    R₃ = (3εA/π) ∫₀^{2π} sin θ sin(3u) dθ
    R₃/ε³ = −9AL/4 − 9ε²AL²/16 + O(ε⁴).

[Three slices](gowdy-projection.txt) at ε = 0.4, 0.2, 0.1 and 0.05 give agreement within 1e−10 in the scaled value between 8192 and 16384 intervals. After removing both terms the absolute remainder falls by a factor between 12 and 20 per halving, consistent with 16.

This tests a specific slicing and spatial phase. This uniform case leaves Z zero. The [inhomogeneous clock test](GOWDY-CLOCK.md) exercises the 2AZ contribution and feedback from nonzero Z. The fifth-order check concerns geometry alone. The two time orientations are separate solutions with p nonzero. No bounce, modified-gravity evolution or crossing is validated.

## Reproduce

Run from this directory in a full checkout with Python, NumPy, SciPy and SymPy. Use a fresh output directory. The shell script extracts the pinned solver revision.

    python -B gowdy_metric.py
    python -B gowdy_projection.py
    bash gowdy_gr.sh "$HOME/Code/gowdy-replay-fresh"
