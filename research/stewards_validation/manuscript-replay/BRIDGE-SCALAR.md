# What does the modified exterior actually prepare?

The [original contracting branch](BRANCH-PHASE.md) provides very little acoustic propagation for the tuned modes. On the [archived smooth ADM bridge](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/SMOOTH-EXTERIOR-BRIDGE.md), the tuned cubic-correction **linear scalar** instead accumulates about 39.62 radians of principal phase from φ = −5.1 to exit. The curvature component of each of two real initial columns changes sign repeatedly before φ = −0.16. A separate calculation finds classical **linear tensor** data matching the interior fundamental used in the cubic-response paper. The two exercises address different waves. Neither selects a physical state.

[Calculation](bridge_scalar.py) · [Pinned replay](bridge_scalar.sh) · [Output](bridge-scalar.txt)

## A change of model before the interior

The bridge blends the Hubble rate and scalar velocity about φ = −0.04 with half-widths 0.005, 0.01, 0.015 and 0.02. It reconstructs the matter coefficients, matches volume and anchors the longitudinal scale to the original interior at the right edge. The cubic-response paper sets its data at −0.16, **before** every transition. Even at the same field label the exterior and original trajectories there differ.

| At −0.16, cubic paper seed | Original | Modified |
| --- | ---: | ---: |
| H | −1.07022 × 10⁻⁵ | −1.38423 × 10⁻⁵ |
| Field velocity | 1.61187 × 10⁻⁴ | 5.15876 × 10⁻⁵ |

The widest switch ends at −0.02, just after the original contracting g = 1 event. Matching at the right edge preserves the interior **from that edge onward**. It cannot justify using every original entry observable on the modified geometry.

## Scalar test

Use the axial metric–scalar constraint system of [Section II](axial-readout.pdf), with the bridge's instantaneous matter, braiding and curvature coefficients. In the supplied unitary ADM action the switch functions depend on the field clock. Lapse variations at fixed field leave them unchanged. The principal coefficient does require time derivatives of the switched G and D, including the switch derivative. The archived reconstruction supplies both. We use only its cubic curvature correction. The term “cubic” here describes F − 1 proportional to X³. The propagated scalar is first order in perturbation amplitude.

Compute the interior D crossing, tune k = 3s a∥ / √(−G) there and keep that comoving wave fixed along each continuation. Evolve two initial columns of (ζ, V u / P*) from −5.1. Here u is the manuscript's half-momentum per volume, V the volume and P* = 1.094606789093913 × 10⁻⁵ a fixed coordinate scale. The first implementation reconstructs lapse and shift and evolves the canonical momentum. The second uses p = u − Δζ, with Δ = 3s. Since VΔ is constant this is a constant shear of the canonical pair. With L = Δ² + Gq the shifted equations are

    Cα = Dp − Lζ,       ζ̇ = Δζ + Dα,
    d(Vp)/dt = V[(Fq − 3Δ²)ζ + Lα − Δp].

The second implementation transforms both input and output to the first convention. We test the transfer determinant against unity and compare matrix entries. The code evaluates positivity of C and the axial principal gradient at solver evaluation points. It integrates the principal phase alongside the states. It also counts successive opposite signs of ζ on 4,001 samples from −5.1 to −0.16 after removing samples below 0.0001 of that column's maximum absolute amplitude. This gives numerical evidence of reversals independent of a phase interpretation. It is not a certified zero count or an all-direction stability proof.

## Tensor handoff

For the cubic paper shear seed and its reference tensor fundamental, hold k = 8.906660565627987 × 10⁻⁶ and P* fixed. Use P = V Ȧ / P*. First evolve the original initial pair to the right edge on the original background. Then solve backward through the bridge and check by propagating forward again. This is a boundary-value construction with two adjustable real numbers for two target numbers.

| Field location | A | P |
| --- | ---: | ---: |
| Original input at −0.16 | 0.81923 | −0.46657 |
| Required bridge input at −0.16 | 0.82654 | −0.45710 |
| Required bridge input at −5.1, half-width 0.01 | −0.0443254 | 14.37241 |

The large early P uses the same fixed momentum unit. It has no direct energy interpretation. Copying the original input onto the modified trajectory at −0.16 misses the target at the right edge by about −0.00752 in A and −0.00936 in P. This comparison holds the comoving label and normalized coordinates fixed. It does not match physical energy. Even exact linear agreement leaves the twelve higher-order initial coordinates of the cubic packet undetermined.

## Reproduction and limitations

Run `bash bridge_scalar.sh bridge-build` from this directory with a fresh destination, Git history containing the archived bridge and Python with NumPy and SciPy. The wrapper extracts the pinned source tree. The code uses the archived calibration (1.772509973276885 × 10⁻⁶) and rebuilds the exterior separately for the axial and cubic manuscript seeds (1.7725099365127051 and 1.7725104203235656 in the same units of 10⁻⁶). The two fixed seeds replace only the calibration assignment in the pinned constructor. Constants such as the tensor momentum unit are held fixed.

An initial integration at width 0.02 encountered a floating-point switch argument rounding to one just inside the endpoint. The replay returns the flat endpoint value and zero slope if the normalized coordinate reaches either endpoint numerically. It checks the nearest interior floats and promotes warnings to errors. No upstream file changes.

Across 20 runs (four widths, one archived seed run and two background solver choices for each manuscript seed), the scalar phase ranges from 39.61961 to 39.61969 radians, rounded outward. All four columns tested per run (two equivalent representations of two states) show 12 sampled sign changes each. Replaying the early tensor pair gives maximum absolute component error below 6 × 10⁻¹² at the target. The incoming states were obtained by inversion, so this is a consistency check.

Switching DOP853 to Radau in the archived routines that accept a method changes the compared transfer entries, phase and required pair at −0.16 by less than 1.6 × 10⁻⁶ relative. This changes the exterior background and scale integration. The archived interior and the new perturbation solves still use DOP853. Both momentum implementations share background and constraints. All tolerances are numerical checks. There is no independent action reconstruction here, no continuous stability enclosure for the bridge, no mixed-correction bridge and no established vacuum or nonlinear completion.

A Claude Code Sonnet 5.5 text review of the initial transfer calculation checked the canonical shift, derivative terms and normalization dependence. It emphasized the limits of inversion. The required pair is a different preparation on the modified background. No jump at −0.16 is applied to an evolving solution. The archived G derivative includes evolution of X even after the switch finishes. Only the derivative of the switch itself is confined to the transition.

## Separate evolution by eliminating the lapse

[Equation check](bridge_flux.py) · [Replay](bridge_flux.sh) · [Results](bridge-flux.txt)

Use the axial paper's seed. Stop at the right edge of each switch, where D is still negative. Define the flux Π = V C(ζ̇−Δζ)/D² = V(u−Jζ/D), with J = Δ(D+Δ)+Gq. Differentiating, using Δ̇ = −3HΔ and q̇ = −2(H+2s)q, gives

    ζ̇ = Δζ + D²Π/(VC),
    Π̇ = −ΔΠ − V [m + q g/D²] ζ,
    m = Δ² [3 + (2Δ−3H)/D − Ḋ/D²],
    g = D(Ġ + (H+2s)G − FD) − GḊ.

Here g denotes the principal gradient numerator only. Unlike the regular propagation, this evolution directly depends on the derivatives of the switched coefficients. Transform the input and output momenta by subtracting and restoring VJζ/D, respectively. The implementation divides Π by P* and converts proper-time derivatives to field derivatives by dividing by y.

Run `bash bridge_flux.sh flux-build` with a new destination. The largest relative difference among 16 transfer entries is below 3.8 × 10⁻⁹. All four flux determinant errors are below 2 × 10⁻¹¹. This tests the exterior-to-interior leg only. Continuing this eliminated equation through D = 0 would invalidate the test. Both calculations share the same background, physical assumptions and DOP853 integrator. Agreement checks implementation consistency and derivative terms, without independently verifying the action.

[Symbolic sign test](bridge_identity.py) uses SymPy. A negative sign in an initial reviewer prompt was wrong. The manuscript's momentum and shift equations imply u̇ = (Fq−Δ²)ζ − (Δ+3H)u **+ Jα**. Run `python -B bridge_identity.py`. Replacing the plus by a minus leaves a residual −2Jα in Π̇/V. The transfer implementations already used the positive sign.

[Full cubic comparison](BRIDGE-FULL.md) tests what the matched tensor pair leaves undetermined.
