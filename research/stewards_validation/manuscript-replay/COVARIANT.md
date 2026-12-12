# Does a second shear direction change the sign test?

**No.** For diagonal flat Bianchi I with a homogeneous scalar, the extra shear enters the [negative-profile test](PROFILE.md) as another nonnegative square. This extends the test to three unequal directional rates. It leaves the scope of the positive-profile bounce calculations in the drafts unchanged.

[SymPy calculation](covariant_action.py) · [Recorded output](covariant-check.txt) · [Author decisions](SUBMISSION-CHECK.md)

## From the metric to the constrained action

Use [Ilyas et al., Eqs. 2.3–2.5](https://arxiv.org/pdf/2002.08269v2#page=5) and [Eq. 3.1](https://arxiv.org/pdf/2002.08269v2#page=6), with the Case 1 polynomial f = c₁X² + c₂X³. Take ds² = N²dt² − Σ aᵢ²dxᵢ² with positive lapse and scale factors. Write D = N⁻¹d/dt, U = a₁a₂a₃, hᵢ = D ln aᵢ, θ = Σhᵢ, q = Σhᵢ², v = Dφ and X = v²/2.

The curvature scalar is −2Dθ − θ² − q. The mixed scalar Hessian has eigenvalues Dv and vhᵢ. Thus L₁ − L₂ = v²(q − θ²) − 2vθDv and L₄ − L₃ = −v³θDv. The apparently singular coefficients reduce to J = −(c₁X + c₂X²)/2 and A = −(3c₁ + 5c₂X)/2, including their continuous values at rest.

Per unit coordinate spatial volume the original integrand equals

    NU [(q − θ²)/2 + (1 − g)X + βX² − V + γθv³/3]
      + d/dt {U [(1 + f)θ + γv³/6]}.

The second line contributes only at the endpoints for compactly supported variations. The script constructs the connection from the metric and checks the identity and all five reduced Euler–Lagrange equations before fixing N. This establishes necessary homogeneous equations. It makes no assertion about perturbation stability.

## Two independent shear components

Write the three coordinate rates as H − s + √3 r, H − s − √3 r and H + 2s. Their sum is 3H. The gravitational term per U becomes (−3H² + 3s² + 3r²)/N. Both anisotropy coordinates are cyclic, with conserved momenta 6Us/N and 6Ur/N.

Set N = 1 after variation. At H = 0 the constraint becomes W = (1 − g)X + 3βX² + 3(s² + r²), with W = −V. The volume equation uses R = (1 − g)X + βX² + W + 3(s² + r²), while the scalar equation is unchanged. Thus X ≤ W and R ≥ W still hold for the printed negative profile. The [same bound](profile-note.pdf) gives dH/dt < 0 at every regular finite-field zero under the same parameter assumptions. A smooth crossing from contraction to expansion is excluded in this sector.

The sign attribution is specific to [arXiv v2, Eq. 3.2](https://arxiv.org/pdf/2002.08269v2#page=6). The [journal record](https://doi.org/10.1088/1475-7516/2020/09/002) identifies the publication. The [Crossref record](https://api.crossref.org/works/10.1088/1475-7516/2020/09/002) returned no linked correction on December 11, 2026. The journal PDF was unavailable for comparison. Neither the typeset sign nor the simulation convention has been established here.

## Replay

With SymPy 1.14.0 in this directory run

    python -B covariant_action.py | diff -u covariant-check.txt -

This is a proposed supplement for independent review. The frozen manuscripts and their archives are unchanged.
