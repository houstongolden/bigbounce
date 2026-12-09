# The curvature third harmonic is mostly sourced after the near-bounce window in this run

At incoming $K/|H|=0.50$ and the phase that maximizes the zero-cubic-momentum third harmonic, **67.2%** of the positive sourced contribution to the outgoing curvature third harmonic comes from after the near-bounce window. The near window contains the closest 10% of each scalar-clock leg to the bounce. Moving the cut to 5% or 20% leaves the after-window share between **61.6% and 70.2%**. [Parent phase scan](TENSOR-RICCI-PHASE-BOUNDARY.md) · [Case 1 source](https://arxiv.org/abs/2002.08269)

![The signed propagated and sourced contributions and their outgoing sum. The second panel shows how varying the scalar-clock cuts changes the source shares.](tensor-retarded-budget.png)

| Cubic initial data at the same incoming linear phase | Propagated incoming term | Sourced before | Sourced near | Sourced after | Outgoing sum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero canonical momentum | 0 | 1.0952 | 0.3386 | 2.9392 | 4.3730 |
| Zero coordinate velocity | −2.3148 | 1.0952 | 0.3386 | 2.9392 | 2.0582 |

All entries are in millionths of the proper-wavelength-normalized cubic curvature coefficient. The rows use identical linear input phase and identical scalar initial data. The outgoing difference is the propagated incoming cubic term. With zero incoming **linear** velocity, the sourced contribution is $4.1209\times10^{-10}$ and gives the same 10% window split for either cubic preparation. In that case zero cubic coordinate velocity adds a propagated contribution of $1.9900\times10^{-8}$, which adds to the sourced term.

## What the time attribution measures

Hold the background and linear tensor trajectory fixed. Then the second-harmonic scalar amplitudes $(Z,P_Z)$ and third-harmonic tensor amplitudes $(a_3,P_3)$ form a closed affine system $X'=M(\phi)X+S(\phi)$. The constrained scalar lapse and shift are affine in $(Z,P_Z)$. Their coupling to the known linear tensor passes through the off-diagonal block of $M$. The source $S$ consequently includes the forcing of the scalar response and its feeding of the third harmonic.

For terminal weight $w=(2A_\mathrm{out},0,9,0)$, solve $\lambda'=-M^\mathsf{T}\lambda$ backward from $\lambda_\mathrm{out}=w$. The normalized curvature coefficient satisfies
$$
w^\mathsf{T}X_\mathrm{out}=\lambda_\mathrm{in}^\mathsf{T}X_\mathrm{in}
  +\int_{\phi_\mathrm{in}}^{\phi_\mathrm{out}} \lambda^\mathsf{T}S\,d\phi.
$$
The terminal weight includes $2A_\mathrm{out}Z_\mathrm{out}$, so the time split includes the sourcing of the scalar contribution to the outgoing observable. That terminal product is recorded separately for inspection and contributes only once to the sum.

The background Hubble zero sets the window center. The scalar constraint zero lies on the expanding leg and falls inside all three near windows. We used unequal pre-bounce and post-bounce clock intervals. The shares are exit-weighted contributions integrated over the chosen intervals. Their values depend on the endpoints and window cuts. A link to observations would require a physically prepared state and an observational transfer calculation. The tested preparations remain finite-time initial conditions.

The coupled adjoint reconstructed the direct outgoing curvature at both phases and under both preparations. DOP853 and Radau checked the full trajectories. An independent forward Radau solve then enabled the source only within each main window, propagated the resulting state to the exit, and matched the corresponding adjoint contribution to $5.8\times10^{-19}$. Codex/Astra independently checked the coupled equations and terminal projection. [Numerical records](tensor-retarded-budget.json)

## Reproduce on CPU

Python 3.14.4 with NumPy 2.5.5 and SciPy 1.18.1 on the Pro.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_retarded_budget.py > retarded-replay.json
cmp tensor-retarded-budget.json retarded-replay.json
python -B plot_tensor_retarded_budget.py
```
