# Dominant-scalar transfer across the bounce

For the smooth half-width 0.2 history, continuing the curvature and its finite, pole-subtracted flux gives the following transfer from entry to exit of the negative-gradient interval. The state on each endpoint is the original pair (R, Π). At the illustrative physical bounce wavenumber k/a_B = m_Pl,

```text
(R, Π)_exit = [ 0.902964982   0.155100431 ] (R, Π)_entry
              [−0.613213833   1.002132185 ]
```

An entry displacement of one with zero flux thus exits with curvature 0.902965. The second column gives the independently specified unit-flux solution. This response concerns the canonical dominant scalar on the prescribed trajectory. The entropy-field amplitude and its subsequent curvaton conversion enter a different calculation. [Canonical background reconstruction](../canonical-matter/README.md) · [Matched smooth histories](../smooth-history/README.md)

## Variables and mass conventions

Use A=a/a_B, τ=η a_B/t_d, κ=k t_d/a_B, h=1+w(y), c=1+w_d and p=2/(3h). Then (log A)_y=p tanh y, ρ/ρ_c=sech²y, H t_d=p_d tanh(y)/cosh(y), p_d=2/(3c), and Ω=1−2 sech²y. For the adopted deformed-algebra scalar equation, v=z_S R and z_S=a φ̇/H. The canonical field satisfies φ̇²=ρ h, giving Z²=z_S²/(3 M² a_B²)=A² h/tanh²y with reduced M=m_Pl/√(8π). There is no separate V″ term to append to this curvature equation. The dimensionless flux is Π=Z² R_τ. The conformal clock g=dτ/dy=c cosh(y)/(h A) sets R_y=FΠ and Π_y=−κ² g Ω Z² R, with F=g/Z². [Scalar equation and pump](https://arxiv.org/pdf/1211.6269#page=3) · [Holonomy-corrected constraint calculation](https://arxiv.org/abs/1111.3535)

The boundaries y=±asinh(1) are Ω zeros. At width 0.2, κ=0.400860992 and k/(a|H|) equals 1.13161 at entry and 0.95239 at exit. The cutoff uses t_d=√3 p_d M/√ρ_c and the density fitted in the prior history. This is a finite-wavelength transfer diagnostic at an assumed physical scale. EFT control there, a choice of vacuum and well-posed evolution for arbitrarily large k require separate physical inputs. [Conventions and tensor comparison](../perturbation-prescription/README.md)

## Continuation and checks

Let u=κ²c, B=c cosh(y)/(A³h²), D=−u coth(y), and T=Π−DR. Then F=B tanh²y, FD=−u B tanh y, FD²=u²B. With C=A cosh(y), differentiating D gives κ²gΩZ²+D_y=u[C−(C−1)/sinh²y]. Its central value is u[1−(1+p(0))/2] because C(0)=1 and C_y(0)=0. The finite generator for (R,T) is

```text
[   FD                              F   ]
[ −κ²gΩZ²−D_y−FD²                 −FD   ] .
```

The code evaluates the combined lower-left entry with expm1 and computes log(C)/y² near zero by integrating (1+p) tanh(y) on the scaled interval. The generator is smooth and traceless, so continuity of both regular variables defines a unique continuation with conserved Wronskian. In particular R=R₀−u B(0) R₀ y²/2+O(y³), while Π=−u R₀/y+O(1). Finiteness of R alone leaves the independently specifiable finite flux undetermined. Even a jump T₊=T₋+λR₀ would preserve the determinant while changing the transfer. The calculation selects continuity of T through the unforced regular ODE. An independent metric/field constraint analysis or a boundary prescription could further test that selection.

At the endpoints Π=T+DR restores the reported basis. At κ=0 the matrix is triangular with diagonal one and upper-right ∫Fdy=0.155338882 at width 0.2. The finite-κ Wronskian differs from unity by less than 10⁻¹² across five widths. As a second integration, evolve the original singular flux system to −ε and from +ε, bridging the excision with only the leading Taylor propagation of (R,T). For width 0.2 the largest matrix-entry discrepancy drops from 1.73×10⁻⁵ at ε=0.04 to 3.96×10⁻⁹ at ε=0.0025. This checks the chosen matching and numerical solution. Coupled two-field transfer, an observable curvature spectrum and a stability claim require additional theory.

Run `PYTHONDONTWRITEBYTECODE=1 python check.py` with NumPy and SciPy. The [full numerical receipt](results.json) includes the two columns, Hubble ratios and zero-mode checks for every matched width.
