# Synchronization gives a sharp maximum of four in the elapsed box

The [exceptional elapsed example](EXCEPTIONAL.md) permits a free clock displacement. If observers instead start with equal readings on the paper's contracting field surface φ = −0.16, **no solution in this box can cancel even the first five consecutive coefficients** of the same cubic Ricci signal. The signal therefore has a nonzero coefficient at or before order four. At every point in the box a unique choice of the five response data attains order four under synchronization.

This is a local exclusion in the reduced equations, at exact k = 8.906660565627987 × 10⁻⁶, A = 1 and

    |s − 9.39740978684667 × 10⁻⁶| ≤ 10⁻¹¹
    |v − 6.42510310594978 × 10⁻⁶| ≤ 5 × 10⁻¹¹.

It does not give a global bound for synchronized observers or select a physical incoming state. We assume the [clock prescription](ELAPSED.md) remains applicable. We establish no absence of caustics in a finite-amplitude spacetime.

## Why the test excludes every fit in the box

1. At each (s,v), zero coefficients at orders 0 through 4 determine the five bounce data Z,u,a,p,h uniquely. The response determinant is separated from zero. The same bivariate enclosure as in the exceptional proof bounds each Cramer numerator after replacing one response column by minus the forcing. The degree in scaled v is the sum of the column degrees, at most six. Divide by the determinant enclosure to obtain a box containing all fits. Treating the resulting intervals independently can only enlarge the allowed set.
2. Propagate the background, log axial scale, A,v,Z,u,h backwards in φ to −0.16. Neither a nor p feeds these equations. The h rate is minus the lapse divided by field speed. The [validated step method](DOMAIN.md) uses strict inclusion of a trial state box, positivity of field speed and C, then a degree-13 polynomial with normalized order-14 remainder enclosed anywhere on the step. The last step targets the exact entry surface.
3. For tighter control, intersect the endpoint field speed with the Friedmann relation. Write the residual as 15X² + bX + c with b = 1 − g + 0.018 H y, c = V + 3s² − 3H². Its proper-time derivative is −3H times itself by [symbolic substitution](conservation.py). The expanding-field bounce starts on zero residual. Whenever c is strictly negative, freeze b at the actual solution value. Only one quadratic root is positive. Evaluating that root with the enclosed b, including its y dependence, encloses the actual X. Intersect y with the positive square root of 2X.
4. The [658 accepted steps](sync-output.txt) enclose every resulting entry h strictly between **49.75 and 49.77** in paper units. Synchronization requires h = 0. This incompatibility applies to the entire box, including any exact order-seven root, without knowing its exact coordinates.

## Replay

Run `python sync_bound.py` with assertions, Python 3.12, python-flint 0.9.0 and SymPy. The [program](sync_bound.py) verifies the symbolic propagation identity, checks the response determinant, and fails if the lower and upper bounds or the endpoint are missed. The displayed minima are lower bounds from trial boxes. The earlier direct two-solver result is a numerical cross-check only.

A [second run](sync-repeat.txt) used 32 Fourier samples, order 16 and tighter remainder thresholds. Its 726 accepted steps give the same exclusion. Reproduce from this directory with

```sh
sed "s/N=14/N=16/;s/,24,fit=True/,32,fit=True/;s/1e-17/1e-20/g;s/1e-23/1e-27/g" sync_bound.py | python
```

This varies numerical settings within a single implementation. Outside reproduction remains open.


## Why fourth order is attainable everywhere in this box

Use H for the five-by-five response matrix of orders 0 through 4. Let r₀ be the unique five-row fit above. Set r₁ = 10⁻⁹ H⁻¹ e₅, where e₅ selects the last row. Then r₀ + λ r₁ gives every fit of the first four rows, with fourth Taylor coefficient 10⁻⁹ λ. This follows directly by multiplying through by H.

At fixed background and fixed linear wave, entry displacement is affine in these five data. Subtracting two trajectories removes the quadratic wave sources from the scalar and displacement equations. Thus the **difference** trajectory uses zero A and v during propagation, while the calculation of H still uses the physical wave. Cubic tensor data never drive the clock. The [slope calculation](attain.py) obtains r₁ using signed minors of the first four rows, then propagates its scalar and clock components. All interval enclosures include the full original box.

The [entry response](attain-output.txt) per unit λ lies between −22.880 and −22.877. Write this response as S and the original entry displacement as B. The unique synchronized fit has λ = −B/S. For every point in the box the resulting fourth Taylor coefficient satisfies

    2.17484 × 10⁻⁹ < c₄ < 2.17523 × 10⁻⁹.

This is a bound on a local coefficient when the preceding four coefficients vanish and A = 1. It supplies no lower bound on an observable at finite time or on a wave of arbitrary normalization.

Run `python attain.py`. For a numerical comparison, `python attain_check.py` uses SciPy and replaces the fifth row with a directly integrated entry condition. [Two solvers](attain-check-output.txt) give c₄ ≈ 2.17503543 × 10⁻⁹ at the center. The small printed radii cover arithmetic on the numerical values only. They do not bound integration error. The two paths share the bounce equations.

## Changing the incoming direction permits fifth order

Keep the same shear interval, exact k, normalization A = 1 and synchronization surface. Change only the allowed range of the bounce wave velocity to

    2.68 × 10⁻⁵ ≤ v ≤ 2.72 × 10⁻⁵.

For each fixed shear in the interval there is at least one velocity strictly inside this second range at which the synchronized maximum is **exactly five**. No direction in this second range allows a higher order. This does not assert uniqueness of that velocity, a common velocity for every shear or coverage of the gap between the two ranges.

The [certificate](direction.py) uses the same five-row fit r₀ as above. It encloses det H and the determinant D(5) of rows 0 through 5 including forcing on the entire second rectangle. The scaled direction variable v / 0.0005 has radius 0.0004 here. Both determinants exclude zero. Consequently r₀ is continuous in v and the next coefficient −D(5)/det H is nonzero. The minus sign comes from moving the forcing column across five response columns.

For any fixed shear, propagate r₀ to the entry surface. Entry h depends continuously on v because the verified background is independent of v and the remaining equations are a triangular sequence of regular linear systems with continuous sources. [Endpoint enclosures](direction-output.txt) apply uniformly over shear.

| Bounce velocity | Enclosed h at entry |
| --- | --- |
| 2.68 × 10⁻⁵ | (−0.1710, −0.1705) |
| 2.72 × 10⁻⁵ | (0.1611, 0.1617) |

By the intermediate value theorem the displacement vanishes somewhere in between. At such a velocity the first five coefficients vanish and the sixth, indexed 5, survives. Run `python direction.py`. The endpoint integrations use small extra velocity margins, while the determinant test covers the exact stated rectangle.

For manuscript use, preserve the distinction between optimizing over freely chosen incoming response data and evaluating the paper's one fixed preparation. These are statements about possible local cancellations. They do not predict the selected wave, its exit amplitude or a measurable cosmological signature.
