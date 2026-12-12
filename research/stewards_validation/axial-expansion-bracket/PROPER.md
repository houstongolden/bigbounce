# Equal proper time breaks both coincidences

For ideal freely falling clocks synchronized on the entry field slice, **neither candidate rectangle contains a zero of the expansion response**. The result resolves an interpretation question. Agreement of two local clock choices fails to predict agreement with an elapsed-time measurement.

The [test prescription](PROPER-PROTOCOL.md) was committed locally at 88b4d02c9a before this calculation, after the two-clock locations were known. This was a targeted diagnostic. It was not a blind search or a public preregistration.

## Observable

Assume minimally coupled test observers following the stated metric, with no backreaction. They start normal to the entry hypersurface. Before a caustic, proper time along these geodesics from that surface defines orthogonal slices. The expansion of this congruence is the trace of their extrinsic curvature with future normal. For related geodesic observer constructions see [Marozzi, section 3](https://arxiv.org/pdf/1011.4921). Here the geometry, Fourier mode and two-event determinant are those of the [axial calculation](DERIVATION.md).

In the original coordinates, write the proper time scalar as t − tᵢ − T(t) cos(kz) to linear order. Its unit timelike gradient condition gives Ṫ = −α. The field entry fixes Tᵢ = 0. An equal-time surface is displaced by +T cos(kz). The measured perturbation at exit is

    Tₒ = −∫ᵢᵒ α dt,
    Rₒ = Fₒ + (3Ḣₒ − qₒ) Tₒ,

where F is the expansion perturbation on the original field surface and q = k²/a∥². The shift of background time supplies 3ḢT and the tilt of the normal supplies −qT. Spatial relabeling along the geodesics cannot change the homogeneous background trace at first order. The synchronization choice removes the free spatial integration constant. T depends on the whole trajectory, so the endpoint-gradient theorem for [local clocks](CLOCKS.md) does not decide this test.

## Calculation

Run `python proper.py` and `python proper_check.py` in the [pinned environment](requirements.txt). The interval solver follows both [shifted columns](CROSSING.md) and integrates −α/y in field time. It sets each antiderivative to zero at the bounce, then subtracts its entry value from its exit value. This implements synchronization at entry, even though numerical integration starts at the bounce.

Use the entry-then-exit determinant det(Fᵢ,Rₒ) in the bounce basis with w at the bounce fixed to 2 × 10⁻⁵. The intervals below round [the direct interval output](proper-output.txt) outward. Each rectangle extends ±10⁻⁶ in r and ±10⁻⁹ in u around the given centers.

| Correction | Center r | Center u | 10¹⁶ det(Fᵢ,Rₒ) | Floating check at center, same units |
| --- | --- | --- | --- | --- |
| Mixed | 0.455771615 | −0.0005582964 | (−2.17885, −2.17847) | −2.178657 |
| Cubic | 0.380749060 | −0.0005580917 | (−1.71207, −1.71170) | −1.711886 |

The full determinants exclude zero throughout. This conclusion uses neither exact field proportionality away from a root nor the existence proof itself. Determinant magnitudes depend on normalization. The zero test does not. A zero of a response would not imply a zero variance.

## Different numerical route

The floating check propagates the original canonical columns from entry. For the covariant spatial component of four-velocity the linear geodesic equation gives dU_z/dt = −∂_z α, with spatial dependence understood. Let V = ∂_z(U_z/a∥²) in Fourier amplitudes. Then

    V̇ = −2ℓV + qα,     Vᵢ = 0,     V = −qT.

At fixed coordinate time, the four-divergence gives 2ζ̇ − 3Hα − ξ + V including the shift divergence ξ. Changing to fixed elapsed time adds −3ḢV/q. The canonical evolution has determinant one and the constant momentum shift has determinant one, so the determinant in the entry basis has the same normalization. The floating check samples centers only. Both implementations use Pro Codex and share the benchmark and theoretical assumptions.

This test supplies a counterexample to clock universality. It leaves other wavenumbers, other synchronization surfaces, actual matter coupling, nonlinear caustics, observable spectra and novelty open. Include the counterexample with the clock-dependence discussion in the supplement.
