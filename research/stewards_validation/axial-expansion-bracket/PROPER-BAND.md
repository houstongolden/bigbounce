# Equal proper time shifts the zero

With the same positive 1% shear calibration and [synchronization at field entry](PROPER-PROTOCOL.md), each correction has **one simple response zero for every exit in the final 0.001 field units** before and including the expanding root of g = 1. The search covers 0 < r ≤ 1. The zero moves strictly downward in r as exit field increases. No conclusion follows outside this domain.

![The mixed root falls from about 0.485 to 0.410 and the cubic root from about 0.398 to 0.351 as exit field increases.](proper-band.png)

Here r is physical axial wavenumber at entry divided by |Hᵢ|. The horizontal coordinate is 1,000 times the difference between the exit field and its reference value. The [table](proper-band.csv) stores lower and upper bounds in millionths of r, at offsets (step/64 − 1)/1,000. Shading uses the monotonicity proof below. Connecting the midpoints is only a guide.

| Correction | Exit | Proper-time root r | Two-column estimate at center |
| --- | --- | --- | --- |
| Mixed | Reference | (0.40980755, 0.40980758) | 0.409807566 |
| Cubic | Reference | (0.35079109, 0.35079112) | 0.350791103 |
| Mixed | −0.0005582964 ± 10⁻⁹ | (0.43171137, 0.43171338) | 0.431712371 |
| Cubic | −0.0005580917 ± 10⁻⁹ | (0.36468687, 0.36468888) | 0.364687878 |

The last two intervals in exit field contain the [field and kinetic coincidences](CROSSING.md). The two examples use slightly different exits in those rows. At the common reference exit the proper-time zero is about 10.1% lower than the [field zero](README.md) for mixed and 8.25% lower for cubic. These are model-dependent shifts in a response condition. No spectrum, detection or suppression of variance is inferred.

## Proof

Set x = r². Use the shifted variables ζ and v = m − Δζ/w from [the two-column derivation](CROSSING.md). For each x, launch the single column ζᵢ = 1, vᵢ = Sᵢ(Δᵢ² + Gᵢq₀ᵢx) in the kernel of the entry expansion row Fᵢ. Its momentum coefficient −Wᵢ is nonzero. Both entry and exit data are linear functionals of the two incoming variables. Thus the entry-then-exit determinant equals Wᵢ times the exit response on this column. It vanishes exactly when the response does.

Write T for [the proper-time displacement](PROPER.md). With q = q₀x, L = Δ² + Gq and α = (Dwv − Lζ)/C, evolve

    ζ̇ = Δζ + Dα,
    w v̇ = (Fq − 3Δ²)ζ + Lα − Δwv,
    Ṫ = −α,    Tᵢ = 0.

Divide by y in field time. Differentiate these equations and the initial data with respect to x, including ∂ₓL = Gq₀. The exit response is

    R = −wv − (3b/2)α + (3Ḣ − q)T.

The interval enclosure of Rₓ includes the explicit −q₀T term. For an anchor c inside [0,1], the set c − R(c)/Rₓ([0,1]) lies strictly inside (0,1) and Rₓ is strictly negative. Applying the mean value theorem between c and each edge gives opposite edge signs, hence exactly one root. Extension to x = 0 here is algebraic. No homogeneous perturbation is claimed.

To cover continuously varying exits, split each of 64 accepted integration steps into 16 subintervals. For each elapsed field range I from step start, enclose the state by the starting enclosure plus I times the derivative over the validated whole step. At a possible root, each column component is enclosed by its anchor value plus its full-band x derivative times x − c. First-order field series evaluate the partial R_φ at fixed x, including the changing normal and wave number. Then dr/dφ = −R_φ/(2r Rₓ). Its upper bound is negative in every subinterval. This argument uses no interpolation of signs from the picture.

## Replay

With the [pinned dependencies](requirements.txt) and assertions enabled, run in this directory

    python proper_band.py
    python proper_roots.py
    python proper_plot.py

The [interval output](proper-band-output.txt) uses the calibrated seed enclosure established in [certify.py](certify.py). The second script checks four point locations with a floating-point velocity equation and both canonical columns. It brackets numerically from r = 0.001 to 1. It shares the original theory and author, and supplies no separate proof of uniqueness. Preserve the wider limitations in [the observer protocol](PROPER.md).

The table deliberately rounds the enclosures outward. For example, the replay bounds at the mixed reference exit lie inside (0.4098075654547, 0.4098075655777). At the mixed displaced exit they lie inside (0.4317116970, 0.4317130447). The displaced interval includes both uncertainty in the exit field and interval overestimation. Its width is not a measurement of the response to a change in exit field.

The table gives the default floating-point cross-check rounded to nine decimals. The default mixed reference estimate 0.409807565650 falls about 7.3 × 10⁻¹¹ above the full interval upper bound. To test solver tolerance, repeat in a scratch copy after applying `patch -p1 < tighter.patch` as in [the contraction test](CROSSING.md). The tighter background gives 0.409807565531 and 0.350791102490 at the reference exit, both inside the full interval bounds. Both moving-exit center checks also fall inside their enclosures. The interval proof sets the precision of the result.
