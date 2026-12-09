# Blinded diagnostics for the replicated DESI pilot

Freeze shell 9 and two independent, disjoint ten-bank batches per cap for
each of eight blinded mock realizations. Each batch produces the log SD ratio
for 48/24 versus 32/32 in each cap. Subtract South from North to get two
contrasts per mock. Report the paired contrasts, squared batch differences
divided by two, centered covariance between batches, and the full
leave-one-mock-out covariance range. These are descriptive diagnostics.
Do not use a positive covariance as a transfer or significance decision.
Retain negative estimates.

The [diagnostic](pilot-diagnostics.py) consumes shell 9 and eight ordered
records labeled blind-01 through blind-08. Each record holds two batches
with north and south objects. Each cap object holds a finite
log_sd_ratio and ten bank_sha256 strings. The diagnostic rejects repeated
digests anywhere in the manifest. A separate verifier must bind the
digests to complete, preregistered bank records and confirm independent
allocation. Distinct digests alone cannot establish independence.

## What the covariance estimates

Let the two batch contrast vectors be X = t + e₁ and Y = t + e₂, where t is
the fixed vector of true mock contrasts. Let P center a vector and d = K−1.
The estimator is C = XᵀPY/d. If the errors have mean zero and the two batch
error vectors are independent conditional on t, its conditional expectation
is tᵀPt/d. Each mock may have a different error variance. The squared batch
difference divided by two estimates the average of the two within-mock
error variances. With just two batches, that per-mock number is noisy.

For iid mock effects with variance τ², C has expectation τ². For iid
Gaussian effects and fixed within-batch covariance matrices D₁ and D₂,
an independent derivation checked

Var(C) = 2τ⁴/d + [τ² tr(P(D₁+D₂)) + tr(PD₁PD₂)]/d².

Shared errors between batches add a covariance trace term to the
expectation. The analysis therefore requires independently generated paint
draws in each cap and batch, with a preflight check against reused draw
lineage. Common catalogue dependence is the intended mock effect.

## Finite pilot sensitivity

In 200,000 synthetic Gaussian experiments per scenario with unequal noise
across mocks and between batches, the covariance mean tracked τ². At
τ=0.15 the target was 0.02250, the estimate averaged **0.02246**, and its
observed standard deviation was **0.03710**, versus prediction 0.03713.
**26.4%** of estimates were negative at this effect. Unbiasedness does
not make eight mocks precise enough to determine transfer. The pilot
measures within-mock noise and checks how much individual mocks drive the
estimate. A calibrated decision still requires a separately verified
uncertainty method and likely a larger matched-mock sample.

## Intake remains closed

Before reading additional catalogues, record an eligible public realization
list with explicit exclusion of the sealed reserve, the source and digest of
each input, and a one-writer assignment. Seal the blind mapping before
generating any batches. Record globally disjoint paint seeds and confirm bank
lineage against the development replay before analysis. This work used only
synthetic contrasts. No candidate identities or reserved inputs were read.

```sh
python3 -B stress.py
python3 -B pilot-diagnostics.py BLINDED_SHELL9_MANIFEST.json
```
