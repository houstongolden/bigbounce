# Independent proper-time background for the cubic boundary replay

This check reconstructs the Bianchi I background used by the [cubic-boundary draft](https://github.com/houstongolden/bigbounce/pull/44) at `7198aeb0a22228c76333c3e62c6cb852f2b0ba1c`. Pro Codex independently varied the homogeneous action and integrated in proper time. The check uses the draft's Case 1 conventions, positive $g$ profile, finite-slice incoming tensor pair, perturbation vertices, and Ricci readout. The physical model originates in [Ilyas et al., DHOST Bounce](https://arxiv.org/abs/2002.08269).

## Background variation

Let $a=e^{\alpha}$ be the mean scale factor and `u` the log anisotropy, with directional scale factors $e^{\alpha-u}$, $e^{\alpha-u}$ and $e^{\alpha+2u}$. The velocity coordinates are $(H,s,y)=(\dot\alpha,\dot u,\dot\phi)$ at unit lapse. With a variable lapse $N$ and $X=y^2/(2N^2)$, the action per coordinate volume has reduced density

```math
L=e^{3\alpha}\left[\frac{-3H^2+3s^2}{N}
+\frac{\gamma H y^3}{N^3}
+N\big((1-g)X+\beta X^2-V\big)\right].
```

The flat homogeneous spatial metric removes the intrinsic curvature term. The lapse equation gives the constraint residual $E=e^{-3\alpha}\partial_N L|_{N=1}$. For $\ell=e^{-3\alpha}L|_{N=1}$, let $P=\partial_{(H,s,y)}\ell$. The code differentiates $P$ symbolically and solves the velocity Hessian system against $(3\ell,0,\ell_{,\phi})-3HP-yP_{,\phi}$. SymPy verifies $\dot E+3HE=0$ and $\dot s+3Hs=0$.

The bounce slice fixes $H=\phi=\alpha=u=0$. A bracketed lapse solve selects the positive field velocity on the archived branch. A separate bracketed shooting solve imposes the archived shear fraction of 0.01 at its anchor. Each proper-time solution terminates when it reaches the original field endpoints. Dense-output inversion supplies the background at each requested field value, including both directional and mean logarithmic scale factors.

## Results

The DOP853 background preserved the lapse constraint to $5.56\times10^{-16}$ absolute and shear charge to $6.67\times10^{-16}$ relative over 513 sampled field positions. Radau reduced the constraint residual to $2.43\times10^{-17}$. All three sampled backgrounds had positive field velocity and a nonzero velocity Hessian determinant.

| Proper-time background | Largest outgoing Ricci shift from archive | Largest full-state restart Ricci shift | Largest exit-state error as a multiple of the archive's restart tolerance |
| --- | ---: | ---: | ---: |
| DOP853 | $1.555\times10^{-11}$ | $8.55\times10^{-17}$ | 35.57 |
| Radau | $1.809\times10^{-12}$ | $1.04\times10^{-16}$ | 23.92 |
| RK45 | $1.952\times10^{-12}$ | $5.51\times10^{-16}$ | 24.12 |

Both perturbation integrators retained both full-state restarts, the reset control and the tuned cancellation. For the outgoing observable, the Radau and RK45 backgrounds meet the archive's original $10^{-11}$ absolute gate. DOP853's background misses it. The maximum observable relative shift is about $8.0\times10^{-9}$. The archived mixed restart tolerance applied across backgrounds is exceeded in small exit-state components, with the maximum normalized discrepancy in the homogeneous shape coordinate. The receipts retain all 14 component differences. These results verify the finite-slice effect at the reported observable accuracy and expose the background precision sensitivity. Exterior state selection, finite amplitude, and nonaxial behavior remain open.

## Run

Use Python with NumPy, SciPy, and SymPy. From the repository root, pass the paper directory and an output path.

```sh
python -B research/stewards_validation/cubic-background-audit/audit.py \
  papers/cubic-boundary-response /path/to/dop853-replay.json
python -B research/stewards_validation/cubic-background-audit/audit.py \
  papers/cubic-boundary-response /path/to/radau-replay.json --background-method Radau
python -B research/stewards_validation/cubic-background-audit/audit.py \
  papers/cubic-boundary-response /path/to/rk45-replay.json --background-method RK45
```

The receipts came from Pro-local CPU runs. The DOP853 output reproduced byte for byte. Raw values are in [DOP853](dop853-replay.json), [Radau](radau-replay.json), and [RK45](rk45-replay.json).
