# A tuned zero can last one derivative longer between benchmarks

The [four-point maxima](CONTACT.md) do **not** hold uniformly in shear. At fixed exact k = 8.906660565627987 × 10⁻⁶, each row below gives a separate box containing a real solution. The order is the first nonzero Taylor coefficient of the cubic signal in proper time. We set initial A = 1 and vary v = dA/dt and bounce shear s.

| Clock | Center of s | Center of v | Order attained | Four-point maximum |
| --- | ---: | ---: | ---: | ---: |
| Field | 9.160560511028825e−7 | 6.871327107533756e−6 | 6 | 5 |
| Kinetic | 7.7292415340229375e−6 | −1.3136442519757855e−5 | 6 | 5 |
| Elapsed, free displacement | 9.39740978684667e−6 | 6.42510310594978e−6 | 7 | 6 |

The half-widths are 10⁻¹¹ in s and 5 × 10⁻¹¹ in v. The listed centers are search inputs. Existence holds somewhere inside each box. For example the first row means the field signal and derivatives one through five vanish at the bounce while derivative six survives. The [no-persistence result](README.md) remains intact.

These examples bound the maximum over the band from below. We do not establish a global maximum, uniqueness, a common solution across clocks, an observational effect or compatibility with a selected incoming state. Free displacement includes an extra adjustable initial datum. The elapsed example might be excluded by synchronization at entry.

## Reduction to two equations

Use the [same reduced equations and response conventions](PROOF.md). For kinetic time the code uses the numerator and checks that the multiplying time derivative is nonzero. With d = 5 for field and kinetic or 6 for elapsed, write coefficient j as a row acting on (1, response data). Let H be the square response block of rows 0 through d−2. Let D(j) be the determinant of those full rows followed by row j, retaining the forcing column first.

If det H stays nonzero, the first d−1 rows fix all response data. Each remaining coefficient after that solve equals D(j) divided by det H up to a fixed sign by elimination. Thus a common zero of D(d−1) and D(d) with D(d+1) nonzero realizes order exactly d+1.

## Interval proof

[Executable certificate](exceptional.py) · [Numerical receipt](exceptional-output.txt). Run `python exceptional.py` here with Python 3.12 and python-flint 0.9.0. The two sampling counts use the same method.

1. Resolve the response columns from the proper-time probes by differences. Put t = v / 0.0005. Each D has degree at most d in t by column degrees and det H has degree at most d−3. Recover their coefficients by sampling degree plus one roots of unity. The coefficient of every power is bounded on the outer complex shear disk by the product of column norm bounds on the unit t circle. The code uses the sum of absolute monomial coefficients per entry and Hadamard's inequality.
2. Center shear at the tabulated value. On the disk of radius 10⁻⁴ the background enclosure checks positive real parts for the square root arguments and the constant denominators. Taylor recurrences use only analytic operations there. Sample shear at radius 10⁻⁸ with N = 24 and again with 32. For each coefficient with outer bound M, set ρ = 10⁻⁴ and q = 10⁻³. On the target box, the sum of aliasing and tail errors is bounded by

       M [ρᴺ / ((1−ρᴺ)(1−q)) + (qρ)ᴺ / (1−qρ)].

   Indeed each recovered coefficient n includes aliases n + mN for m ≥ 1 bounded by M ρⁿ ρᴺ/(1−ρᴺ), weighted by at most qⁿ. Omitted terms start at N. Add the uniform error to the constant enclosure before translating t.
3. Write s = s₀ + 10⁻¹¹ x and t = t₀ + 10⁻⁷ y on the unit square in absolute coordinates. Take one fixed real preconditioner from the inverse linear coefficient matrix of the first two determinants and verify invertibility. Subtract (x,y) from the preconditioned pair. The sum of absolute coefficient bounds for each component, including the uniform error, is below 0.000034. Hence each component has opposite strict signs on its corresponding opposite faces. The Poincaré–Miranda theorem gives a simultaneous zero. Equivalently, subtract the preconditioned pair from the identity to get a continuous self-map of the square and apply Brouwer.
4. The last two printed intervals per case enclose det H and D(d+1) throughout the square by the same coefficient bound. Both exclude zero. No inference relies on rounded root coordinates.

## What tuning means numerically

Run `python center_check.py` for a [direct solve](center_check.py) without either Fourier transform, using the same underlying evolution. The [rounded-center check](center-output.txt) solves the leading response equations then evolves again with those data. At the three centers the scalar amplitude Z is about −0.4243, +0.4648 and −0.0910 respectively in this normalization. The last case uses a displacement of about 3.47 × 10⁻⁷. These coefficients multiply perturbative powers. They do not determine a physical preparation probability or validity scale.

For the field example, coefficients four and five at the rounded center are about 4.07 × 10⁻²⁶ and −1.73 × 10⁻²⁵. Both are nonzero. This illustrates the distinction between a small numerical residual and the existence proof within the box. The kinetic check reports coefficients of the multiplied numerator, so comparing amplitudes across its rows and the other clocks requires undoing that multiplier.

## Does the elapsed example fit the entry prescription?

The [numerical probe](entry_probe.py) integrates the rounded elapsed example backwards to the manuscript's φ = −0.16. Run `python entry_probe.py` with SciPy 1.18.1 in addition to the packages above. At the tighter tolerance DOP853 and Radau give h at entry of 49.76134583 and 49.76134582 in paper units. The [forward replay](entry-output.txt) sets that value to zero while retaining the other entry data. The resulting bounce h is about −49.76134547, far from the fitted +3.47 × 10⁻⁷. This is consistent with the offset being conserved since the lapse is independent of h.

This is numerical evidence against interpreting the rounded example as entry synchronized. It does not rigorously propagate the existence box, exclude other roots, or reproduce the paper's specific incoming wave. Finding the maximum order under fixed entry synchronization remains open.

## Review checks on the exceptional solutions

Claude Sonnet 5.5 reviewed an earlier version of the code without executing it. It raised the choice of kinetic rows, polynomial closure and the need to distinguish rational centers from roots.

- The [separate ten-column rank witness](PROOF.md) selects a square minor by omitting row 1. It tests persistent cancellation only. Both contact tests use **consecutive** rows starting at zero, including row 1. In particular `response_rows` calls `jet.column` directly and `contact.profile` reads the raw modular coefficients. Skipping a row in a multiplicity test would be incorrect.
- Closure follows from the triangular equations in [the proof](PROOF.md) with the additional bilinear displacement term for elapsed time. [Mixed probes](audit_contact.py) test the reconstructed coefficients through order d+1 against direct evolution at three additional waves per clock and center, with all response data nonzero. The code also checks positive field speed explicitly.
- [Modular results](audit-output.txt) from `python audit_contact.py` give full obstruction ranks at all three **exact rational center shears** on all 16 branches. This excludes order d+1 there even if v is varied. Thus the exceptional s values must differ from the printed centers. The modular calculations cannot verify irrational solutions. Existence inside the boxes relies on the interval argument above. Independent reproduction of that argument remains open.

**Updated synchronization test.** [Interval propagation](SYNCHRONIZATION.md) excludes order five and higher under entry synchronization throughout the elapsed box.
