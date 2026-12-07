# Flavor routing of the Paper 1A scalar gap

The scalar exchange of a flavor-summed axial current keeps the repulsive sign in Paper 1A's convention. It gives a different multiplicity from the separate flavor-singlet NJL example. For a flavor-universal current and a common four-ball cutoff, the linearized scalar gap equation has **no factor of** $N=N_fN_c$. At the paper's bookkeeping ceiling the magnitude of the dimensionless scalar exchange coupling is **0.238732** for $N=1,3,9$. The separate singlet benchmark with the same bare coefficient has magnitudes 0.238732, 0.716197 and 2.148592.

## Contact and exchange

Take $N$ Dirac fields with internal labels $i$ and a common minimal axial current. In the convention of Paper 1A, write

$$
J_5^\mu=\sum_i\overline{\psi}_i\gamma^\mu\gamma^5\psi_i,\qquad
\mathcal L_{\rm int}=\lambda J_5^\mu J_{5\mu},\qquad
\lambda=-\frac{3\kappa}{16}\frac{\gamma^2}{1+\gamma^2}.
$$

The minimal coefficient follows from setting the non-minimal coupling to zero in Eq. 23 of the primary source, with $\kappa=8\pi G$ and the declared Lorentzian conventions. The Einstein–Cartan limit is $\lambda=-3\kappa/16$. [Freidel, Minic and Takeuchi](https://arxiv.org/pdf/hep-th/0507253#page=6)

The signed, anticommuting axial Fierz row in Paper 1A has scalar coefficient $+1$. Keep the internal labels attached to their spinors during the exchange. For each $i,j$, the new scalar bilinears are $\overline{\psi}_i\psi_j$ and $\overline{\psi}_j\psi_i$. With $B_{ij}=\overline{\psi}_j\psi_i$, the scalar term is

$$
\mathcal L_{S}=\lambda\operatorname{tr}(B^2)
=\lambda\operatorname{tr}\bigl[\left(B-\frac{\operatorname{tr}B}{N}\mathbb 1\right)^2\bigr]
+\frac{\lambda}{N}(\operatorname{tr}B)^2.
$$

The basis identity and the field-exchange sign concern separate steps. The Clifford contraction is $\sum_\mu\gamma^\mu\gamma^5\gamma_\mu\gamma^5=-4\mathbb 1_{\rm spin}$. With one Grassmann exchange this gives the scalar coefficient $+1$. The source already reports this Dirac coefficient and explicitly scopes the separate NJL benchmark. The new check keeps the internal tensor through projection and the self-consistency equation. [Paper 1A source at the audited revision](https://github.com/houstongolden/bigbounce/blob/771fefb9dca72bf1cfb6e19fa4a4bf5a66f79bd3/arxiv/paper1a_ech_nogo.tex#L4810) · [Nieves and Pal](https://arxiv.org/abs/hep-ph/0306087)

## Check starting from the original axial contact

In a homogeneous, parity-even scalar Gaussian background, let $C_{ij}=\langle B_{ij}\rangle$. The local spinor contraction is proportional to the spin identity with coefficient $C_{ij}/4$. Each direct axial trace vanishes. Exchange in Wick's rule contributes a minus sign, and the contracted spin trace is $-16$. Their product divided by $4^2$ gives

$$
\langle J_5^\mu J_{5\mu}\rangle_{\rm scalar\ Gaussian}
=\operatorname{tr}(C^2).
$$

This is a check using the original vertex. It also verifies why the other Fierz bilinears need no second mean-field contribution when using the scalar Hartree projection of the exchanged row. Doing both would count the same contraction twice. In the mass-term convention $-\overline{\psi}M\psi$, the derivative of $\lambda\operatorname{tr}(C^2)$ gives $M=-2\lambda C$.

For a constant Hermitian $M$ in the chiral limit, with a regulator common to the internal labels, the free Dirac trace at each eigenvalue gives

$$
C(M)=-4 \int_{p_E^2\le\Lambda^2}\frac{\mathrm d^4p_E}{(2\pi)^4}
       M(p_E^2\mathbb 1+M^2)^{-1}.
$$

Every hypothetical nonzero real eigenmass $m$ would therefore satisfy

$$
1=8\lambda \int_{p_E^2\le\Lambda^2}\frac{\mathrm d^4p_E}{(2\pi)^4}
                    \frac{1}{p_E^2+m^2}
=\frac{\lambda}{2\pi^2}
\left[\Lambda^2-m^2\log\left(1+\frac{\Lambda^2}{m^2}\right)\right].
$$

The bracket is positive. The minimal coefficient is nonpositive for real Immirzi parameter, so the only solution is $M=0$. The sign conclusion extends to a convergent nonnegative Euclidean loop weight in the same ansatz. For the sharp cutoff, the positive-coupling bifurcation is at $\lambda_{\rm crit}=2\pi^2/\Lambda^2$. No extra internal trace remains in this equation for one mass eigenvalue.

## Consequence for the paper and exhibits

The toy operator $G_s(\operatorname{tr}B)^2$ produces a singlet mass proportional to $G_s\operatorname{tr}C$, so its attractive threshold is $2\pi^2/(N\Lambda^2)$. In contrast, the matched singlet coefficient of the minimal exchanged operator is $G_s=\lambda/N$. Its factor of $N$ then cancels. For the original current, the formal positive-sign control at $\Lambda=M_{\rm Pl}$ remains subcritical even with nine components. The regulator-profile and two-condition matching results still hold at fixed dimensionless coupling. Their artificial control $g=27/(4\pi)$ should be labeled as a test of the separate scalar singlet benchmark with nine labels, since it is not the bare flavor-summed torsion prediction.

The companion note describes a three-momentum integral over $p^2/\sqrt{p^2+M^2}$ while naming a four-momentum cutoff. That displayed integral has the form obtained by integrating temporal momentum over the entire real line and cutting spatial momentum. A four-ball cutoff limits the temporal integration too and yields the bracket displayed here. The companion's sign-only inference uses positivity in either prescription. [Companion source](https://github.com/houstongolden/bigbounce/blob/771fefb9dca72bf1cfb6e19fa4a4bf5a66f79bd3/arxiv/paper1bc_ech_note/main.tex#L294)

## Independent and executable checks

Codex/Astra independently obtained the exchanged internal tensor, its singlet coefficient, the factor eight, and the absence of an internal multiplicity in the eigenmass equation. On the Pro, `check.py` constructs the Clifford matrices in both signatures, expands the axial and Fierz quartics as antisymmetric polynomials, and checks equality of every coefficient for one, two and three internal labels. Integer and half-integer values in these test constructions are exactly representable. The Wick test includes a traceless Hermitian condensate with $\operatorname{tr}(C^2)=6$, for which the separate singlet term vanishes. Run `python3 check.py` with NumPy and compare with `result.json`.

This test assumes flavor-universal minimal coupling, a common regulator, a scalar Dirac background and the one-vertex Hartree–Fock truncation. It leaves pseudoscalar, axial, paired, and inhomogeneous phases, non-minimal contacts, and vacuum stress unanswered. No reserved data or paid compute was used.
