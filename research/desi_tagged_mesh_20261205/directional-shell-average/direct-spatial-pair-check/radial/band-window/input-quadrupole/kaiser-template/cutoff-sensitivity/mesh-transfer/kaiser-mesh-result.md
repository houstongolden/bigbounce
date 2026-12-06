# The wider-input result survives mesh refinement

All six broadband quadrupoles through 0.080 h/Mpc and all six
increments from adding 0.020–0.080 input remain positive at
256³. The axis Nyquist wavenumber at this mesh is 0.089361 h/Mpc.
All 54 simultaneous paired mesh-change intervals lie inside
the prespecified ±5% margins. The largest absolute interval
endpoint is 0.236% of its fixed 96³ reference amplitude.

| Output k (h/Mpc) | Sight line | 256³ through 0.080 | 256³ added-input increment | 256³ minus 128³, 95% interval |
| --- | --- | ---: | ---: | ---: |
| 0.009081 | assignment-cell endpoint average | 0.618543 | +0.062030 | [+0.000520, +0.000711] |
| 0.011056 | assignment-cell endpoint average | 0.763156 | +0.079526 | [+0.000599, +0.000896] |
| 0.013053 | assignment-cell endpoint average | 0.877304 | +0.156414 | [+0.000622, +0.001102] |
| 0.009081 | physical midpoint | 0.620994 | +0.062275 | [-0.000035, +0.000055] |
| 0.011056 | physical midpoint | 0.765750 | +0.079326 | [-0.000072, +0.000112] |
| 0.013053 | physical midpoint | 0.879664 | +0.156037 | [-0.000132, +0.000202] |

At the registered output bin, the narrow-band monopole-only
response remains positive below the input split and negative
above it on all three grids. The full linear model gives
positive responses in both bands under both sight lines.
The 96³ replay matches the archived batches within
1.29e-14 in fixed-peak units.
The fine-grid lookup passed the independent sparse Fourier
and pair-swap controls in every bin.

These intervals apply to the original single development mask,
fixed linear input and shared quadrature references. The test
compares three discrete meshes at fixed volume and input support.
Actual survey inference needs the observational estimator,
a converged wider model and independent matched-mock transfer.
