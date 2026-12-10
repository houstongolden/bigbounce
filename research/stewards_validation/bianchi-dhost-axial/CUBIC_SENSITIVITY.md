# Input sensitivity of the outgoing third harmonic

The signed third-harmonic coefficient changes sign when the input clock
or wavenumber moves away from the reference preparation. The coefficient
changes by at most 0.022% under the tested changes in the smooth switch.
This separates a sensitivity to the finite-clock preparation from the
small response to these two local changes in the interpolation.

![Signed exit coefficient and percent of absolute contributions sourced before the bridge.](cubic-sensitivity.png)

| Change from reference | Displacement exit | Velocity exit | Before-bridge share, displacement | Before-bridge share, velocity |
| --- | ---: | ---: | ---: | ---: |
| Reference | −877.034 | +8818.234 | 99.427% | 99.998% |
| Earlier launch, φ = −5.5 | −124.016 | −19107.062 | 94.939% | 99.992% |
| Later launch, φ = −4.7 | +392.567 | −3420.681 | 99.445% | 99.987% |
| Longer wavelength, k/k₀ = 0.8 | +749.922 | −5885.988 | 99.460% | 99.9999% |
| Shorter wavelength, k/k₀ = 1.2 | +1144.102 | −11874.230 | 99.490% | 99.995% |
| Slower switch, steepness 0.8 | −877.222 | +8818.557 | 99.427% | 99.998% |
| Faster switch, steepness 1.2 | −876.886 | +8817.995 | 99.426% | 99.998% |

Each share divides the magnitude of the earlier contribution
by the sum of magnitudes of the three window contributions.

## Setup

Vary one input at a time around half-width 0.02, input clock −5.1, switch
steepness 1, and $k_0=8.906660565627987\times10^{-6}$. Rescale the compact
switch's log-odds and its derivative by the steepness, then refit the
volume-matching shift for each profile. At each new input clock or
wavenumber, set the initial displacement pair to $(1,0)$ or the
velocity pair to $(0,V_i\sqrt{F_i}K_i/P_{\rm unit})$. All runs reset
the higher-order dynamical coordinates at the chosen input clock. The
canonical units and outgoing slice remain fixed.

The excitation at a new input clock is a different finite-clock
preparation. An experiment that carries the full state between those
clocks addresses a different question. The third-harmonic coefficient
here is normalized by outgoing physical wavenumber squared and uses
the original report's convention for the transverse Ricci difference.
For dimensional comparisons between different $k$, restore that
common normalization and the corresponding physical wavenumber factor.

## Verification and limits

On 301 sampled bridge clocks per case the scalar kinetic coefficient,
tensor gradient coefficient and minimum angular gradient determinant
were positive. This is a sampled screen on the specified interpolations,
which use the Case 1 interior of [DHOST Bounce](https://arxiv.org/abs/2002.08269).

Independent vertex and constraint probes passed at three transition
clocks for all nine switch–wavenumber combinations. The production
simulation grid varies one input at a time. Forward propagation and
adjoint quadrature agree within
$2.60\times10^{-8}$ relative across the 42 window terms. The maximum
absolute closure discrepancy against the direct exit is
$2.19\times10^{-5}$. A wider grid would be needed to determine a
physical envelope. These classical axial trials do not specify a
quantum incoming state or predict an observable.

## Replay

Run with the Python, NumPy and SciPy versions pinned in the
[cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_sensitivity.py > sensitivity-replay.json
cmp cubic-sensitivity.json sensitivity-replay.json
python -B plot_cubic_sensitivity.py
```

The plot used Matplotlib 3.11.2. Independent Codex Astra review checked
switch consistency, volume matching and wavenumber normalization.
