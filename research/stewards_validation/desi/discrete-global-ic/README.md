# The DESI global-mean correction depends on footprint and infrared support

For the development QSO mock 1, with modeled fNL = +100, the first measured quadrupole subtraction is **−4,753** at low Galactic latitude and **+5,602** at high latitude in the southern Galactic cap, in (Mpc/h)³. Both use exactly the same 658 Fourier vectors at 0.002 ≤ k < 0.004 h/Mpc. North shows the same sign pattern with different magnitudes. Subtracting a negative term raises the resulting quadrupole. All values below describe the window applied to controlled theory inputs on one development realization.

![First-bin monopole and quadrupole corrections and the separately measured response to a nearly constant wave](mean-response.png)

| Footprint on the 9000 Mpc/h box | P₀ unconstrained at zero | First monopole subtraction | First quadrupole subtraction |
|---|---:|---:|---:|
| North, low latitude | 170,241 | 6,459 | −2,264 |
| North, high latitude | 278,326 | 6,365 | +1,150 |
| South, low latitude | 116,217 | 7,416 | −4,753 |
| South, high latitude | 275,173 | 8,758 | +5,602 |

**The infrared test changes the interpretation.** Doubling the box length at fixed cell size and mask changes the northern low-latitude first-bin monopole subtraction from 6,459 to 12,889 at +100 and from 3,063 to 9,098 at −100. At zero it moves from 598 to 581. The wider box admits longer modeled waves and changes output-shell sampling from 658 to 5,604 vectors. The exact raw zero-row ratios are 2.045, 3.044 and 0.996, respectively. A fit using only the change in this subtraction would omit its cancellation against the raw bandpower. The cross-check below demonstrates that cancellation at the field level.

The independent monopole test puts all 4,476,740 northern low-latitude randoms on a 96³ mesh and measures the same 658 output modes. For six incident directions, exact weighted-mean removal gives a residual response proportional to q² near a uniform input. The rank-one approximation differs by −0.38% in the limiting coefficient and +12.16% at q=0.001 h/Mpc. The coefficient from refining the exact mask from 48³ to 96³ shifts 1.67%. These samples test the scalar mask. Propagating the full redshift-space response and calibrating the fitted parameter against independent mocks remain open. [Field-level measurement, limiting coefficients and scope](long-wave/README.md)

### Inputs and checks

The registered calculation uses four complete public random selections, each matched to its archived native window. It supplies nonzero input multipoles ℓ=0,2,4, projects outputs ℓ=0,2 on all nine measured bins and conditions on a specified shell-constant spectrum. Cubic self-pair contamination of the three native zero tests has a conservative upper bound under 27 (Mpc/h)³ on all four original grids. The four native monopole window sums over the measured sphere, including the DC window, range from 0.869 to 0.930 after division by box volume. A unit sum would be an incorrect normalization for these measured windows.

[Preregistered inputs](protocol.md) · [Equations, units, self terms and reproduction](method.md) · [All spectra, signed subtractions and mode counts](results.json) · [Underlying DESI method](https://arxiv.org/html/2411.17623v2#A1.SS6)
