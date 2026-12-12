# Expansion from a normalized spacetime gradient

The observer comparison uses a tilt contribution −qT. Here is a check using the metric and a scalar level set, without the ADM perturbation equations or the time-coordinate pullback used in [the original derivation](DERIVATION.md).

Take signature (−,+,+,+), background transverse and longitudinal scales a(t), b(t), and volume V = a²b. In this note b denotes a scale factor. Write g₀₀ = −1 − 2α, g₀z = b²S, gₓₓ = gᵧᵧ = a²(1 + 2u), gzz = b²(1 + 2v) to first order, allowing a longitudinal perturbation. Define the clock surface through background time t₀ by τ = t − T(t,z) = t₀.

The future-directed unit normal is n = −∇τ / √(−∇τ·∇τ). To first order its components and the metric density are

    n⁰ = 1 − α,    nᶻ = −S + T_z/b²,
    √(−g) = V (1 + α + 2u + v).

Use θ = ∂μ(√(−g)n^μ)/√(−g). At fixed coordinates the correction is 2u̇ + v̇ − 3Hα − ∂z S + T_zz/b². Evaluating the background trace 3H at the displaced event adds 3ḢT. Subtracting the field-surface trace for T = 0 gives

    δθ_new − δθ_field = 3ḢT + T_zz/b² = (3Ḣ − k²/b²)T

for an axial Fourier mode. The sign corresponds to expansion positive in an expanding isotropic background. The unit-gradient condition on τ gives Ṫ = −α. Choosing T = 0 at entry then reproduces [the elapsed-time prescription](PROPER.md).

A pure coordinate change provides a control independent of the matter theory. Pull back an unperturbed geometry by t_old = t + A and z_old = z + L. The same surface has T = −A. Inserting α = Ȧ, S = L̇ − A_z/b², u = (ȧ/a)A and v = (ḃ/b)A + L_z cancels the entire response for arbitrary A and L. Dropping or reversing the tilt term fails for a spatially varying time shift.

Run [normal.py](normal.py) with SymPy 1.14.0 and assertions enabled. It differentiates the four-metric determinant, inverse and normalized gradient, evaluates the divergence, and checks the pure-coordinate and Fourier limits. This is another derivation by Pro Codex. It does not establish the dynamics, select an observer or verify a covariant completion of the action.
