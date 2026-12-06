# Exact angular kernel across nine output bins

At the preregistered input radius (k=0.0102127863,h,mathrm{Mpc}^{-1}),
the direct spatial-pair estimate resolved 16 of 18 ordered quadrupole
signs on the 96³ southern DESI mock-1 QSO–LRG grid. All 16 agree in sign
with the finite order-17 angular rule. The QSO-first intervals cross zero
at output (k=0.00508293) and (0.01704099,h,mathrm{Mpc}^{-1}).
This calculation does not assign signs to those two cells.

| Output (k), (h,mathrm{Mpc}^{-1}) | QSO-first | LRG-first |
| ---: | :---: | :---: |
| 0.003160 | + | − |
| 0.005083 | unresolved | − |
| 0.007090 | − | − |
| 0.009081 | − | − |
| 0.011056 | − | − |
| 0.013053 | + | + |
| 0.015054 | + | + |
| 0.017041 | unresolved | + |
| 0.019028 | − | − |

At the previously registered output bin, the QSO-first estimate is
−0.54674 with interval [−0.54966, −0.54382] and the LRG-first estimate
is −0.49532 with interval [−0.49869, −0.49195]. Each response is scaled
by the fixed peak of its own order-17 reference curve. In these units,
the largest absolute point-estimate differences from that rule across
the nine bins are 0.114% for the monopole, 1.227% for QSO-first and
1.163% for LRG-first. These are observed discrepancies, not error
bounds. The archived order-17 value lies outside the simultaneous
interval in six cells, including both ordered quadrupoles at
(k=0.009081,h,mathrm{Mpc}^{-1}).

The same 4,096 pilot pairs fit the control coefficients for all bins
and the same 65,536 independent validation pairs estimate their
responses. The raw result includes 32 common batches and the full
27×27 Monte Carlo covariance matrix. The largest lookup discrepancy
relative to the corresponding dense repaint peak was (1.40	imes
10^{-13}) on the preflight controls. The run took 107.04 seconds on
the MacBook Pro, with CPU only.

The intervals use a Bonferroni-adjusted Student t multiplier over
18 cells and have approximate joint 95% coverage over pair draws
conditional on the fixed mask and estimator. They do not include
survey variance, mask-to-mask variation, or uncertainty in other
input radii. Held-out masks and the radial window matrix remain
separate tests.

[Protocol](profile-protocol.md) · [Raw batches and covariance](exact-angular-profile.json) · [Execution receipt](profile-execution-receipt.json)
