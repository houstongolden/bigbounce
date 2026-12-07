# Vector subtraction leaves a mass-dependent axial cutoff term

For a nonzero Dirac mass, subtracting the common-vector Hessian from the opposite-axial Hessian removes the shared massless quadratic term. A negative, mass-dependent logarithm remains in the **log determinant convention** of the earlier calculation. The axial and vector responses become equal at zero mass. Thus the massless routing check cannot by itself extend to a massive axial gap equation. This result uses a flat infinite Euclidean background and a fixed canonical four-ball. [Massless routing calculation](../REPORT.md)

![Vector, axial and axial-minus-vector log determinant Hessians versus mass at a common fixed cutoff](massive-response.png)

## Exact difference before angular averaging

Use Weyl spin matrices $W(k)=k_4\mathbb 1+i \sum_{j=1}^3 k_j\sigma_j$, with a common real mass $m$ on the diagonal and off-diagonal blocks $iW(p+b)$ and $iW^\dagger(p-b)$. Evaluating the trace and determinant of the block product gives the per-Dirac determinant

$$
D_A=(p^2+m^2+b^2)^2-4(p\cdot b)^2-4m^2b^2.
$$

The common vector shift has $D_V=[(p+v)^2+m^2]^2$. At zero shift, each determinant is $(p^2+m^2)^2$. The pointwise Hessians of the logs differ by

$$
(H_A-H_V)_{ij}(p)=-\frac{8m^2\delta_{ij}}{(p^2+m^2)^2}.
$$

This identity holds before angular averaging. It follows because the terms proportional to $p_i p_j$ and the massless scalar numerator cancel. Recentering the Weyl blocks independently transfers their relative shift into a position-dependent phase of the mass term. The constant-mass problem therefore retains an axial dependence.

## Sharp cutoff

Integrating over $|p|\le\Lambda$ with measure $d^4p/(2\pi)^4$ gives

$$
(H_V)_{ij}=\frac{\Lambda^4\delta_{ij}}{8\pi^2(\Lambda^2+m^2)},\qquad
(H_A-H_V)_{ij}=-\frac{m^2\delta_{ij}}{2\pi^2}
\left[\log\left(1+\frac{\Lambda^2}{m^2}\right)-\frac{\Lambda^2}{\Lambda^2+m^2}\right].
$$

The vector result is a surface term and vanishes for a common shift with an equal kinetic cutoff. The displayed axial-minus-vector term is the subtraction within the same canonical scheme. It retains logarithmic UV sensitivity at fixed nonzero $m$. The coefficient changes sign if the effective action uses minus the log determinant. A physical curvature still requires an auxiliary-field quadratic term, a matching condition for the mass-dependent response, and a justified continuation. Within this calculation the logarithm is a constraint on that matching, without establishing a condensate.

Codex/Astra independently obtained the exact spin determinant and the same pointwise and integrated differences. The fixture checked 128 complex spin matrices to relative error below $2.5\times10^{-15}$ and verified the integrated Hessians by quadrature for eleven masses. A separate local finite-difference Hessian check agreed within $2.0\times10^{-7}$. The result replayed byte for byte on the Pro. No independent mock or GPU was used.

[Protocol](PROTOCOL.md) · [Verification](check.py) · [Numeric result](result.json)
