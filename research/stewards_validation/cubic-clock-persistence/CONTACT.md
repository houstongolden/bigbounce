# How long can a tuned zero last at the bounce?

At the four exact points below, maximize the order of vanishing of the reduced third-harmonic Ricci signal over real initial data with a nonzero linear wave. Order d means coefficients 0 through d−1 vanish and coefficient d survives.

| Slicing | Maximum order | Independently adjustable response data |
| --- | ---: | --- |
| Scalar field | 5 | Two scalar and two cubic tensor data |
| Kinetic scalar | 5 | Same four |
| Elapsed proper time with free initial displacement | 6 | Same four plus initial displacement |

These are separate optimizations. A displacement determined by synchronization at entry retains the upper bound but might never attain six. Nor do we establish a maximizer for a fixed incoming phase or physical state. This is a local result in the [specified sector](README.md), without an amplitude floor, finite-amplitude prediction or observational inference.

Use exact decimal k = 8.906660565627987e−6 and shear s in {0, 1.7725099365126887e−6, 1.7725104203235656e−6, 1e−5}. These points do not certify a continuous interval or an implicitly calibrated root. The earlier interval calculation addresses a weaker question.

## Independent arithmetic check

[modular.py](modular.py) differentiates the Friedmann constraint, evolves in field time and uses volume-weighted momenta. At the bounce volume equals one. Changing time has an invertible triangular action on each initial segment of Taylor coefficients because y = dφ/dt is nonzero. The kinetic numerator is the kinetic signal multiplied by dy/dt, also nonzero there. Both operations preserve multiplicity.

For each prime the code enumerates both signs of √2 and √5 and all four roots of 15y⁴ − 0.2y² + 12s² − 4e−8 = 0. The roots split distinctly. Reduce the physical algebraic inputs at a prime above this prime. They are integral there by the monic equations after division by units. Their reduction is among the 16 combinations tested, even if the radicals are dependent. All required divisions are by units on success. Rank loss in characteristic zero would force all relevant maximal minors to vanish on that component, contradicting full rank. This also applies to rectangular matrices with different successful minors per component.

The four pure probes use A = 1 and v = 0,1,2,3. Subtracting those responses from the remaining probes isolates two evaluations of each linear column and one of each constant column. The cubic Vandermonde determinant has magnitude 12. [Output](modular-output.txt) confirms ranks 10, 10 and 12 using the first 10, 11 and 12 coefficients respectively. Claude Sonnet 5.5 reviewed the supplied rank implementation and algebra before the contact extension. This was a code critique, not independent execution.

## Sharp bound

Write each row as a pure forcing column times 1 plus response columns times adjustable data. The linear wave evolves linearly. Scalar and displacement solutions are quadratic in the wave plus linear in their initial data. Cubic tensor forcing then gives a homogeneous cubic column in (A,v), two or three linear columns and two constant columns. Their degrees sum to d, the column count.

[contact.py](contact.py) uses two tests for each clock.

1. In rows 0 through d the full matrix has rank d in every projective direction. Otherwise its maximal minors, binary forms of degree d, would share a zero.
2. In rows 0 through d−1 the response columns alone have rank d−1 everywhere. Their maximal minors have degree d−3.

For either test let e be the minor degree. Multiply each minor by every monomial of degree e−1. Evaluate at (1,t) for t from 0 through 2e−1. This is an invertible evaluation map on degree 2e−1 forms since the points are distinct. Rank 2e means the products span every such form, including both pure powers. No projective zero survives, including A = 0. The same rank lifting argument applies. [Receipt](contact-output.txt) lists both ranks and an auxiliary existence check on the first d−1 response rows per clock. Prime 1129 was inconclusive at the last point. Prime 1279 sufficed.

Test 1 forbids cancellation through row d. To attain order d, the square matrix of rows 0 through d−1 needs a real singular direction. Test 2 then puts the forcing column in the response span. For d = 5 the determinant is odd on the unit circle and has a zero. For d = 6 [contact_sign.py](contact_sign.py) encloses the real determinant in proper time at A = 1 and v = 0 and 1e−5. The signs are strictly negative and positive at each seed. Continuity gives a root. This sign check reuses the elapsed-time interval implementation.

## Replay

Use Python 3.12 with assertions enabled. Only the last command needs python-flint 0.9.0.

```sh
python modular.py
python contact.py
python contact_sign.py
```

**Scope correction.** [Exceptional real directions](EXCEPTIONAL.md) disprove extension of these four-point maxima to the full shear band.
