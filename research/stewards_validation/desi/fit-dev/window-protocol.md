# Matching each DESI development spectrum to its survey window

The installed cosmodesi pypower 1.0.0 points to commit `8606a05b357357c7cc71a5324cc3fdbdda522875` in its direct_url.json. This protocol comes from installed source and the documented API. No window, fit or holdout was executed for this review. [Pinned source](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/smooth_window.py) · [API](https://pypower.readthedocs.io/en/latest/api/api.html)

## First executable DEV step

On one mock cap and one latitude half, retain the actual `CatalogFFTPower(...).poles` object from the existing measurement and call `p.save(path)` before the process exits. Start with the same masked random array in memory. The present fft-full.py JSON export omits pole-object attributes consumed by the window API. Match the mock/observed selection separately, strict 0.8 < z < 2.1, first-point LOS, identical cap and latitude boundary, Cartesian distance conversion, and WEIGHT × WEIGHT_FKP for both catalogues. Record the random source and realization, file hashes and weighted sums.

```python
from pypower import CatalogSmoothWindow, PowerSpectrumSmoothWindowMatrix
from pypower.wide_angle import PowerSpectrumOddWideAngleMatrix

# p is that exact subset's CatalogFFTPower(...).poles; r and rw are its selected randoms.
even = [(0, 0), (2, 0), (4, 0)]  # Kaiser theory includes ell=4 even when measuring only 0,2
inputs = even + PowerSpectrumOddWideAngleMatrix.propose_out(even, wa_orders=1)
# (4+2)=6 is the largest order-zero window L; (5+2)=7 at order one.
qprojs = [(ell, 0) for ell in (0, 2, 4, 6)] + [(ell, 1) for ell in (1, 3, 5, 7)]
q = CatalogSmoothWindow(randoms_positions1=r, randoms_weights1=rw,
                        position_type="pos", power_ref=p, edges=window_edges,
                        projs=qprojs).poles
matrix = PowerSpectrumSmoothWindowMatrix(
    kout=p, projsin=inputs, projsout=[(0, None), (2, None)],
    window=q, sep=log_sep, kin_lim=theory_limits, default_zero=False)
matrix.resum_input_odd_wide_angle(los="firstpoint")
# Evaluate each theory multipole on the matching post-resummation input grid.
prediction = matrix.dot([theory(proj.ell, kin) for proj, kin in zip(matrix.projsin, matrix.xin)],
                        unpack=True)
```

`window_edges`, `log_sep` and `theory_limits` are convergence-study inputs, not values selected by this protocol. The observed multipoles here are 0 and 2. The theory includes 4 because anisotropic windows couple it to both outputs. Explicit qprojs matters because default construction considers only the highest ell in the reference measurement. First-order odd inputs are generated from the even theory; the wide-angle API resums them once. Larger theory multipoles or higher wide-angle orders require a new convergence check. [Multipole coupling implementation](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/smooth_window.py#L1048-L1082) · [Wide-angle projections and matrix convention](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/wide_angle.py)

## Normalization and grids

For an auto-window with the same single random catalogue supplied, pypower sets each projection’s normalization to `p.wnorm * (sum(rw) / p.attrs["sum_data_weights1"])**2`. Check the vector of q.wnorm values numerically and check q.wnorm_ref against p.wnorm. Leave wnorm and shot noise unset for this calculation. Preserve the estimated random auto shot-noise subtraction. The development smoke window normalized its first three separation bins to unity and used only a monopole. Replace that normalization with the reference-based result for this comparison. [Normalization source](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/smooth_window.py#L868-L882)

The current data FFT uses nmesh=96, boxsize=9000 h⁻¹ Mpc, center at the origin, interlacing=2 and TSC. Output bin edges run from 0.002 through 0.020 h/Mpc in steps of 0.002. Pass kout=p to inherit measured mean k and nmodes, and check them against matrix.xout and matrix.weightsout. For accurate bin averaging test construction on finer output modes followed by identical mode-count rebinning for both predictions and data. Evaluating at a coarse mean k approximates a shell average. Use a broader window FFT k grid starting at zero with fine fundamental-scale resolution; truncating it to the nine data bins discards window power needed by the configuration-space transform. Vary FFT box size, mesh resolution, random density, window k limits and log-spaced separation extent/sampling. A larger window FFT box can sample longer modes; preserve position and reference normalization while explicitly checking resolution, periodic images and convergence. Compare the change of each convolved component to a predeclared DEV numerical error tolerance. Save q, matrix, ordered projections, input/output grids and four subset hashes separately. [Matrix constructor](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/smooth_window.py#L1125-L1227)

## Integral constraints remain open

The two constructors above provide geometric convolution and wide-angle mixing. The matrix constructor has no argument for a global, radial or angular integral-constraint operator. The zero-mode flag on the power measurement handles the exact Fourier zero mode. Each half’s estimated mean introduces a global constraint affecting finite k. If random redshifts came from data, characterize the radial constraint using the actual catalog generation prescription. Imaging-weight estimation can also require an angular response. Record the normalization domain and which steps were shared across caps or halves.

Before fitting, construct or calibrate the missing terms on independent DEV simulations with the same split, weights and random-construction rules. Compare otherwise matched measurements with known selection and with the estimated selection, including the global mean step. Test recovery of injected large-scale spectra per subset, including the cross-half covariance. The exact correction matrix, calibration ensemble, accessible k range and accuracy tolerance are unresolved here. A full-footprint correction or scalar subtraction would require its own subset validation. [Integral-constraint formalism](https://arxiv.org/abs/1904.08851) · [DESI PNG implementation and validation](https://arxiv.org/abs/2411.17623)
