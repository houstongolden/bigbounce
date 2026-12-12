# Can a cubic initial adjustment cancel the paper's signal on three clocks?

**No, with the specified lower orders fixed.** At the manuscript exit the smallest possible maximum absolute coefficient among these three clocks is about **5.985 × 10⁻⁶** in the paper's normalization. This is an optimization over the incoming cubic tensor pair. It measures the cost of requiring one preparation to cancel the same harmonic on three different slices. It gives no detection threshold or bound over arbitrary scalar or linear states.

## Which wave?

Use [the manuscript at 7198aeb0](https://github.com/houstongolden/bigbounce/tree/7198aeb0a22228c76333c3e62c6cb852f2b0ba1c/papers/cubic-boundary-response), the positive profile, nominal bounce shear 1.7725104203235656 × 10⁻⁶ and fixed decimal k = 8.906660565627987 × 10⁻⁶. The entry at φ = −0.16 has (A,P) = (0.8192279148168076,−0.46656965309535636), momentum unit 1.094606789093913 × 10⁻⁵ and zero higher-order data before any cubic adjustment. Observers start synchronized, h(entry) = 0. Compare slices at the background labels of the bounce and exit φ = 0.0931431588607898.

The normalized bounce velocity v/A ≈ −6.298055 × 10⁻⁶ has the opposite sign to the [two exceptional synchronized windows](SYNCHRONIZATION.md). Their shear also differs. All three untuned coefficients already differ from zero at the bounce. This preparation has order zero there.

| Normalized cubic coefficient | Bounce | Exit |
| --- | ---: | ---: |
| Constant field | 0.0019496412790 | 0.0019528922512 |
| Constant kinetic scalar | 0.0019496412783 | 0.0019528862708 |
| Equal elapsed time | 0.0019543757456 | 0.0019648560253 |

The [interval output](paper-wave-output.txt) treats decimal inputs as exact. The result concerns the coefficient of ε³ cos(3u) for each slice's normalized proper-distance phase. The slices are distinct geometric prescriptions. Their values need not be identical.

## Why the minimax value is sharp

Write the constant-field result as R = 9a + 2AZ. For the same preparation the other two are R + δₖ and R + δₑ. With y = dφ/dt, v = dA/dt and α the second-harmonic lapse,

    L = 9v/2 + (2H⊥ − 9H∥/4) A
    δₖ = L α / (dy/dφ)
    δₑ = L h,     dh/dt = −α.

The [proper-phase check](gauge.py) gives L. The lapse convention follows from the [paper equations](../../../papers/cubic-boundary-response/FACTS.md). A positive lapse perturbation gives α − 2Z in the inverse kinetic momentum factor and Gα in the gradient factor. On a graph displaced forward by T, the first variation of X = y²/(2N²) is y²[(dy/dφ)T − α], with the common harmonic and perturbation power suppressed. Setting this variation to zero gives the **positive** sign in δₖ. The [symbolic check](clock_sign.py) tests both signs. Only regular local kinetic patches at the two endpoints are used.

The cubic variables never enter these displacements. Changing either component of the incoming cubic pair translates all three outputs by the same real number. At exit δₖ < 0 < δₑ. The triangle inequality implies that at least one absolute output is at least (δₑ − δₖ)/2. Centering the two extremes around zero realizes this bound. The middle value lies between them.

To verify that this translation is attainable even with zero incoming cubic momentum, propagate a unit cubic coordinate displacement U from entry with W = 0 under

    dU/dt = W,     dW/dt = −3H W − 9F K² U.

Here K is the proper wavenumber. The exit gain 9U ≈ 8.999061599 is strictly positive. The centering displacement −(2R + δₖ + δₑ)/(18U) is approximately −0.00021767504607. With both incoming components free the optimal translation remains unique while the realizing pair need not be unique. This is an endpoint result. Optimizing at another time can require a different adjustment.

## Reproduction

Run in this directory with assertions, Python 3.12, python-flint 0.9.0, SymPy, NumPy and SciPy.

```sh
python clock_sign.py
python gauge.py
python paper_wave.py
python paper_wave.py calibrated
python paper_check.py
python paper_check.py refined
```

[Validated transport](paper_wave.py) reuses the [Taylor enclosure](SYNCHRONIZATION.md). Evolve the background backward, retain only H,y,s and log axial scale at entry, then initialize the physical wave. Since s times volume is conserved and the bounce volume is one, v at entry equals P times the fixed momentum unit times s(entry)/s(bounce). Propagate the reduced wave, scalar pair, elapsed displacement, cubic pair and unit displacement response forward. The backward leg's zero perturbations do not set the incoming wave. Each printed interval endpoint has its own rounding enclosure.

[Full-state comparison](paper_check.py) augments the manuscript's 14 equations with a passive clock and directly reshoots the centered initial displacement. [Default background](paper-check-output.txt) matches the archived field output to within 10⁻¹⁰. Its exit field value differs from the decimal-input enclosure by about 3 × 10⁻¹², larger than the difference between the two perturbation solvers. [Tighter background integration](refined-output.txt) reduces this discrepancy to about 7 × 10⁻¹⁴. Agreement of two solvers sharing one background cannot establish that background's accuracy.

## Calibration and interpretation checks

The [exact 1% bracket](DOMAIN.md) contains a root for the shear fraction at the pinned reference φ. [Reintegrating across that entire bracket](calibrated-output.txt), with k, momentum unit and entry state held fixed, gives half-range ≈ 5.984878787 × 10⁻⁶ versus ≈ 5.984877262 × 10⁻⁶ at the nominal seed. This comparison changes the background shear alone. It does not repeat phase selection or recalibrate k. The field-only exit coefficients are about 0.00195289224955 and 0.00195289225116 respectively.

Claude Sonnet 5.5 reviewed the affine argument and an earlier implementation by inspection. It questioned the lapse sign, nonzero gain and observer assumptions. The sign test and unit-response integration above address the first two. The h near 49.76 in the [exceptional-box study](SYNCHRONIZATION.md) comes from a different wave and a different optimization. Here h at entry is exactly zero. The time-displacement convention and fixed lower orders are essential. Both shifts contain the same tilt factor. Enclosing them separately can widen the resulting difference conservatively.

This is a candidate supplement to the paper's affine cancellation result. It restricts simultaneous cancellation under three specified clock choices at a single exit. It neither forbids a zero under any individual choice nor establishes a general lower bound under other initial conditions. Detectability, physical generation of the preparation, exterior matching, novelty and independent reproduction remain open.

**Allowing more initial freedom.** [Scalar and cubic pairs](TWO-SURFACE.md) suffice to erase all three exit coefficients together. The two-surface comparison leaves a much smaller positive residual.
