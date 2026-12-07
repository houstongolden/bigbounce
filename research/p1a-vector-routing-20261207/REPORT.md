# A fixed cutoff creates a vector response in the massless Paper 1A loop

A real constant vector or axial-vector momentum shift produces a quadratic response when the Weyl determinant is integrated over a fixed canonical four-ball. The exact finite-cutoff response is **zero** when each determinant is cut at the same kinetic momentum. This separates a momentum-routing effect from evidence for a homogeneous torsion phase in this sector. The calculation covers flat infinite Euclidean space, massless fermions, and commuting Hermitian flavor sources within each chirality. [Momentum-routing context](https://arxiv.org/abs/1110.6186)

![The fixed canonical cutoff produces a nonzero determinant difference and derivative, while both vanish with equal kinetic cutoffs](vector-routing.png)

## Exact loop

For real vector and axial sources, write the right and left momentum shifts as $a_R=v+b$ and $a_L=v-b$. The massless Dirac operator is off-diagonal in chirality. Each Weyl block has a determinant of the form $(p+a)^2$, so the Dirac log determinant is the sum of two Weyl terms. With internal labels the same statement applies to each joint eigenvalue of the four source matrices in that chirality. The left and right diagonalizations can be different. This factorization requires no bare torsion coefficient.

Let $r=|a|$ and $x=r/\Lambda$. One Weyl block with a fixed canonical cutoff gives

$$
I_\Lambda(a)=\int_{|p|\le\Lambda}\frac{d^4p}{(2\pi)^4}
\log\frac{(p+a)^2}{p^2}
=\frac{\Lambda^4}{16\pi^2}f(x),
\qquad
f(x)=\begin{cases}
x^2/2-x^4/12,&0\le x\le1,\\
\log x+1/4+1/(6x^2),&x\ge1.
\end{cases}
$$

The four-dimensional angular measure is $2\sin^2\theta/\pi$. For $r<p$ the angular average of the log ratio is $r^2/(2p^2)$. For $r>p$ it is $2\log(r/p)+p^2/(2r^2)$. These averages follow from the cosine expansion of $\log(1+2t\cos\theta+t^2)$. The weight selects the second Fourier harmonic. Multiplying by $p^3/(8\pi^2)$ and integrating on each side of $p=r$ gives the formula.

The zero-shift Hessian is $\Lambda^2\delta_{ij}/(16\pi^2)$ per Weyl determinant. It is the surface integral of $n_i\partial_j\log p^2$ on the canonical cutoff sphere divided by $(2\pi)^4$. The two branches meet through their third derivatives at $x=1$. The coefficient and its units refer to the log determinant as defined above. An effective-action convention can carry an additional overall sign.

Cutting at equal kinetic momentum gives a distinct prescription. Integrate the shifted log over $|p+a|\le\Lambda$ and the reference log over $|p|\le\Lambda$, using the same scale inside each log. The change of variables $q=p+a$ gives identical integrals. A common integrable radial weight on each block's kinetic momentum has the same property. The two prescriptions differ even at finite cutoff.

## Consequence and tests

Adding the canonical loop's curvature to an auxiliary-field quadratic term can change the apparent stability of the zero-source saddle. The same loop supplies zero curvature in the equal-kinetic prescription. A regulator-independent vector or axial condensation claim therefore needs explicit matching of the auxiliary-field response, its continuation, and the physical criterion for stability. This calculation does not fix such a matching condition or address complex shifts, mass mixing, noncommuting backgrounds, finite-temperature boundary conditions, or anomalies. The scalar exchange and homogeneous chiral-mass results concern different deformations. [Paper 1A scalar exchange](../p1a-compact-regulator-20261206/flavor-exchange/RESULTS.md)

Codex/Astra reproduced both branches independently by applying the radial Poisson equation and the four-dimensional shell average of $1/|p+a|^2$. Two numerical methods agreed with the closed form at eleven radii, including both branches and the boundary. Direct angular quadrature differed by at most $6.2\times10^{-16}$ at $\Lambda=1$. Geometric integration over the displaced ball differed by at most $8.4\times10^{-17}$. The complex-matrix fixture tested 128 factorizations with independently rotated left and right sources and observed maximum relative determinant error $3.4\times10^{-15}$. The small-displacement test recovered the surface-term Hessian. No GPU, new data access, or paid compute was used.

[Protocol](PROTOCOL.md) · [Calculation](check.py) · [Numeric receipt](result.json)
