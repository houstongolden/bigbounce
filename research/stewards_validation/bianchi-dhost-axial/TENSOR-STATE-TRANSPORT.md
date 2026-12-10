# Can the same finite-time DHOST preparation survive a change of interface?

Transporting the complete state preserves the outgoing third harmonic at **0.00195289224817**. Across two cuts and two solvers the largest restart error was **7.59 × 10⁻¹⁷**. The independent solvers differed by 7.77 × 10⁻¹⁶ on the uninterrupted result. Resetting higher orders at the reference slice gives **4.372992415 × 10⁻⁶**, a factor of 446.6 smaller. The boundary response slope was 8.999061599 per unit initial a₃. Setting a₃ to −0.000217010654586 cancelled the late-time coefficient to within 2.23 × 10⁻¹⁵ in both solvers. The deterministic replay matched the [numerical receipt](tensor-state-transport.json) byte for byte.

![The outgoing coefficient stays near 0.00195 across two complete-state restarts. Resetting at g=1 reduces it to 0.00000437. An affine boundary response crosses zero at the tested incoming cubic coordinate.](tensor-state-transport.png)

The incoming standing wave uses the reference peak phase and the one-percent-shear Case 1 background. We prescribe vanishing higher-order coordinates and canonical momenta at scalar clock −0.16. The calculation follows this one preparation continuously to the outgoing reference clock, then repeats with solver restarts at −0.08 and at the contracting g=1 reference slice. Each method independently integrates each leg. All legs use the original comoving k, |H| unit and volume × |H| momentum unit at −0.16. The reference reset control retains the same transported linear data and discards the other twelve entries.

The carried fields are the linear tensor pair, homogeneous metric coordinates and momenta, scalar 2k pair, both cubic fundamental response pairs, and the cubic 3k tensor pair. The homogeneous lapse, second-harmonic lapse and shift divergence are reconstructed from the constraints on each evaluation. The measured outgoing proper-wavelength-normalized intrinsic Ricci third harmonic is 9 a₃ + 2 A Z. The receipt records the carried vector and reconstructed constraints at both cuts, plus all fourteen outgoing components.

A separate test changes just the initial cubic transverse tensor coordinate a₃ while holding its canonical momentum and all lower-order data fixed. This freely specifiable transverse mode satisfies the reduced constraints to the perturbative order retained. A finite difference gives the slope of the affine map from a₃ to the one outgoing curvature coefficient. A fresh evolution tests the predicted zero directly. This direction changes the physical incoming intrinsic curvature and preserves the lower-order forcing. Its ability to cancel one late-time coefficient establishes a one-dimensional degeneracy for that observable. A physical contracting exterior, its matching conditions, and its restrictions on allowed cubic data remain open. The tuned coefficient has no assigned probability or naturalness prior.

## Reproduction

From this directory, with Python 3.14.4, NumPy 2.5.5 and SciPy 1.18.1 installed:

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_state_transport.py > transport-replay.json
cmp tensor-state-transport.json transport-replay.json
python -B plot_tensor_state_transport.py  # Matplotlib 3.11.2
```

The [entry-slice scan](TENSOR-ENTRY-SLICE-SCAN.md) supplies the initial linear pair and independent endpoint benchmarks. The shared equations in `tensor_feedback.py` accept the same normalization for the initial evolution and each restart. Both solvers use relative tolerance 7 × 10⁻¹³ with the original individual absolute tolerances. The check requires agreement in all 14 state entries to relative 10⁻⁸ plus 1000 times their absolute integration tolerances. The restarted and cancelled Ricci coefficients have an absolute error threshold of 10⁻¹¹.

Model reference: [Ilyas et al., DHOST Bounce, Case 1](https://arxiv.org/html/2002.08269v2#S4.SS1). Codex/Astra ran the transport calculation on the Pro. The Pro Codex steward integrated the changes into the shared equations and replayed both the new and prior receipts byte for byte.
