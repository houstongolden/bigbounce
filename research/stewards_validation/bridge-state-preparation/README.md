# Linear state preparation through the smooth axial bridge

The smooth bridge defines a particular background for evolving a linear tensor mode. Its canonical oscillator is $q=\sqrt Vh$, with $V=\exp(3\alpha)$ and squared frequency $FK^2-3\dot H/2-9H^2/4$. We compare three normalized initial pairs on each of three contracting slices, at field clock −7, −6 and −5.1. The choices are instantaneous oscillator data, leading WKB data differentiated at the starting slice, and the normalized principal pair of the archived transport. The principal-pair transformation to the canonical momentum includes $3Hq/2$.

| Mode | Normalized exit amplitude over preparations and starts, width 0.01 | Width 0.02 |
| --- | ---: | ---: |
| Fundamental | 198.9963–199.2941 | 198.9960–199.2938 |
| Third harmonic | 126.2015–126.2470 | 126.2012–126.2467 |

The direct solver propagates each state separately. The second implementation composes a fundamental matrix from the earliest slice to each initial slice and the exit. Across 72 matched amplitudes, the methods agree within 2.48 × 10⁻¹⁰ relative. DOP853 and Radau agree within 1.51 × 10⁻⁸ relative. The largest Wronskian defect in either computation is 4.45 × 10⁻⁹. These are benchmark amplitudes in the archived model’s units and the stated mode normalization. The exercise checks finite-clock linear preparation on the archived geometry. A covariant exterior state, coupled cutoff and third-order initial data are still open.

## Reproduce

From a Git copy with access to the [pinned archived bridge](https://github.com/houstongolden/bigbounce/tree/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial), run with Python, NumPy and SciPy. The direct run does 72 independent integrations. Prefer the fundamental-matrix replay for a quick check.

```sh
mkdir -p bridge-state-replay
git archive 219f8ab74431bd48f064563f0faeb42e515a1984 research/stewards_validation/bianchi-dhost-axial |
  tar -x -C bridge-state-replay
cp research/stewards_validation/bridge-state-preparation/canonical-start*.py bridge-state-replay/
cd bridge-state-replay
python -B canonical-start-fundamental.py > canonical-start-fundamental.json
python -B canonical-start.py > canonical-start.json
```
