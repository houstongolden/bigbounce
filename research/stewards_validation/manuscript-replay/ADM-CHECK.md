# Four constraints from the spatial metric

[Review draft](direction.pdf) · [Exact algebra](direction_adm.py) · [Replay output](direction-adm.txt)

The three shift variations and the lapse variation agree with the linearized local constraints. The check keeps the odd polarization and arbitrary meridional mixing m. It uses the action on page 1, without importing project matrices, numerical trajectories or the page 4 completed squares.

## Two routes

Take the instantaneous spatial frame to be orthonormal. Write the perturbed spatial metric as exp(2ε Q cos(kx)) between the background scale factors. Use cosine phase for the lapse and sine phase for the shift. The three amplitudes of k times the shift are ξ, σ and η. The transverse block of Q has diagonal ζ ± χ and off-diagonal ψ.

1. Expand the metric, inverse, time derivative and Lie derivative of the spatial metric through second order. Sum the quadratic coefficient at the crest and node. This equals twice the spatial mean because the two squared phases each average to one half and the mixed phase averages to zero. Shift advection contributes ξ Q to the summed rate numerator. Contract the three-dimensional Ricci tensor directly from the connection at both points, keeping the derivative of the inverse metric at the node.
2. Separately linearize the divergence of the mixed tensor K − tr(K) I + b I/(3n³). Keep both connection corrections to its divergence. For the lapse use the local variation at fixed shift and metric rates, with density (1−g)X/n² + 15X²/n⁴ + V. Multiplication by the spatial volume adds tr(Q) times the background lapse constraint. Retaining that term gives agreement even off shell.

With the spatial phase derivative factored out, the momentum residuals in wave, meridional and azimuthal order are

    −2[ζ̇ − (ℓ−p)ζ + δχ − Dα]
    2m(2ζ+χ) − σ/2 − mα
    2mψ − η/2

The third equation gives η = 4mψ. Thus eliminating the odd shift changes position terms only. The Ricci term is k²[F(ζ²−χ²−ψ²)+2Gαζ]. The joint half-Hessian determinant is −C/16, including at D = 0. The auxiliary determinant alone is −D²/16.

## Coordinate test and scope

Restore arbitrary spatial displacements with physical amplitude A/k and coordinate velocity represented in the physical frame by B/k. For unit physical wave direction ν, the pure coordinate perturbation is Q = sym(A νᵀ). In the nonrotating frame, Ȧ = H₀ A + B − ℓ A and ν̇ = ℓν − H₀ν. All four local residuals vanish identically for arbitrary A and B. This tests the local equations before imposing the spatial gauge. The density variation off shell need not itself vanish.

Deliberately dropping advection, replacing G by F or freezing ν leaves a nonzero symbolic discrepancy in the respective tests. Run `python -B direction_adm.py` with SymPy and assertions enabled. These are separate derivation routes within the same project. They do not independently establish the covariant origin of the action, the full lower-order evolution, the interval bounds, novelty or observational viability.

## Comparison with the transfer code

[Comparison program](direction_transfer.py) · [Recorded output](direction-transfer.txt) · [Pinned solver directory](https://github.com/houstongolden/bigbounce/tree/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial)

Run `python -B direction_transfer.py /path/to/bianchi-dhost-axial` with NumPy, SciPy and SymPy. The program verifies the three solver module hashes. It compares every entry of the full ten-variable half-Hessian, including the position terms, against the matrix used by the transfer code before elimination. Three synthetic coefficient choices × four directions × two expansion rates × four gradient scales give 96 comparisons. The second expansion rate sets D to zero up to rounding. The zero gradient scale isolates the algebraic terms and is not a physical homogeneous mode. The largest absolute entry discrepancy was 1.421 × 10⁻¹⁴. These tests check the matrix implementation at selected inputs. They do not validate the time integrator or establish a physical amplification observable.
