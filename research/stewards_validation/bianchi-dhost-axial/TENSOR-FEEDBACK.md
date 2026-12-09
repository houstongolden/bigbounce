# Retarded cubic tensor feedback from the homogeneous and second-harmonic metric

An axial standing tensor wave on the cubic Case 1 DHOST branch drives metric responses at zero and twice its wavenumber. Feeding both responses back into the tensor equation gives a cubic correction at the original wavenumber and a generated third harmonic. For incoming $K/|H|=0.50$, the outgoing amplitude coefficients are $-1.03824469\times10^{-10}$ at $k$ and $+1.03824469\times10^{-10}$ at $3k$, each per cubed incoming tensor coordinate amplitude. [Homogeneous metric response](HOMOGENEOUS-METRIC-RESPONSE.md) · [Second-harmonic scalar response](SECOND-HARMONIC-RESPONSE.md)

![Fundamental amplitude correction, third harmonic, and source-resolved momentum](tensor-feedback.png)

The dashed line marks $D=0$. The upper panel compares the cubic amplitude coefficients with the linear change for unit incoming coordinate amplitude. For physical incoming amplitude $\varepsilon$, the linear term scales as $\varepsilon$ and the cubic terms as $\varepsilon^3$. Momentum is normalized by $\mathcal V_\mathrm{in}|H_\mathrm{in}|$.

## Tensor Hamilton equations with a sourced metric

Use a uniform-field slice and a periodic axial interval with fixed identifications. The first-order tensor wave is $\varepsilon A\cos(kz)$, with $v=p_A/\mathcal V=\dot A$ at linear order. Write homogeneous metric perturbations per $\varepsilon^2$ as volume $w$, axial log-scale $\eta_0$, and lapse $\alpha_0$. The second harmonic consists of $\zeta=Z\cos(2kz)$, lapse $\alpha_2\cos(2kz)$ and shift $n=\xi_2\sin(2kz)/(2k)$. These include the constrained response to tensor stress at order $\varepsilon^2$.

At fixed scalar fields and lapse and shift, the tensor Hamiltonian density divided by the background volume is
$$
N e^{-w-2\zeta}\left(\frac{\pi_t}{2\mathcal V}\right)^2+
2n\left(\frac{\pi_t}{2\mathcal V}\right)t'
+NF(X/N^2)e^{w+2\zeta-2\eta_0}\frac{(t')^2}{a_\parallel^2}.
$$
It is quadratic in the tensor variables at fixed metric fields. The scalar variables here are the order-$\varepsilon^2$ solutions, so their insertion supplies cubic terms in the tensor equations. Variation at fixed auxiliary fields is valid on their stationary solution and includes the auxiliary contact once. The homogeneous and nonzero-momentum scalar degrees of freedom continue to evolve. [Case 1 ADM formulation](https://arxiv.org/html/2002.08269v2#S3.SS1)

Let $c_0=\alpha_0-w,\ d_0=F(w-2\eta_0)+G\alpha_0,\ c_2=\alpha_2-2Z$, and $d_2=2FZ+G\alpha_2$. With $j\in\{1,3\}$, $s_1=-1,s_3=+1$, and $\delta_j=1$ for $j=1$ and zero otherwise, the order-$\varepsilon^3$ amplitudes $a_j$ and mode momenta $p_j$ obey
$$
\begin{aligned}
\dot a_j &= \frac{p_j}{\mathcal V}+(\delta_j c_0+c_2/2)v+s_j\xi_2 A/4,\\
\frac{\dot p_j}{\mathcal V} &=-j^2F K^2 a_j
-j K^2(\delta_j d_0+s_j d_2/2)A+j\xi_2v/4.
\end{aligned}
$$
Here $K=k/a_\parallel$. The gradient term uses opposite signs for the fundamental and third harmonic because $\sin(kz)\sin(jkz)\cos(2kz)$ averages to $-1/4$ and $+1/4$, respectively. The shift term has opposite signs in the coordinate equations and the same sign in the momentum equations.

## Numerical checks

At the two internal $g=1$ slices, use the same incoming basis as the preceding calculations. The incoming fundamental has $A=1$ and zero momentum. All incoming metric perturbations and cubic-mode coordinates and canonical momenta are zero. The constraints supply their incoming lapse and shift values. The calculation evaluates four incoming tensor $K/|H|$ values from 0.05 to 0.50.

| Incoming tensor $K/|H|$ | Fundamental amplitude correction | Third-harmonic amplitude |
| ---: | ---: | ---: |
| 0.05 | $-1.0382\times10^{-12}$ | $+1.0382\times10^{-12}$ |
| 0.10 | $-4.1530\times10^{-12}$ | $+4.1530\times10^{-12}$ |
| 0.25 | $-2.5956\times10^{-11}$ | $+2.5956\times10^{-11}$ |
| 0.50 | $-1.0382\times10^{-10}$ | $+1.0382\times10^{-10}$ |

For the largest input the homogeneous channel contributes $-1.0471\times10^{-15}$ to the outgoing fundamental amplitude and the second-harmonic metric contributes $-1.03823\times10^{-10}$. Both contribute to the outgoing fundamental momentum. The opposite-sign amplitude coefficients are numerically consistent with cancellation at a standing-wave antinode over the sampled trajectory. The solver comparison does not resolve an exact equality. Waveform corrections away from the antinodes remain present.

An independent spatial Fourier projection of the exact fixed-metric Hamilton equations, differentiated by complex step, matches the analytic sources before, at, and after the crossing. The maximum scaled source replay discrepancy was $2.4\times10^{-20}$, using $|H_\mathrm{in}|$ for coordinate rates and $|H_\mathrm{in}|^2$ for momentum rates per volume. DOP853 and Radau agreed on the cubic amplitude and normalized momentum coefficients within $2.7\times10^{-22}$. [Numerical records](tensor-feedback.json)

These finite-time coefficients depend on the specified standing-wave phase and boundary data. A physical cutoff still needs scattering states, off-axis amplitudes, and the full angular normalization. [Anisotropic unitarity comparison](https://arxiv.org/abs/2505.07794)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. Numerical execution used the Pro CPU. An independent Codex/Astra derivation checked the auxiliary variation, gradient projection and shift factors.

    OPENBLAS_NUM_THREADS=1 python -B tensor_feedback.py > tensor-feedback-replay.json
    cmp tensor-feedback.json tensor-feedback-replay.json
    python -B plot_tensor_feedback.py
