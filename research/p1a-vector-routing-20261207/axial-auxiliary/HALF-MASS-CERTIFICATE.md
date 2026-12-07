# A sign certificate throughout the cutoff at half mass

For nine identical Dirac copies with $m=\Lambda/2$, maximal
Einstein–Cartan contact, and $\Lambda=M_{\mathrm{Pl}}$ in the
unreduced convention, the homogeneous temporal potential decreases
strictly throughout $0<b\le\Lambda$. This gives a controlled
field-range statement at the [local-instability example](LOCAL-STABILITY.md).
There is no interior stationary point on that positive interval.

Set $\Lambda=1$. The loop part $L(b)$ of the one-copy log determinant
is even. Hence $L'(b)/b=\int_0^1 L''(tb)\,dt$ for $b>0$, and

$$
\frac{L'(b)}{b}=\frac{S(b)}{2\pi^2},\qquad
S(b)=\int_0^1dt\int_{-1}^1dp\,
\frac{p^2m^2}{[(p-tb)^2+m^2]^{3/2}}.
$$

A sufficient condition for negative $U'(b)$ at these constants is
$S(b)>2\pi/27$. The proof uses $44/189>2\pi/27$ from
$\pi<22/7$, and bounds $S(b)$ below using integer arithmetic. In each
of 64 field cells, each integration rectangle uses the exact minimum
of $p^2$ and maximum of $|p-tb|$. The upper rounded square root and
lower rounded kernel preserve a lower bound throughout the rectangle.
Multiplying these lower bounds by the exact cell areas gives a weakest
lower integral of $7102836515083271/26843545600000000$, approximately
$0.2646013$, which exceeds $44/189$.

The finite partition proves a strict inequality over a continuous field
interval because the cell bounds hold over the full boxes. No fitted field
grid or quadrature error estimate enters the sign decision. Codex/Astra
independently checked the integral identity, cell extrema, integer scale
factors and rational comparison, and reproduced the limiting fraction.

A lower value at the field cutoff does not supply a stationary state.
This certificate applies at the stated mass and within a single
homogeneous auxiliary-field ansatz at bare coupling. It leaves the
interior field range at other masses and the matched potential open.

[Integer certificate](certify-half-mass.py) · [Replay result](half-mass-certificate.json)
