# A nonlinear homogeneous check of the entropy mass through a kinetic bounce

On a straight two-field trajectory the transverse mass can be tested by displacing neighboring homogeneous universes. This checks a physical response independently of the linear perturbation solver. Take a canonical free rolling field and a second canonical field with separable potential $V(s)=m^2s^2/2$. Set $s=\dot s=0$ on the reference trajectory. Its density, expansion and both first potential derivatives are identical for every $m$. The transverse Hessian is $m^2$.

In the sharply peaked effective dressed-metric prescription, Eqs. 25–30 reduce exactly on this trajectory to $\delta\ddot s+3H\delta\dot s+(k^2/a^2+m^2)\delta s=0$: all terms involving the transverse background momentum or first derivative vanish, including the off-diagonal entries. The entropy displacement is gauge invariant since the background field is constant. This sector also follows by varying the canonical spectator action on the prescribed metric. The benchmark does not depend on the disputed mixed coefficient. [Frion, Pascual & Vidotto, Secs. II–III](https://arxiv.org/html/2509.06148v1#S3); [Pascual, scalar Hamiltonian](https://arxiv.org/html/2503.20886v1#S6).

Set $t_B^{-2}=3\kappa\rho_c$, $x=\operatorname{asinh}(t/t_B)$, $A=a/a_B=\cosh^{1/3}x$ and $K=kt_B/a_B$. The two columns map unit entrance displacement and unit entrance momentum separately from $x=-1$ to $+1$. Use $p=A^3 d\delta s/d(t/t_B)=d\delta s/dx$. Then
$$
\delta s_{xx}+[K^2\cosh^{4/3}x+(mt_B)^2\cosh^2 x]\delta s=0 .
$$

| $mt_B$ | $K$ | Exit displacement for unit initial displacement | Exit momentum |
|---:|---:|---:|---:|
| 0 | 0 | 1 | 0 |
| 1 | 0 | −0.737739 | −0.616182 |
| 0 | 1 | −0.620837 | −0.767185 |
| 1 | 1 | −1.027139 | +0.621801 |

For the independent zero-wavelength check, integrate the nonlinear Klein–Gordon and effective Raychaudhuri equations in cosmic time. Measure fields in units $\sqrt{2\rho_c}t_B$, velocities in units $\sqrt{2\rho_c}$. Perturb either transverse displacement or canonical momentum by $\pm\epsilon$ at fixed entrance density, $a$ and $H$, adjusting the positive rolling velocity to satisfy the constraint. Compare at fixed final proper time. The reference field and its velocity vanish identically, so the linear transverse readout has no time-slicing shift. For $mt_B=1$, the maximum absolute discrepancy over four transfer entries falls from $8.57\times10^{-5}$ to $8.57\times10^{-7}$ to $8.57\times10^{-9}$ as $\epsilon$ decreases from $10^{-2}$ to $10^{-4}$. Each exit satisfies the dimensionless Friedmann constraint within $10^{-10}$. The massless zero-mode matrix is analytically $((1,2),(0,1))$. All six linear maps conserve the canonical determinant to $10^{-10}$.

Run `python3 check.py` with NumPy and SciPy for the complete [transfer matrices](result.json). The nonlinear comparison tests only zero wavelength. Finite wavelength uses the specified dressed-metric gradient. The mass choices illustrate distinct physical potentials with the same background. In the released two-rolling-field FPV model the potentials are separately specified; its Hessians cannot be varied while claiming to preserve that model. This control supplies neither its coupled transfer nor a vacuum or curvature spectrum.
