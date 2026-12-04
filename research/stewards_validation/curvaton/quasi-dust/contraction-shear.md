# Contraction duration and homogeneous shear for the thermal pivot

For the [conditional thermal history](thermal-pivot.md) with $t_R/t_B=1000$, the CMB pivot exits the contracting Hubble radius **106.65 scale-factor e-folds** before $t=-10t_B$. Starting its canonical vacuum evolution ten or one hundred times inside the Hubble radius requires **111.30 or 115.94 e-folds**, respectively, if quasi-dust contraction is uninterrupted. At the latter starting time the homogeneous shear-to-dominant-density ratio must be at most **$3.16\times10^{-154}$** to stay at or below 1% at the specified endpoint.

Let $x=|t|/t_B$, $p=2/[3(1+w)]$, and $\kappa_*=k_*t_B/a_B=3.42827072\times10^{-24}$, with $w=-0.0028995564$. On the far contracting branch the exact Hubble ratio and contraction to the endpoint are

$$
R=\frac{k_*}{a|H|}=\frac{\kappa_*}{p}\frac{(1+x^2)^{1-p/2}}{x},
\qquad N=\ln\frac{a_i}{a_{-10}}=\frac p2\ln\frac{1+x_i^2}{101}.
$$

The power-law approximation gives $x_i\simeq(Rp/\kappa_*)^{1/(1-p)}$. Each extra decade inside the Hubble radius costs $p\ln 10/(1-p)=4.64558$ more e-folds before exit. $R=1$ labels exit; $R=10,100$ are candidate initialization depths, not tests of vacuum preparation physics. In the asymptotic power-law solution $k|\eta|\simeq[p/(1-p)]R$.

| Initial $R$ | $\log_{10}(|t_i|/t_B)$ | Contraction to $-10t_B$ (e-folds) | $\log_{10}(f_{\sigma,-10}/f_{\sigma,i})$ | Maximum $f_{\sigma,i}$ |
|---:|---:|---:|---:|---:|
| 1 | 70.2790 | 106.6532 | 139.3596 | $4.370\times10^{-142}$ |
| 10 | 73.2966 | 111.2987 | 145.4298 | $3.717\times10^{-148}$ |
| 100 | 76.3141 | 115.9443 | 151.5000 | $3.163\times10^{-154}$ |

Here $f_\sigma=\rho_{\rm shear}/\rho_{\rm dominant}$, distinct from a curvaton power fraction. In perturbative Bianchi I with vanishing anisotropic stress, the GR shear tensor decays as $a^{-3}$ in expansion, so its effective density scales as $a^{-6}$. The chosen dominant density scales as $a^{-3(1+w)}$. During contraction the ratio therefore grows by $\exp[3(1-w)N]$, and $f_{\sigma,i}\le0.01\exp[-3(1-w)N]$. The endpoint has $\rho_{\rm dominant}/\rho_c=1/101$. No anisotropic evolution through the bounce is assumed.

The shear-growth law and the motivation for an ekpyrotic phase are established in the matter-bounce literature. A $w>1$ contracting phase suppresses the shear fraction; its location relative to pivot exit matters. A changed expansion or entropy history also changes $\kappa_*$ and requires recalculating the crossing times. These are deterministic conditions on an unsourced homogeneous component of one background history. Assigning probabilities to initial shear would require a measure. The [finite-band induced vector calculation](../scale-mapping/README.md) instead concerns perturbations sourced by scalar modes and has a separate normalization. [Cai, Easson & Brandenberger (2012)](https://doi.org/10.1088/1475-7516/2012/08/020)

[Run the standard-library check](contraction_shear.py) with Python 3. It solves the exact Hubble-ratio equation in logarithmic time, verifies the independent power-law inversion, and checks growth directly from the endpoint density ratio. [Numerical receipt](contraction-shear-results.json)
