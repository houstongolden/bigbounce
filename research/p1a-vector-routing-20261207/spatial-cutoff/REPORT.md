# Cutting spatial momentum gives a different Paper 1A vector Hessian

For a real static spatial shift and a sharp cutoff on spatial momentum alone, the canonical determinant's small-shift Hessian is $\Lambda^2\delta_{ij}/(6\pi^2)$ per Weyl block. That is **8/3 times** the canonical four-ball Hessian at the same numerical cutoff. Both Hessians vanish when each determinant is cut at equal kinetic momentum. This comparison evaluates the same massless determinant with two different regulated domains. It leaves the physical auxiliary-field matching problem open. [Four-ball result](../REPORT.md)

Start with Euclidean frequency $\omega$ over the full real line. For $A,B\ge0$, differentiation in $A$ and normalization at $A=B$ give

$$
\int_{-\infty}^{\infty}\frac{d\omega}{2\pi}
\log\frac{\omega^2+A^2}{\omega^2+B^2}=A-B.
$$

Continuity gives the cases with one vanishing norm. Set $A=|\boldsymbol p+\boldsymbol a|$ and $B=|\boldsymbol p|$. The angular mean of the shifted norm is $((p+r)^3-|p-r|^3)/(6pr)$, where $r=|\boldsymbol a|$. For $p\ge r$ the mean is $p+r^2/(3p)$ and for $p<r$ it is $r+p^2/(3r)$. Integrating against $p^2/(2\pi^2)$ gives

$$
J_\Lambda(r)=\frac{1}{2\pi^2}
\begin{cases}
r^2\Lambda^2/6-r^4/60,&0\le r\le\Lambda,\\
r\Lambda^3/3-\Lambda^4/4+\Lambda^5/(15r),&r\ge\Lambda.
\end{cases}
$$

The branches agree through third order at $r=\Lambda$. For a cutoff tied to kinetic spatial momentum, translate the three-momentum independently for each Weyl block. The full frequency integration is unaffected by a purely spatial shift, and the two integrals then coincide. Finite density, temporal sources with contour changes, mixed masses, and noncommuting sources require their own analysis.

Codex/Astra independently derived the full spatial formula and confirmed the 8/3 Hessian comparison. Seven numerical integrations checked the frequency identity, including vanishing norms. The maximum discrepancy was $1.04\times10^{-13}$. Eleven radii checked the spatial expression with two independent quadratures. The largest normalized discrepancy was $5.1\times10^{-17}$ at unit cutoff. The JSON reproduced byte for byte on the Pro. [Calculation](check.py) · [Numeric receipt](result.json) · [Frozen protocol](PROTOCOL.md)
