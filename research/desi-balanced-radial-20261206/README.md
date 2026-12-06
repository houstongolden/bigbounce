# The DESI sky–redshift interaction after balancing radial draws

The largest realized weighted redshift-histogram mismatch across the
tested caps, tracers and arms fell **53.23×**, from 0.003491 to 0.00006559
in total variation. At the prespecified SGC low-latitude shell,
\(k=0.007090285\,h\,\mathrm{Mpc}^{-1}\), the interaction moved
from **−17.619 ± 0.061** to **−17.664 ± 0.026** percentage points
of the native regional peak. It retained 100.25% of its prior amplitude
with the same sign. Both preregistered criteria passed.

![Four regional panels before and after balancing the weighted radial draws](balanced-radial.png)

| Region | Shell \(k\) | Independent-draw interaction | Balanced-draw interaction |
|---|---:|---:|---:|
| NGC low latitude | 0.00316 | +0.773 ± 0.016 | +0.779 ± 0.006 |
| NGC high latitude | 0.00709 | −4.963 ± 0.034 | −4.968 ± 0.014 |
| SGC low latitude | 0.00709 | −17.619 ± 0.061 | −17.664 ± 0.026 |
| SGC high latitude | 0.00508 | +8.530 ± 0.011 | +8.532 ± 0.008 |

Values use the most responsive balanced shell per region and its matched
independent-draw shell. Uncertainty is one Monte Carlo SE from eight
paired draws within a design. The designs used independent draw streams
from one public mock. The SGC low difference between designs is 0.045
percentage points. The two underlying external-minus-mock contrasts
moved by about four points each in that shell, while their interaction
stayed stable. The interaction is therefore robust to the tighter
redshift balancing in this mock, even though individual contrasts can
depend on the assignment design.

Each fixed-weight group's random row order defines a partition of the
unit interval into row-weight fractions. We draw once inside each
interval and reuse the probabilities across the two target curves and
both sky-dependence arms. At most one interval in a group crosses a CDF
threshold, so its maximum row weight bounds the group cumulative error.
Pool those errors by total cap weight and add the small fitting residual.
For 60 bins, total variation is at most 59 times the cap CDF bound.
The largest measured cap CDF discrepancy was 6.40e-6. All four cap and
tracer combinations met their deterministic bounds in every arm and draw.

The CDF bound controls the pooled radial distribution. It does not
supply a spectral bias bound or make individual row distributions the
same as independent draws. The group fits still derive from mock1.
[DESI's radial integral constraint calibration](https://arxiv.org/html/2604.05213v1#S3.SS3)
requires independent randoms and multiple paired mocks. A held-out
comparison remains necessary to assess generalization. No cosmological
parameter was fitted.

The [protocol](protocol.md) fixes the primary comparison. The
[measurements](result.json), [reducer](verify_balance.py), and
[previous comparison](previous-summary.json) reproduce the tabulated
results. The same native 96-cube baseline was verified before painting
the four balanced arms. One rank on the MacBook Pro took 264.14 seconds
and 2.68 GB maximum RSS. No remote compute was used.
