# Independent review of the cross-mock planning calculation

The signed-in Claude Code Sonnet 5.5 review independently recomputed the
working variance (about 0.03162), chi-square threshold, 31.4% power at τ=0.15,
and the τ≈0.291 threshold for 80% power. Its principal concern was treating
a plug-in within-mock variance as a known common value.

A direct sensitivity calculation quantifies the concern. With seven degrees
of freedom and zero actual cross-mock dispersion, the same fixed cutoff
rejects 5.0% of the time under the working variance. If the true within-mock
variance is 20% higher, the modeled false positive rate rises to 11.0%. If it
is 50% higher, the rate rises to 22.7%. These scenarios keep the Gaussian
assumption and change only the variance used to calibrate the cutoff.
The proposed pilot should estimate and stress-test its within-mock error
before any heterogeneity claim.
