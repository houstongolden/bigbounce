# Fourth-order constraints and a preparation-dependent correction

**Numerical result within the axial expansion.** For the nominal [two-surface decimal witness](two-output.txt) and zero incoming fourth-order scalar coordinates and canonical momenta in the convention below, the estimate of the local derivative m′(0) is **+5.84 × 10⁻⁶**. The known clock geometry alone had given a partial value of −2.30 × 10⁻¹¹. The early fourth-harmonic lapse integral dominates. Changing just one incoming fourth-order scalar momentum changes the sign. No preferred physical fourth-order state has been derived.

Here m is the retuned worst absolute third harmonic **after division by ε³**, differentiated with respect to σ = ε². The calculation uses the assumptions of the [conditional derivative](FIFTH.md), the original synchronized entry and the [clock graphs](CLOCK-GRAPHS.md). It evaluates the correction numerically at a rounded optimizer. It does not establish a finite-amplitude minimum, a crossing of that minimum through zero, or a detection threshold.

## Reduced action and boundary convention

Use the [scalar action](../cubic-lower-order-audit/README.md) and [tensor normalization](../cubic-forcing-audit/README.md) in uniform-field gauge. Let x be the comoving phase and primes its derivatives. Write P and L for the background transverse and axial rates, q for the squared background proper wavenumber, b = γ φ̇³ and X = φ̇²/2. Let z be the common transverse scalar warp, E the homogeneous axial warp, W = 2z + E, S the phase shift and N the lapse. Define

    a = P + ż − S z′,    c = L + Ė − S′,    Y = X/N².

With ε U the tensor half-canonical momentum per background volume and ε T the tensor spatial derivative, partially Legendre transform only the tensor. The resulting density per background volume is

    R = exp(W) [ (−a²−2ac)/N + b(2a+c)/(3N³)
                  + N((1−g)Y + 5Y² − V)
                  − N(1+2000000 Y³) q exp(−2E)(2z″+3z′²+σ T²) ]
        − σ [ N exp(−W) U² + 2 S U T ].

This uses the axial restriction with spatially homogeneous E. For the scalar momentum remove the quadratic total derivative specified in the lower-order audit separately for each harmonic. Subtract no higher-order time boundary term. Thus the fourth-order momentum includes the nonlinear contribution to the raw canonical derivative. Starting with zero momentum in this convention does not generally mean zero velocity. For example, adding the time derivative of a term proportional to the fourth harmonic coordinate times the square of the second harmonic coordinate shifts the fourth harmonic momentum even when its coordinate vanishes.

## Source extraction

Insert the order-σ scalar, axial, lapse and shift solutions, and include both tensor orders ε and ε³ in U and T. Set unknown order-σ² fields to zero **only while computing the forcing**. For n = 2,4 let Cₙ = cos(nx), Sₙ = sin(nx). Take the order-σ² coefficient of each phase average

    rN = ⟨ Cₙ R_N ⟩
    rS = ⟨ Sₙ R_S / n + Cₙ R_(S′) ⟩
    rM = ⟨ Cₙ R_ż ⟩
    rZ = ⟨ 2 Cₙ R_W − n Sₙ R_(z′) − n² Cₙ R_(z″) ⟩.

Subscripts denote partial derivatives at fixed independent slots. The fourth-order homogeneous sector does not enter either nonzero projection linearly. Products involving that sector would enter above this order. Both cubic fundamental components do enter the forcing. The [implementation](fourth_sources.py) differentiates symbolically before substituting the lower-order fields. A 16-point phase average resolves these products, whose largest frequency including the test harmonic is eight.

Let Zₙ and Pₙ be the order-four scalar coordinate and dimensionless canonical momentum, u = Pₙ P_* / volume, βₙ the order-four lapse and ξₙ the shift divergence. Use the manuscript coefficients D,B,C,F,G,Δ and J = (B−D)Δ + G n²q. The shift and momentum equations give

    Żₙ = Δ Zₙ + D βₙ − rS
    ξₙ = u + Żₙ − B βₙ − rM.

Insert these in the lapse stationarity equation B Żₙ + Σ βₙ − D ξₙ + G n²q Zₙ + rN = 0. Then

    C βₙ = D u − J Zₙ + (B−D) rS − D rM − rN
    Ṗₙ = (volume / P_*) [n²q(F Zₙ + G βₙ) − Δ ξₙ + rZ].

There is no division by D. The numerical flow uses φ as independent variable, dividing proper-time rates by φ̇. It evolves both lapse integrals from zero at entry.

## Six inputs and the sign test

[Two solvers](fourth-results.txt) give the following estimates with zero incoming fourth-order pairs.

| Quantity | Mode 2 | Mode 4 |
| --- | ---: | ---: |
| Entry to bounce integral | 0.08126576 | 0.07491115 |
| Bounce to exit integral | 1.4390 × 10⁻⁶ | −1.8212 × 10⁻⁶ |
| Exit lapse | 4.3594 × 10⁻⁵ | −5.5221 × 10⁻⁵ |

The mode-2 homogeneous solution at order four is the same scalar freedom as an order-σ change to the incoming second-order pair. Its effect on the derivative vanishes after retuning by stationarity. The numerical residual slopes below 3 × 10⁻¹⁵ are consistent with this. For the independent n = 4 pair the estimated affine dependence is

    m′(0) ≈ 5.84357 × 10⁻⁶ − 0.00398586 Z₄,in − 0.000543603 P₄,in.

Here the subscript 4 means the fourth spatial harmonic of the fourth-order scalar. At Z₄,in = 0 the predicted sign change is near P₄,in = 0.01075. [Fresh integrations](fourth-shoot.txt) with P₄,in = 0.010 and 0.012 give opposite signs. These values are counterexamples to treating the sign as independent of arbitrary allowed formal data. They do not establish that any particular exterior preparation produces such data.

## Checks and limits

From the [paper replay environment](CLOCK-SPREAD.md), first regenerate clock-replay-output.txt as in the [clock calculation](CLOCK-GRAPHS.md), then run

```sh
python fourth_audit.py refined
python fourth_controls.py refined
python fourth_shoot.py refined
```

[The source audit](fourth_audit.py) varies the original velocity-form density at fixed tensor velocity. It extracts the linear variation and order-σ² term by two complex contours with 31 spatial points. [Six time samples](fourth-audit.txt) agree with the symbolic momentum-form projection within 3.0 × 10⁻¹⁷ absolute. Eight additional mixed probes agreed within 5.1 × 10⁻¹⁵ absolute. The audit also checks a 37-point grid, the order-σ tensor source and the paper's scalar rates. These numerical tests share the axial action and lower-order trajectory. The [basis transport](fourth_controls.py) and [direct re-shoot](fourth_shoot.py) share the [same constraint solver](fourth_flow.py).

This is a formal, model-specific computation. It has no interval enclosure of the fourth-order dynamics. Independent reduction from the full field equations, physical boundary selection, control of omitted orders and the range of validity of the local optimizing branch remain open.

## Can entry measurements select the sign?

Yes for each of two specified preparations, but they disagree. Hold fixed the field slice, proper axial phase (homogeneous axial metric), transverse symmetry generators, lower-order witness and order-four second harmonic. Prescribe zero cos(4x) coefficient at order σ² of the transverse orbit area relative to background. Since the area ratio is exp(2z), the condition is 2 Z₄ + Z² = 0, where Z is the order-σ second harmonic. This fixes Z₄ = −0.00063911946 in both trials. It leaves the normal evolution unspecified.

Choose one additional zero fourth harmonic on the same slice. The first trial uses the scalar kinetic ratio Y/X, the second uses the volume expansion Θ of the future normal. These are conditions on local fields, so changing the canonical boundary term requires translating the quoted momenta to preserve the same trial.

| Additional condition | Incoming P₄ in this convention | Local m′(0) |
|---|---:|---:|
| Kinetic ratio | 0.01727570 | −1.00011 × 10⁻⁶ |
| Volume expansion | 0.00761135 | +4.25346 × 10⁻⁶ |

For reproduction, write α for the second harmonic lapse at order σ and ξ for the corresponding shift divergence. Use β₄ and ξ₄ at the next order. Taking the indicated harmonic of Y/X = N⁻², transverse mean expansion a/N and axial expansion c/N gives

    (Y/X)₄ = −2β₄ + 3α²/2
    T₄ = Ż₄ − Pβ₄ − ξZ/2 − α(Ż − Pα)/2
    L₄ = −ξ₄ − Lβ₄ + α(ξ + Lα)/2
    Θ₄ = 2T₄ + L₄.

In particular the shift advection contributes −ξZ/2. For h = P_* / volume and j = D h/C, the slopes with respect to P₄ at fixed Z₄ are −2j for the kinetic ratio, −h − 3bj/2 for Θ₄ and −bj/2 for T₄. The first two are nonzero here, so each condition fixes one unique momentum within this expansion. The last slope is only about 8.27 × 10⁻¹⁷ in these units and vanishes for b = 0. Transverse expansion alone would be a poorly conditioned choice.

Run `python entry_geometry.py` in the same environment. The [test](entry_geometry.py) extracts the harmonics directly on a 41-point spatial grid and a 24-point complex σ contour, tests the slopes, and compares direct DOP853 integrations against Radau basis transport. [Replay output](entry-geometry.txt). Both methods share the reduced equations.

The two trials show why the area condition alone is insufficient even when the remaining input is specified by a local scalar. Neither condition is derived from a contracting exterior. An exterior matching calculation could select different data or exclude both trials. The opposite signs concern a correction to the normalized optimum, with no inference about the sign of a finite-amplitude observable.

## How much earlier can the same contracting branch prepare the state?

Extending the manuscript equations backward from φ = −0.16 gives a **turnaround** near φ = −0.35600042. Here the mean Hubble rate crosses from positive to negative in forward time and its proper-time derivative is negative. This is distinct from the later bounce at φ = 0. Over the added contracting interval the mean log scale factor falls by only 0.007671. The fundamental mode accumulates ∫√F k exp(−log a∥) dt ≈ 0.01491 radians of integrated gradient frequency. This diagnostic omits friction and pump terms. It gives no evidence for a long oscillatory preparation on this segment. In particular, a large ratio of frequency to |H| near H = 0 would by itself be misleading.

The [extension](contraction.py) integrates the background anew from the original boundary and locates the same event in both field and proper time. Only the background is followed beyond the turnaround to bracket it. The lower 14 components of the rounded witness are transported backward to each trial slice. There we impose the two area-based prescriptions above, zero the order-four second harmonic pair, then evolve forward and check recovery of all 14 lower components. The original synchronized clock still starts at −0.16. The forward fourth-order data at that slice feed the same linear response calculation as before.

| Preparation φ | Kinetic condition, m′(0) | Expansion condition, m′(0) |
|---|---:|---:|
| −0.16 | −1.00011 × 10⁻⁶ | +4.25346 × 10⁻⁶ |
| −0.20 | −2.28009 × 10⁻⁶ | +4.16382 × 10⁻⁶ |
| −0.30 | −1.01273 × 10⁻⁵ | +3.88542 × 10⁻⁶ |
| Turnaround | −3.15080 × 10⁻⁵ | +3.69430 × 10⁻⁶ |

Run `python contraction.py refined` for the [seven-slice replay](contraction.txt). DOP853 and Radau agree within the scripted tolerances. On 501 samples the maximum absolute Friedmann residual divided by 3H² + |ρ| + 3s² was below 4.9 × 10⁻⁸. As a sensitivity check, solving the constraint for the entry field velocity shifted it by −6.82 × 10⁻¹⁵ on the extension only, reducing the sampled residual below 4.8 × 10⁻¹³ and preserving the signs. The original interior calculation stays fixed in this check.

This is a conditional continuation of the same profiles beyond the manuscript domain. It tests a fixed lower-order trajectory with different fourth-order preparations. It neither generates that trajectory from an independent past state nor establishes stability, a physical exterior, a vacuum prescription or a sign theorem between the sampled slices.

## Axial stability and the incoming tensor basis

On the added segment, the sampled principal coefficients pass the axial sign test. The fundamental tensor fails a separate test for slowly varying frequency. A positive squared speed alone cannot justify a preferred incoming oscillatory state here.

### Scalar principal part

Use the unsourced scalar equations with physical squared wavenumber Q, so Q̇ = −2LQ, and u the momentum per volume. Eliminating the lapse gives

    u = (C/D²)(Ż − ΔZ) + [(B−D)Δ + GQ] Z/D.

In u̇ + 3Hu = Q(FZ + Gβ) − Δξ, substitute β = (Ż − ΔZ)/D and ξ = u + Ż − Bβ. The terms in QŻ cancel. Using 3H − 2L + 2Δ = L gives kinetic coefficient K = C/D² and gradient coefficient Bₛ = d(G/D)/dt + LG/D − F. This calculation requires D ≠ 0. On 1,001 samples D remains negative, both coefficients exceed 65 and Bₛ/K is approximately one. As a cross-check, the code computes the acceleration at fixed Z = 1 and Ż = 0 directly from the canonical system with and without Q. The finite difference in Q reproduces the speed squared at 25 interior points. This sector does not test oblique propagation or the entire bounce.

### Tensor oscillator

Write a∥ for the axial scale and a⊥ for the transverse scale. The paper's linear equation is Ä + 3HȦ + F(k/a∥)²A = 0. With dη = dt/a∥ and U = a⊥A, primes now denoting η derivatives,

    U″ + Ω² U = 0
    Ω² = F k² − a⊥″/a⊥ = F k² − a∥² [Ṗ + P(P+L)].

F is positive. The negative pump a⊥″/a⊥ adds to Ω², with magnitude about 52–127 times the gradient term. Including it raises the integrated frequency from 0.01491 to 0.13369 radians. On 999 interior samples |Ω′|/Ω² ranges from 3.17 to 3.57, far from the small parameter required by the leading slowly varying approximation. The replay also reports max(sampled Ω) times the conformal duration as a scale estimate.

To check this without a phase approximation, propagate the two columns of the exact linear transfer matrix numerically. The raw (A,Ȧ) and canonical (U,U′) systems agree after transforming the endpoints. The canonical determinant is one to numerical tolerance. Starting with the instantaneous vector (1,−iΩ)/√(2Ω) at turnaround and projecting onto the conjugate instantaneous vector at entry gives |β| ≈ 0.22024. This basis test uses a separate complex probe. It does not replace the real manuscript wave or measure physical particle production. The result depends on the canonical convention and endpoint bases.

Run `python axial_screen.py refined` in the same replay environment. [Code](axial_screen.py) and [output](axial-screen.txt) include DOP853, Radau and a constraint-corrected sensitivity run. The solvers share the same background equations. These are sampled diagnostics, without interval certification or independent replication. A proposed past preparation still needs its own physical justification.
