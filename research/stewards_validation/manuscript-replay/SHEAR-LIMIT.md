# The small-shear scale of all three clock roots

The [local-clock expansion](../axial-expansion-bracket/ORIENTATION.md) predicts the leading and first orientation-dependent terms for field and kinetic surfaces. Here we carry the synchronized elapsed-time variable explicitly and check the three prescriptions in one normalization. The two elapsed-time rows are the additional cases. No literature priority or observational interpretation is claimed.

Let f = 3sᵢ²/ρᵢ and σ = sign(sᵢ)√f. At fixed field endpoints write r² = aσ² + bσ³ + O(σ⁴), where r is the physical entry wave number divided by |Hᵢ|. Then

    r± / √f → √a,       (r₊ − r₋)/f → b/√a.

The clock roots approach zero with the shear. A nonzero limiting value of r/√f does not give a finite-wavenumber root at isotropy.

| Model | Clock | √a | b/√a |
|---|---|---:|---:|
| Mixed | Elapsed | 4.118630 | 0.000165115 |
| Mixed | Kinetic | 4.353301 | 0.000180037 |
| Mixed | Field | 4.582638 | 0.000213027 |
| Cubic | Elapsed | 3.525485 | 0.000146116 |
| Cubic | Kinetic | 3.687679 | 0.000154171 |
| Cubic | Field | 3.842363 | 0.000177965 |

## Derivation

Use the [shifted momentum equations](../axial-expansion-bracket/MPFR.md), denoting their momentum p by P. Dots refer to background proper time. Use isotropic quantities on the right. Let wᵢ = |Hᵢ|, ẇ = −3Hw, İ = w, Iᵢ = 0 and Q = wᵢ²(w/wᵢ)^(2/3). Then s = σw + O(σ³). The mean background corrections start at order two. At unit incoming curvature, ζ = 1 + 3Iσ + O(σ²). The squared physical wave number is Q[aσ² + (b−4Ia)σ³] through third order.

Set b to zero temporarily. Write each of P, lapse α and elapsed shift T as σ² times a subscript-two coefficient plus σ³ times a subscript-three coefficient. Define J = FQa − 27w² and L = 9w² + GQa. From the exact constraint D changes by −wσ, giving

    C α₂ = D P₂ − L
    C α₃ = D P₃ − wP₂ − 3I L + 4I GQa
    Ṗ₂ = J − 3HP₂
    Ṗ₃ = 3I J − 4I FQa − 3wP₂ − 3HP₃
    Ṫⱼ = −αⱼ,     Tⱼ(entry) = 0.

Here D = H − γy³/2 at isotropy. At either endpoint put B = 3γy³/2, subtracting 3Ḣy/ẏ for the kinetic clock alone. The term in the endpoint tilt proportional to squared wavenumber multiplies a second-order displacement and starts at fourth order. The entry kernel therefore requires

    P₂ = B L/(C+BD),      P₃ = B wP₂/(C+BD).

At exit compute Rⱼ = −Pⱼ − Bαⱼ, adding 3ḢTⱼ for the elapsed-time prescription only. R₂ is affine in a. Solve R₂(a) = 0. Restoring b adds b times the slope R₂′ to R₃, so b = −R₃(a)/R₂′. All six numerical slopes are nonzero and a is positive. This is a local asymptotic calculation assuming smooth regular backgrounds, invertible entry conditions and regular endpoints. It does not prove global uniqueness for varying shear.

## Checks

[Implementation](shear_limit.py) computes the coefficients from isotropic evolution before calculating finite-shear roots. [Results](shear-limit.txt) compare the orientation average divided by √f and the split divided by f with the predictions. Across six cases, maximum relative discrepancies are 0.500% and 0.996% at f = 0.01. They decrease to 0.000504% and 0.00101% at f = 0.00001. No bound between tests is implied. The [calibration audit](AXIAL-CALIBRATION.md) distinguishes input changes from trajectory error.

    python -B shear_limit.py
