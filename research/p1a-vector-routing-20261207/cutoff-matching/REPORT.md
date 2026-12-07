# The massive axial logarithm has a cutoff-dependent finite part

The common-vector subtraction cancels the shared quadratic term in each
canonical scheme. A massive Dirac field then gives the same logarithmic
coefficient in a fixed Euclidean four-ball and a fixed spatial three-ball with
the entire frequency line. Equal numerical cutoffs still differ by a finite
mass-dependent contribution. The subtraction therefore leaves a definite
matching task for the quadratic auxiliary-field term.

## Spatial cutoff

Use the real constant spatial shifts and log determinant convention of the
[four-ball control](../massive-response/REPORT.md). With
$E=\sqrt{\mathbf p^2+m^2}$ and $x=\Lambda/m$ for $m>0$,

$$
\int_\mathbb R\frac{dp_4}{2\pi}\frac{1}{(p_4^2+E^2)^2}=\frac{1}{4E^3}.
$$

The pointwise log determinant Hessian difference
$-8m^2\delta_{ij}/(p_4^2+E^2)^2$ therefore integrates to

$$
\Delta H^{(3)}_{ij}
=-\frac{m^2}{\pi^2}
\left[\operatorname{arsinh}x-\frac{x}{\sqrt{1+x^2}}\right]\delta_{ij}.
$$

Here $\Delta H=H_A-H_V$. The spatial vector term alone has
$H^{(3)}_{V,ij}=\Lambda^3\delta_{ij}/[3\pi^2\sqrt{\Lambda^2+m^2}]$.
It follows from the boundary integral of the Hessian of $2E$ in the
three-ball.

## Matching at large cutoff

The four-ball difference, in the same units, has bracket
$\tfrac12[\log(1+x^2)-x^2/(1+x^2)]$. At large $x$, the spatial bracket
is $\log(2x)-1+O(x^{-2})$ and the four-ball bracket is
$\log x-\tfrac12+O(x^{-2})$. Thus at equal cutoff the difference between
schemes tends to $-m^2(\log 2-\tfrac12)\delta_{ij}/\pi^2$. Under these
two specific prescriptions, $\Lambda_4=2\Lambda_3/\sqrt e$ matches the
asymptotic finite parts. At finite cutoff, power corrections remain.

The log determinant contribution changes sign when inserted as minus the log
determinant in the effective action. These free, infinite-volume Euclidean
calculations leave the renormalized auxiliary-field term and the continuation
to a physical phase to be fixed separately.

## Verification

Codex/Astra independently derived the frequency integral, both differences
and the finite scale conversion. The Pro replay integrated the frequency and
radial kernels directly for seven masses. It also differentiated the spatial
energy integrals numerically at small nonzero shift. The maximum absolute
errors in the dimensionless $\Lambda=1$ calculation were $1.4\times10^{-17}$
for the frequency-integral route and $1.3\times10^{-14}$ for the energy route.
The JSON reproduced byte for byte with SciPy 1.18.1.

[Replay script](check.py) · [Numeric results](result.json)
