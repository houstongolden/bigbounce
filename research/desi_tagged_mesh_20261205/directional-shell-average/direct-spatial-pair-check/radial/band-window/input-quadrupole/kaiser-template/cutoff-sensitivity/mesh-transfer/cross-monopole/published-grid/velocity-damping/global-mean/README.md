# Projecting out both weighted means in the DESI cross-monopole

[Protocol](protocol.md) · [Raw paired batches](cross-mean.json) · [Numerical summary](summary.json)

![Mean projection and the remaining damping shift across the three output shells](desi-cross-mean.png)

On the fixed public QSO–LRG development mask, removing each tracer's weighted global mean leaves the previously measured broadband damping shift positive in shells two and three at both nonzero dispersion settings. At (10, 10) Mpc/h, the third-shell damping shift is +0.8487 fixed-reference peak units, with simultaneous 95% interval [+0.6388, +1.0586]. The lowest-shell damping shift stays unresolved.

Global mean subtraction itself alters the lowest broadband shell. At (10, 10) Mpc/h and input through 0.080 h/Mpc, it changes total cross-monopole power by −0.03594 peak units, with interval [−0.06743, −0.00446]. At input through 0.020 h/Mpc, all three dispersion settings have a positive mean-subtraction correction in the middle shell for total power and a negative correction there for the anisotropic-only contribution. Those two quantities have different baselines.

For each selected mode we evaluated the exact TSC assignment mean over 336,651 QSO and 780,248 LRG randoms. We projected each tracer independently and kept the interlaced assignment and fixed cross normalization. A manufactured field checked both means and the projected cross-power against native FFTs. The constant mode and additive one-tracer covariance terms cancel. A periodic uniform catalogue leaves the tested nonzero modes unchanged. The uncentered anisotropic paired estimates replayed the prior frozen velocity-damping batches to 2.7×10⁻¹⁵ peak units.

All intervals come from one simultaneous 96-cell family over 32 paired integration batches. The calculation took 91 seconds on the Pro CPU. It isolates subtraction of each weighted constant and does not estimate the radial redshift-shuffle or imaging-systematic constraint. Survey covariance, the observed likelihood and blinded transfer remain open.

[DESI global integral constraint](https://arxiv.org/html/2411.17623v2#A1.SS6) · [DESI cross-tracer RIC and AIC](https://arxiv.org/html/2604.05213v1#S3.SS3)

[Radial mode removal](radial-projection/README.md) compares three and six
redshift bins with the global projection on the same mask.
