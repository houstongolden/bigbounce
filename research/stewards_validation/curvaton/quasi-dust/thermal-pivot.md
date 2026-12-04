# Matching the CMB pivot through a conditional radiation history

For thermalization at $t_R=1000t_B$, the physical pivot $k_*=0.05\,\mathrm{Mpc}^{-1}$ maps to $k_*t_B/a_B=3.4283\times10^{-24}$. Matching the observed scalar amplitude requires $\rho_c=5.8927\times10^{-14}m_{\rm Pl}^4$. The pivot remains far outside the Hubble radius at thermalization. This example uses the [quasi-dust transfer](README.md) and the [continuous-decay branch](../continuous_decay.py). It determines $t_B$ from the effective homogeneous density and introduces no identification with the independent dust-endpoint length $L_0$.

## Matching the background and the mode

Set $a_0=1$, $M=(8\pi G)^{-1/2}$, $m_{\rm Pl}=\sqrt{8\pi}M$, $p=2/[3(1+w)]$ and $w=-0.0028995564$. At $x=t_R/t_B$ let $A=(1+x^2)^{p/2}$, $\rho_R=\rho_c/(1+x^2)$ and $H_R=px/[(1+x^2)t_B]$, with $t_B=2M/[(1+w)\sqrt{3\rho_c}]$. Thermalize the dominant component instantaneously at fixed $a_R$, total density and $H_R$. Use the same effective Friedmann relation on the radiation side. Bookkeep a homogeneous frozen component $V=m^2(0.02M)^2/2$ at matching and put $\rho_b=\rho_R-V$ in radiation. The frozen fraction at matching is below $9\times10^{-15}$ in all examples. Treat the spectator fluctuation as massless until sudden oscillation at $H\simeq m$; this last approximation is part of the benchmark.

The scale factor at thermalization follows from bath entropy conservation apart from the subsequent curvaton entropy release $D$:

$$
T_R=(30\rho_b/\pi^2g_*)^{1/4},\quad
a_R=\frac{T_{\gamma0}}{T_R}\left(\frac{g_{s0}}{g_{sR}D}\right)^{1/3},\quad
a_B=a_R/A,\quad \kappa_*=\frac{k_*t_B A}{a_R}.
$$

Use $g_*=g_{sR}=106.75$, $g_{s0}=43/11$, $T_{\gamma0}=2.72548$ K, $M=2.435\times10^{18}$ GeV. Multiplying $0.05/\mathrm{Mpc}$ by $\hbar c$ gives $3.19747\times10^{-40}$ GeV, with no extra $2\pi$. On the oscillation slice the radiation fraction is $f=1-0.02^2/6$. With $N=\log(a/a_{\rm osc})$, the decay solver gives $D=[(\rho_r a^4)_{\rm final}/(\rho_r a^4)_{\rm osc}]^{3/4}=2.48645$. Late entropy injection therefore decreases the inferred $a_R$ at fixed $T_R$. The [existing scale-mapping calculation](../scale-mapping/scale_mapping.py) supplies unit conversions and thermal constants only.

Continuity of the spectator and its canonical momentum $a^3\dot{\delta\sigma}$ retains the decaying radiation mode. Write $Y=a_{\rm osc}/a_R=[\rho_b/(3M^2m^2 f)]^{1/4}$ and $h_b=\sqrt{\rho_b/(3M^2)}$. In units $t_B/a_B^3$, the conserved-momentum integral through oscillation is

$$
I_{\rm osc}=\int_{-\infty}^{x}(1+s^2)^{-3p/2}\,ds+
\frac{1}{A^3t_Bh_b}\int_{1/Y}^{1}
\frac{dz}{\sqrt{[1+V/(\rho_bz^4)][1-(\rho_bz^4+V)/\rho_c]}} .
$$

Here $z=a_R/a$. Immediately after the transition $H^2=(\rho_bz^4+V)[1-(\rho_bz^4+V)/\rho_c]/(3M^2)$; at $z=1$ this reproduces the contracting-model expression for the **expanding** $H_R$. In the classical pure-radiation limit the second integral reduces to $1-1/Y$. Let $J$ denote the unbroken quasi-dust momentum integral in the previous derivation. Solve the following scalar equation in $\log\rho_c$, recomputing $a_R,\kappa_*,I_{\rm osc}$ at every trial:

$$
2.09890\times10^{-9}=
\left[20.42481\,\frac{C(w)}{M t_B}\,\kappa_*^{(n_s-1)/2}\,
\frac{I_{\rm osc}}{J}\right]^2 .
$$

| $t_R/t_B$ | $T_R$ (GeV) | $\kappa_*$ | $k_*/(a_R H_R)$ | $I_{\rm osc}/J$ | $\rho_c/m_{\rm Pl}^4$ |
|---:|---:|---:|---:|---:|---:|
| 100 | $2.461\times10^{14}$ | $2.335\times10^{-24}$ | $1.61\times10^{-23}$ | 1.001559 | $5.7975\times10^{-14}$ |
| 1000 | $7.813\times10^{13}$ | $3.428\times10^{-24}$ | $5.06\times10^{-23}$ | 1.000153 | $5.8927\times10^{-14}$ |
| 10000 | $2.479\times10^{13}$ | $5.037\times10^{-24}$ | $1.59\times10^{-22}$ | 1.000015 | $5.9745\times10^{-14}$ |

## Oscillation and decay hierarchy

Choose $m=10^4$ GeV and $\Gamma/m=1.92469336\times10^{-9}$. The latest transition still has $H_R=8.64\times10^8$ GeV. The implied $T_{\rm osc}=8.44\times10^{10}$ GeV and $T(H=\Gamma)=3.22\times10^6$ GeV are both above the electroweak scale. At $N=13$, $T=2.58\times10^5$ GeV and $\rho_\sigma/\rho_r<2\times10^{-44}$, justifying constant hot degrees of freedom through the modeled entropy injection. Later Standard Model entropy changes enter via $g_{s0}$. The residual perturbation velocity at oscillation obeys $|\dot{\delta\sigma}/(m\delta\sigma)|<1.6\times10^{-6}$ under the matched massless evolution. The quoted bound evaluates the conserved momentum on the oscillation slice; it does not integrate a smooth mass turn-on.

These are conditional pivot and density values. They require an instantaneous homogeneous transition, the specified entropy history, a sufficiently long quasi-dust vacuum phase, and the sudden-onset single-source decay response. A dynamical onset could alter the field amplitude, its phase and the conversion derivative. No perturbation action for the dominant bounce matter, reheating mechanism, or shear stability is established. [Reproduction script](thermal_pivot.py) · [Numerical receipt](thermal-pivot-results.json)
