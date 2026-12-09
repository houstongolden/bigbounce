# Incoming data set the strength and zeros of the curvature third harmonic

At incoming $K/|H|=0.50$, the maximum normalized curvature third harmonic over phase is **4.3730 × 10⁻⁶** with zero incoming cubic canonical momentum. It falls to **2.0582 × 10⁻⁶** with zero incoming cubic coordinate velocity, a **52.9% reduction**. The preparations start with the same linear tensor and the same induced scalar initial data. Both produce a third harmonic over a range of phases. Each also has incoming phases where the third harmonic vanishes to numerical precision. [Geometric observable](TENSOR-INTRINSIC-RICCI.md) · [Case 1 source](https://arxiv.org/abs/2002.08269)

![The curvature third harmonic versus incoming phase at the largest sampled wavenumber for two cubic preparations. Points show its nodal phases. The second panel compares peak magnitude at each wavenumber.](tensor-ricci-phase-boundary.png)

| Incoming $K/|H|$ | Peak third harmonic, zero cubic momentum | Peak third harmonic, zero cubic velocity |
| ---: | ---: | ---: |
| 0.05 | $4.3724\times10^{-7}$ | $2.0477\times10^{-7}$ |
| 0.10 | $8.7449\times10^{-7}$ | $4.0984\times10^{-7}$ |
| 0.25 | $2.1863\times10^{-6}$ | $1.0266\times10^{-6}$ |
| 0.50 | $4.3730\times10^{-6}$ | $2.0582\times10^{-6}$ |

The peak over position and phase of the total cubic curvature correction changes from $5.5750\times10^{-6}$ to $3.1604\times10^{-6}$ at $K/|H|=0.50$. That total includes the fundamental and third harmonic and can peak at a different phase from the third harmonic alone.

## Scope of the preparation test

The outgoing quantity is the normalized transverse Ricci difference on the fixed scalar-field slice. Its third harmonic is $9a_3+2AZ$ in the proper-phase convention. The incoming quadratures $x=\cos\theta$ and $y=\sin\theta$ preserve the initial quadratic energy. The linear solution is linear in these quadratures. It sources the scalar and background responses quadratically, and their feedback drives the tensor cubically. Setting the initial cubic coordinate velocity to zero supplies a homogeneous tensor solution whose initial momentum cancels the cubic source in the coordinate equation. This initial momentum also depends cubically on the quadratures. The two boundary choices therefore both give homogeneous cubic phase polynomials, while their difference isolates the homogeneous evolution of the initial momentum difference.

At $K/|H|=0.50$ the momentum preparation gives three third-harmonic roots modulo $\pi$, at $\theta/\pi\simeq-0.49819$, $0.00001155$, and $0.49815$. The velocity preparation gives one, at $0.001222$. A nonzero odd cubic on the phase circle always has a zero between antipodal phases. The measured zero locations depend on the preparation. These are zeros of the third harmonic. The fundamental is a separate coefficient.

Four integrations determine each cubic. Three held-out phases per curve test it, and Radau repeats each third-harmonic peak. Direct integrations at all fitted zeros gave residual third harmonics below $3.4\times10^{-19}$. A separate phase-position grid checks the predicted spatial envelopes. Codex/Astra independently verified the cubic dependence, the nodal argument, and the interpretation of the boundary difference. This comparison measures sensitivity across two preparations and neither supplies a physically prepared vacuum. Locating where the forced contribution accumulates requires integrating its source with a retarded response kernel. [Numerical records](tensor-ricci-phase-boundary.json)

## Reproduce on CPU

Python 3.14.4, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2 on the Pro.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_ricci_phase_boundary.py > phase-replay.json
cmp tensor-ricci-phase-boundary.json phase-replay.json
python -B plot_tensor_ricci_phase_boundary.py
```
