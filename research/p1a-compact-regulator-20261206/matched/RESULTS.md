# Matching the massless Paper 1A scalar loop across regulators

At a common massless scalar-loop normalization, three standard Euclidean
prescriptions give the same attractive threshold. Their massive kernels
still differ in a strict order, and so do their positive-coupling test
roots. The repulsive Paper 1A coefficient gives only zero mass in this
homogeneous real scalar ansatz for each prescription.

## Normalization and prescription

Measure $y=M^2/\Lambda_0^2$ relative to the sharp reference cutoff
$\Lambda_0$. The gap equation for nonzero $M$ is $1=gK(y)$ with
$g=G_s N\Lambda_0^2/(2\pi^2)$. In dimensionless proper time $s$, each
kernel is the integral of $\exp(-ys)$ against its density on $(0,\infty)$:

$$
h(s)=\frac{1-(1+s)e^{-s}}{s^2},\qquad
t(s)=\frac{\mathbf{1}_{s\ge1}}{s^2},\qquad
v(s)=\frac{(1-e^{-as})^2}{s^2},\qquad a=\frac1{2\log 2}.
$$

The sharp density comes from integrating $x e^{-sx}$ over $0\le x\le1$.
Proper time keeps $s\ge1$. The two-subtraction Pauli–Villars prescription
has coefficients $(1,-2,1)$ on squared-mass shifts $(0,a,2a)\Lambda_0^2$.
Its regulator density is nonnegative after the subtraction terms combine.
Integration by parts gives $\int_0^\infty v(s)\mathrm{d}s=2a\log 2$.
The sharp and proper-time densities also integrate to one. Each critical
positive coupling is therefore $2\pi^2/(N\Lambda_0^2)$.

## Strict ordering at nonzero mass

The difference $h-t$ is positive below $s=1$ and negative above it.
For $v-h$, multiply by the positive factor $s^2 e^{as}$ and write
$b=1-a$, $c=2a-1$. The sign is the sign of

$$
F(s)=(1+s)e^{-bs}+e^{-as}-2,\qquad
D(s)=e^{bs}F'(s)=a-bs-ae^{-cs}.
$$

Here $D(0)=0$, $D'(0)=2a^2-1\gt0$, $D''(s)=-ac^2e^{-cs}\lt0$, and
$D(s)$ eventually tends to minus infinity. Thus $F$ rises from zero,
then decreases to $-2$, and crosses zero exactly once at positive $s$.
The density difference $v-h$ consequently starts positive and ends negative.
For either difference $\Delta(s)$, let $S$ be its crossing. The integral of
$\Delta$ is zero. For $y\gt0$, subtracting the constant $e^{-yS}$ from
the Laplace weight makes the integrand
$\Delta(s)(e^{-ys}-e^{-yS})$ positive away from the crossing. Therefore

$$
K_{\rm PV}(y)\gt K_{\rm sharp}(y)\gt K_{\rm PT}(y)\quad(y\gt0).
$$

Each kernel is positive, strictly decreasing from one to zero, and produces
one positive mass magnitude for $g\gt1$. At any such fixed attractive $g$,
the Pauli–Villars control mass exceeds the sharp one, which exceeds the
proper-time one. The formal negative Einstein–Cartan coefficient remains
negative in this normalization, and none of these kernels permits a nonzero
real scalar gap with it.

## Numerical controls and interpretation

At the artificially positive $g=27/(4\pi)$, the computed $M/\Lambda_0$
values are **0.551454** for proper time, **0.683420** for sharp cutoff,
and **0.690296** for the two-subtraction Pauli–Villars prescription. The
maximum disagreement between the closed Pauli–Villars momentum integral
and independent Laplace quadrature was $2.20\times10^{-14}$ across ten
mass values. Codex/Astra independently checked the single-crossing proof.

The one-number matching condition fixes the massless kernel only. The
proper-time and Pauli–Villars prescriptions do not impose hard momentum
support. Their use here is a formal comparison, with no controlled
trans-Planckian interpretation. The ordering concerns the stated
vacuum scalar ansatz. Axial or inhomogeneous order, matched physical
observables, and fully renormalized stress remain separate problems.
[Kohyama, Kimura and Inagaki’s comparison of NJL regularizations and fitted observables](https://arxiv.org/abs/1601.02411)

The [compact-support comparison](../RESULTS.md) uses a different matching
condition: the same hard Euclidean support. Run the present comparison from
this directory with Python 3, executing compare.py and comparing stdout to
result.json. The script uses the archived quadrature helper in the parent
directory. No GPU or reserved data was used.
