# BigBounce independent review kit

Two review drafts, their numerical challenges and an offline rebuild. No account, Git history, remote data, API keys or GPU are needed once dependencies are installed. The original paper branch is unchanged. This kit is for scrutiny before any submission. Neither independent peer review nor physical validation is assumed.

## What would change the conclusions?

| Test | Prediction on the specified background | What to challenge |
| --- | --- | --- |
| Axial, Fig. 4 | Each of the six matched roots falls in its corresponding MPFR interval. Elapsed, kinetic and field roots occur in that order in each model. | Recompute the expansion including the tilt of the normal. A zero of the entry row, a singular normalization or another root on the band would invalidate the stated argument. The two crossed rows in the figure are comparisons outside the six-root check. |
| Cubic, Table II | At equal initial quadratic energy, the carried coefficient changes sign around each of three angles. The matched change remains positive at each central angle in the chosen representatives. | Use the full precision angles in wave-scan.txt. The six-decimal table labels are too coarse for the brackets. Check both incoming curvature and its derivative before comparing exits. A vanishing matched change at the same phase would weaken the cancellation example. |
| Cubic, Fig. 3 | The gap already exists at the restart in the uncompensated comparison. | Distinguish changing the state from amplification during propagation. Vary the restart and inspect absolute differences before forming ratios. |

The two papers have **different** shear calibrations. Do not exchange their bounce seeds. A calculation with different initial data or a new clock tests a different claim. A successful replay establishes numerical consistency under shared equations. It cannot establish novelty, stability outside the tested sector, a probability distribution on phases or an observed cosmological effect.

## Run from the extracted bigbounce-review directory

Inspect the programs before execution. For a quick check, only Python 3.12 and the files in this directory are required.

    python3.12 -B referee.py verify ../receipt-check

For the full test, install a C++17 compiler, pkg-config with MPFR and GMP, pdfLaTeX with REVTeX 4.2, and Poppler with pdftoppm. The reference machine used Apple Silicon, MPFR 4.2.2, GMP 6.3.0 and pdfTeX 1.40.29 from TeX Live 2026. Install the Python packages in a fresh environment before going offline.

    python3.12 -m venv ../review-env
    . ../review-env/bin/activate
    python -m pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 python-flint==0.9.0 sympy==1.14.0
    python -B referee.py all ../full-check

Each invocation requires a fresh output directory. To isolate a failure run the stages separately.

    python -B referee.py axial ../clock-check
    python -B referee.py cubic ../wave-check
    python -B referee.py papers ../paper-check

- Every stage checks SHA256SUMS and compares manuscript numbers with frozen receipts. For archive integrity compare the downloaded ZIP hash against the separately published digest before extracting it.
- Axial runs fixed-step RK4 and the MPFR interval calculation, then checks the six finest-grid values against the new intervals.
- Cubic runs two proper-time Taylor orders, then a field-time scan with the original equations and a second phase fit. Check proper-28.txt, proper-36.txt and field.txt. The fitted crossing tolerance is 1e−8 radians and the change tolerance is 1e−17 absolute. Taylor output is checked at its printed precision. No rigorous remainder bound is claimed.
- Papers expands both baseline archives below the output directory, applies the proposal text, regenerates the two new figures from frozen data, writes source differences, compiles each paper three times with shell escape off, renders pages and requires exact PDF bytes. Older figures are supplied with the baseline archives. Platform or TeX differences may break byte equality. Preserve the output and compare text, logs and page renders before interpreting a mismatch.

## Provenance and review response

Review sources and PDF targets come from BigBounce commit 6d7a840083b6d0d78c4e2b57a60f217c1af64614. The frozen directory groups inputs by full source commit. The builder and receipt checker use a local input reader for this distribution. To regenerate the archive from the repository with all pinned objects, run `python -B pack_referee.py /path/to/new-review.zip` beside the builder. The review kit includes the tests for the added results. It does not rederive the underlying theory or rerun every baseline verification experiment.

For each challenge record the archive SHA-256, execution environment, command, first failing input or equation, measured result, tolerance and whether the proposed correction changes the claim. Report disagreements separately for model assumptions, numerical results, and interpretation. Include failures and negative results.

## Backward preparation test

The kit includes a later [prior-art comparison and physical interpretation](PRIOR-ART.md) from a9686f86b111e3b710379a1c01aa9a5e96083beb. The cubic review reports this test in Section V. To check it alone, run the following from the extracted folder. The full run also includes it.

    python -B referee.py preparation ../preparation-check

This compares the early data recovered by two backward integrations with the signed values in preparation.txt. A reproducible difference in the early data would confirm that the matched reset compares different preparations, even though two measured quantities coincide at the restart.

## Fifth-order restart supplement

Read the [one-page note](restart-note.pdf) alongside the cubic draft. The cubic review now includes the instantaneous comparison and continuity test in Section V. The note gives the full window table. Neither baseline manuscript has been changed. See [restart prescriptions](RESTART.md), [tensor evolution](QUINTIC.md) and the frozen [scalar constraints](frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md). The additional replay requires SymPy, NumPy and SciPy.

    python -B referee.py restart ../restart-check

This stage uses only bundled sources and also runs under all. It recomputes both solver blocks, compares each numeric field to the frozen logs, and checks the signs, sensitivity exception and every row in the note source against fresh output. The note PDF is supplied separately from the two manuscript builds. To typeset it, run pdfLaTeX twice on restart-note.tex.

Try to falsify the sign change by reconstructing the order-four constraints independently, checking how the early data transform under a boundary term and carrying the same lower-order state through the rematch. Establish whether a physical preparation mechanism allows both sets of data before inferring anything about an actual cosmological transition.

### Scope against related work

- [Xue et al., Eq. 70 and Fig. 9](https://arxiv.org/pdf/1308.3044#page=22) already decompose a simulated bounce into Fourier modes of integrated expansion. Higher harmonics through a bounce alone do not establish novelty.
- [Arroja et al., Sections IV and V](https://arxiv.org/pdf/0907.3618) study second-order tensor matching at a transition, including how the chosen hypersurface matters. Here the field slice stays fixed while the preparations differ.
- [Nishi et al., Eq. 32 and following](https://arxiv.org/pdf/1401.1045#page=5) derive junction conditions for linear perturbations in Horndeski theory. Equality of a projected harmonic in our comparison does not impose those junction conditions.

The candidate contribution is the explicit sign contrast in the specified reduced model, with both curvature values and slopes rematched. This targeted comparison cannot establish priority. A prior equivalent response calculation or a constraint that excludes either preparation would weaken the claim.

## Can these preparations arise without a reset?

Read [the early-state test](EARLY.md) before interpreting the one-page supplement. Equal early data in the restart comparison describe the reference trajectory up to the cut. The two continued alternatives require different earlier data when evolved as uninterrupted trajectories.

    python -B referee.py pullback ../early-check

The two solver orders reconstruct both alternatives and their midpoint. Each forward integration merely samples the matching slice. The stage also tests a predicted zero of the correction along the interpolating line. Inspect early_paths.txt for the early fourth-harmonic difference and the lower-order area mismatch at a proposed splice.

## Checks added after adversarial review

The preparation stage repeats the matched difference with two background integrations. See background-check.txt for the baseline and refined values. The pullback stage records both signal norms and their absolute separation, followed by all three derivatives with respect to squared amplitude. The gap derivative changes sign even when the ratio denominator is removed. Use the background proper-time derivative at fixed normalized phase throughout.

## Symmetric and earlier-only windows

    python -B referee.py windows ../window-check

This stage evolves each reconstructed history from the early slice across the entire window without a restart. Each numerical row gives field half-width, kinetic gap and ratio derivatives, then expansion gap and ratio derivatives. The density rows report extrema on the sampled grid and roots of the cubic interpolant of gap derivative integrands (4 kinetic and 6 expansion). Left means earlier. The one-sided rows give width, earlier and later kinetic gap slopes. The past and direct rows use 24-node Gauss--Legendre quadrature on earlier-only and centered windows, respectively. Compare the two forward integrators and grid resolutions. A spline sign check does not bound integration or interpolation error. See window-results.txt for the reference run.

In metric-results.txt each row gives backward solver, preparation, instantaneous Euclidean gap derivative, ratio derivative, critical cross-term, critical slope weight, critical metric eigenvalue ratio and ratio derivative at cross-term 0.03. The [metric derivation and separate replay](https://github.com/houstongolden/bigbounce/blob/109ef0b4b85d0cd78817077cf63cd3a14c7d4273/research/stewards_validation/manuscript-replay/METRIC.md) use identical evolution code.
