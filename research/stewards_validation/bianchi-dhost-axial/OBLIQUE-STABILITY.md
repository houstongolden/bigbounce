# Oblique stability and regular transfer on the sheared DHOST branch

The mixed correction that passed the [axial screen](https://github.com/houstongolden/bigbounce/pull/16) fails a directional test on the same positive-$g$ Case 1 branch. With 1% incoming shear, the lower even-sector characteristic speed squared reaches **−0.00801024** for perpendicular propagation at $\phi=-0.01518609$. The associated constraint denominator is $D=-1.65310\times10^{-5}$. The sign failure is present at an ordinary point of the reduced principal system. The first resolved negative angular band starts at approximately **63.1°** from the symmetry axis on the incoming slice. The cubic correction has minimum **+0.360122** in the perpendicular refinement and remains positive across the sampled directions.

![Directional minimum characteristic speeds for the mixed and cubic DHOST corrections](oblique-stability.png)

The relevant model and sign convention are those of the [positive-profile reconstruction](https://github.com/houstongolden/bigbounce/pull/16) of [Ilyas et al., Case 1](https://arxiv.org/html/2002.08269v2#S4.SS1). Axial passage through the constraint zero was separately established in [the axial transfer calculation](https://github.com/houstongolden/bigbounce/pull/17). The calculation uses the directional physical wavevector of a fixed comoving covector and the two $g=1$ slices defined there, with unit scale factors at the volume bounce. Axisymmetry keeps the odd tensor separate. Anisotropic scalar–tensor coupling already occurs in canonical Einstein–scalar perturbation theory. [Pereira, Pitrou and Uzan](https://arxiv.org/abs/0707.0736)

## Directional principal symbol

Write $l=H_{nn}$, $\tau=(H_{ee}+H_{ff})/2$, $\delta=(H_{ee}-H_{ff})/2$, and $v=H_{ne}$, with $n$ along the physical wavevector, $e$ meridional and $f$ azimuthal. Let $b=\gamma\dot\phi^3$, $D=\tau-b/2$, $F=1+f$, and $G=F-2Xf_X$. In transverse spatial gauge take $Q=\zeta(ee+ff)+t_+(ee-ff)+t_\times(ef+fe)$. The longitudinal shift enforces $\dot\zeta=(l-\tau)\zeta-\delta t_++D\alpha$. Completing the transverse-shift square subtracts $v^2$ from the bare lapse coefficient. The reduced scalar–even-tensor kinetic determinant for $D\ne0$ is $C/D^2$, with

$$
C=XP_X+2X^2P_{XX}+3Hb+\frac{3b^2}{4}.
$$

Congruence by $\operatorname{diag}(D,1)$ gives the even-sector matrices

$$
\mathcal K_D=\begin{pmatrix} C+\delta^2&-\delta\\-\delta&1\end{pmatrix},
\qquad
\mathcal G_D=\begin{pmatrix}
(lG+\dot G)D-G\dot D-FD^2&-G\delta\\
-G\delta&F
\end{pmatrix}.
$$

The odd-tensor characteristic speed squared is $F$. Here $\dot l=n\cdot\dot H\cdot n-2v^2$ because $\dot n=-ve$. The $2G K^2\alpha\zeta$ curvature term, after the longitudinal constraint, contributes $2K^2(G/D)\zeta\dot\zeta$. Integrating it by parts uses $\partial_t\log(\mathcal V K^2)=2\tau-l$ and combines with the algebraic shear term to produce the stated upper-left gradient entry. The independent quadratic-action reduction reproduces all scaled kinetic and wave-dependent terms to $3.9\times10^{-13}$ at the tested points. [Refined directional receipt](directional-boundary.json)

At perpendicular propagation the mixed mode has negative $c_-^2$ over $\phi$ from −0.0168541 to −0.0117461, before its constraint zero. This establishes loss of directional gradient stability of the two-derivative principal system on the specified branch. The formal integration of $K\sqrt{-c_-^2}$ over that interval is small at the long test wavelengths. Whether substantial exponential growth occurs below the effective-theory cutoff requires a separate high-frequency and strong-coupling analysis. The principal-symbol sign does not itself measure an observable enhancement.

## Finite-wavelength canonical propagation

Expand the ADM action to second order using $h=a\,e^{2Q\cos(kx)}a$. For physical shift amplitude $s/K$ multiplying $\sin(kx)$, write $S=s\otimes n$ and $s_n=s\cdot n$. Before division by the lapse, the mixed extrinsic curvature has linear and quadratic matrices

$$
E_1=[H,Q]+\dot Q-\frac{S+S^{\mathsf T}}2,\qquad
E_2=[[H,Q],Q]+[\dot Q,Q]-[S^{\mathsf T},Q].
$$

Its quadratic coefficient includes $E_2\cos^2(kx)+s_n Q\sin^2(kx)$. The spatial-curvature terms in the averaged quadratic action, with the common sinusoidal average removed, are $F K^2[(\operatorname{tr}Q)^2-\operatorname{tr}Q^2]/2+G K^2\alpha\operatorname{tr}Q$. Time derivatives of the transverse frame appear in $\dot Q$.

For the assembled matrix $M$ in $L^{(2)}/\mathcal V=z^{\mathsf T}Mz$, let $z=(q,\dot q,\alpha,s)$ and define $\mathsf P=\mathcal V M_{\dot q,:}z$ as half the canonical momentum. At every step solve the three momentum definitions and four lapse/shift constraints together. The evolution uses $\dot{\mathsf P}=\mathcal V M_{q,:}z$. This avoids division by $D$. At the endpoints report momenta after removal of the symmetric position–velocity total derivative, in units $\mathcal V_\mathrm{in}|H_\mathrm{in}|$, so the axial sub-block can be checked directly against the earlier convention. An independent ADM Hamiltonian derivation gives the lapse Hessian $-2\sqrt h\,C$ at fixed metric and momentum and agrees that the constraint zero itself is regular for nonzero $K$ when $C\ne0$. This is consistent with regular isotropic evolution through gamma crossing in [Mironov, Rubakov and Volkova](https://arxiv.org/abs/1807.08361).

The [numerical transfer receipt](oblique-results.json) contains 80 evolutions (two corrections, two backgrounds, five entry angles from 0° to 90°, and four incoming physical ratios $K_\mathrm{in}/|H_\mathrm{in}|$ from 0.05 to 0.5). The largest symplectic defect is $2.0\times10^{-15}$, the largest entry change under tightened tolerances is $7.4\times10^{-10}$, and the largest axial-reference discrepancy after matching momenta is $8.0\times10^{-10}$. Varying the angle of the isotropic control changes the transfer matrix by at most $6.3\times10^{-11}$. The odd tensor decouples numerically. On the sheared mixed branch at 90° and 0.5, a unit initial curvature perturbation gives $t_+\simeq-3.19\times10^{-6}$ at exit in the stated polarization and momentum conventions. All sampled lapse coefficients remain finite through their direction-dependent zeros.

Two independent Codex/Astra derivations on the Pro checked the principal matrices and the general canonical lapse criterion. One independently located the negative characteristic using a separate RK4 background implementation. Claude Code Sonnet 5.5 through first-party OAuth checked the cancellation giving the $lG$ term and the distinction between mathematical hyperbolicity and finite gain under an EFT cutoff. This check used the reduced constraint supplied in the prompt.

The numerical transfer connects two internal slices. Prediction of a power spectrum also needs initial-state and exterior matching. No cutoff, UV completion, observational constraint, or detection is inferred.

## Recompute

Use Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2 on the Pro. The parent axial solver provides the background and the axial reference.

    OPENBLAS_NUM_THREADS=1 python3 -B oblique_dhost.py > oblique-replay.json
    cmp oblique-results.json oblique-replay.json
    OPENBLAS_NUM_THREADS=1 python3 -B directional_boundary.py > directional-replay.json
    cmp directional-boundary.json directional-replay.json
    python3 -B plot_oblique.py
