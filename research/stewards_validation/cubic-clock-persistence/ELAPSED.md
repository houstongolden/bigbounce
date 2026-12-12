# Can a cubic cancellation persist for freely falling observers?

**Candidate result.** On the specified analytic axial branch, a nonzero linear tensor wave rules out an identically vanishing cubic third harmonic of the transverse intrinsic Ricci difference on any open interval of equal elapsed proper time. This allows arbitrary finite incoming scalar and cubic pairs within the reduced system. It also allows a free second-harmonic displacement at the bounce, which includes the value obtained by synchronizing on the contracting entry surface.

The statement concerns the x³ reconstruction, the proper-distance phase and the domain in [the original test](README.md). It is separate from the linear expansion-response zeros. An instantaneous cancellation is still possible. No minimum signal, quantum preparation, observational sensitivity or cutoff control follows.

## Observer prescription

Assume test observers minimally coupled to the metric. Launch them orthogonally to an initial uniform-field surface with equal clock readings. Work before a caustic and with the standing wave and parity in the draft. At first order only the tensor is present. The second harmonic of the clock first appears at second order. Write the proper-time scalar, up to a homogeneous offset, as

    τ = t − ε² h(t) cos(2u).

The unit timelike gradient equation gives ḣ = −α, with α the second-harmonic lapse. Indeed the spatial gradient of τ and the shift are both second order. Their product and the squared spatial gradient first enter at fourth order. Equal-τ slices have time displacement +h. Synchronization fixes h at entry to zero. Allowing any finite value at the bounce enlarges this class. A homogeneous second-order offset affects the fundamental only at cubic order.

The [proper-phase projection](gauge.py) gives the observable

    Rτ = 9a + 2AZ + h [9v/2 + (2H⊥ − 9H∥/4) A],

where v = Ȧ. The longitudinal proper-distance contribution must be kept when changing surfaces. The background labels of proper time and t differ by a constant at zeroth order.

## Proof

Extend the [ten original monomials](PROOF.md) by Ah and vh. The clock displacement has perturbative weight two. The lapse is linear in the scalar pair plus quadratic in the linear pair, so these twelve monomials close under differentiation. The observable is a linear combination of them with background-dependent coefficients. The two additional initial tuples set h = 1 with (A,v) equal to (1,0) or (0,1) and all other data zero. The original ten have h = 0. Their exact monomial evaluation matrix has determinant 2.

Compute the first twelve Taylor coefficients of Rτ for each probe at the bounce. [The recurrence](elapsed.py) evolves the displacement alongside the six reduced variables through order 11. The resulting matrix is the monomial evaluation matrix times the transpose of the coefficient map. Nonsingularity therefore forces a trajectory with all twelve coefficients zero to have A³ = v³ = 0 initially. Uniqueness would then give a zero linear tensor throughout. Analytic continuation along the connected regular branch turns a zero on any open interval into precisely this contradiction. There is no approximation of the exit by a short Taylor polynomial.

## Enclosure and replication limits

For real shear seeds 0 through 10⁻⁵ and comoving k = 8.906660565627987 × 10⁻⁶ ± 10⁻²⁰ in paper units, [the interval computation](elapsed_certificate.py) uses the same analytic disk and Fourier error bound as [the two local-clock tests](PROOF.md). The extra differential equation adds no new division. The analyticity of the finite coefficients in shear follows from the checked branch and denominator guards at the bounce. The verified time domain remains restricted as described in [DOMAIN.md](DOMAIN.md).

At 256-bit precision use 256 samples on each of two circles centered at 5 × 10⁻⁶, with radii 2 × 10⁻⁵ and 10⁻⁵. The corresponding normalized real half-widths are 1/4 and 1/2. Direct interval Horner evaluation on one box includes zero. Partition each normalized interval into 32 equal closed pieces and bound the polynomial plus the aliasing and truncation error on each piece. Both runs place the full determinant strictly between 3 × 10⁻³⁶ and 1.7 × 10⁻³⁴. Only its nonvanishing matters. Its magnitude is basis dependent.

Run in this directory with the [same environment](README.md) and assertions enabled.

    python gauge.py
    python elapsed_check.py
    python elapsed_certificate.py

[Recorded output](elapsed-output.txt) includes symbolic closure and 108 coefficient comparisons on three additional initial tuples at each of three seeds. Those comparisons reuse the recurrence. The two sampling radii also share the implementation and interval backend. Pro Codex performed these tests. Independent replication and external scientific review of this extension remain open.
