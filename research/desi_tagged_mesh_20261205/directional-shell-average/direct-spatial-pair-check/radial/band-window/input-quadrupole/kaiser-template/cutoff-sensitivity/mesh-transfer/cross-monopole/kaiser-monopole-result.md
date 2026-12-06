# The input anisotropy lowers the development cross-monopole

The published DESI DR1 LRG×QSO fit uses the cross-monopole.
On one released development mask, adding input P2 and P4 to the
fixed linear model lowers the predicted cross-monopole across
all three tested output bins at 256³ with input through 0.080 h/Mpc.
The studied output modes are 0.009081, 0.011056 and 0.013053 h/Mpc.
The simultaneous pair Monte Carlo intervals exclude zero for these
three cells and 22 of 24 cells over both meshes and all four
input constructions. The P2 term supplies the dominant change.
[Published DESI sample and fit](https://arxiv.org/html/2604.05213v1#S2)

| Output k (h/Mpc) | Input P0 only | Added P2+P4 [joint 95% interval] | Change / P0-only mean |
| --- | ---: | ---: | ---: |
| 0.009081 | +2.9919 | -0.3866 [-0.6693, -0.1040] | -12.92% |
| 0.011056 | -1.6061 | -0.3091 [-0.5809, -0.0373] | +19.25% |
| 0.013053 | -8.0921 | -0.8708 [-1.1349, -0.6067] | +10.76% |

All values use the original fixed input mass and fixed peak. A
positive ratio in the last two rows reflects a negative monopole-only
reference, so it corresponds to a more negative full response.
The signed cross response of unequal masks need not obey the
positivity of an auto-power window. The intervals apply to the
additive estimates conditional on the fixed model, mask and
numerical references. No likelihood, observational fNL fit or
new holdout observation entered this test.
