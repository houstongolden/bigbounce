# Independent methods reviews

The reviewers received the method before seeing the radial results
and had no role in drawing pairs or selecting cells.

- Codex/Astra checked the shared normalization, separation without
  wrapping, 72-cell family and rank at most 31. It limited opposite
  signs to the sampled cells and cautioned against interpreting them
  as the location of a zero.
- Claude Code on the Pro used first-party OAuth and the response reports
  Sonnet 5.5. It recommended exhaustive equality of the weighted control
  expectation and the full-field estimator, including normalization,
  interlacing, tracer order and coincident pairs. The implemented synthetic
  check evaluated 108 cells with maximum absolute error 2.57e-16.
- Google Antigravity on the Pro used signed-in Gemini 4 Hydrogen Extra High
  in a separate no-project window. Its selector marked Gemini 4 Neon and
  Carbon unavailable. Hydrogen derived the exact spherical sinc and its
  value at zero, confirmed the control-mean parity requirement and noted
  that a rank-31 covariance cannot be inverted conventionally. Its
  endpoint-symmetry observation applies only to opposite signs for the
  two orders at the same input radius and output bin.

The estimates and interval reductions were computed on the Pro CPU.
No vendor review served as validation of a measured numerical outcome.
