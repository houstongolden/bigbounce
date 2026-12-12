# From the clock equations to six missing lapse quantities

[Fourth-order calculation](FOURTH.md) · At the rounded two-surface optimum, changing one incoming scalar momentum reverses the sign of the first correction. The cubic coefficient stays fixed. A physical prescription for the incoming state remains open.

For the [conditional local derivative](FIFTH.md), the missing dynamics can be targeted more narrowly than a full fifth-order spacetime solution. With the axial gauge, prescribed clocks and even/odd family fixed, only the second and fourth harmonics of the fourth-order lapse enter the remaining clock differences. Their required inputs are four time integrals and two endpoint values. This step isolates the lapse contribution.

## 1. Choose the clock origins

Use field time parametrized by background proper time t. Write σ = ε², with x the comoving phase fixed at the reflection plane. The time and axial part of the line element is

    N² dt² − exp(2ℓ)/k² (dx + σ B dt + O(σ²) dt)²,
    N = 1 + σ α + σ² β + O(σ³),    ℓ = ℓ₀(t) + σ η(t) + O(σ²).

Here β means the lapse coefficient itself, not a log lapse or the matter coupling. The axial metric is spatially homogeneous on field slices at every retained order. Take α = α₀ + α₂ cos(2x), B = ξ₂ sin(2x)/2 and q = k² exp(−2ℓ₀). This shift sign gives the paper's +ξ₂ A/4 contribution at mode 3 via B times the derivative of A cos x. A dot is a background proper-time derivative and a prime here differentiates x.

Write the equal-clock graph through the background label t as t + σ T + σ² D. Keep homogeneous shifts. For the kinetic clock let y = dφ/dt, r = ẏ/y and Y = ÿ/y. On the positive branch solve y(graph)/N(graph) = y(t), giving

    T = α/r,     D = (β + T α̇ − Y T²/2)/r.

This only holds where r is nonzero. For the elapsed clock fix τ = t at the common entry surface including its homogeneous part. Put τ = t − σ h − σ² j. The future-directed unit-gradient equation is

    τ̇ − σ B τ′ = N sqrt(1 + q (τ′)²) + O(σ³),
    ḣ = −α,     j̇ = B h′ − β − q(h′)²/2,     h(entry) = j(entry) = 0,
    T = h,      D = j − h α.

Inverting τ accounts for the last product. For h = h₀ + h₂ cos(2x) the known part of j̇ is −(ξ₂ h₂ + 2q h₂²) sin²(2x). Setting β to zero in this one integral isolates a particular contribution. It does not solve the constraints. The elapsed prescription requires a regular congruence up to each slice.

## 2. Compute normalized proper distance on the tilted graph

Let L = ℓ̇₀ and H the transverse background expansion. Divide the induced axial length density by the background length per unit phase. The result is 1 + σ J₂ + σ² J₄ with

    J₂ = η + L T,
    J₄ = η̇ T + L D + L̇ T²/2 + J₂²/2 + B T′ − q(T′)²/2.

A homogeneous fourth-order axial term has been suppressed since it cancels upon normalization. The last two terms come from pulling the shift and the time part of the metric back to the graph. For I(f) the primitive of f minus its mean, anchored at zero, put

    f = I(J₂),    g = I(J₄ − mean(J₂) J₂).
    u = x + σ f + σ² g,     x = u − σ f(u) + σ² (f f′ − g)(u).

Before replacing x by this inverse, the tensor log warp divided by ε has coefficients

    t₁ = A cos x,
    t₃ = a + v T cos x,
    t₅ = b + T ȧ + (v D + Ä T²/2) cos x.

Here a = a₁ cos x + a₃ cos(3x) and b denotes the field-slice fifth-order warp. The common transverse log warp has coefficients z₂ = z + H T and z₄ = W + ż T + H D + Ḣ T²/2 with z = (w − η)/2 + Z cos(2x) and W the fourth-order field-slice scalar. At fixed background label, b and W contribute the same terms on all three slices, so they drop from clock differences. Composition with the inverse phase and projection of −tᵤᵤ − 2zᵤtᵤ retain the lower-order products. See [implementation](clock_graph.py).

## 3. What remains after the known terms

Let L₂ and L₄ be the displacement responses in [the fifth-order test](FIFTH.md). For a surface j write βₙ for the coefficient of cos(nx) and define Iₙ(j) as its background proper-time integral from entry to j. The unknown contributions to kinetic minus field and elapsed minus field are respectively

    (L₂ β₂ + L₄ β₄)/r,      −L₂ I₂(j) − L₄ I₄(j).

The inactive kinetic bounce output has zero first-variation weight. Split the integrals at the bounce. At the nominal decimal witness, the numerical estimate for the derivative of the retuned, ε³-normalized optimum is the following partial value plus a linear combination.

    known portion ≈ −2.30056 × 10⁻¹¹

| Missing input | Multiplier for mode 2 | Multiplier for mode 4 |
| --- | ---: | ---: |
| Integral from entry to bounce | 8.49 × 10⁻¹³ | 7.801 × 10⁻⁵ |
| Integral from bounce to exit | 1.166 × 10⁻⁵ | 8.306 × 10⁻⁵ |
| Value at exit | −3.846 × 10⁻⁷ | −2.739 × 10⁻⁶ |

The first entry is a near cancellation with no proven exact identity. The rows have different units. Holding all other unknown contributions at zero, a late mode-4 integral near +2.77 × 10⁻⁷ in paper units would cancel the computed portion. This is a sensitivity scale, not an allowed independent adjustment. The same dynamics determine all six inputs. No finite-amplitude threshold follows.

## Replay and limits

Use the environment in [the paper comparison](CLOCK-SPREAD.md). From this directory run

```sh
python graph_identities.py
python clock_graph.py
python clock_replay.py refined > clock-replay-output.txt
python lapse_weights.py
```

[Symbolic checks](graph_identities.py) substitute into the eikonal, both inverse clock relations and the squared induced length. The finite-graph test in clock_graph.py evaluates the exact normalized line element on synthetic time polynomials. It projects in the original coordinate by integration by parts, without using the inverse phase series. Symmetric steps and Richardson extrapolation over 24 cases gave a largest absolute difference about 4.1 × 10⁻¹⁰. This tests projection for given graphs, not gravitational dynamics.

[The numerical replay](clock_replay.py) uses the nominal joint decimal witness, zero initial homogeneous and cubic fundamental data and the paper's full 14-variable evolution. It adds h₀,h₂ and the known integral for j. It checks two finite-difference steps for local derivatives. [DOP853 and Radau results](clock-replay-output.txt) list the partial kinetic and elapsed differences, then the two kinetic and two elapsed multipliers per surface. An initial looser replay failed the agreement tolerance. Tightening both integrators and factoring differences before subtraction passed. [Weight calculation](lapse_weights.py) uses the interval-map dual and the [printed numerical contrasts](lapse-output.txt). The printed derivative is an estimate at a rounded witness, not an interval bound at the exact optimizer.

Next derive the fourth-order constraints and sources in the same lapse convention. Propagate admissible fourth-order data before assigning physical meaning to any one contribution. A finite wave also needs a controlled remainder and a physically motivated input class.

The synthetic suite also checks 96 incremental fourth-order displacements on top of nonuniform graphs. Uniform and mode-6 changes give zero third-harmonic response. Modes 2 and 4 agree with the analytic displacement factors to absolute tolerance 10⁻¹¹. The shift convention follows the [tensor action audit](../cubic-forcing-audit/README.md).

## Normalization audit

Claude Sonnet 5.5 questioned time units and the factor of two by inspection. The following checks distinguish the conventions.

- The clock displacement is in background proper time. The paper's axial_dhost.rhs returns Ḣ, ẏ and ṡ. Its field integrator divides those by y. Thus the finite-difference derivative of the second rhs component with respect to φ is already ÿ/y. By contrast dα/dφ must be multiplied by y to get α̇. The replay uses both conversions. The kinetic relation y(graph)/N(graph) = y(t) is equivalent to y(graph)/y(t) = N(graph). The symbolic test also expands the squared kinetic relation directly for a cubic polynomial φ(t) with nonconstant speed and checks that reversing the leading shift fails.
- The cosine Fourier factor 2 mean(...) extracts a coefficient because the mean of cos²(3u) is 1/2. Separately, the three positive difference weights sum to one and act on a range. Minimizing the largest absolute signal by centering divides that range by two. The resulting signed contrast weights need not sum to one. The five-output signed calculation in [the preceding check](clock_budget.py) reaches the same weights without using the range reduction.
- The six missing values are functionals of a common lapse history. The partial replay prints two clock contrasts and four local response factors at each surface. Only after time integration and combination with the active weights do the four integrals and two endpoint values appear. The direct projection test shares the graph inputs and does not independently derive them.
