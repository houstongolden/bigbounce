# How the sampling stress compares with mock1

The native NGC mock1 QSO catalogue gives an independently measured monopole shot level. At unit intensity, matching its **data-only, globally normalized white-noise amplitude** gives 0.7847 and 0.7982 expected objects per synthetic support point. The two numbers do not establish a spatial occupancy model for the two latitude selections.

| Quantity, 0.8 < z < 2.1 | Low latitude | High latitude |
|---|---:|---:|
| Objects / synthetic support rows | 213,174 / 279,796 | 344,629 / 445,981 |
| Effective objects / effective support rows | 207,977 / 265,042 | 337,188 / 422,421 |
| Full random-to-data normalization α | 0.045882 | 0.045877 |
| Native window normalization I | 3.55318 | 6.15694 |
| Data shot + finite-random shot, (Mpc/h)³ | 44,952.36 + 2,204.71 | 41,650.01 + 2,077.53 |
| Reciprocal data shot, (h/Mpc)³ | 2.22458×10⁻⁵ | 2.40096×10⁻⁵ |
| Pooled synthetic/native data noise at d = 1 | 0.785 | 0.798 |
| Pooled synthetic/native data noise at d = 0.1 | 7.847 | 7.982 |

Weights are the released WEIGHT × WEIGHT_FKP. Define D and R as their data and full-random sums, α=D/R, and I as the native pypower subset normalization. Its default D−αR auto shot is (ΣwD²+α²ΣwR²)/I. We recovered ΣwD² from that archived shot and full-random squared weights recomputed on hash-verified retained columns. This infers the data second moment without rereading the data FITS. The reciprocal data shot is a selection-weighted noise-equivalent density. D²/I is the conversion volume for the unit-weight-sum power, not a measured geometric volume.

For normalized synthetic weights p, homogeneous intensity and pooled occupancy d, the white diagonal before mean projection is Σp²/d. The native analogue is ΣwD²/D². Equating them gives d=N_eff,data/N_eff,support, where N_eff=(Σw)²/Σw². Each **half** of the earlier synthetic cross has twice the pooled noise in the table. Independent halves remove the conditional Poisson self term from the mean cross but retain noise in its variance. The fixed synthetic mask has no fluctuating random catalogue term.

Scalar agreement does not fix the position-dependent second moment, weighting of discrete tracer objects versus random rows, angular/radial selection, or field-dependent intensity. Those quantities enter the mean-projected multipoles and their covariance. An exact occupancy match would require a specified joint spatial model for the weighted point process or independent validation of local second moments. No survey-equivalent matched draw or interpolation of the previous recovery errors follows from this comparison. All inputs are from development mock1.

[Native estimator receipt](../../../fit-dev/fft-full.json) · [Catalogue audit](../../../pilot/results.json) · [Reproduce](occupancy.py) · [Numerical results](occupancy.json)
