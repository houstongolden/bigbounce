# Synchronization limits the order to at most four in the elapsed box

The [exceptional elapsed example](EXCEPTIONAL.md) permits a free clock displacement. If observers instead start with equal readings on the paper's contracting field surface φ = −0.16, **no solution in this box can cancel even the first five consecutive coefficients** of the same cubic Ricci signal. The signal therefore has a nonzero coefficient at or before order four. We do not establish attainment of order four.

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
