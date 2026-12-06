# Velocity damping changes the broadband cross-monopole forecast

[Protocol](protocol.md) · [Paired batches](velocity-damping.json) · [Numerical summary](summary.json)

![The three cross-monopole shells respond differently to velocity damping](desi-velocity-damping.png)

We propagated the [DESI DR1 velocity-damping prescription](https://arxiv.org/html/2604.05213v1#S3.SS2) through the same QSO–LRG development mask, with the three previously registered output shells on DESI’s published 6000 Mpc/h box and 6 Mpc/h cells. The linear CLASS spectrum, cross-tracer biases, growth and undamped reference normalization were fixed. Four nonzero dispersion settings sample the published prior. The run used 32 paired batches on the Pro CPU.

With input through 0.080 h/Mpc, all four damping settings yield positive changes in both anisotropic leakage and total cross-monopole power in the two higher shells. In the lowest shell the corresponding paired intervals include zero. Absolute leakage stays significantly negative in the first and third shells for all four settings. At (10, 10) Mpc/h the third-shell total change is +0.8461 of the fixed reference peak, with simultaneous 95% interval [+0.6270, +1.0652]. The largest paired change in mean anisotropic leakage is +0.4849 peak units. The largest absolute mean from multipoles ℓ≥6 is 0.0000813 peak units.

At the 0.020 h/Mpc input cutoff, anisotropic changes resolve with signs (+, −, −). The narrow-cutoff total changes resolve as negative in shell one and positive in shell three. Shell two includes zero. The two cutoffs therefore give different conclusions about the sign and scale of the damping response.

The undamped case reproduces the archived fixed-grid paired batches to 6.1×10⁻¹¹ peak units. Independent Codex/Astra reduction reproduced all 150 simultaneous intervals within 3.3×10⁻¹⁵. Angular projection, radial quadrature, tracer exchange, the independent small-grid native FFT and the monopole-plus-anisotropy identity passed. The run took 72.39 s on the Pro and used no paid compute.

The intervals quantify numerical integration on this mask. Survey weighting and covariance, radial and angular integral constraints, observed fNL and transfer to blinded mocks remain open. The stress points are fixed model settings.

[Author-review insert](author-insert/note.pdf) and its synthetic tests specify
how to evaluate the damping response with the fitted likelihood.

[Global mean removal](global-mean/README.md) tests the same damping
responses with both tracers' weighted means projected out.
