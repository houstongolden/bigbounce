# Cutoff and initial-state checks for the cubic DHOST reconstruction

The positive-$g$ Case 1 trajectory used in [the coupled stability calculation](https://github.com/houstongolden/bigbounce/pull/18) offers only **0.01518189 e-folds of contraction** before the bounce. Backward continuation reaches a turnaround at $\phi=-0.356000425$, with $a_\mathrm{turn}/a_\mathrm{bounce}=1.01529772$. The largest previously tested wavenumber on the sheared cubic branch also fails the principal-frequency adiabatic test at the internal contracting $g=1$ surface. This trajectory needs a separate exterior matching prescription to supply a long contracting preparation stage.

![The short contracting branch and the entry frequency drift on the cubic DHOST reconstruction](cutoff-branch-audit.png)

“Cubic” refers to $f(X)=2\times10^6 X^3$ in the curvature term of the positive-profile reconstruction of [Ilyas et al., Case 1](https://arxiv.org/html/2002.08269v2#S4.SS1). The incoming shear fraction is 1%. Momenta, energies and evolution rates use reduced Planck units.

## Backward extension

DOP853 and Radau locate the turnaround within $2.7\times10^{-12}$ in $\phi$ and agree on the contraction to $7.3\times10^{-11}$ e-folds. An independent fixed-step RK4 integration with a halved-step control recovered the same result. On the sampled solution from $\phi=-4$ to the bounce, $H$ changes from positive to negative at the turnaround, with $\dot H=-4.07003\times10^{-9}$. The scalar energy density there is negative and cancels the positive shear contribution $3s^2\simeq8.60\times10^{-12}$. The primary integration's cancellation residual is $7.4\times10^{-6}$ relative to that shear term.

At the turnaround $K/|H|$ diverges even for arbitrarily small nonzero physical $K$. The largest previously tested mode has $\omega/\mathcal R=0.0737$–$0.0745$ there in the sampled directions and polarizations, with $\mathcal R=(R_{\mu\nu\rho\sigma}R^{\mu\nu\rho\sigma})^{1/4}$. This demonstrates why a Hubble-normalized ratio alone cannot diagnose an adiabatic regime near $H=0$. The result is specific to the reconstructed connected phase and does not constrain independently specified exterior histories. [Branch extension and solver receipt](branch-extension-results.json)

## Initial-state check on the internal $g=1$ slice

For fixed comoving $k_i$, $K^2=\sum_i(k_i/a_i)^2$ and $\dot K/K=-H_{nn}$. The local principal frequencies are $\omega_A=K\sqrt{\lambda_A}$, with $\lambda_A$ the directional characteristic eigenvalues. We evaluate the diagonal drift $|\dot\omega_A|/\omega_A^2$ by projecting the derivative of the symmetric principal frequency-squared matrix $A$ onto its eigenspaces. We also compute a matrix-norm envelope for this diagnostic,

$$
\mathcal E_\mathrm{pr}=\frac{\|A^{-1/2}\dot A A^{-1/2}\|_2}{2\min_A\omega_A}.
$$

This envelope can be computed without individually tracking a pair of degenerate principal modes. It is a diagnostic in the chosen kinetically normalized principal basis. A vacuum construction also requires the full finite-$K$ canonical mass and mixing terms and a choice of initial state.

The largest earlier sample has $K_\mathrm{in}/|H_\mathrm{in}|=0.5$ and $K_\mathrm{in}=8.90663\times10^{-6}$. At that entry slice, the largest $\omega/|H_\mathrm{in}|$ is at most 0.602 and the most rapidly varying even mode has drift $7.10\times10^5$ to $7.23\times10^5$ across the seven sampled directions. The drift scales as $K_\mathrm{in}^{-1}$ in the principal diagnostic. Extrapolating it to 0.1 at entry requires $K_\mathrm{in}\simeq63.3$–$64.4 M_\mathrm{Pl}$. Requiring the norm envelope to remain below 0.1 over the whole internal interval gives about $182$–$193 M_\mathrm{Pl}$. These extrapolations quantify the cost of a local or uniform adiabatic approximation. A numerical spectrum may evolve through a nonadiabatic interval starting from a separately justified initial state. Reducing the finite-difference step and refining the search grid changed the reported envelope threshold by less than $3.8\times10^{-10}$ in relative value. [Frequency audit receipt](cutoff-audit-results.json)

## A scattering threshold inside the fixed-metric truncation

Freeze the metric and scalar velocity $y=\dot\phi$. For $P=(1-g)X+\beta X^2-V$, write $\chi=\sqrt Z\,\delta\phi$ with $Z=P_X+2XP_{XX}$. The isolated speed squared is $c_\chi^2=P_X/Z$. With $U=\dot\chi^2-|\nabla\chi|^2$, the interactions are $\mathcal L_3=(\beta y/Z^{3/2})\dot\chi\,U$ and $\mathcal L_4=\beta U^2/(4Z^2)$.

When $P_X>0$, the $\mu^2$ coefficient of the COM contact amplitude is $4\beta K^4/Z^2$ with $\mu$ the cosine of the scattering angle. The $t$ and $u$ cubic vertices vanish at zero exchanged frequency because the external frequencies have opposite signs and the external magnitudes agree. The $s$ exchange is angle independent. The resulting identical-scalar elastic partial wave is

$$
\widetilde a_2=\frac{1}{64\pi c_\chi^3}\int_{-1}^{1}P_2(\mu)\mathcal M(\mu)\,d\mu
=\frac{\beta K^4}{60\pi c_\chi^3 Z^2},
\qquad
K_{2,\mathrm{tree}}=\left(\frac{30\pi c_\chi^3 Z^2}{\beta}\right)^{1/4},
$$

where the tree threshold uses $\left|\mathrm{Re}\,\widetilde a_2\right|=1/2$. The numerical code checks the projection using Gauss–Legendre quadrature. [Identical-particle normalization, Ageeva and Petrov](https://arxiv.org/abs/2206.03516)

The incoming threshold is $K_{2,\mathrm{tree}}=0.04521$, with per-particle energy $c_\chi K_{2,\mathrm{tree}}=0.02610$. The outgoing values are 0.07890 and 0.04555. Between $\phi=-0.0202855$ and $0.0927222$, the frozen truncation has $P_X<0$ and therefore no oscillatory scalar for this scattering calculation. The full coupled cubic principal system stays positive across the sampled internal interval. The receipt records bare coefficient masses for the isolated $P(X)$ and braiding terms and the explicit $\delta F$ tensor-gradient term using the same frozen normalization. These are order-of-magnitude operator diagnostics.

The full cutoff remains undetermined. It requires cubic and quartic vertices in constrained canonical variables regular through the constraint zero, the exchange and contact amplitudes among physical modes, and a coupled angular unitarity calculation. The endpoint threshold and entry drift cannot be combined into a cutoff for the full model. Relevant methods and comparison models use different actions. [Koehn, Lehners and Ovrut](https://arxiv.org/abs/1512.03807) · [Two-field DHOST study](https://arxiv.org/abs/2606.03302) · [Anisotropic unitarity](https://arxiv.org/abs/2505.07794)

## Recompute

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. Execution was on the Pro. Separate Codex/Astra passes checked the branch extension, principal-frequency interpretation, and isolated interaction algebra.

    OPENBLAS_NUM_THREADS=1 python3 -B branch_extension.py > branch-extension-replay.json
    cmp branch-extension-results.json branch-extension-replay.json
    OPENBLAS_NUM_THREADS=1 python3 -B cutoff_audit.py > cutoff-audit-replay.json
    cmp cutoff-audit-results.json cutoff-audit-replay.json
    python3 -B plot_cutoff_audit.py
