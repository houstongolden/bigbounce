# A different exit surface changes the compensated contrast

Hold the two histories fixed, including their matching on the incoming scalar-field slice. Change only the surface on which the outgoing harmonic is read. At the same background exit epoch, eliminate the second harmonic of transverse orbit area in each solution. Keep the homogeneous time label fixed. This is a different geometric measurement on each history. It is not a coordinate change on one hypersurface.

| Preparation | Uniform field | Uniform orbit area through second order |
|---|---:|---:|
| Carry all modes | 0.001952892248 | 0.002142696852 |
| Reset all higher modes | 0.000004372992 | 0.000004799395 |
| Clear scalar pair and compensate tensor | 0.001952892719 | 0.001953319121 |
| Compensated minus carried | +4.70706 × 10⁻¹⁰ | −1.89378 × 10⁻⁴ |
| Difference divided by carried | +0.24103 ppm | −8.83829% |

The raw carry/reset ratio hardly moves (446.580 to 446.451). The compensated agreement is specific to the measurement. The scalar pair was free and its exit area perturbation differs sharply between preparations. Neither comparison measures a new instability or a physical splice. The percentage refers to a cubic coefficient, not a percentage variation of the metric.

## Geometry

On the exit slice let A be the fundamental tensor amplitude, v its proper-time derivative, p and ℓ the transverse and axial expansion rates, and Z the transverse logarithmic scale mode at twice the frequency. Move the surface along the background normal by ε² T cos(2u). A homogeneous displacement at this order only changes the fundamental. The orbit area mode becomes proportional to Z+pT, so choose T=−Z/p locally. Here p=0.0002418387382 is nonzero. No evolution in area time through a turning point is required.

The induced axial length gains ε² ℓT cos(2u). The graph slope squared and the product with the perturbative shift first enter at fourth order. Normalizing the length and keeping the reflection origin gives a new phase U=u+ε² ℓT sin(2u)/2. The shifted wave contributes vT/2 to the third harmonic. Inverting the phase map contributes −ℓAT/4. Hence

    R_field = 9 a₃ + 2 A Z
    R_area  = 9 [a₃ + T (v/2 − ℓ A/4)]
    R_area − R_field = T [9v/2 − 9ℓA/4 + 2pA].

The tilt coefficients are −2.30737 and −0.00518359 for the carried and compensated cases. The resulting difference comes predominantly from evaluating different events. The surfaces coincide to this order for zero Z. No assertion of equal absolute area between histories beyond the specified harmonic is needed.

[Replay](area_clock.py) takes the recorded carried cut, clears Z and its momentum, and solves for a₃ and its momentum to preserve the field-slice harmonic and slope before evolving. Both DOP853 and Radau reproduce the original two exit values and agree on the compensated change. An angular projection with 4096 points and two amplitudes checks the phase inversion using the truncated graph. It shares the time displacement and is not a nonlinear spacetime evolution. [Numerical record](action-constraints.txt)

## Constraint check

[Symbolic calculation](action_constraints.py) starts from the [restricted axial action](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/AXIAL-CUBIC-INTERACTIONS.md) in the [Case 1 theory](https://arxiv.org/html/2002.08269v2#S3.SS1). Assign the tensor order one and scalar variables order two. Eight equally spaced phases integrate the fourth-order coefficient exactly since its highest frequency is four. Remove the background lapse residual and the quadratic endpoint derivative using the transverse background equation. Differentiate with respect to scalar velocity, lapse, shift divergence and scalar amplitude.

Substitution of the frozen solver gives four exact zero residuals. The velocity and auxiliary Hessian has determinant −C. Thus D=0 alone does not obstruct this solve when C is nonzero. Removing shift advection leaves residual −Av/4. This tests the reduced equations conditional on the axial action, background identities and momentum convention. It does not derive the covariant theory or control omitted modes.

Run from the repository with Python, SymPy, NumPy and SciPy. The script extracts the frozen manuscript code and data to a fresh directory.

    bash action_constraints.sh "$HOME/Code/cubic-area-fresh"
