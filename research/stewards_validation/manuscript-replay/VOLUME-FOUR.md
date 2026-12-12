# The fourth-order spatial mean for the three exit histories

The [exit comparison](EXIT-CONTRAST.md) cancels terms that are common to the kinetic and expansion preparations. To compute each history separately, we first need the mean metric response. The calculation below restores the fourth-order spatial mean of log volume and axial log scale in the reduced model. These variables affect the fifth-order fundamental, which can feed the seventh-order third harmonic.

## Choice of initial data

Use the [Table III](cubic-exterior.pdf#page=5) phase, clock and canonical normalization. Set both fourth-order mean coordinates and their canonical momentum perturbations to zero at the early event of the carried solution. At the matching cut assign its four mean data to both alternatives. This is an additional prescription for missing coefficients, not a physical junction. The alternatives share all lower-order data with one another at that cut, so they share the subsequent fourth-order mean. Their fourth-order nonzero modes may differ.

| History | Exit log volume | Exit axial log scale | Exit mean lapse |
| --- | ---: | ---: | ---: |
| Carried | −1.0552902e−7 | −2.0777029e−9 | 1.7087393e−8 |
| Kinetic and expansion | −1.0552918e−7 | −2.0778239e−9 | 1.8937533e−8 |

All entries are coefficients multiplying ε⁴. None is a finite-amplitude error estimate.

## Mean equations

Use the [fourth-order Routhian convention](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md). Denote the log-volume and axial perturbations by w and e. The transverse perturbation is (w−e)/2. The homogeneous canonical momenta are conjugate to w and e at fixed other coordinate, per background volume. Average uniformly over the axial phase. The Routhian already includes the volume factor.

Let W,E be the fourth-order means and A,J their momentum perturbations in physical units. For each of the five partial derivatives with respect to ẇ, ė, lapse, w and e, take the spatial mean of the ε⁴ coefficient with fourth-order metric variables omitted. Call these sources pᵤ, pᵥ, rₙ, r_w and r_e. Include both the fundamental and third harmonic of the cubic tensor in forming them. At linear order in the omitted variables only their means survive averaging. The shift gradient has zero mean by periodicity.

Write P,L for the background transverse and axial rates, H = (2P+L)/3, b = γ φ̇³, D = P−b/2, Dₗ = L−b/2, and C = (1−g)X + 30X² + 3Hb + 3b²/4. The derivatives of the background density with respect to transverse and axial rates are r₁ = −2(P+L)+2b/3 and r₂ = −2P+b/3. Solving the two momentum definitions and lapse constraint gives

    j₁ = 2(A−pᵤ) − r₁W
    j₂ = A+J−pᵤ−pᵥ − r₂W
    α = (D j₁ + Dₗ j₂ − rₙ)/(2C)
    l₁ = −j₂/2 + D α
    l₂ = (j₂−j₁)/2 + Dₗ α.

With m = P²+2PL−b(2P+L)/3−[(1−g)X+5X²−V], the average Euler equations are

    Ẇ = 2l₁+l₂                Ė = l₂
    Ȧ = −3HA − mW + r₁l₁ + r₂l₂ + r_w
    J̇ = −3HJ + r_e.

Dots use background proper time. Integration converts to the field clock. The inversion requires C nonzero and never divides by H. The stored momenta are divided by the fixed Hubble unit.

## Checks and limitations

[Source](volume_four.py) · [Output](volume-four.txt). From this directory run `python quintic.py "$HOME/Code" hom4` with the [quintic dependencies](QUINTIC.md) and repository history. Each row gives the solver, grid size, history, four cut data, four exit data and exit lapse coefficient. The four data are W, E, A/H₀ and J/H₀.

DOP853 with 16 phase points and Radau with 32 agree within the scripted tolerances. The implementation differentiates the density symbolically. At nine points per integration leg an additional calculation evaluates explicit canonical variations on a complex contour and checks their second- and fourth-order coefficients. At H = 0 it also varies the fourth-order mean data and checks the induced change against the archived unforced homogeneous operator. These checks share the background and action.

The fifth-order tensor fundamental and fifth harmonic, forced sixth-order nonzero scalar modes and absolute seventh-order third harmonic still need propagation per history. A finite-amplitude claim would also need control of later terms or a converged nonlinear solution.
