# The fixed linear template gives positive output in both registered bands

At output k = 0.011056 h/Mpc, the input monopole alone changes sign
between the lower and upper bands. Adding physically tied input
quadrupole and hexadecapole power yields positive totals in both bands
under both output line-of-sight definitions. The upper-band input P2
contribution exceeds the absolute P0 contribution by 2.87× for the
assignment-cell endpoints and 2.81× for the physical midpoint. The
upper-band P4 contribution is negative and below 0.56% of the total
in absolute value in both cases. The model has P2/P0 = 0.537834 and
P4/P0 = 0.034550 at the published DESI DR1 effective redshift z = 0.956.
[DESI DR1 cross-tracer analysis](https://arxiv.org/abs/2604.05213) ·
[CLASS](https://arxiv.org/abs/1104.2933)

The lower input interval is 0.008713–0.009713 h/Mpc and the upper one
is 0.009713–0.010713 h/Mpc. Values are relative to the common fixed
reference peak. The intervals are approximate simultaneous 95% pair
Monte Carlo intervals within each prespecified family.

| Input band | Output sight line | P0 input | P2 input | P4 input | Total | Interval |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lower | assignment-cell endpoint average | +0.149929 | +1.565635 | -0.004227 | +1.711337 | [1.709976, 1.712698] |
| Upper | assignment-cell endpoint average | -0.593854 | +1.703050 | -0.005217 | +1.103980 | [1.102280, 1.105679] |
| Lower | physical midpoint | +0.262290 | +1.560777 | -0.003934 | +1.819133 | [1.817713, 1.820553] |
| Upper | physical midpoint | -0.616243 | +1.732520 | -0.006197 | +1.110080 | [1.108326, 1.111834] |

## Combined input range 0.002–0.020 h/Mpc

The broadband calculation weights nine disjoint bands by their
CLASS-derived integral of k²Pₘ(k). All six output intervals exclude
zero. Across all 66 individual band and output combinations, 64 signs
are resolved at the separate simultaneous threshold.

| Output sight line | Output k (h/Mpc) | Total | Interval |
| --- | ---: | ---: | ---: |
| assignment-cell endpoint average | 0.009081 | +0.555329 | [0.526874, 0.583784] |
| assignment-cell endpoint average | 0.011056 | +0.682249 | [0.655526, 0.708972] |
| assignment-cell endpoint average | 0.013053 | +0.719469 | [0.686062, 0.752877] |
| physical midpoint | 0.009081 | +0.558748 | [0.530098, 0.587397] |
| physical midpoint | 0.011056 | +0.686471 | [0.659561, 0.713381] |
| physical midpoint | 0.013053 | +0.723698 | [0.690158, 0.757238] |

## Interpretation for the paper

The neighboring-band monopole response changes sign on the released
DESI mock mask, while the fixed linear cross-tracer model gives a
positive convolved quadrupole in both intervals. Input quadrupole
mixing determines the sign in this example. A manuscript that uses
the monopole-only reversal as its predicted observable should revise
that claim. This is a narrow methodological result conditional on
the single mock mask, 96³ estimator, fixed biases and cosmology, and
truncated input spectrum. The intervals capture Monte Carlo
integration uncertainty for those inputs. The survey result still
requires independent matched mocks, a converged wider input range,
and the observational covariance and likelihood.

Two executions at the same seed produced identical raw paired response
batches. A reduction check identified an array-axis reorder in the
first four-cell summary. The corrected reduction preserves
[band, geometry] indexing and independently recomputes the intervals.
