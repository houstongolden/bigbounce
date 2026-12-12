# Four exit measurements of one prepared tensor wave

At the same background epoch the reset coefficient changes sign when the scalar flow's expansion is used as the clock. Even the large carry/reset factor of the [first comparison](AREA-CLOCK.md) is conditional. Incoming data are unchanged. The field-slice label of the exit is φ = 0.09314315886.

| Uniform quantity at exit | Carried | Reset | Compensated | Carry / reset | (Compensated − carried) / carried |
|---|---:|---:|---:|---:|---:|
| Scalar field | 0.00195289225 | 0.00000437299 | 0.00195289272 | 446.58 | +0.24103 ppm |
| Transverse orbit area | 0.00214269685 | 0.00000479939 | 0.00195331912 | 446.45 | −8.83829% |
| Scalar kinetic density | 0.00195288627 | 0.00000436693 | 0.00195288666 | 447.20 | +0.19948 ppm |
| Expansion of scalar flow | 0.00178376974 | −0.00016728779 | 0.00178123194 | −10.66 | −0.14227% |

These are cubic curvature coefficients in the truncated model. The two small ppm differences are resolved by the evolution solvers. The projection errors below concern the individual coefficients. In particular the coarser expansion projection error should not be used to claim ppm precision.

## What changes under a displacement?

Let the second harmonic of a scalar Q on a field slice be q and the derivative of its background value be Qdot. A proper time displacement ε² T cos(2u) gives q → q + Qdot T. At a regular level set, T = −q/Qdot. As derived in the area comparison, the curvature coefficient transforms as R → R + S T with S = 9v/2 − 9ℓA/4 + 2pA. Consequently

    I_Q = R − S q/Qdot

is unchanged by a preliminary displacement of the same form if both fields are transformed. This algebraic cancellation fixes a reference scalar. It gives no reason to expect the same answer for different Q. The transformation is restricted to this mode and perturbative order.

For kinetic density X = y²/(2N²), y = dφ/dt on the background, q = −y²α and T = yα/ẏ. For expansion Θ of the unit future scalar normal, the volume derivative minus the shift divergence gives q = 2Ż − ξ − 3Hα, hence T = −q/(3Ḣ). This is the expansion of the original scalar congruence evaluated on the displaced surface. Recomputing the normal of that surface would define a different problem. At exit ẏ = −0.1496053 and Ḣ = −1.675885 × 10⁻⁷ in the solver units. These are local clocks only. Scalar flow expansion gives a similar time shift in all three preparations, so the added term is large relative to the small reset coefficient.

## A separate geometric check

[Code](clock_graph.py) reconstructs a local metric on a time grid around exit. It keeps the perturbations relevant to the third harmonic. Homogeneous order-two and fundamental order-three corrections have no third harmonic at this order. At each angle solve for the level of the chosen scalar through the background epoch, with its spatially constant part fixed at a node of cos 2u. Include both the time slope and shift in the induced length. Fourier differentiation and integration yield the proper phase U and the projection of −t_UU − 2ζ_U t_U. The graph solver never takes the analytic displacement as input.

The [coarse replay](clock-graph.txt) uses 81 time samples and amplitudes 0.04, 0.02, 0.01. The [refinement](clock-fine.txt) uses 321 and 0.02, 0.01, 0.005. Each uses 128 and 256 angular nodes, with extrapolation weights (1, −20, 64)/45 after dividing by amplitude cubed. Across both evolution methods, three histories and three displaced surfaces, the refined 256-node coefficients differ from the displacement law by less than 2.5 × 10⁻¹¹. This is a second extraction on shared evolutions, not an independent simulation or a bound on omitted dynamics.

## Relation to prior work

[Third-order perturbation theory](https://arxiv.org/abs/0909.0942) already treats high-order gauge transformations. [Domènech and Sasaki](https://arxiv.org/abs/2012.14016) study the dependence of induced gravitational wave spectra on slicing. [Fröb and Lima](https://arxiv.org/abs/2303.16218) construct relational observables using dynamical coordinates. These precedents preclude treating the general clock issue as new. The narrower candidate here is the calculated contrast between preparations for this axial intrinsic harmonic. A targeted search is insufficient to establish priority. No detector response or observable gravitational wave spectrum has been calculated.

Run with the environment of the [first comparison](AREA-CLOCK.md). Compare the output starting at the line beginning with “phi p ell”.

    bash action_constraints.sh "$HOME/Code/clock-coarse-fresh" --graphs
    bash action_constraints.sh "$HOME/Code/clock-fine-fresh" --graphs --fine

The calculation uses exponential transverse scales, zero inhomogeneous axial metric perturbation on field slices and the positive shift in the spatial line element. Dots denote background proper time. A regular local displacement requires the derivative of the chosen clock to stay away from zero over the sampled interval. At the largest coarse amplitude the leading |ε²ℓT| is below 9.2 × 10⁻⁷. The amplitudes are numerical probes only. No physical amplitude is inferred.
