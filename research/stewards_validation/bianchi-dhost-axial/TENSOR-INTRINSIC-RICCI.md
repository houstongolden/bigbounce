# An intrinsic curvature harmonic survives the metric antinode cancellation

The outgoing scalar-clock slice has a nonzero cubic third harmonic in the difference of its two transverse Ricci eigenvalues. At incoming $K/|H|=0.50$, the coefficient is **4.3730 × 10⁻⁶** in units of twice the squared proper wavenumber, at the incoming phase that maximizes the parent metric correction. The largest spatial curvature correction is **5.5750 × 10⁻⁶** at $kz/\pi=0.31761$. Its magnitude is **2.70×** the curvature at the antinode for that same phase. [Parent metric calculation](TENSOR-SPATIAL-ENVELOPE.md) · [Case 1 action](https://arxiv.org/html/2002.08269v2#S3.SS1)

![Cubic transverse Ricci difference and metric waveforms at the largest sampled wavenumber. The panels use separate vertical scales.](tensor-intrinsic-ricci.png)

## Geometric definition and expansion

Take the slice at the same outgoing scalar field value as the parent calculation. Keep the labels of the two transverse Killing directions. Let $s$ be proper axial distance from the labeled reflection plane, $L$ the proper wavelength there, and $u=2\pi s/L$. Those relations fix the slice and comparison points when axial coordinates are relabeled. The sign of the splitting reverses if the transverse axes are exchanged.

The transverse log warp factors are $p_x=p_0+\zeta+t$ and $p_y=p_0+\zeta-t$. With proper axial distance as the third coordinate, the mixed Ricci eigenvalues are $R^i{}_i=-\partial_s^2 p_i-(\partial_s p_i)\partial_s(p_x+p_y)$ for $i=x,y$. Subtracting them and normalizing by the actual proper wavelength gives
$$
\frac{R^x{}_x-R^y{}_y}{2(2\pi/L)^2}=-t_{uu}-2\zeta_u t_u.
$$
Insert $t=\varepsilon A\cos u+\varepsilon^3[a_1\cos u+a_3\cos(3u)]$ and $\zeta=\varepsilon^2 Z\cos(2u)$ from the coupled calculation. The cubic coefficients at $k$ and $3k$ are $a_1-2AZ$ and $9a_3+2AZ$. The $9$ comes from the second axial derivative of the third harmonic. The product of gradients adds $-2AZ$ at $k$ and $+2AZ$ at $3k$. Normalizing by the unperturbed wavelength instead adds $-2\eta_0 A$ to the fundamental, where $\eta_0$ is the outgoing homogeneous axial log-scale coefficient. The third harmonic is the same for both normalizations. A cubic reparameterization of the common incoming amplitude also changes only the cubic fundamental, because the linear profile is proportional to $\cos u$.

## What survives the choice of observable

| Incoming phase at $K/|H|=0.50$ | Normalized cubic third harmonic | Maximum magnitude across the outgoing slice | Cubic coefficient at the antinode |
| --- | ---: | ---: | ---: |
| Zero incoming linear velocity | $4.1209\times10^{-10}$ | $8.3060\times10^{-10}$ | $8.3060\times10^{-10}$ |
| Phase of largest metric correction | $4.3730\times10^{-6}$ | $5.5750\times10^{-6}$ | $2.0675\times10^{-6}$ |

At zero incoming velocity, normalizing by the unperturbed wavelength gives an antinode coefficient of about $4.2\times10^{-15}$. The third harmonic remains $4.1209\times10^{-10}$. An antinode value is sensitive to both the observable and its normalization. The parent **1,590×** comparison used the metric field and independently maximized over incoming phase. Here the curvature comparison uses the same one phase at two spatial locations. We evaluated two incoming phases for each of four wavenumbers. A curvature maximum over all incoming phases remains unmeasured.

DOP853 and Radau agreed to $7.9\times10^{-19}$ across the cubic curvature coefficients. Direct evaluation of the warped metric with a nonuniform axial coordinate agreed at equal proper phase within $1.2\times10^{-16}$ in the normalized full curvature. Codex/Astra independently derived the curvature splitting and checked its normalization and coordinate scope. This observable pertains to the fixed-polarization standing wave at the specified clock slice and initial data. A physical incoming vacuum and linkage to measured observations remain open. [Numerical records](tensor-intrinsic-ricci.json)

## Reproduce on CPU

Python 3.14.4 with NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2 on the Pro. The direct metric calculation compares the cubic expansion with the truncated exponential metric at an auxiliary amplitude of $0.25$ to keep roundoff below the small curvature coefficients. This amplitude is used for the algebra and coordinate replay.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_intrinsic_ricci.py > intrinsic-replay.json
cmp tensor-intrinsic-ricci.json intrinsic-replay.json
python -B plot_tensor_intrinsic_ricci.py
```
