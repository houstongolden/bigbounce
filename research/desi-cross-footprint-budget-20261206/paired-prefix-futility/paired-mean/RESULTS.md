# Comparing the paired DESI prefix means

The 48-QSO/24-LRG and 32/32 allocations reuse 32 QSO draws, 24 LRG draws and 768 crossed cells. Ignoring this overlap gives a much larger error bar for the difference in their estimated means. In the first three complete trial pairs on public EZmock 1, the first-shell standard error of that difference was **44.72%** of the value calculated assuming separate draw banks. This was an exploratory diagnostic from six banks. The predeclared reliability decision does not use it.

For independent, identically distributed draws within each tracer axis, write $f(X_i,Y_j)=\mu+a(X_i)+b(Y_j)+c(X_i,Y_j)$ with the interaction centered conditionally on either axis. Let $A,B,C$ be the corresponding scalar variances for one shell. Distinct interaction cells have zero covariance even when they share one axis, by conditional centering. The covariance of the two prefix means therefore is $A/48+B/32+C/(48\cdot32)$. Taking the difference gives

$$
\mathrm{Var}(\widehat\mu_{48,24}-\widehat\mu_{32,32})
=\frac{A}{96}+\frac{B}{96}+\frac{5C}{9216}.
$$

The comparison that assumes independently painted banks uses the sum of the two marginal variances. The signed component estimates use the entire 48×32 bank. A shell is omitted from the diagnostic ratios if either estimated variance is nonpositive. All 54 shells in these six banks had positive estimates. Their first-shell mean differences ranged from −0.89 to +1.77 fitted paired standard errors. The variance identity needs finite second moments and independent axes. Estimating the components and dividing by the resulting standard error supplies no normal or Student's t reference distribution. The diagnostic addresses conditional painting error on a fixed mock, without establishing cosmological equivalence or surveying independent realizations. [Crossed-array covariance structure](https://arxiv.org/abs/1106.2125)

An exact rational weight check reproduced all three coefficients, and a direct covariance sum on smaller unequal prefixes verified the same identity by enumeration. Codex/Astra independently derived the coefficients and checked the inference limits. The JSON replays byte for byte. Run `python3 paired_mean.py` with the six measurement files in order, north then south for each of the first three trials. These bytes are in the first two checkpoints. Each bank SHA-256 is recorded in the output. The calculation did not reopen a catalogue or use RunPod.

[First checkpoint](../checkpoint-01/REPORT.md) · [Second checkpoint](../checkpoint-02/REPORT.md) · [Frozen reliability protocol](../PROTOCOL.md)
