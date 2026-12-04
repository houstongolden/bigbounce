# Why does radial transport miss the plane-parallel monopole increment?

For point positions xᵢ, fixed source weights wᵢ and radial displacements vᵢ = nᵢ uᵣ(xᵢ), the Fourier amplitude with sign convention exp(+ik·x) has the exact first derivative

    F′(k) = Σᵢ wᵢ i(k·nᵢ) uᵣ(xᵢ) exp(ik·xᵢ).

A purely radial shift leaves each first-point line-of-sight direction unchanged. The same identity thus holds with the directional Legendre factor inside the sum for the quadrupole. The reference catalog stays fixed. Moving the source points preserves total weight, so the α subtraction has zero displacement derivative, and the unnormalized self-pair shot term is constant under this movement. For a fixed denominator the power derivative follows by the product rule, F′F* + FF′*. In contrast, adding a velocity-density term to the weights changes α and self pairs; each control recomputes both with the native estimator.

In the continuum, the corresponding change to a selected, weighted density W is −div(W n uᵣ). In spherical coordinates this splits into the radial gradient −W ∂ᵣuᵣ, the spherical volume term −2W uᵣ/r, and transport of the selection −uᵣ∂ᵣW. For a radial top-hat, the last expression contains surface terms at both edges. The angular boundary alone does not move under radial transport. For a weighted tracer multiply W by its source density, including any PNG weight, before applying the divergence. The exact finite-catalog formula requires no smooth selection estimate.

## Controlled estimators

All eight fields, 502,988 tracer positions, 502,717 reference positions, sky directions and nine FFT shells match the [radial run](radial.md). The comparisons share a single denominator for each seed, the native zero-PNG **real-space** catalog normalization. We multiply each retained native, shot-subtracted power by its own normalization before forming differences. Every row uses the same nine-bin velocity-only Kaiser template and projection weights. Each native difference is half the +100 minus −100 input response.

1. With positions fixed, add −∂ᵣuᵣ to the tracer overdensity. We construct it from the spectral tensor f kᵢkⱼ δ/k² and contract it with each object's nᵢnⱼ.
2. On the same positions, also add −2uᵣ/r. Subtract step 1 to isolate this spherical volume term.
3. Subtract step 2 from the native estimator on the fully transported catalog. The remainder contains advection of the weighted selection, finite reference sampling and mean subtraction differences, advection of the biased/PNG perturbations, and higher-order displacement terms. These controls alone cannot attribute that remainder uniquely to radial boundary flux.

We also repeat the full native estimator for the first seed at displacement multipliers ±0.05 and both PNG signs. This central derivative separates finite displacement nonlinearity from the first-order transported response for this seed. The auxiliary direct-mode check uses the exact phase change at k = 2π(3,−2,1)/9000 and a ±0.01 displacement for each source position.

## Measured contributions

| Paired amplitude contribution | Monopole ± MC SE | Quadrupole ± MC SE |
|---|---:|---:|
| Local velocity gradient on the fixed mask | 90.38 ± 9.76 | 99.42 ± 9.46 |
| Additional spherical volume dilution | −2.38 ± 2.95 | +1.93 ± 1.69 |
| Remaining effect of transporting the catalog | −11.36 ± 5.33 | +20.58 ± 4.10 |
| Full transported velocity increment | **76.64 ± 6.19** | **121.94 ± 10.71** |

The target for the full increment is 100 per multipole. The full monopole shortfall is 23.36 amplitude units. Its point estimate splits into 9.62 already present in the fixed-position gradient estimate, 2.38 from spherical dilution, and 11.36 left by transporting the catalog instead of adding the two volume terms on the fixed mask. The paired terms are correlated. The gradient alone is within one Monte Carlo standard error of 100. The remaining transport term dominates the quadrupole excess. Using a common denominator changes the previous full monopole by only −0.19.

For seed 76120 the small-displacement central derivative and the full finite displacement give monopole amplitudes 106.44 and 106.60 respectively. Their bandpower vectors differ in relative L² by 0.37% for the monopole and 0.72% for the quadrupole. This rules out a large finite-step artifact **for that seed**. The independent single-mode analytic phase derivative agrees with its finite difference to within 5.9 × 10⁻¹⁰ relatively across the eight fields. The checked remainder measures the consequence of transporting selected weighted objects; it is not an isolated measurement of edge flux. No fitted weights or mask were adjusted.

Run `transport.py` and `transport.py --derivative-only` with the same catalog argument and environment as the [original recipe](README.md#reproduction). Then run `python check_transport.py` to verify the decomposition directly from [32 native control spectra](transport.json), [four derivative spectra](transport-derivative.json), and the saved original powers. The eight-field control run took 119 seconds.
