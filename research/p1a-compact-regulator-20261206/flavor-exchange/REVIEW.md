# Independent review of the flavor-exchange gap equation

## Provider findings

On the Pro, Codex/Astra derived the signed gap equation, the exchange tensor and the absence of a flavor multiplicity. A fresh tool-free Claude Code review used first-party OAuth and reported the serving model as `claude-sonnet-5-5`. It independently reproduced the absence of $N$, the different trace in the singlet benchmark, and the threshold magnitude $2\pi^2/\Lambda^2$. Claude left the continuation sign open. Its description of the cutoff as non-covariant does not characterize the regulator used in this calculation, which is rotationally invariant in Euclidean momentum.

## Sign requested by the reviewer

The primary contact uses Lorentzian signature $(+,-,-,-)$, with the usual $i\bar\psi\gamma^\mu\partial_\mu\psi$ kinetic action. The source defines the axial current with $\gamma^5$ on the left. It differs by an overall minus from the axial current in the audit and its square is identical. [Freidel, Minic and Takeuchi, Eqs. 7, 13 and 23](https://arxiv.org/pdf/hep-th/0507253)

First project the non-derivative contact in Lorentzian signature, where the action contains $+\lambda\operatorname{tr}(B^2)$. In scalar mean field the bilinear part is $+2\lambda\operatorname{tr}(CB)=-\bar\psi M\psi$ and gives $M=-2\lambda C$. After $t=-i\tau$, the Euclidean action puts the opposite sign on a non-derivative Lorentzian Lagrangian term. Thus the Euclidean Dirac mass term is $+\bar\psi M\psi$, with the same $M$. In the Euclidean Gaussian ensemble the contraction $\langle\bar\psi\psi\rangle$ has a minus sign relative to the trace of the inverse Dirac operator. Its scalar Dirac trace is $4m/(p_E^2+m^2)$ for each real eigenvalue. This gives $C=-4MI(M^2)$ and $M=8\lambda MI(M^2)$. No extra continuation sign changes the condition $1=8\lambda I$. The cutoff and scalar ansatz remain the assumptions of the audit.
