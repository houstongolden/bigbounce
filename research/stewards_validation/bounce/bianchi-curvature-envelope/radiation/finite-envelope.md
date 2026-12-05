# Radiation and the finite-shear curvature cutoff

![Calculated shear limits under a fixed dust reference and separately normalized isotropic references](finite-radiation-cutoffs.png)

For a fixed cutoff of twice the dust-only isotropic curvature scale, adding radiation at C=0.1 lowers the shear limit from 0.427 to 0.375. At C=0.33 it falls to 0.263. Above C=0.930330, the isotropic turning point alone exceeds this cutoff. Resetting the cutoff to twice the isotropic scale of each separate model leaves a limit of 0.348 at C=1 because the absolute cutoff then rises with radiation.

| Conserved radiation amplitude C | Fixed dust reference | Same-radiation isotropic reference |
| --- | ---: | ---: |
| 0 | 0.427 | 0.427 |
| 0.01 | 0.421 | 0.425 |
| 0.1 | 0.375 | 0.414 |
| 0.33 | 0.263 | 0.390 |
| 1 | No allowed shear fraction | 0.348 |

Here A=B=M=1, the shear fraction is S/B, and C is the coefficient of the density term C/V^(4/3). At the isotropic minimum for C=0.1 the radiation-to-dust density ratio is 0.1033. The cutoff is imposed on the fourth root of K. The five marked radiation abundances are the preregistered comparison. The curves use a separate grid of 101 amplitudes.

## Curvature envelope

Let D=1−S>0, T=2S=Σsᵢ², Q₃=Σsᵢ³, X=HV and L=V²(Ḣ+H²). The mean equations give F=V+CV^(2/3)−D=3X² and L=(−V−2CV^(2/3)+4D)/6. With Σsᵢ=0, the directional orthonormal contraction reduces to

```text
K V⁴/4 = 3(L²+X⁴) + (2L+X²)T − 4XQ₃ + 3T²/4.
```

On expansion, Q₃=−T^(3/2)/√6 maximizes curvature. On contraction the opposite sign maximizes it. A fixed generic orientation can therefore peak at different curvatures on its two time branches. Maximizing over the full orientation family gives the same envelope on each branch.

With r=(V/V_min)^(1/3), the numerator is P(r)+c√F(r), with c=4T^(3/2)/√18 and P the part independent of Q₃. The stationary equation is 2√F(rP′−12P)+c(rF′−24F)=0. The solver finds roots after squaring, checks them in the unsquared equation, and compares them to the r=1 endpoint. F increases for r≥1, its only zero there is the endpoint, and curvature tends to zero at infinity.

## Isotropic exclusion and checks

At S=0, the dimensionless turning curvature scale is √[(V+2)/(3V²)], where V+CV^(2/3)=1. Equating this to 2 gives V=(1+√97)/24 and C=0.93033004884. At fixed C≥0, increasing S decreases V_min. The physical Ḣ at the minimum increases because 2Ḣ=1/V_min+2C/(3V_min^(4/3)). Each term in K=12Ḣ²+8ḢT/V_min²+3T²/V_min⁴ then increases with shear. The isotropic exclusion therefore applies to every shear orientation.

The stationary solutions recover all four dust-only cutoffs. An independent direct contraction on 2,101 volumes, 121 angles and both time branches agreed across the registered cutoff crossings to within 6.27×10⁻⁸ relative error. The sampled peak was increasing in S on all five 161-point grids. This grid evidence concerns finite-shear monotonicity of the full envelope. The isotropic exclusion uses the analytic turning-point argument.

Claude Code with Opus 5.5 on the Pro independently checked the algebra, orientation extremum and cutoff threshold. Its review clarified the distinction between one fixed orientation and the full orientation family, and between the scaled acceleration L and the physical Ḣ in the turning-point argument.

These results apply to conserved perfect fluids in homogeneous diagonal Bianchi I. The physical radiation abundance, the physical cutoff, anisotropic stresses and inhomogeneous stability remain open.

Run `python finite_envelope.py finite-envelope-results.json` with NumPy and SciPy, then `python plot_finite_envelope.py` with Matplotlib. See the [registered comparison](finite-envelope-protocol.md) and [numerical results](finite-envelope-results.json).
