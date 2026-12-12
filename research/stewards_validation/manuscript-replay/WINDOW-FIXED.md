# Can one short background-time window cancel both responses for every state?

**Locally no, if the background kinetic density is changing.** For a single axial mode the instantaneous zeros of lapse α and kinetic perturbation δX coincide on a uniform-field slice. Their proper-time averages generally require different settings even with perfect control of the wave and clock. Here “zero” means a vanishing linear map for **every** initial scalar state. An individual state can give different cancellations.

[Symmetric derivation](LAPSE-WINDOW.md) · [Axial manuscript](AXIAL-REVISION.md) · [Fixed initial time calculation](window_fixed.py) · [Output](window-fixed.txt)

## A common clock and a fixed basis

Choose a normalized nonnegative kernel K on [−1,1] with mean μ and variance v > 0. Write t = c + hr and let b = c + hμ be the kernel centroid, before any observable-dependent weighting. Q denotes physical squared wave number at the original crossing t₀. Hold the comoving wave fixed in each propagation. Write f(Q,t) = a(Q,t)P(Q,t,tᵢ), the response on an initial basis fixed at tᵢ. The propagator P is invertible for the regular system. At the instantaneous root f = 0, derivatives of P drop out of the first derivatives of f. The Jacobian in (Q,b) is the instantaneous one multiplied on the right by P, so it retains full rank.

For a smooth scalar W nonzero near t₀, integrate W(t)f(Q,t) against K(r)dr. At fixed Q,b its expansion is

    W(b)f(Q,b) + (v h²/2) ∂²ₜ(Wf)(Q,b) + O(h³).

Subtract the unweighted equation after division by W(b). At the instantaneous zero only v h² (Ẇ/W) fₜ survives through second order. This is exactly the centroid direction of the Jacobian. Thus with c₂ and Q₂ defined for the unweighted symmetric box in the [earlier calculation](LAPSE-WINDOW.md),

    b = t₀ + v [3c₂ − Ẇ/W] h² + O(h³),
    Q = Q₀ + 3v Q₂ h² + O(h³).

The time derivative is evaluated at t₀. For symmetric kernels the remainder improves to O(h⁴) by reflection. For skew kernels the nominal center also moves by −μh. The two settings are locally unique by the implicit function theorem, assuming smooth evolution, continuous tuning and small support inside the regular interval.

Since δX = −2Xα, the kinetic centroid minus the lapse centroid is −v(Ẋ/X)h² + O(h³). With Ẋ ≠ 0 the two unique solutions separate for all sufficiently small positive h. Equivalently, at the lapse root the kinetic row normalized by −2X(b) is v(Ẋ/X)h² fₜ + O(h³), nonzero by rank. This is a statement about linear perturbations with the same averaging kernel. It is neither a detector prediction nor a statement about the kinetic density of an averaged field.

## Numerical test on the central trajectory

Run `python -B window_fixed.py` with the [proper-time dependencies](PROPER-REPLAY.md). This check reuses the background equations, initial data and profiles. It reintegrates the background by DOP853 and starts two independent columns at the mean bounce in curvature and half-momentum divided by the fixed crossing volume. It solves for the shift and evolves the momentum directly, accumulating the mean by an extra pair of differential equations. The earlier script instead uses a moving initial slice, per-volume momentum, a reduced matrix, Radau background and Gauss–Legendre quadrature. Both implementations assume the same physical constraints. Neither provides independent verification of the action.

The 48 solutions cover both corrections, both weights, three half-widths and four kernels. The kernels are 1/2, 3(1−r²)/4 and (1±r)/2. Their variances are 1/3, 1/5 and 2/9 for either ramp. Reflecting the ramp removes odd powers when comparing the pair. At h = 0.0001 the unweighted and kinetic box centroid shifts divided by h² are approximately +1.299759 and −0.055053 for both corrections.

In 24 additional evaluations the script holds the lapse settings fixed and reads the kinetic row there. It expresses that residual in units of a fractional Q change and a centroid change, each scaled by h², using the local unweighted response matrix estimated by finite differences. For the box at h = 0.0001 the centroid component is +1.354812 for both models. This has the opposite sign to the center adjustment required to remove it. Every kinetic residual exceeded the corresponding refined lapse residual by over 1,000 times in the code's scaled maximum norm. The scaling factors on the two columns are 10⁷ and 10³. These are numerical checks, without rigorous error bounds.

A Claude Code Sonnet 5.5 text review checked the earlier symmetric expansion conditional on the supplied equations. It did not run either implementation or review this generalization. The mixed fractional wave coefficient near 30 remains a numerical estimate. No integer identity, external replication or novelty claim follows.

## Reviewer challenge and negative control

A second Claude Code Sonnet 5.5 text review checked the generalization and asked for an explicit test of the wave component and a stationary weight. It did not execute the tests. The common kernel uses **background** proper time on the prescribed slices. A clock integrated along a perturbed worldline would require a separate calculation including the displacement of the sampling times. The result makes no claim for that clock.

The revised script predicts the centroid residual directly from 2vẏ/y at the crossing, independently of fitted shifts. It requires the wave residual in the scaled parameter basis to decrease by at least 35% at each halving and stay below 25h in magnitude. It also replaces X/X₀ by the synthetic weight 1 + 10(t−t₀)², with time in model units. This changes the weighting while keeping its derivative zero at the crossing. For all 24 controls the absolute scaled centroid component stays below 3h. These are checks on the sampled widths with tolerances selected after inspecting the earlier results. The analytic Taylor expansion supplies the asymptotic claim. The control does not simulate a different background with stationary X.
