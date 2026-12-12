# Recovering the missing momentum from normal expansion

The [crossing calculation](EVEN-CROSSING.md) leaves a practical question. What could replace the missing derivative on a uniform-field slice? Use the perturbation E of the trace of the extrinsic curvature of that slice, in the sign convention of the axial draft. The clock displacement is zero here. This is an internal geometric quantity, with no assumed detector or survey mapping.

## Linear algebra

Hold the two transverse metric positions fixed. Let U,W be increments in the two half-canonical momenta per volume. Denote the induced lapse change by a. In the [directional notation](direction.pdf) the velocity and shift changes are

    Ca = DU + δW
    Δζ̇ = Da,   Δχ̇ = W + δa,   Δξ = U + (D−B)a.

The trace gives ΔE = 2Da − Δξ − 3Ha = −U − 3ba/2 since D+B = 3H−3b/2. Therefore the determinant of the map from (U,W) to (ΔE,Δχ̇) is

    −1 − (δ² + 3bD/2)/C.

On axis δ = 0. At D = 0 the expansion sees −U directly, whereas the metric rates miss U. With the two metric positions known, expansion and the plus-polarization rate recover the two momenta wherever this determinant is nonzero. The purely axial scalar needs only ζ and E. A single expansion number alone still leaves an undetermined state. The two-event clock determinant in the axial paper asks a different question.

[SymPy check](expansion_readout.py) · [Output](expansion-readout.txt). Run `python -B expansion_readout.py`. This verifies the joint inverse against the metric Hessian and derives the trace from the linear extrinsic curvature.

## Continuous test

[Guard](expansion_guard.cpp) · [Build](expansion_guard.sh) · [Output](expansion-guard.txt). Run `bash expansion_guard.sh expansion-build` with the [MPFR prerequisites](ANGLE-CERTIFICATE.md). On the isotropic seed and separately on the [calibrated shear box](ANGLE-CERTIFICATE.md) the absolute determinant stays strictly between 0.99 and 1.01 for all directions between the two g = 1 surfaces. This is a determinant bound, not a condition number or a bound on the errors from differentiating data.

The 192-bit directed calculation checks each full Picard tube of the order-16 solver. It encloses D by H + [−1,1/2]s − b/2, uses 0 ≤ δ² ≤ 9s²/4, verifies positive C and y, and tests both inequalities before accepting a step. The isotropic trajectory used 2,994 accepted steps and the calibrated box used 2,995. The test is independent of the polynomial coefficients because the homogeneous slices are flat and the momenta are varied at fixed positions. It gives no guarantee of gradient stability. The mixed polynomial retains its perpendicular instability.

The [directional calculation](EVEN-CROSSING.md) and this reconstruction use the same action and project authorship. The determinant concerns linearized Cauchy data in a specific gauge. It does not remove higher-order preparation freedom in the cubic paper or prove observational access to these quantities.
