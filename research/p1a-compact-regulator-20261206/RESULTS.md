# Paper 1A scalar gap with compact momentum profiles

The absence of a nonzero homogeneous real scalar gap extends from the sharp
four-momentum cutoff to any nonnegative weight with the same compact
Euclidean momentum support. This is a check of the existing mean-field
ansatz and repulsive scalar coefficient. The numerical coupling-to-threshold
diagnostic varies with the profile.

## Fixed-support kernel

Keep the manuscript's normalization and unreduced Planck mass. Write
(N=N_fN_c), (x=p_E^2/Lambda^2), and (y=M^2/Lambda^2). The
four-dimensional radial measure gives

[
I_4(R,M)=rac{Lambda^2}{16pi^2}K_R(y),qquad
K_R(y)=int_0^1 rac{x,R(x)}{x+y},dx.
]

The factor follows from (d^4p_E/(2pi)^4), using the sphere area
(2pi^2) and (p^3,dp=	frac12Lambda^4 x,dx).
The condensate in the paper is (-4NM I_4) and
(M=-2G_slanglearpsipsi
angle). For (M
e0) the equation is

[
1=rac{G_s N Lambda^2}{2pi^2}K_R(y).
]

For an integrable nonnegative (R) with positive integral, (K_R(y)>0)
at finite (y>0), is continuous and strictly decreasing, tends to zero
as (y	oinfty), and reaches (int R,dx) as (ydownarrow0).
The (M=0) solution remains when (G_s=-3kappa/16).
An attractive comparison admits a nonzero mass magnitude precisely when
(G_s>2pi^2/(NLambda^2int_0^1R,dx)). Equality is the zero-mass
bifurcation. For (0le Rle1), the sharp profile maximizes the kernel
at every (y) and gives the lowest critical coupling at fixed support.
Zero weight admits no nonzero solution.

## Sensitivity at the Planck bookkeeping ceiling

![Signed scalar coefficients and absolute-value diagnostics relative to each profile’s critical attractive coupling](scalar-cutoff-profiles.png)

Keep the same bare scalar coefficient across profiles. At (N=9) and
(Lambda=M_{
m Pl}), the paper's absolute-value diagnostic becomes
(27K_R(0)/(4pi)), with (G_s) remaining negative.

| Radial profile on (0le xle1) | Critical attractive coupling relative to sharp | (|G_s|/G_{
m crit}) | (M/Lambda) if the scalar sign is artificially reversed |
| --- | ---: | ---: | ---: |
| Sharp (R=1) | 1 | 2.148592 | 0.683420 |
| Linear (R=1-x) | 2 | 1.074296 | 0.096220 |
| Quadratic (R=(1-x)^2) | 3 | 0.716197 | No nonzero root |
| Smooth compact (R=exp[-x/(1-x)]) | 2.477378 | 0.867285 | No nonzero root |

All profiles vanish outside the same support. The actual repulsive
scalar case gives no nonzero solution in any row. The smooth profile
extends by zero at (x=1). Its integral is (1-eE_1(1)). For the power
profiles (R=(1-x)^p), the integral is (1/(p+1)). For (y>0),
substituting (u=1-x) and doing polynomial division gives

[
K_{(1-x)^p}(y)
=rac1{p+1}-yleft[(1+y)^plog(1+1/y)
-sum_{k=1}^prac{(1+y)^{p-k}}k
ight].
]

## Scope and verification

This changes the weight in the same Euclidean loop while keeping the support
and bare coupling fixed. Each weight defines a specific model prescription.
Matching these effective models to a shared physical observable or running
coupling is a separate calculation. Matrix or sign-changing kernels,
Fierz-complete or exchange-channel flows, finite density, axial order,
and stress-tensor renormalization require separate evidence. There is no
general claim of regulator independence, physical gap stability beyond this
ansatz, or global novelty for cutoff-profile comparisons in NJL models.

The Pro replayed 27 analytic-versus-quadrature comparisons, agreeing within
(4.31	imes10^{-14}) absolute kernel units. Positive-coupling roots are
algorithmic controls with their residual checked separately. Codex/Astra
independently derived the normalization, sign, threshold, and power-profile
cases. No GPU, reserved mock, or reviewer vendor API call was used.

The checked source is [Paper 1A, appendix on the regulated scalar gap](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1a_ech_nogo.tex#L4872).
For the distinction between cutoff choice and model fitting, see
[Kohyama, Kimura and Inagaki's comparison of NJL regularizations](https://hiroshima.repo.nii.ac.jp/record/2007818/files/NuclearPhysicsB_906_524.pdf).

Run `python3 evaluate.py > replay.json && cmp result.json replay.json` on the
same Python platform. Scientific agreement across platforms can be checked with
the residual bound rather than exact float serialization.
