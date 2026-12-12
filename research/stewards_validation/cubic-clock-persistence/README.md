# When can a cubic Ricci harmonic stay zero?

[Fourth-order calculation](FOURTH.md) · At the rounded two-surface optimum, changing one incoming scalar momentum reverses the sign of the first correction. The cubic coefficient stays fixed. A physical prescription for the incoming state remains open.

Research supplement for [Cubic Boundary Response at 7198aeb0](https://github.com/houstongolden/bigbounce/tree/7198aeb0a22228c76333c3e62c6cb852f2b0ba1c/papers/cubic-boundary-response). This extends a calculation in the specified axial x3 reconstruction. It changes no paper text or status.

**Candidate result.** In the reduced equations, a nonzero linear tensor wave precludes identically vanishing transverse intrinsic Ricci difference at third harmonic and order ε³ on any open interval of the connected regular analytic branch through the bounce. This holds separately for constant scalar field φ and for any regular local patch of constant kinetic scalar X, allowing arbitrary finite second-harmonic scalar and cubic tensor initial pairs. The determinant test covers bounce shear seeds in [0,10⁻⁵] at comoving k = 8.906660565627987 × 10⁻⁶ ± 10⁻²⁰ in paper units. The validated time window below applies to narrower seed ranges.

**[Elapsed proper time](ELAPSED.md)** gives a third test. For ideal freely falling observers synchronized at entry, a twelve-variable monomial calculation also excludes persistent cancellation in the stated sector. It has a separate replay and shares the underlying equations.

Instantaneous zeros can differ between clocks. At the reference exit, tuning the paper's φ coefficient to zero leaves an estimated X coefficient of −5.98 × 10⁻⁹. This small difference is a floating-point diagnostic. The proof gives no lower limit on detectability. A scalar-only disturbance with both tensor pairs zero is an exception to any claim about arbitrary disturbances. No vacuum, EFT cutoff, exterior evolution, survey prediction or priority is inferred.

**[Actual paper wave and three-clock comparison](CLOCK-SPREAD.md)** gives a separate, conditional lower bound on the maximum across three clocks at exit with the lower-order data fixed.

## From covariant action to the bulk equations

Use [Ilyas et al.](https://arxiv.org/pdf/2002.08269), equations (2.3)–(2.5) and the ADM form after (3.3), with +−−−, positive spatial metric, unit normal n, acceleration a, B = nφ, W = nB, X = B²/2, expansion K and U = Kij K^ij − K². Write D for the spatial derivative and F = 1+f(X). In an orthonormal frame aligned with n the Hessian blocks are W, D_i B and −B Kij. Hence

    L1 − L2 = B² U − 2BW K − 2|DB|²
    L4 − L3 = −B³ W K − B² |DB|².

With J = −f/B² and A_DHOST = 2(f−B²f_X)/B⁴ the quadratic terms combine to −f U/2 + f_X(BWK + |DB|²). Gauss–Codazzi gives −R₄ = R₃ + U + 2 div(nK−a). Differentiating F in the divergence subtracts precisely the f_X terms since the spatial contravariant acceleration is −D B/B. Finally Q = γB²/2 gives Q □φ = γ B³ K/3 + div(n γB³/6). Thus covariant minus bulk ADM is

    div[ F(nK−a) + n γB³/6 ].

The common scalar Lagrangian cancels. This is a bulk statement. A boundary variational principle and physical incoming momenta require their own choice of surface terms. The positive g profile is the manuscript reconstruction, with its sign choice stated there. In action.py the spacetime curvature is evaluated directly from inverse metric derivatives and Christoffel symbols at twelve exact rational metric jets. All residuals vanish and all omitted-boundary controls are nonzero. See the [lower-order reduction](../cubic-lower-order-audit/README.md) and [cubic forcing](../cubic-forcing-audit/README.md) for the axial restriction.

## Spatial labels versus a change of physical clock

Keep a labeled reflection plane and transverse Killing axes. The log warp factors on a φ slice are p + ζ ± t. In normalized proper phase u, the normalized difference is −tᵤᵤ − 2ζᵤtᵤ. With t = ε A cos u + ε³(a cos 3u + b cos u), ζ = ε² Z cos 2u up to a homogeneous term, Rφ = 9a + 2AZ. Here a is a tensor coefficient, unrelated to acceleration above.

Displace proper time by ε² T cos 2u plus a homogeneous shift. A homogeneous change only affects the fundamental at cubic order. The shift vector starts at second order, so its product with the tilt gradient and the square of that gradient first enter the induced axial metric at fourth order. Write H⊥, H∥ for the background transverse and longitudinal expansion. The new proper phase is u + ε² H∥ T sin(2u)/2. Evaluating t on the displaced slice contributes Tv/2 to a, where v = Ȧ. Inverting the phase adds −H∥TA/4. The second harmonic Z gains H⊥T. Consequently

    R_new = Rφ + T [9v/2 + (2H⊥ − 9H∥/4) A].

gauge.py projects directly with the shifted proper-distance measure. An arbitrary relabeling u = x + ε² r sin 2x disappears from the proper result. A naive coordinate projection at fixed φ gains Ar/2. For lapse perturbation α cos 2u and y = φ̇, δX₂ = −y²α, so T = yα/ẏ on regular X patches. At ẏ = 0 there is no claim that X defines a clock. Only the **numerator** Y = ẏRφ + yα[9v/2 + (2H⊥ − 9H∥/4) A] is analytically continued. A zero of RX on a regular open patch implies Y vanishes there.

## Proof and replay

See [certificate details](PROOF.md), [domain check](DOMAIN.md) and [receipt](receipt.txt). Use Python 3.12.12, python-flint 0.9.0, SymPy 1.14.0, NumPy 2.5.5 and SciPy 1.18.1. From this directory run `sh replay.sh` with PYTHON pointing to the environment interpreter. Use only the trusted manuscript checkout as compare.py evaluates selected source functions. Run with assertions enabled. No network or paid compute is needed. The exact algebra, interval enclosures and numerical endpoint estimate are separate checks.

[Sharp local orders at four exact points](CONTACT.md) gives a separate finite-field check and tests attainability under tuning.

[Exceptional real directions](EXCEPTIONAL.md) attain orders 6, 6 and 7 between those points.

[Entry synchronization](SYNCHRONIZATION.md) limits the order to at most four in the exceptional elapsed box.

[Sharp synchronized orders](SYNCHRONIZATION.md) refine that upper bound. The maximum is four everywhere in the original box. With a different range of incoming directions at the same shears, five is attainable and cannot be exceeded there.

[Joint cancellation at two surfaces](TWO-SURFACE.md) tests how much survives freeing the scalar pair. All three exit clocks can vanish simultaneously, but adding the bounce prevents perfect cancellation for the fixed wave.

[First omitted order](FIFTH.md) isolates three clock differences needed for the first change of the optimized value. [Manuscript note](REFEREE-NOTE.md) gives proposed text, literature comparisons and independent checks.

[Clock corrections through fourth order](CLOCK-GRAPHS.md) identify what remains to be evolved before testing finite-amplitude significance. The current numerical contribution is partial.

## What cancels in the full theory?

The [source, Eqs. 2.3–2.5](https://arxiv.org/pdf/2002.08269#page=5) fixes **both** quadratic operators. [Eq. 3.1 and the reduction below 3.3](https://arxiv.org/pdf/2002.08269#page=6) give the braiding and ADM conventions. A bare nonminimal curvature coupling would leave derivatives of the lapse. Dropping the operators changes the action.

Run [python bulk_identity.py](bulk_identity.py) with SymPy. It contracts the full symmetric Hessian with arbitrary off-diagonal extrinsic curvature and three independent spatial derivatives of B. The identity uses Gauss–Codazzi, X > 0, f = f(X) and constant γ. Omitting either quadratic operator breaks the generic identity. As a separate coordinate check, [action.py](action.py) evaluates twelve rational axial metric jets for **each** of the mixed and cubic polynomials. Removing the boundary divergence or the two quadratic operators gives nonzero residuals in every trial. [Replay](bulk-identity.txt).

This establishes a bulk identity with the stated conventions. Equation 3.2 prints a negative g profile. The positive reconstruction is a separate choice in both manuscripts. No boundary preparation, matter coupling, unique physical clock or stability outside this sector follows from the identity. Clocks in the reference comparison treat the metric in this action as the one seen by ideal freely falling tests and neglect backreaction.
