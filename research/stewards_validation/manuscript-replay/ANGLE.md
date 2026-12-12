# Two directions bound all instantaneous squared speeds

**At a fixed background time with C > 0, the lowest and highest squared speeds of the scaled axisymmetric principal system occur among the parallel and perpendicular values.** This reduces the angular stability test to two evaluations per time. The [continuous interval calculation](ANGLE-CERTIFICATE.md) supplies separate time control for the calibrated cubic trajectory. The statement concerns the [directional matrices at 219f8ab](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/OBLIQUE-STABILITY.md).

![For both corrections the positive velocity fails near perpendicular propagation and negative velocity fails near parallel propagation.](angle.png)

The curves show the continuous scaled symbol for the [equal-shear example](ORIGIN.md), X = 1997/300000 and positive shear. The horizontal coordinate is the instantaneous physical wave angle. Curves include limiting values through isolated constraint zeros. [Code](angle_bounds.py) · [Numerical receipt](angle-check.txt)

## What happens to the two roots?

The smaller example has a [negative kinetic direction](BRANCH-KINETICS.md). On the larger example, each sign of field velocity fails a gradient test at a direction with nonsingular elimination. The table gives the lower even-sector squared speed at the endpoints and the approximate boundary of the negative range. Angles in the last column are in degrees from the symmetry axis, on 0° through 90°.

| Correction | Velocity | Parallel | Perpendicular | Negative range of scaled lower eigenvalue |
|---|---|---:|---:|---|
| Mixed | positive | 1.1903 | −5.3560 | above 54.806° |
| Mixed | negative | −10.7330 | 1.1899 | below 54.665° |
| Cubic | positive | 1.5899 | −16.6314 | above 55.625° |
| Cubic | negative | −34.0319 | 1.5891 | below 53.856° |

The parallel minimum includes the tensor polarization, so it can be smaller than the axial scalar value reported separately. Negative squared speed signals an instability in the principal equations. The amount of physical amplification depends on duration, wavelength and the validity range of the effective description.

**Separate manuscript control.** On the calibrated 1% incoming-shear trajectory at φ = −0.01518609 the mixed minimum is −0.00801024 across the axis while the cubic minimum there is +0.498672. The cubic endpoints are both positive at that instant. The equal-shear counterexample does not overturn the earlier sampled cubic result for that other trajectory.

## Proof by kinetic normalization

Set z = sin²θ and use the physical direction of a fixed comoving wavevector. For rates H−s, H−s, H+2s write

    ℓ = H + (2−3z)s                 δ = 3sz/2
    D = H − s + δ − b/2            b = γy³
    Ḋ = Ḣ − (1−3z/2)ṡ + 9s²z(1−z) − ḃ/2
    A = (ℓG + Ġ)D − G Ḋ − FD².

The angular term follows from redshift of the components, giving ż = 6sz(1−z). Freezing the physical angle during differentiation spoils the result. The material coefficients F, G and C are angle independent. In the notation of the [kinetic check](BRANCH-KINETICS.md), F = 1+f and G = F−2Xf_X.

The scaled even matrices and change of variables are

    K = [ C+δ²  −δ ]      P = [  A    −Gδ ]      T = [ 1/√C   0 ]
        [  −δ    1 ]          [ −Gδ    F  ]          [ δ/√C   1 ].

Then TᵀKT = I. The normalized gradient matrix is

    M = TᵀPT = [ (A+(F−2G)δ²)/C    (F−G)δ/√C ]
               [ (F−G)δ/√C              F     ].

The coefficient of z² in A is 9s²(2G−F)/4. The δ² term cancels it exactly. Hence **M(z) = (1−z)M(0) + zM(1)**. Every unit-vector quadratic form lies between the two endpoint spectral extremes. Taking the minimum and maximum over unit vectors proves the claim. The odd mode F is already a diagonal entry. The argument includes isotropy, F = G and repeated eigenvalues.

As a further check the quadratic coefficient of det(P−λK) is −9s²(F−G)²/4 for every λ. In particular the angles with positive definite gradient matrix form an interval in z. For the table, F > 0 and the endpoint determinant signs are opposite, giving one interior zero.

## Evidence and scope

The [symbolic check](angle_bounds.py) independently expands the longitudinal shift terms and spatial curvature for waves along principal axes. For transverse log perturbations ζ ± χ with rate splitting t, the shift gives Dα = ζ̇ − (ℓ−p)ζ + tχ, where p is the mean transverse rate. The integrated curvature terms give q[F(ζ²−χ²)+2Gαζ]. Integration by parts combines 2p−ℓ from volume times physical wavenumber squared with 2(ℓ−p) to give ℓ. For general oblique directions the proof assumes the earlier constrained matrices. The identity for the scaled matrices is continuous at D = 0. The rescaling there is singular, so the identity alone cannot prove regularity or establish the physical characteristic count at that point.

Claude Sonnet 5.5 checked the determinant coefficient from supplied matrices and flagged the need for an angular argument beyond pointwise definiteness. The normalized matrix proof supplies that argument. Independent external review, priority and full time-interval certification remain open. See [Mironov and Shtennikova](https://arxiv.org/abs/2305.19171) for related anisotropic perturbation work.

## Replay

Run the first command for the exact checks with SymPy alone. For numerical replay use the three files from the pinned commit, SciPy, NumPy and Matplotlib. Choose an unused output directory for the extraction.

    python -B angle_bounds.py
    mkdir angle-source
    for f in axial_dhost regular_axial oblique_dhost; do
      git show "219f8ab74431bd48f064563f0faeb42e515a1984:research/stewards_validation/bianchi-dhost-axial/$f.py" > "angle-source/$f.py"
    done
    OPENBLAS_NUM_THREADS=1 python -B angle_bounds.py angle-source angle-source/replay.png

The script verifies source hashes and compares 8,528 pairs of squared speeds with the direct directional solver. The maximum absolute difference was 7.11 × 10⁻¹⁵. These comparisons test implementation consistency. The continuum argument comes from the affine identity.
