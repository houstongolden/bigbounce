# A near-isotropic average can hide large directional spectator power

For the same homogeneous Bianchi I contraction used in the
[arbitrary-direction crossing calculation](https://github.com/houstongolden/bigbounce/pull/12),
a minimally coupled massless spectator has a near-isotropic angular mean
at the 1% final shear cap. At the longest tested wavelength, power is
1.217 times the isotropic reference across the shear axis and 0.669 times
it along the axis. The angular mean is 0.997 times the reference.

The background has (w=-0.0029), (r_0=10^{-22}),
(r_f=0.01), and (q=(-1,-1,2)). The same pre-bounce fluid density at
the same mean scale factor defines the isotropic comparator.
Here (K_f/h_{mathrm{iso},f}) uses the physical mode wavenumber on the
final slice and the isotropic reference Hubble magnitude. All directions
in each row have the same final physical wavenumber. The angular
measure is uniform over physical wavevector directions in the final
orthonormal frame.

| (K_f/h_{mathrm{iso},f}) | Transverse power ratio | Axial power ratio | Angular mean ratio | Quadrupole / monopole |
| ---: | ---: | ---: | ---: | ---: |
| 0.05 | 1.21694 | 0.66929 | 0.99690 | −0.38591 |
| 0.10 | 1.21067 | 0.67825 | 0.99699 | −0.37505 |
| 0.25 | 1.17491 | 0.72975 | 0.99752 | −0.31284 |
| 0.50 | 1.10790 | 0.82746 | 0.99853 | −0.19582 |

![Axial and transverse power ratios, angular mean, and quadrupole for four matched final wavelengths.](spectator-transfer.png)

The lowest-wavenumber axial and transverse powers have terminal logarithmic
growth rates (dln P/dN=2.987) and 2.990. Both powers are increasing on this pre-bounce slice. The leading long-mode check predicts
ratios 0.6684 along the axis and 1.2231 across it from the early isotropic
Hankel scaling (lvertchi_k
vert^2propto k^{-2
u}),
(
u=2/(1+3w)-1/2), and the finite directional scale-factor
change between the early regime and the final physical wavelength
comparison. The fully evolved values at (K_f/h_{mathrm{iso},f}=0.05)
agree with that approximation to within 0.0062 in the power ratio.
The finite-wavelength calculation matters progressively more toward
(K_f/h_{mathrm{iso},f}=0.5).

## Equations and controls

With (N=ln(a_0/a)), (h=lvert H
vert), and
(K^2=sum_i k_i^2/a_i^2), the field mode satisfies
[
chi''+left(rac{h'}{h}-3
ight)chi'+rac{K^2}{h^2}chi=0.
]
Primes denote derivatives with respect to (N). The initial data use
(chi=(2a^3K)^{-1/2}) and
(chi'/chi=[3-(ln K)']/2-iK/h).
The diagnostic (-2a^3h,{
m Im}(chi^*chi')=1) tracks canonical
normalization. Set the conserved covector components to
(k_i=a_{i,f}K_fhat d_i) for a unit final physical direction
(hat{oldsymbol d}). At equal (K_f), the dimensionless power ratio
is the ratio of (lvertchi
vert^2) in the common final physical
coordinate normalization. Use (P/P_0=sum_ell g_ell
mathcal P_ell(hat d_z)) to identify the reported (g_2/g_0),
with (P_0) the isotropic reference.

An independent Codex/Astra derivation on the Pro checked the field equation,
adiabatic velocity, Wronskian, wavelength matching and zero linear stress.
Direct field evolution and the volume-rescaled variable (a^{3/2}chi)
differed by less than (7	imes10^{-9}) in the reported power ratios.
The isotropic reference also matches the exact finite-initial-state Hankel
solution. Beginning the adiabatic initialization two contraction e-folds
earlier changes the reported ratios by at most (1.3	imes10^{-5}).

A constant background spectator with zero potential has no linear stress
perturbation. This result therefore tests the evolving spectator field on
the chosen geometry. A prediction for the observable curvature spectrum
requires matter–metric coupling and a physical conversion and matching
prescription. The general Bianchi I perturbation variables and their
couplings are described by [Pereira, Pitrou and Uzan](https://arxiv.org/abs/0707.0736).
Adiabatic scalar initial conditions in anisotropic backgrounds have
additional state choices, discussed by [Kim and Minamitsuji](https://arxiv.org/abs/1002.1361).

## A specified matter action for the coupled follow-up

A canonical dominant scalar can realize this constant-(w) background
exactly along the declared trajectory. Set
(dotarphi^2=(1+w)
ho) and (V=(1-w)
ho/2).
Writing (z=operatorname{asinh}(1/sqrt r)) gives
[
arphi(N)-arphi(0)=
rac{2M_{
m Pl}sqrt{3(1+w)}}{3(1-w)}(z_0-z),
qquad
V(arphi)=V_f
left(rac{sinh z(arphi)}{sinh z_f}
ight)^{-2(1+w)/(1-w)} .
]
Indeed (arphi'/M_{
m Pl}=sqrt{3(1+w)/(1+r)}), so
(arphi''+(h'/h-3)arphi'=-3(1-w)arphi'/2) and
(V_arphi/h^2=3(1-w)arphi'/2).
This fixes a positive kinetic term and unit matter sound speed for
the pre-bounce coupled calculation. It leaves the bounce mechanism open.

## Reproduction

Python with NumPy and SciPy runs the [solver](spectator_transfer.py) and
regenerates the [machine-readable result](result.json). Matplotlib
regenerates the figure. The byte-for-byte replay used Python 3.12.12,
NumPy 2.5.5, and SciPy 1.18.1 on the Pro.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B spectator_transfer.py > replay.json
cmp result.json replay.json
python3 -B plot_transfer.py
```
