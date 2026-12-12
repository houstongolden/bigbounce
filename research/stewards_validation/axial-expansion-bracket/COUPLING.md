# Which metric does the test clock see?

**For the writer.** The [reference ordering](MPFR.md) fixes a freely falling test clock minimally coupled to the metric in the reconstructed action. The two local prescriptions select level sets of φ and X in that same geometry. Treat the ordering as a statement about these three choices. The gravity action alone does not choose a spectator coupling.

## Why this is a separate assumption

The [covariant reduction and exact checks](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/README.md#what-cancels-in-the-full-theory) include both quadratic Hessian operators of [Ilyas et al., Eqs. 2.3–2.5](https://arxiv.org/pdf/2002.08269#page=5). They cancel terms that would remain for a bare nonminimal curvature coupling. This accounts for the bulk ADM form for f = f(X), up to a surface divergence, on a timelike scalar gradient. We use positive spatial metric and future expansion +3H. The positive g profile in the manuscripts differs from the sign printed in [Eq. 3.2](https://arxiv.org/pdf/2002.08269#page=6). Neither the cancellation nor this reconstruction specifies the propagation of an added test clock.

## Change the clock history alone

Keep the reduced gravitational trajectory, field reference events, comoving mode, entry synchronization and linear input fixed. Neglect backreaction. Vary only the elapsed-time probe. Let it freely fall in the conformal metric Ω²g, leaving the other two reference measurements unchanged. Between φᵢ and φₒ use

    u = (φ − φᵢ)/(φₒ − φᵢ)
    h = [4u(1−u)]³
    Ω = 1 + λh,   λ ≥ 0.

Ω equals one at both events, and its first two derivatives vanish there. Each probe compares readings at its own unperturbed elapsed time to the same background exit. The background reading itself changes with λ.

In uniform-field coordinates Ω has no spatial perturbation. Write the elapsed scalar as the integral of Ω dt from entry to t minus ΩT cos(kz). The unit-gradient condition in the probe metric at linear order is

    d(ΩT)/dt = −Ωα,   Tᵢ = 0.

Here T is the displacement in the original time coordinate. The eikonal construction is local and assumes the geodesic congruence remains regular. For a hypersurface normal n in g, the expansion in Ω²g is (Θ + 3 n·∂ log Ω)/Ω. The endpoint conditions suppress the conformal correction through first order even on the displaced slice. The exit response is therefore

    R(λ) = R_field − (3Ḣₒ − qₒ) ∫ᵢᵒ (1 + λh) α dt.

At fixed r the response on the kernel of entry expansion is affine in λ. A second integration solves directly for T with the additional rate −(Ω̇/Ω)T. The ratio r uses the original physical entry wave number and Hubble magnitude, unchanged here.

## Numerical countercheck

| Correction | Minimal λ = 0 | Peak Ω = 2 | Target r above kinetic | Tuned λ |
|---|---:|---:|---:|---:|
| Mixed | 0.40980757 | 0.40981736 | 0.434156 | 2021.87 |
| Cubic | 0.35079110 | 0.35085483 | 0.367931 | 247.05 |

The target in each case is 0.001 above the six-decimal kinetic reference. The tuned λ is chosen after seeing that target, separately for each model, by solving the affine equation. It is intentionally extreme. At the resulting **fixed** λ both DOP853 and Radau give opposite signs at target ±0.0001. These checks locate a crossing numerically. They do not prove uniqueness under changed couplings. The doubled-rate examples preserve the original ordering locally. The larger changes illustrate why one cannot extend that ordering to arbitrary test clocks.

Run [python clock_coupling.py](clock_coupling.py) with NumPy and SciPy. [Results](clock-coupling.txt) report the coefficient at λ = 0, its λ derivative at the target, and the responses to the left, at and to the right of each candidate. Both integrations share the numerical background and linear equations. The [MPFR enclosures](MPFR.md) apply only to the reference prescriptions. No real matter sector, finite-amplitude congruence or likelihood for these coupling choices has been established.

[python coupling_identity.py](coupling_identity.py) uses SymPy to check the first-order eikonal and the trace on a displaced endpoint. Setting only Ω = 1 and Ω̇ = 0 would leave 3Ω̈T in the trace. The chosen cubic taper makes this extra term vanish.

The geodesic probe generally acquires a **first-order** spatial velocity relative to the field normals. Its divergence contributes the linear tilt. The velocity squared enters the clock norm only at second order. The displaced covector is normalized before taking the divergence, as in the [normal calculation](NORMAL.md).
