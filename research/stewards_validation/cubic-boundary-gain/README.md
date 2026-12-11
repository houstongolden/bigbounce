# Cubic boundary response across wavenumber

Pro Codex numerical follow-up to the [cubic-boundary manuscript and referee report](https://github.com/houstongolden/bigbounce/pull/44), pinned to draft commit `7198aeb0a22228c76333c3e62c6cb852f2b0ba1c`. The change is to the incoming transverse third-harmonic coordinate or its canonical momentum. The background, lower-order states and imposed forcing are fixed in each difference.

![Coordinate gain falls from nine to zero near 109 reference wavenumbers. Momentum gain stays positive across the plotted range.](boundary-gain.png)

| Check | Result |
| --- | ---: |
| Coordinate gain at the paper's wavenumber | 8.999061598606 |
| Difference from the paper's forced-system finite difference | 1.75 × 10⁻¹² |
| Momentum gain at the paper's wavenumber, in its normalization | 0.052611991194 |
| Coordinate retuning per unit momentum change at the paper's wavenumber | −0.005846386383 |
| First zero of the coordinate gain, in units of the paper's wavenumber | 108.70913179 |
| Momentum gain at that zero | 0.03360477382 |

The last two rows describe a formal property of the reduced equations. At this point, $K/|H|$ on the contracting reference slice is about 54.35, compared with 0.5 in the paper. The effective-theory cutoff has not been established. The scan leaves the nonlinear forcing, stability of additional sectors, and exterior matching open.

## Calculation

Using the manuscript's homogeneous difference equation, write the scalar clock as $\phi$, the fluctuation coordinate as $a$, the normalized momentum as $p=\delta P/P_*$, and the wavenumber ratio as $r=k/k_{\rm ref}$. Then

$$
a'=A p,\qquad p'=-r^2 B a,\qquad
A=\frac{P_*}{\mathcal{V}\dot{\phi}},\qquad
B=\frac{9 k_{\rm ref}^2 F\mathcal{V}}{P_*a_\parallel^2\dot{\phi}}.
$$

The projection multiplies the outgoing coordinate by nine. Propagating both columns of the identity tests coordinate and momentum separately. The generator has zero trace, so the exact matrix has unit determinant. The computed determinant deviates from unity by at most $3.8\times10^{-14}$ across the 81 sample points. At zero wavenumber the solution has unit diagonal and upper-right entry $\int A\,d\phi$.

For a displacement-only preparation, unwrap $\theta=\operatorname{atan2}(-p,a)$ from zero. Direct differentiation gives $\theta'=r^2B\cos^2\theta+A\sin^2\theta$. The positive-velocity branch has $A,B>0$ since $F=1+2\times10^6 X^3$ with $X=\dot\phi^2/2$. Differentiating the angle equation in $r^2$ gives a linear inhomogeneous equation with source $B\cos^2\theta\geq0$ and zero initial derivative. The integrating-factor solution is strictly positive at the exit because the source is positive near entry. The observed root has exit angle $\pi/2$, the first zero of the coordinate projection as $r^2$ increases.

DOP853 and Radau independently located the root within $6\times10^{-13}$ in $r$ using the same background. Exponential midpoint at 2048 and 4096 cells located it within $9.7\times10^{-6}$ and $2.5\times10^{-6}$ of the adaptive result. The bracket and all values are in [receipt.json](receipt.json).

## Reproduce

From the repository root, run with Python 3.12, NumPy, SciPy, and Matplotlib.

```sh
python -B research/stewards_validation/cubic-boundary-gain/audit.py \
  papers/cubic-boundary-response research/stewards_validation/cubic-boundary-gain/receipt.json
python -B research/stewards_validation/cubic-boundary-gain/plot.py
```

The numerical scan took approximately 12 seconds on the MacBook Pro. No GPU or paid compute was used.
