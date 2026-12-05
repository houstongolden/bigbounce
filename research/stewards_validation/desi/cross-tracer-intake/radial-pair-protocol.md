# Same-angle random pairs with different radial positions

Use only checksum-pinned public mock-1 QSO, northern low-latitude randoms.
Sample 1,024 rows from the previously constructed shared parent index
class (selected row number 1 modulo 4), with seed 319850. Hold angles and
both endpoint weights fixed. Examine coincident positions, fixed radial
offsets of 50 and 150 h⁻¹ Mpc, and a cyclic reassignment of sampled radii.
The fixed offsets are controlled displacements. The cycle preserves the
unweighted radius set and is not a model of the release's assignment rule.

Isolate the matched one-to-one pairs. Divide their contribution by the
zero-separation sum of endpoint weight products. On a continuous shell the
real first-point even multipole for a radial pair is
`(2ℓ+1) (-1)^(ℓ/2) j_ℓ(k |Δχ|)`, for ℓ=0,2.
Average it over the actual lattice mode magnitudes in each native bin,
then independently calculate the exact first-point discrete sum using
the sampled sky directions and the 9,000 h⁻¹ Mpc cube. Compare continuous
shell evaluation with Gauss–Legendre integration at the nine bin means.
Before reading results, require absolute agreement below 10⁻¹¹ for
quadrature and exact agreement between the pair orders within 10⁻¹¹.
Require zero-displacement lattice monopole one and quadrupole below
10⁻¹¹ in every bin. Report the largest monopole disagreement with a
constant correction and the largest induced quadrupole for each case.

This is the tagged-pair term only. It omits all unmatched cross pairs,
window normalization and mesh assignment. It does not estimate the true
radial overlap distribution, LRG–QSO spectrum or sample covariance.
