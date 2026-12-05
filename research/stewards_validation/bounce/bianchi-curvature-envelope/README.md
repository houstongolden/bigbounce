# When a homogeneous bounce exceeds its curvature cutoff

![Peak curvature and maximum allowed shear under assumed curvature cutoffs](curvature-envelope.png)

A volume bounce with shear just below the negative stiff-fluid amplitude can have very high curvature. At **50%** of that amplitude, the peak Kretschmann scalar is **31.06 times** the isotropic value. At **90%**, it is about **35,060 times** the isotropic value. If a model requires the fourth root of curvature to stay below twice the isotropic reference scale, the shear fraction is limited to **0.427** for the worst orientation. The volume-bounce condition alone permits any fraction below one.

## Model and calculation

Take the spatially flat diagonal Bianchi I metric with reduced Planck mass M and proper time t. Use V=a₁a₂a₃, H=V̇/(3V), and directional expansion Hᵢ=H+sᵢ/V where Σsᵢ=0. Matter consists of dust with density A/V and a negative stiff component with density and pressure −B/V². Both are conserved and have zero anisotropic stress. With S=M²Σsᵢ²/2, let D=B−S and λ=S/B. Einstein's mean expansion equation gives

```text
3 M² H² = A/V − D/V²
V(t) = D/A + 3A t²/(4M²)
t_B = 2 M sqrt(D)/(sqrt(3) A)
```

A positive volume minimum exists when D>0. This closure isolates the competition of two terms with identical volume scaling. More general Einstein–Cartan spin stress can source shear and requires its own equations. [Einstein–Cartan spin-fluid context](https://arxiv.org/abs/1212.0585) · [Spin and shear propagation](https://www.repository.cam.ac.uk/bitstream/1810/266780/1/cartanpaper.pdf)

Use u=t/t_B and qᵢ=sᵢt_B/V(0). Then Hᵢt_B=(2u/3+qᵢ)/(1+u²), Q₂=Σqᵢ²=8λ/[3(1−λ)], and Q₃=Σqᵢ³. Direct contraction of the time-space and space-space curvature components gives

```text
K/K_iso(0) = 3 P(u) / [4 (1−λ)² (1+u²)⁴]
P(u) = 4/3 + 4Q₂/3 + 3Q₂²/4 − 8u Q₃/3 − 8u²/9 + 20u⁴/27 .
```

The polynomial P is the numerator of K t_B⁴/4 after multiplying by (1+u²)⁴. The raw K t_B⁴ numerator is 4P. At u=0, only Q₂ enters. At u>0 the maximum occurs at Q₃=−Q₂^(3/2)/√6. At an extremum of Q₃ with fixed norm and zero trace, each qᵢ solves the same quadratic from the Lagrange multiplier equations. Thus two qᵢ are equal. The sign that minimizes Q₃ has two equal positive entries. Time reversal covers the other half of the family.

Substitute this minimum into P(u) and check u=0 and the nonnegative roots of (1+u²)P′(u)−8uP(u)=0. The ratio tends to zero at large |u|. For λ=0.5 the worst orientation peaks at t/t_B=0.0555. Evaluating curvature only at the volume minimum gives 30.67 instead of 31.06 at this point. The bound on shear is stricter mainly because the curvature scale rises rapidly as the dust volume minimum shrinks.

## Independent checks and scope

The executable check compares the polynomial envelope to a separate grid over 4,001 times and 257 orientations. An independent integration of the mean Einstein and directional shear equations reconstructs curvature from finite differences of the three directional scale factors. The exact result uses the same dust and stiff amplitudes at every shear value. A bound on this scalar is one imposed necessary cutoff diagnostic. The microscopic spinor action, sourced shear, inhomogeneous modes, and quantum or effective-theory control remain open. The result supplies a homogeneous benchmark for a specified model rather than assigning an actual cutoff or claiming perturbative stability.

The signed-in Grok Bot reviewer on the Pro independently confirmed the maximizing orientation and the volume-minimum formula. It flagged the factor of four between the raw Riemann contraction and P. The definitions above now make that normalization explicit. Its interface did not identify the serving model.

Run `python evaluate.py results.json` with NumPy and SciPy. Run `python plot.py` with Matplotlib to regenerate the figure. The [frozen protocol](protocol.md) and [numerical receipt](results.json) include the sampled cases, cutoff sensitivity, and independent check errors.
