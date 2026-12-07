# Paper 1A scalar gap with compact momentum profiles

The absence of a nonzero homogeneous real scalar gap extends from the sharp
four-momentum cutoff to any nonnegative weight with the same compact
Euclidean momentum support. This checks the existing mean-field ansatz and
repulsive scalar coefficient. The numerical coupling-to-threshold diagnostic
varies with the profile.

## Fixed-support kernel

Keep the manuscript's normalization and unreduced Planck mass. Write
$N=N_fN_c$, $x=p_E^2/\Lambda^2$, and $y=M^2/\Lambda^2$. The
four-dimensional radial measure gives

$$
I_4(R,M)=\frac{\Lambda^2}{16\pi^2}K_R(y),\qquad
K_R(y)=\int_0^1 \frac{xR(x)}{x+y}\mathrm{d}x.
$$

The prefactor follows from $d^4p_E/(2\pi)^4$, the sphere area $2\pi^2$,
and $p^3\mathrm{d}p=\tfrac12\Lambda^4x\mathrm{d}x$. The condensate in the paper is
$-4NM I_4$ and $M=-2G_s\langle\bar\psi\psi\rangle$. For $M\ne0$ the
equation is

$$
1=\frac{G_s N \Lambda^2}{2\pi^2}K_R(y).
$$

For an integrable nonnegative $R$ with positive integral, $K_R(y)>0$ at
finite $y\gt0$ and is continuous and strictly decreasing. It tends to zero
as $y\to\infty$ and reaches $\int_0^1 R(x)\mathrm{d}x$ as $y\downarrow0$. The
$M=0$ solution remains when $G_s=-3\kappa/16$. An attractive comparison
admits a nonzero mass magnitude precisely when
$G_s\gt2\pi^2/(N\Lambda^2\int_0^1R(x)\mathrm{d}x)$. Equality is the zero-mass
bifurcation. For $0\le R\le1$, the sharp profile maximizes the kernel at
every $y$ and gives the lowest critical coupling at fixed support. Zero
weight admits no nonzero solution.

## Sensitivity at the Planck bookkeeping ceiling

![Signed scalar coefficients and absolute-value diagnostics relative to each profile’s critical attractive coupling](scalar-cutoff-profiles.png)

Keep the same bare scalar coefficient across profiles. At $N=9$ and
$\Lambda=M_{\rm Pl}$, the absolute-value diagnostic becomes
$27K_R(0)/(4\pi)$. The physical scalar coefficient remains negative.

| Radial profile on $0\le x\le1$ | Critical attractive coupling relative to sharp | $\lvert G_s\rvert/G_{\rm crit}$ | $M/\Lambda$ if the scalar sign is artificially reversed |
| --- | ---: | ---: | ---: |
| Sharp $R=1$ | 1 | 2.148592 | 0.683420 |
| Linear $R=1-x$ | 2 | 1.074296 | 0.096220 |
| Quadratic $R=(1-x)^2$ | 3 | 0.716197 | No nonzero root |
| Smooth compact $R=\exp[-x/(1-x)]$ | 2.477378 | 0.867285 | No nonzero root |

All profiles vanish outside the same support. The actual repulsive
scalar case gives no nonzero solution in any row. The smooth profile
extends by zero at $x=1$. Its integral is $1-eE_1(1)$. For the power
profiles $R=(1-x)^p$, the integral is $1/(p+1)$. For $y\gt0$, substituting
$u=1-x$ and doing polynomial division gives

$$
K_{(1-x)^p}(y)
=\frac1{p+1}-y\left[(1+y)^p\log(1+1/y)
-\sum_{k=1}^p\frac{(1+y)^{p-k}}k\right].
$$

## Scope and verification

This changes the weight in the same Euclidean loop while keeping the support
and bare coupling fixed. Each weight defines a specific model prescription.
Matching these effective models to a shared physical observable or running
coupling is a separate calculation. Matrix or sign-changing kernels,
Fierz-complete or exchange-channel flows, finite density, axial order, and
stress-tensor renormalization require separate evidence.

The Pro replayed 27 analytic-versus-quadrature comparisons. They agreed to
within $4.31\times10^{-14}$ absolute kernel units. Positive-coupling roots
are algorithmic controls with their residual checked separately. Codex/Astra
independently derived the normalization, sign, threshold, and power-profile
cases. Grok Bot and Gemini Hydrogen checked the same scalar normalization
and polynomial benchmarks. See [independent checks](INDEPENDENT-CHECKS.md).
The calculation used local CPU and did not access reserved mocks.

The checked source is [Paper 1A, appendix on the regulated scalar gap](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1a_ech_nogo.tex#L4872).
For the distinction between cutoff choice and model fitting, see
[Kohyama and colleagues’ comparison of NJL regularizations](https://hiroshima.repo.nii.ac.jp/record/2007818/files/NuclearPhysicsB_906_524.pdf).

Replay on the same Python platform with:

    python3 evaluate.py > replay.json
    cmp result.json replay.json

Across platforms, use the residual bound to check scientific agreement.
