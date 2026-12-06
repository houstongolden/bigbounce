# Radial mode removal in a DESI development cross-monopole

[Protocol](protocol.md) · [Paired batches](radial-projection.json) · [Numerical summary](summary.json)

![Three- and six-bin radial projections in the DESI development mask](desi-radial-projection.png)

On one public QSO–LRG development mask, subtracting a separately estimated
weighted mean within fixed redshift bins changes the predicted cross-monopole.
Across both cutoffs, all dispersions and both partitions, 36
of 36 total radial-minus-global intervals exclude zero. The three-to-six-bin
comparison resolves in 15 of 18 total
cases, so changing the radial binning is itself part of the sensitivity test.

**Input through 0.080 h/Mpc and dispersion (10,10) Mpc/h.** The last column
compares the damped and undamped six-bin models. All values are in the
original fixed-reference peak units and report the simultaneous 95% interval.

| Output k (h/Mpc) | Three bins minus global | Six bins minus global | Six minus three | Damping change after six bins |
|---:|---:|---:|---:|---:|
| 0.009529 | -0.0615 [-0.0964, -0.0265] | -0.0749 [-0.1165, -0.0334] | -0.0135 [-0.0219, -0.0050] | -0.0325 [-0.2465, +0.1816] |
| 0.011568 | +0.0299 [+0.0034, +0.0563] | +0.0446 [+0.0101, +0.0792] | +0.0147 [+0.0046, +0.0249] | +0.2787 [+0.0643, +0.4932] |
| 0.013524 | +0.1007 [+0.0826, +0.1187] | +0.1585 [+0.1325, +0.1845] | +0.0578 [+0.0477, +0.0680] | +0.8373 [+0.6259, +1.0487] |

The two partitions were frozen at three 0.10-wide and six 0.05-wide bins
over 0.8 < z < 1.1. All 1,116,899 selected randoms contribute to the
conditional means. Both tracers are projected separately. For each selected
Fourier mode the means are evaluated with an exact transverse FFT and
longitudinal phase. A separate native TSC field test agrees for the global,
three-bin and six-bin designs, and fields constant within each radial bin
cancel from the predicted cross-power. The unaltered global baseline replays
the earlier paired archive in every cell. The run took 140.45 seconds on the
Pro CPU.

These intervals cover random pair integration with 32 paired batches.
The deterministic redshift-bin projection measures sensitivity to removing a
fixed set of radial modes. The DESI redshift-shuffle response requires the
matching survey selections and paired shuffled and unshuffled mocks. Radial
and angular integral constraints in the fitted likelihood, survey covariance
and blinded transfer remain open.

[Target cross-tracer RIC methods](https://arxiv.org/html/2604.05213v1#S3.SS3) · [DESI shuffle calibration](https://arxiv.org/html/2411.17623v2#S4.SS4)
