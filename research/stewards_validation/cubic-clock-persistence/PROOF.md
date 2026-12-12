# Two finite rank tests

## Reduction to a finite test

Set proper time t = 0 at the bounce. Use the expanding-field root from the paper with H = φ = log axial scale = 0, shear s, X = φ̇²/2. In paper units 15X² − 0.1X − 10⁻⁸ + 3s² = 0. Put v = Ȧ. Let u,p be the scalar and cubic canonical momenta multiplied by the fixed momentum unit and divided by background volume. Their equations thus include dilution −3Hu and −3Hp. R = 9a + 2AZ. The executable equations appear in jet.py.

The linear tensor pair obeys a homogeneous linear equation. The scalar pair (Z,u) evolves linearly with quadratic forcing in (A,v). The cubic pair (a,p) evolves linearly with forcing bilinear in tensor and scalar variables plus cubic in the tensor. This follows by substituting the lapse and shift constraints. The retained homogeneous and fundamental corrections do not enter these equations. Consequently each Taylor coefficient of R at the bounce is linear in the ten initial monomials

    A³, A²v, Av², v³, AZ, Au, vZ, vu, a, p.

Let J be the map from these formal monomials to the coefficients of t⁰ through t⁹. For Y the additional lapse term is cubic in the same weighted variables. Use coefficients of orders 0 and 2 through 10 instead of 0 through 9. The computed matrix has rows equal to the ten actual output series from the initial tuples in jet.probes. Thus it factors as the matrix of evaluated monomials times the transpose of J. The probes with mixed data include their cubic contributions. A nonsingular product implies J is invertible, regardless of algebraic relations among physically realized monomials.

A zero on an open interval implies an identically zero analytic function on the connected domain. In particular all ten coefficients vanish, hence A³ = v³ = a = p = 0 initially. Uniqueness propagates the zero linear pair. This contradicts any nonzero linear wave. No extrapolation of a Taylor polynomial to the exit is required.

## Certificate for the continuous equations

For the autonomous proper-time ODE, the coefficient of order n+1 of each state is the coefficient of order n of its rate divided by n+1. Truncation above the requested order cannot alter these coefficients. Computation uses 256-bit complex balls with python-flint 0.9.0. The formal series precision is 13. The extra background derivative for Y comes from the coefficient of y at order 11. The determinant is of the probe matrix, with rows in the listed order. Its size is normalization dependent.

For each real k in the stated band the determinant D is analytic in the complex shear disk centered at c = 5 × 10⁻⁶ with radius 10⁻⁴. Only finite jet arithmetic needs analyticity in s. Both square-root inputs have positive real part on a containing complex box. The field denominator and scalar constraint C have positive real parts at t = 0 throughout that box, and both profile denominators there are 2. These are the only nonconstant inversions or branch choices needed for the jets. The script checks the enclosures and bounds |D| by the product of row norms on the box.

Sample D(c + r x) at all 192 roots of unity with r = 2 × 10⁻⁵. For N = 192, ρ = 1/5, q = 1/4 and outer bound M, Taylor coefficients have magnitude at most Mρⁿ by Cauchy's inequality. The discrete Fourier coefficient j sums terms j + mN. Bounding terms m ≥ 1 and separately the omitted Taylor tail gives a uniform absolute error for |x| ≤ q of at most

    M [ ρᴺ / ((1−ρᴺ)(1−q)) + (qρ)ᴺ / (1−qρ) ].

Real interval Horner evaluation plus that error gives the following simultaneous sign tests over the stated shear and wavenumber intervals. Arithmetic uncertainty is included in the balls.

| Output | Proper-time coefficient orders | Strict determinant bounds | Fourier error bound |
| --- | --- | --- | --- |
| Rφ | 0 through 9 | (−1.83 × 10⁻²³, −1.28 × 10⁻²³) | 10⁻⁴⁰ |
| Y | 0 and 2 through 10 | (2 × 10⁻¹³, 2.34 × 10⁻¹²) | 10⁻³⁰ |

The original consecutive minor for Y changes sign between shear seeds 0 and 10⁻⁷ in exploratory calculations. This invalidates a uniform sign proof using that minor. The alternative minor drops order 1 and includes order 10. Its interval certificate does not rely on locating the original zero. Neither test implies a useful magnitude bound.

compare.py translates the pinned manuscript's functions to formal series by replacing floating literals with decimal balls and analytic math calls with series operations. The source formulas use volume-scaled momenta and the unsimplified lapse denominator. For eight seeds and three wavenumbers, both sets of 100 coefficients overlap, totaling 4,800 comparisons. tests.py checks the lift and weighted homogeneity for the field result. These comparisons share a series library. The endpoint estimate uses the recorded terminal states of the two paper solvers. The lower-order solution is unchanged when tuning only third-harmonic data, so the same clock correction adds to the tuned result.
