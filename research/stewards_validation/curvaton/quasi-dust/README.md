# A red quasi-dust spectrum changes the absolute bounce-density inference

The contracting vacuum gives a plateau field RMS per logarithmic wavenumber of (C(w)(k t_B/a_B)^{(n_s-1)/2}/t_B). For (n_s=0.9649), (C=0.1649281). The small red tilt makes the inferred critical density depend on where the observed pivot falls relative to the bounce scale. With identical canonical pumps for the two tensors and the spectator, the tensor-to-scalar ratio remains independent of that mapping under scale-independent, undamped single-source conversion.

## Vacuum normalization and propagation

Let (M=(8\pi G)^{-1/2}), (m_{\rm Pl}=G^{-1/2}), (p=2/[3(1+w)]), (q=p/(1-p)), and (a=a_B[1+(t/t_B)^2]^{p/2}). Here (1/3<p<1): the momentum integral converges and the contracting conformal past is infinite. Far before the bounce, (a=A|\eta|^q) with (A=a_B[(1-p)a_B/t_B]^q). For the minimally coupled massless spectator, (v=a\delta\sigma) has Hankel index (\nu=q-1/2). The incoming positive-frequency mode is (v=\sqrt{\pi|\eta|}\,H_\nu^{(1)}(k|\eta|)/2), up to a constant phase. It tends to a vacuum amplitude (1/\sqrt{2k}).

The leading small-argument term has modulus (2^{\nu-1}\Gamma(\nu) k^{-\nu}|\eta|^{1/2-\nu}/\sqrt\pi). It fixes the growing mode's conserved momentum ( |\Pi|=|a^2\delta\sigma'|=2\nu A\,2^{\nu-1}\Gamma(\nu)k^{-\nu}/\sqrt\pi ). The late constant mode is this momentum times the full zero-wavenumber integral:

$$
\int_{-\infty}^{\infty}\frac{dt}{a^3}=\frac{t_B}{a_B^3}J(p),\qquad
J(p)=\frac{\sqrt\pi\,\Gamma[(3p-1)/2]}{\Gamma(3p/2)}.
$$

Define (\kappa=k t_B/a_B). Including the Fourier factor (k^{3/2}/(\sqrt2\pi)), the long-wave plateau is

$$
\sqrt{\Delta^2_\sigma}=\frac{C(w)}{t_B}\kappa^{3/2-\nu},\qquad
C(w)=\frac{2^\nu\Gamma(\nu+1)(1-p)^q J(p)}{\sqrt2\,\pi^{3/2}}.
$$

Take the long-wave limit before late-time re-entry. At (w=0), (p=2/3,q=2,\nu=3/2,J=\pi), giving exactly (C=1/6). The prior [dust benchmark](../vector-source/dust-bounce-transfer.md) fixes the same vacuum convention.

## Which results need the pivot mapping?

For scale-independent conversion, (n_s-1=n_T=3-2\nu=12w/(1+3w)). Planck TT,TE,EE+lowE+lensing gives (n_s=0.9649\pm0.0042); exact inversion yields (w=-0.002900), with mapped 68% endpoints ([-0.003243,-0.002555]). This infers a model parameter from the tilt. A3M already identified this relation and tilt-matched value; the calculation here extends the dust benchmark's absolute normalization. [Planck VI](https://doi.org/10.1051/0004-6361/201833910) · [A3M manuscript, tilt discussion](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/research/track_a3_multichannel/paper/main.tex#L1077)

For the effective Friedmann background, (t_B^2=4M^2/[3(1+w)^2\rho_c]). Set (s=\sigma/M). For a conditional unit field transfer and a single Gaussian source with (N_s=20.42481), enforce (A_s=N_s^2\Delta_s^2=2.09890\times10^{-9}). For Einstein–Hilbert tensor modes with polarization contraction 2 per helicity, summing and contracting both gives (\mathcal P_T=8\Delta_s^2). If the tensor plateau is conserved, BK18's (r_{0.05}<0.036) gives the separate upper bound below using the observed scalar amplitude at that pivot. All densities are in unreduced (m_{\rm Pl}^4). [Decay derivative](../vector-source/pivot-matching.md) · [BK18](https://arxiv.org/abs/2110.00483)

| Assumed pivot (\kappa_*) | Density matching scalar amplitude | Tensor upper bound (BK18 95%) |
|---:|---:|---:|
| 0.01 | 3.34 × 10⁻¹³ | 6.27 × 10⁻¹³ |
| 10⁻⁴ | 2.84 × 10⁻¹³ | 5.34 × 10⁻¹³ |
| 10⁻⁸ | 2.06 × 10⁻¹³ | 3.86 × 10⁻¹³ |
| 10⁻²⁰ | 7.80 × 10⁻¹⁴ | 1.46 × 10⁻¹³ |

These are leading long-wave estimates. At fixed (A_s,w), both densities scale as (\kappa_*^{1-n_s}); the ratio (r=8/N_s^2=0.01918) in the scalar-matched branch cancels the common normalization and tilt. With separate, linear plateau transfers (G_T,G_\sigma), that ratio gains (|G_T/G_\sigma|^2); scale dependence can also change the tilt. Relating (k_*=0.05\,{\rm Mpc}^{-1}) to (\kappa_*) requires expansion between bounce and today as well as (t_B). The table assigns no reheating history. Very small pivots require the chosen constant-(w) contracting phase and vacuum prescription to extend to horizon exit for those modes.

The homogeneous negative (w) specifies the metric. A strictly barotropic adiabatic fluid with constant negative (w) has (c_s^2=dp/d\rho=w<0), giving a gradient instability rather than an oscillatory subhorizon vacuum for its own scalar perturbations. A scalar field with suitable potential can have negative background (w) and positive rest-frame sound speed; consistent bounce dynamics, stability and backreaction still require specification. The test spectator here has its own canonical sound speed of one.

## Numerical checks

[Run the solver](quasi_dust.py) with NumPy and SciPy. It integrates the complex finite-wavenumber Klein–Gordon equation from asymptotic Hankel data, independently of the gamma-function transfer. At (t/t_B=1000), the numerical/analytical same-time amplitude ratios are 0.999236, 0.999915 and 0.999992 for (\kappa=0.003,0.001,0.0003). The last two imply a power slope of −0.03523 versus the asymptotic −0.03510. Earlier initialization plus tighter tolerance preserve the smallest-mode ratio to better than 10⁻⁷. Direct quadrature checks the momentum integral and the dust coefficient is asserted independently. [Numerical receipt](quasi-dust-results.json)
