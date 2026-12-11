# Scale hierarchy on the smooth axial bridge

The archived bridge joins a reduced contracting exterior to the Case 1 DHOST background. This audit uses the original tensor transport wavenumber and its third harmonic. We compare the tensor principal frequency `sqrt(F) K` to the fourth root of the Bianchi I Kretschmann invariant, where `K` is the axial physical wavenumber. The principal frequency is the gradient term in the linear tensor equation. This comparison is a background-scale diagnostic.

![Top: tensor frequency falls from above the curvature scale before the bounce to below it close to the bounce. Bottom: the isolated scalar tree energy falls through the curvature scale approaching either boundary of the scalar oscillatory branch.](bridge-scales.png)

The frequency-to-curvature ratio of the fundamental is 979.73 at field clock −7 and 107.94 at −5.1 for bridge half-width 0.01. At the bounce it is 0.0004005 for the fundamental and 0.001201 for the third harmonic. Thus the early hierarchy cannot justify a uniform high-frequency approximation across the bounce.

For the isolated scalar on a fixed metric, let `Z = P_X + 4 B X`, `c_s² = P_X / Z`, and use the tree-order momentum threshold `K₂ = (30π c_s³ Z² / B)^(1/4)` from the archived truncation. Its oscillatory mode is absent between the zeros of `P_X` at −0.0202854966 and 0.0927221853. On the oscillatory side of each boundary the tree-order energy `E₂ = c_s K₂` drops below the background curvature scale while the third harmonic still has small momentum relative to `K₂`.

| Crossing | Field clock where tree energy equals curvature scale | Third harmonic momentum / tree momentum threshold |
| --- | ---: | ---: |
| Before oscillations cease | −0.0202866998 | 0.003297 |
| After oscillations resume | 0.0927255686 | 0.002143 |

For finite positive `B` and `Z`, taking `P_X` to zero from above gives `K₂ ∝ P_X^(3/8)` and `E₂ ∝ P_X^(7/8)`. This limit explains why sample maxima of the momentum ratio do not bound the hierarchy uniformly. Both DOP853 and Radau reproduce the quoted crossings at the shown precision for bridge half-widths 0.01 and 0.02. Each computation uses both 1,001 and 2,001 samples on each interval for the survey and root bracketing, then solves the zeros and crossings. The fixed-metric calculation omits scalar–metric mixing and gives no full coupled EFT cutoff. The next calculation is the on-shell angular amplitude with the coupled quadratic modes and cubic exchange terms on the same background.

## Reproduce

Use the archived `research/stewards_validation/bianchi-dhost-axial` directory from [the smooth bridge solver and receipt](https://github.com/houstongolden/bigbounce/tree/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial). Run with NumPy, SciPy and Matplotlib installed.

```sh
python -B audit.py /path/to/bianchi-dhost-axial > receipt.json
python -B plot.py
```
