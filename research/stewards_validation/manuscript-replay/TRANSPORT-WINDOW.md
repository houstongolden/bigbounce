# Can free propagation reproduce the curvature history?

At a single field value, two free tensor coefficients can reproduce a curvature value and slope. We asked whether the **same coefficients** could reproduce the pair at many times. For one fixed incoming direction, the best free fit leaves **92.17% to 92.42%** of the original pair norm over eight sampled backgrounds at field half-width 0.001. This is a relative residual in a reduced model. It is neither a probability nor a measured detection significance.

![Residuals at fixed direction cluster near 92%. Following the singular direction instead gives approximately 58% to 99%.](transport-window.png)

The [competing scalar fit](RIVAL.md) reduces the central residual below 0.008% at fixed wave direction when incoming tensor data can change. The initial curvature match is then lost.

## How the comparison works

Keep the [propagation experiment](PROPAGATION.md) unchanged through the choice of input. Use a symmetric field window about 0.0931431588607898 and normalize the background proper-time measure dφ/y to unit mass on that window. Stack each curvature and frequency-scaled slope pair with the square root of its quadrature weight. The Euclidean norm of the stack is the root mean square pair size. Both components have equal weight.

Let T map the fundamental coordinate and canonical momentum to the stacked response per unit scalar momentum difference. Let H contain the two free third-harmonic tensor solutions on that same background. The earlier control fixed the free coefficients by the incoming pair. Here we grant the free model any two coefficients, chosen once for the entire window. For a thin QR factorization of H define

    E = T − Q(QᵀT)
    residual fraction = ‖E x‖ / ‖T x‖.

The input x includes the scalar momentum difference. This common factor cancels from the fraction when nonzero. The two lower-order prescriptions therefore give the same fractions by construction. No independent replication follows from that equality.

## Width and direction both matter

At the reference shear the two directions coincide. The following values use the kinetic lower condition and 128 nodes.

| Field half-width | Pair RMS | Best free residual RMS | Residual fraction |
| ---: | ---: | ---: | ---: |
| 0.00025 | 3.434e−7 | 3.177e−7 | 92.51% |
| 0.001 | 9.682e−7 | 8.935e−7 | 92.28% |
| 0.004 | 1.511e−6 | 1.083e−6 | 71.70% |

The signed instantaneous slope [nearly cancels](PROPAGATION.md) in this example. Its variation across the window contributes strongly to the pair norm. A wider window does not necessarily increase the residual fraction.

For a different question, fix unit scalar momentum difference and unit incoming magnitude in (A,v/ω). The extremal **absolute** residuals are the singular values of E diag(1,ω/u), where u converts canonical momentum to velocity. At the reference shear and width 0.001 they are 0.10285 and 2.0984e−7. The weakest direction is near 1.51660 radians, compared with the selected 1.54912. Across eight backgrounds the ratio of largest to smallest is about 481,000 to 507,000. This large directional variation limits generalization. The singular values do not optimize the fractional residual, and a physically selected scalar momentum can itself depend on direction.

A free tensor omits scalar forcing and the scalar contribution to the curvature readout. The residual cannot distinguish these causes, identify the bounce uniquely, or exclude a different interacting model. All calculations concern the fifth-order coefficient. No finite-amplitude uncertainty or instrumental noise model is included.

## Verification

The initial 12- and 24-node comparison showed sensitivity at the widest window. We then compared four and eight equal panels with 16 Gauss–Legendre nodes each. Across the recorded metrics, maximum relative change from 64 to 128 nodes was 8.50e−9. At 128 nodes the maximum relative difference between DOP853 and Radau was 9.16e−7. For one reference input, subtracting the full fifth-order trajectories at the 128 nodes for each width agreed with the reduced pairs within 1.88e−15 in absolute component error. These are numerical checks with common equations. The very small singular value deserves a separate high-precision check.

Use the [existing setup](SEVENTH.md) from this directory.

    python -B phase_family.py early-run/bigbounce-review early-run window > early-run/transport-window.txt
    cmp early-run/transport-window.txt transport-window.txt
    python -B check_transport_window.py
    python -B plot_transport_window.py

[Integrator](propagate.py) · [Projection](transport_window.py) · [Checks](check_transport_window.py) · [Plot](plot_transport_window.py) · [Rows](transport-window.txt). Pair rows contain solver, shear factor, field half-width, node count, direction choice, lower prescription, total norm, incoming-matched free norm, best residual, largest and smallest singular values, condition number of H, component norms, input magnitude including scalar momentum and the weakest angle modulo π. Direct rows give solver, half-width and maximum absolute discrepancy. Byte equality assumes the same environment.
