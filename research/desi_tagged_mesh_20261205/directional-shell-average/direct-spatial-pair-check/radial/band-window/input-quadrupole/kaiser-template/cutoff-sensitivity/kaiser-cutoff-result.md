# Extending the input preserves the sign and changes the amplitude

With the linear model and 96³ development mask held fixed, all
24 cumulative output quadrupoles are positive at the simultaneous
pair Monte Carlo threshold. Moving the upper input cutoff from
0.020 to 0.080 h/Mpc raises all six output responses by
11.1–21.7% using the original input-band
mass and the same fixed peak. All six paired change intervals exclude
zero. The highest output bin (0.013053 h/Mpc) already has a resolved
increase under both sight lines at an input cutoff of 0.030 h/Mpc,
below the grid-axis Nyquist wavenumber. Mean amplitudes are nonmonotonic
between cutoffs.

| Output k (h/Mpc) | Sight line | Baseline | Through 0.080 | Paired change [95% interval] | Relative increase |
| --- | --- | ---: | ---: | ---: | ---: |
| 0.009081 | assignment-cell endpoint average | 0.555329 | 0.617356 | +0.062027 [+0.010509, +0.113544] | +11.2% |
| 0.011056 | assignment-cell endpoint average | 0.682249 | 0.761772 | +0.079523 [+0.007659, +0.151387] | +11.7% |
| 0.013053 | assignment-cell endpoint average | 0.719469 | 0.875804 | +0.156335 [+0.080229, +0.232442] | +21.7% |
| 0.009081 | physical midpoint | 0.558748 | 0.621047 | +0.062299 [+0.010463, +0.114135] | +11.1% |
| 0.011056 | physical midpoint | 0.686471 | 0.765858 | +0.079387 [+0.007180, +0.151594] | +11.6% |
| 0.013053 | physical midpoint | 0.723698 | 0.879858 | +0.156160 [+0.079849, +0.232471] | +21.6% |

The exact pairing check recovered all 32 archived original batches
for every original input band, multipole, and both sight lines
at the registered output bin. The maximum absolute difference
was zero. The statistic verifier re-reduced all 24 totals and
24 changes directly from both archives.

The result is conditional on this coarse estimator, mask, and
linear template. Input above the 0.033510 h/Mpc grid-axis Nyquist
wavenumber can alias. The 0.080 cutoff matches the scale of the
published DESI analysis's **output fit** limit, while the estimator
in that work used 6 h⁻¹ Mpc grid cells. A finer fixed-volume mesh,
paired masking and a converged input range are needed to interpret
the effect on a survey prediction.
[DESI DR1 cross-tracer analysis](https://arxiv.org/html/2604.05213v1#S3)
