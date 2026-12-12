# Backward test of the exterior sensitivity

The [forward calculation](BRIDGE-SENSITIVITY.md) propagates four differences to the exit. Here we start from the saved reference exit, solve the six forced state coordinates backward and transport the exit derivative with them. Across all eight start and width pairs, the largest relative difference in the predicted sensitivity is 4.35 × 10⁻⁹. This is a numerical comparison conditional on the supplied background.

[Program](bridge_adjoint.py) · [Replay](bridge_adjoint.sh) · [Output](bridge-adjoint.txt) · [Checks](check_bridge_adjoint.py)

## What is different

Let x = (Z, P_Z, a₃, P₃). Holding the linear trajectory fixed makes the retained equations affine, x′ = Mx + f. For the exit functional R₃ = 2AZ + 9a₃ set g at exit to (2A, 0, 9, 0). Evolve the column g′ = −Mᵀg backward. Then gᵀδx is constant for any difference of solutions at fixed linear pair. The implementation differentiates the rate expressions in reverse, including the lapse and shift terms, without propagating or inverting a fundamental matrix. The packet at each start is computed by backward evolution. Its recorded value is used only for comparison.

The integrator uses modified midpoint with 2, 4, …, 14 substeps and polynomial extrapolation in inverse squared count. State, derivative and extrapolation arithmetic uses python-flint 0.9.0 with 128 bits and a 192-bit check at width 0.01. Midpoints discard interval radii. This is not validated interval integration. Field labels and the archived material functions use binary64. The original exit packet is read at its recorded decimal precision. Neither this calculation nor the forward method certifies the background, sensitivity to model parameters, or the large state condition number.

## Resolution test

An exploratory lower-order mesh gave a grossly wrong early gain near 1.59 million at width 0.01, despite an accurate later gain. Increasing the extrapolation order and resolving the oscillatory exterior changed the early result to 61091.0654, 61090.8276 and 61090.8275 at mesh multipliers 1, 2 and 3. All widths were then checked at multipliers 2 and 3. The worst relative change over the gains and individual signed terms was below 3.56 × 10⁻¹⁰ between these meshes. The 192-bit repeat at width 0.01 agrees with the 128-bit fine mesh to within 10⁻¹⁰ relative. These residuals measure agreement only. They do not supply significant digits for a physical prediction.

## Reproduce

From this directory with the pinned Git history and the [bridge environment](BRIDGE-SCALAR.md) plus python-flint, run the commands below. Use a fresh output directory for each extraction.

```sh
set -e
bash bridge_adjoint.sh adj-a 128 .01 1 2 3 > replay.txt
bash bridge_adjoint.sh adj-b 128 .005 2 3 >> replay.txt
bash bridge_adjoint.sh adj-c 128 .015 2 3 >> replay.txt
bash bridge_adjoint.sh adj-d 128 .02 2 3 >> replay.txt
bash bridge_adjoint.sh adj-e 192 .01 3 >> replay.txt
python -B check_bridge_adjoint.py replay.txt
```
