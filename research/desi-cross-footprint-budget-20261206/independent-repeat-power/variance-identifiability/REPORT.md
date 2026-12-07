# Known correlation cannot certify the DESI variance ratio

An exact paired sign test can use exchangeability. Can a method protect
the same variance decision with weaker assumptions, given known
correlation and finite moments? Without a uniform tail restriction,
the answer is no. A paired rare-contamination witness keeps the
correlation and means fixed. The frozen painter does supply an ideal
support envelope, but its direct bound makes a simple betting test
ineffective on the observed public South banks.
[Exchangeability study](../exchangeability-stress/REPORT.md)

## Finite-sample obstruction with known correlation

Let $P$ be a centered alternative law with covariance $S$, positive
marginal variances, SD ratio below the ceiling after rescaling, and
known correlation $\rho$. Let $R$ be the correlation matrix with unit
diagonal and off-diagonal $\rho$, where $|\rho|<1$. For a sufficiently
large scalar $k^2$ independent of $\epsilon$, the matrix
$k^2R-S$ is positive definite. Take

$$
Q_\epsilon=(1-\epsilon)P+\epsilon\,\mathcal N(0,C_\epsilon),\qquad
C_\epsilon=\frac{k^2R-(1-\epsilon)S}{\epsilon}.
$$

The centered mixture has covariance $k^2R$. Both marginal SDs are equal
and its correlation is still $\rho$. For every positive $\epsilon$,
every finite absolute moment of $P$ remains finite in the mixture.
The construction does not preserve a common bound on those moments.

For a test $\phi$ taking values in $[0,1]$, uniform size $\alpha$ on
the null gives

$$
\alpha\ge E_{Q_\epsilon^n}[\phi]\ge (1-\epsilon)^n E_{P^n}[\phi].
$$

The lower inequality conditions on all $n$ banks coming from the
alternative component. Consequently even when the means and correlation
are known, level-$\alpha$ power at $P$ is at most
$\alpha(1-\epsilon)^{-n}$ for this null. Taking $\epsilon\to0$ makes
the power at most $\alpha$. This is a paired specialization of the
Bahadur–Savage obstruction. A fixed support envelope, a uniform tail
bound, or a justified invariance law restricts the construction. A method
with pointwise asymptotic validity faces a different requirement.
[Bahadur and Savage](https://doi.org/10.1214/aoms/1177728077) ·
[Romano and Wolf on variance and support restrictions](https://doi.org/10.1081/STA-120006065)

With the observed South ratio rescaled by 1.05, correlation 0.84,
and $\epsilon=10^{-4}$, the constructed null covariance has diagonal
1.20163 and correlation 0.84. At 240 banks the power upper bound for
a uniformly level-5% test is **5.12%**. The null mixture's marginal
kurtoses are finite and large, about 4,726 and 848. The Gaussian rare
component itself has kurtosis 3. The mixture is the source of the
inflation, which grows proportionally to $1/\epsilon$ when the
variance residual is nonzero.

## How loose is the direct painter envelope?

For each tracer let $S_i$ be its positive total data weight.
The frozen random catalog is normalized to the same total.
A positive mass-preserving TSC paint has each Fourier coefficient
bounded in modulus by $S_i$. Interlacing averages phase-aligned paints,
and the phases have modulus one. A data-minus-random Fourier amplitude
is bounded by $2S_i$. Applying the triangle inequality to the two
cross-spectrum arms gives $8S_QS_L$. Multiply by the shell-average
positive compensation and the frozen $100/\mathrm{peak}$ normalization.
Each bank prefix is an average and inherits the resulting bound $M$.

At South shell 9 the construction gives $M=5.9451\times10^7$
points using the verified public FITS and the frozen painter's mode
weights. The largest observed absolute prefix mean in that shell was
3.60054 points. This is an ideal-arithmetic triangle bound, not a
roundoff certificate for the native kernel.

For disjoint differences let $W=(c\Delta Y)^2-(\Delta X)^2$.
Then $W\ge-4M^2$ and its null mean is nonpositive. A simple
nonnegative betting factor $1+\lambda W$ with predictable
$0\le\lambda\le1/(4M^2)$ has conditional null mean at most one.
Even allowing the largest retrospective factor for each outcome,
the South shell 9 log capital from these bets is bounded by
$\sum W_+/(4M^2)=5.8\times10^{-17}$ on the released banks.
A 5% e-value rejection needs log capital at least 2.996.
The raw envelope is far too loose to make this construction useful
at the observed effect scale. A tighter defensible tail restriction
or verified invariance remains consequential before allocating
the proposed certification workload.

## Review and replay

The signed-in Grok Bot reviewer independently recovered the rare covariance
construction and the no-contamination power bound. The serving model
was not disclosed. Its wording about the fourth moment was checked
against the exact mixture formula above. The Pro calculation checked
the positive-definite residual, exact target correlation, fixed
Fourier shell geometry, public FITS totals and byte-identical JSON
replay. It read only released South bank means, with the South
reduction SHA-256 pinned in the code.

[Calculation](calculate.py) · [Numeric witness and shell envelopes](result.json)
