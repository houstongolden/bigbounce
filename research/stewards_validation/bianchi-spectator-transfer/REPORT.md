# A near-isotropic average can hide large directional spectator power

For the same homogeneous Bianchi I contraction used in the
[arbitrary-direction crossing calculation](https://github.com/houstongolden/bigbounce/pull/12),
a minimally coupled massless spectator has a near-isotropic angular mean
at the 1% final shear cap. At the longest tested wavelength, power is
1.217 times the isotropic reference across the shear axis and 0.669 times
it along the axis. The angular mean is 0.997 times the reference.

The background has $w=-0.0029$, $r_0=10^{-22}$, $r_f=0.01$, and
$q=(-1,-1,2)$. The same pre-bounce fluid density at the same mean scale
factor defines the isotropic comparator. Here $K_f/h_{\mathrm{iso},f}$
uses the physical mode wavenumber on the final slice and the isotropic
reference Hubble magnitude. All directions in each row have the same
final physical wavenumber. Angular measure is uniform over physical
wavevector directions in the final orthonormal frame.

| $K_f/h_{\mathrm{iso},f}$ | Transverse power ratio | Axial power ratio | Angular mean ratio | Quadrupole / monopole |
| ---: | ---: | ---: | ---: | ---: |
| 0.05 | 1.21694 | 0.66929 | 0.99690 | −0.38591 |
| 0.10 | 1.21067 | 0.67825 | 0.99699 | −0.37505 |
| 0.25 | 1.17491 | 0.72975 | 0.99752 | −0.31284 |
| 0.50 | 1.10790 | 0.82746 | 0.99853 | −0.19582 |

![Axial and transverse power ratios and the angular mean at four matched final wavelengths.](spectator-transfer.png)

The lowest-wavenumber axial and transverse powers have terminal logarithmic
growth rates $d\ln P/dN=2.987$ and 2.990. Both powers are increasing on
this pre-bounce slice. A leading long-mode check starts from the early
isotropic Hankel scaling $\lvert\chi_k\rvert^2\propto k^{-2\nu}$ with
$\nu=2/(1+3w)-1/2$. It maps the finite directional scale-factor change
into the final physical wavelength comparison and predicts power ratios
of 0.6684 along the axis and 1.2231 across it. The evolved values at
$K_f/h_{\mathrm{iso},f}=0.05$ agree to within 0.0062 in the ratio.
The finite-wavelength calculation matters progressively more toward
$K_f/h_{\mathrm{iso},f}=0.5$.

## Equations and controls

With $N=\ln(a_0/a)$, $h=\lvert H\rvert$, and
$K^2=\sum_i k_i^2/a_i^2$, the field mode satisfies

$$
\chi''+\left(\frac{h'}{h}-3\right)\chi'+\frac{K^2}{h^2}\chi=0.
$$

Primes denote derivatives with respect to $N$. The initial data use
$\chi=(2a^3K)^{-1/2}$ and $\chi'/\chi=[3-(\ln K)']/2-iK/h$.
The diagnostic $-2a^3h\,{\rm Im}(\chi^*\chi')=1$ tracks canonical
normalization. Set the conserved covector components to
$k_i=a_{i,f}K_f\hat d_i$ for a unit final physical direction
$\hat{\boldsymbol d}$. At equal $K_f$, the dimensionless power ratio
is the ratio of $\lvert\chi\rvert^2$ in the common final physical
coordinate normalization. Expand
$P/P_{\mathrm{iso}}=\sum_\ell g_\ell\mathcal P_\ell(\hat d_z)$
to identify the reported $g_2/g_0$.

An independent Codex/Astra derivation on the Pro checked the field equation,
adiabatic velocity, Wronskian, wavelength matching and zero linear stress.
Direct field evolution and evolution of $a^{3/2}\chi$ differed by less
than $7\times10^{-9}$ in the reported power ratios. The isotropic reference
also matches the exact finite-initial-state Hankel solution. Starting
the adiabatic state two contraction e-folds earlier changes the reported
ratios by at most $1.3\times10^{-5}$.

A constant background spectator with zero potential has no linear stress
perturbation. This result tests the evolving spectator field on the chosen
geometry. Observable curvature requires matter–metric coupling and a
physical conversion and matching prescription. [Pereira, Pitrou and Uzan](https://arxiv.org/abs/0707.0736) · [Kim and Minamitsuji](https://arxiv.org/abs/1002.1361)

## A specified matter action for the coupled follow-up

A canonical dominant scalar can realize this constant-$w$ background
exactly along the declared trajectory. Set $\dot\varphi^2=(1+w)\rho$
and $V=(1-w)\rho/2$. With $z=\operatorname{asinh}(1/\sqrt r)$,

$$
\varphi(N)-\varphi(0)=
\frac{2M_{\rm Pl}\sqrt{3(1+w)}}{3(1-w)}(z_0-z),
\qquad
V(\varphi)=V_f
\left(\frac{\sinh z(\varphi)}{\sinh z_f}\right)^{-2(1+w)/(1-w)} .
$$

Then $\varphi'/M_{\rm Pl}=\sqrt{3(1+w)/(1+r)}$ and
$\varphi''+(h'/h-3)\varphi'=-3(1-w)\varphi'/2$ while
$V_\varphi/h^2=3(1-w)\varphi'/2$. This fixes a positive kinetic term
and unit matter sound speed for the pre-bounce coupled calculation.
The bounce mechanism remains open.

## Reproduction

Use the [solver](spectator_transfer.py) to regenerate the
[machine-readable result](result.json). The byte-for-byte replay used
Python 3.12.12, NumPy 2.5.5 and SciPy 1.18.1 on the Pro. Matplotlib
regenerates the figure.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B spectator_transfer.py > replay.json
    cmp result.json replay.json
    python3 -B plot_transfer.py
