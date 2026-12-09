# The DHOST curvature harmonic depends on when higher-order data are set

Moving the zero higher-order data from the internal contracting $g=1$ slice to $\phi=-0.16$ raises the outgoing normalized curvature third harmonic from **4.3730 × 10⁻⁶** to **1.9529 × 10⁻³** at the phase of the reference peak. That is a factor of **446.6**, with the same comoving wavenumber and the same linear wave at the reference slice. With zero linear velocity at the reference slice, the corresponding coefficient rises from $4.1209\times10^{-10}$ to $7.6769\times10^{-6}$. [Geometric initial data](TENSOR-GEOMETRIC-INITIAL-DATA.md) · [Case 1 source](https://arxiv.org/html/2002.08269v2#S3.SS1)

![Two matched linear phases both give larger outgoing curvature harmonics as the higher-order reset moves earlier. The horizontal axis is logarithmic in the contraction remaining at each reset.](tensor-entry-slice-scan.png)

| Slice $\phi$ where higher-order data are set | E-folds of contraction to the bounce | Third harmonic, zero linear velocity at reference | Third harmonic, phase of reference peak |
| ---: | ---: | ---: | ---: |
| −0.020393 | $4.5792\times10^{-6}$ | $4.1209\times10^{-10}$ | $4.3730\times10^{-6}$ |
| −0.04 | $4.2360\times10^{-4}$ | $1.8891\times10^{-7}$ | $9.0788\times10^{-5}$ |
| −0.08 | $2.2912\times10^{-3}$ | $1.2988\times10^{-6}$ | $5.0212\times10^{-4}$ |
| −0.12 | $4.8181\times10^{-3}$ | $3.6232\times10^{-6}$ | $1.1382\times10^{-3}$ |
| −0.16 | $7.5108\times10^{-3}$ | $7.6769\times10^{-6}$ | $1.9529\times10^{-3}$ |

## Compare the same linear wave

Use the parent's one-percent-shear background and comoving mode, with $K/|H|=0.50$ at the reference $g=1$ slice. The quoted phase and amplitude normalization belong to that reference slice for every row. Transport both components of the linear wave backward to each earlier cut with one fixed canonical momentum unit. Convert that momentum into the solver's local unit $\mathcal V_\mathrm{cut}|H_\mathrm{cut}|$ at entry. The local ratio $K/|H|$ varies because the comoving wavenumber is fixed.

Set the higher-order scalar and homogeneous coordinate and canonical momentum data to zero at the chosen cut, together with the cubic tensor coordinates and momenta. This sets the incoming geometric cubic shear to zero under the specified background data. The lapse and shift still follow the constraints. Evolve to the common outgoing clock slice and evaluate the proper-wavelength-normalized intrinsic Ricci third harmonic $9a_3+2AZ$ there.

Independent backward and forward integrators checked the canonical transfer determinant and round-tripped both reference basis vectors. The matched outgoing linear amplitudes agreed within $5.6\times10^{-16}$. Independent DOP853 and Radau integrations reproduced the cubic coefficients within $7.8\times10^{-16}$. The sampled contracting extension has a monotonic scalar clock and positive scalar constraint coefficient. Codex/Astra independently audited the matching and momentum conversion. [Full numerical records](tensor-entry-slice-scan.json)

The cut scan measures sensitivity to imposing zero higher-order data at different finite times. Its rows describe different nonlinear preparations of the same linear wave. A physical initial state would need to specify how the higher-order data evolve into the short connected contracting branch. [Contracting branch and adiabaticity audit](CUTOFF-AND-MATCHING.md)

## Reproduce on CPU

Python 3.14.4 with NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2 on the Pro.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_entry_slice_scan.py > entry-slice-replay.json
cmp tensor-entry-slice-scan.json entry-slice-replay.json
python -B plot_tensor_entry_slice_scan.py
```
