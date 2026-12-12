# A background consistency test for both papers

[Two-shear derivation](COVARIANT.md) · [One-page proof](profile-note.pdf) · [LaTeX source](profile-note.tex) · [Source audit](REFERENCES-CHECK.md) · [Symbolic and numerical check](profile_obstruction.py)

The [axial draft](axial-review.pdf) and [cubic draft](cubic-review.pdf) compare the two signs on the isotropic origin slice. The proposed replacement argument applies at **every regular zero of the mean expansion rate at finite field**, for the stated parameters and flat homogeneous action. The negative profile gives a strictly negative derivative there, excluding a smooth bounce of the mean scale factor. The positive sign used in the drafts evades this bound. Existence of a local upward crossing alone cannot establish global regularity or perturbative stability.

## Suggested manuscript wording for author review

> We use the positive sign of Cai et al., Eq. (15), with the parameter values of Ilyas et al., Eq. (3.12). The negative sign printed in arXiv:2002.08269v2, Eq. (3.2), would preclude a smooth bounce in our flat homogeneous reconstruction. At zero mean expansion, the constraint bounds the kinetic energy X by the magnitude W of the potential. The braiding correction in the numerator of the expansion-rate derivative is at most 5.76 × 10⁻⁸ W, whereas the opposing term is at least W. The derivative is thus strictly negative. This consistency check concerns the printed profile alone and does not identify the convention used in prior numerical work.

Adopt the displayed proof with this paragraph if the result is retained. Keep the numerical origin control as a sign and units check. The result has not been inserted into either frozen paper. The mean scale factor and directional scale factors are distinct in the anisotropic case.

## How to falsify the argument

1. Re-derive the homogeneous action from the covariant theory, checking boundary terms and the time coordinate. The verification starts with the reduced Lagrangian, so it cannot detect a faulty reduction.
2. Check that the lapse variation retains the factor of three multiplying the braiding term in the density. The scalar and volume equations must be varied before setting H to zero. No field-clock inversion is needed.
3. Check the range of the potential on the entire real line. The inequality uses a finite field and a strictly positive potential magnitude. A limiting state at infinite field is outside it.
4. Distinguish the braiding coefficient γ = 0.003 from the large coefficients of f(X) multiplying intrinsic spatial curvature. That curvature vanishes on the flat homogeneous background. The proof concerns the stated model and does not extend by default to other operators.

## Reproduce

Use the [extracted review kit](SEVENTH.md) with SymPy 1.14.0, NumPy and SciPy. In this directory run

    python -B profile_obstruction.py early-run/bigbounce-review > early-run/sign.txt
    cmp early-run/sign.txt profile-check.txt

[Recorded results](profile-check.txt) include symbolic lapse, volume and field variation, exact rational bounds and 2,568 comparisons to the frozen proper-time right-hand side. These sample 321 field values, four allocations of potential magnitude to shear and both velocity signs. The zero-velocity endpoint repeats for the two signs. The analytic inequalities provide the global argument. The finite grid is a regression test.

The manuscript reviewer should check this proposed addition separately. AI assistants developed the proof and checked its algebra. A second model's critique is not external peer review.
