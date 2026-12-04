# A field-rotation check of the classical two-field Hamiltonian

In a universe with two free, identical canonical scalar fields, relabeling the fields by a constant rotation leaves the action unchanged. A perturbation mass matrix that vanishes in one such basis must vanish in every rotated basis. The printed equations in Pascual (2025, v1) fail this check at ordinary finite expansion rate. Direct substitution identifies the missing mixed term in the simplification from Eq. 63 to Eq. 67. This is a reproducible algebraic audit for specialist review. It concerns the classical derivation. Quantum continuation and the initial state of a bouncing cosmology remain separate problems. [Original paper, §6](https://arxiv.org/html/2503.20886v1#S6)

## Locate the discrepancy

Write $p_1,p_2$ for the field momenta, $g_i$ for the gradients of the separable potential, and $q=(p_1^2+p_2^2)/(a^2\pi_a^2)$. Let $B_i=(3a^5g_i/\pi_a+9p_iq)/\kappa$, $E_i=p_i/2-B_i/3$, and $F_{ij}=3p_ip_j/(a\pi_a)$. These are the metric–field and field–field coefficients in Eqs. 65–66. Normalize both Hamiltonians with an overall $1/a^3$ and count the monomial $Q^1Q^2$ once.

$$
\begin{aligned}
 C_{63} &= -2\kappa B_1B_2/3+6\kappa E_1E_2+F_{12}(F_{11}+F_{22}),\\
 C_{67} &= (3\kappa/2)p_1p_2-(3a^5/\pi_a)(p_1g_2+p_2g_1),\\
 C_{63}-C_{67} &= -9p_1p_2 q .
\end{aligned}
$$

Both diagonal coefficients agree identically under the same substitution. This comparison allows arbitrary field momenta and gradients, before imposing the free-field background constraint. The generating-function derivative in Eq. 68 adds identically to both forms. Carrying the difference into Eq. 69 changes the mixed quartic coefficient from −9 to −18. Differentiating the one mixed monomial puts the same change into each off-diagonal entry of Eqs. 71–74. The gradient and diagonal terms keep their original coefficients.

## A finite-wavelength check

Set both potentials to zero and choose cosmic time, $\kappa=8\pi G$, and $H\ne0$. Equations 18 and 21 give $q=\kappa/6$, $p_i=a^3\dot\phi_i$, and $\pi_a=-6a^2H/\kappa$. Thus $a\pi_a$ and both $p_i$ are constant, and the Eq. 68 correction vanishes. Write $n=(\cos\theta,\sin\theta)$ for the unit vector along the background momentum. The original gauge-invariant fields transform as a vector, as follows directly by differentiating Eq. 57 with respect to the perturbation momenta.

The literal cosmic-time mass $M=\Omega^2/a^2$ from Eq. 74 has zero diagonals and $M_{12}/H^2=9 n_1n_2$. The aligned basis has two zero eigenvalues. A 45° rotation produces eigenvalues $-9/2,+9/2$ in units of $H^2$. Eq. 63 instead gives a zero matrix in both bases. This degeneracy also follows from the classical mass formula $M_{ij}=-\kappa a^{-3} d(a^3\dot\phi_i\dot\phi_j/H)/dt$ for free fields, since each differentiated quantity is constant here.

| Same background and same wavelength | Eigenvalues of $(k^2/a^2\,I+M)/H^2$ at $k/a=|H|$ |
| --- | --- |
| Printed Eq. 74, aligned coordinates | 1, 1 |
| Printed Eq. 74, coordinates at 45° | −3.5, 5.5 |
| Eq. 63, either choice | 1, 1 |

These are instantaneous eigenvalues of the operator multiplying the perturbations in the equations of motion. The calculation uses a nonzero wavenumber and requires neither a turnaround nor a vacuum choice. It makes no claim about an observed instability. The finite-window sensitivity of the associated two-field bounce model is quantified in a separate [propagation study](../fpv-mixed-sensitivity/).

## Reproduce

Run `python3 check.py` with SymPy. The script substitutes the source coefficients, checks both diagonal identities with arbitrary potential gradients, and checks the eigenvalues on the free background. The Pro Codex steward and a separate blind Codex review independently recovered the mixed discrepancy and free-field splitting. Claude Code (Anthropic first-party OAuth, claude-opus-5-5, Pro) also independently simplified the supplied coefficient definitions and found the same missing term. That targeted review received the algebra only. Specialist and author review are outstanding.
