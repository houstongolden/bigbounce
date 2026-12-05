# Benchmark the information available for the sign of the latitude contrast

This exploratory benchmark uses the archived matched-noise simulations and the released mock-1 windows. The endpoint comparison uses the existing injected contrasts of −40 and +40, the same 192 Gaussian vectors at both ends, and the specified synthetic population covariance. The published fitting results already exist. The comparison rules below are fixed before scoring the linear classifiers.

Compare three fixed decisions on each endpoint trial.

1. Use the sign of the archived nonlinear fit. Count failed fits as no decision in the 192-trial denominator and preserve their IDs.
2. Compute the optimal likelihood-ratio decision for two *fully specified* means with the same Gaussian covariance and equal prior weights. The midpoint of their whitened means sets the cutoff. Its analytic success probability is Φ(d/2), where d is their Mahalanobis distance. Independently compute both full quadratic losses for every trial to verify the score and its sign.
3. Compute a local linear score at zero contrast that projects out the whitened derivatives with respect to the low and high tracer biases and a common amplitude. Keep this score, projection and cutoff fixed across all trials. Use exact injected means to predict the resulting classifier's success probabilities under the nominal Gaussian law. The projection handles only the three specified first-order nuisance directions at the expansion point.

Report correct, incorrect and missing decisions at each endpoint, plus paired decision differences by noise draw. Treat the two endpoint trials for a noise draw as dependent. Also report zero-injection directional balance and the worst paired discrepancy between the oracle's two algebraic implementations. This study does not refit selection, estimate an observed confidence interval, or use any reserved mock. The oracle knows both injected means and is a benchmark for this synthetic decision problem. Differences from the nonlinear fit may reflect nuisance estimation, optimizer behavior and deliberate restrictions in the benchmark. The experiment cannot assign a causal share to each.
