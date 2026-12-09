# Cubic coordinate rest can carry incoming geometric shear

In the axial DHOST calculation, the zero-cubic-canonical-momentum preparation has **zero cubic transverse extrinsic-curvature splitting on the incoming scalar-field slice**. The zero-cubic-coordinate-velocity preparation generally has a nonzero splitting. The earlier experiments used the same incoming linear wave in both preparations. This test identifies the higher-order geometric data that differ. [Retarded source analysis](TENSOR-RETARDED-BUDGET.md) · [Case 1 source](https://arxiv.org/html/2002.08269v2#S3.SS1)

## Geometric boundary data

On the uniform-field slice, use the labeled transverse axes and proper axial phase from the intrinsic Ricci calculation. Write $W=\dot t-n\partial_z t$, where $t$ is the tensor metric field and $n$ is the axial shift. In the ADM sign convention of the axial calculation, the mixed transverse extrinsic eigenvalue difference is
$$
K^x{}_x-K^y{}_y = \frac{2 W}{N}
  = \frac{\pi_t}{\mathcal V e^{w+2\zeta}}.
$$
The second equality follows from varying the momentum term in the parent tensor Hamiltonian. The code expands the half momentum $\pi_t/(2\mathcal V)$ in cosine modes. Its full geometric splitting carries a factor of two.

The incoming perturbations $w$, $\zeta$ and the axial scale correction vanish. The cubic tensor coordinates are zero in both preparations, so the incoming intrinsic curvature splitting has zero cubic coefficient. Vanishing cubic canonical momentum also sets the cubic extrinsic splitting to zero. Setting the cubic coordinate velocity to zero instead leaves the cubic coefficient $-2[n_2\partial_z t_1+\alpha_{(2)}\dot t_1]$, with $N=1+\varepsilon^2\alpha_{(2)}$ and $n=\varepsilon^2 n_2$ at entry. The shift term can survive when the incoming linear tensor velocity vanishes.

## Numerical check at incoming $K/|H|=0.50$

The initial columns are coefficients of $\varepsilon^3$ in $(K^x{}_x-K^y{}_y)/(2|H_\mathrm{in}|)$. The last column is the part of the normalized outgoing intrinsic curvature third harmonic obtained by freely propagating that initial cubic momentum.

| Incoming phase | Cubic preparation | Initial $k$ shear | Initial $3k$ shear | Propagated outgoing $3k$ curvature |
| --- | --- | ---: | ---: | ---: |
| Zero linear velocity | Zero canonical momentum | 0 | 0 | 0 |
| Zero linear velocity | Zero coordinate velocity | $-1.0344\times10^{-4}$ | $1.0344\times10^{-4}$ | $1.9900\times10^{-8}$ |
| Canonical curvature peak phase | Zero canonical momentum | 0 | 0 | 0 |
| Canonical curvature peak phase | Zero coordinate velocity | $1.2244\times10^{-2}$ | $-1.2032\times10^{-2}$ | $-2.3148\times10^{-6}$ |

The direct ADM Fourier projection checked both modes at four wavenumbers and two incoming phases. Independent DOP853 and Radau solutions propagated a unit cubic momentum through the homogeneous third-harmonic equation. At the largest wavenumber the resulting outgoing curvature contribution agreed with the earlier adjoint estimate within $3.0\times10^{-17}$. Codex/Astra independently derived the geometric identity and its normalization. [Numerical records](tensor-geometric-initial-data.json)

These data define a geometric condition on the chosen incoming clock slice and in the fixed-polarization standing-wave sector. Incoming volume or scalar-coordinate perturbations would change the relation between canonical momentum and cubic shear. A physical vacuum would also require a state prescription in the contracting region.

## Reproduce on CPU

Python 3.14.4, NumPy 2.5.5, and SciPy 1.18.1 on the Pro.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_geometric_initial_data.py > geometric-replay.json
cmp tensor-geometric-initial-data.json geometric-replay.json
```
