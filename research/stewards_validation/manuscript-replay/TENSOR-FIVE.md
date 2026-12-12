# Three fifth-order tensor modes for the matched histories

The two matched alternatives have the same fifth-order fundamental but different fifth harmonics. The latter will enter the seventh-order third harmonic through products with mode two. The [previous ratio calculation](EXIT-BUDGET.md) needed only the fifth-order third harmonic. Its exit pair is recovered to within 10⁻¹⁵ in each normalized component.

## Initial conditions

Keep the [fourth-order mean prescription](VOLUME-FOUR.md). In the carried solution all fifth-order tensor coordinates and momenta vanish at the early event. At the contracting cut, both alternatives retain the carried fifth-order pairs in modes one and five. The pair in mode three follows the [curvature matching rule](RESTART.md). These are choices of initial data beyond the original cubic problem.

| History | Mode one | Mode three | Mode five |
| --- | ---: | ---: | ---: |
| Carried | 2.209455 | −3.108387 | 0.899429 |
| Area and kinetic ratio | 1.817811 | −3.793149 | 0.730348 |
| Area and expansion | 1.817811 | −3.794010 | 0.704415 |

Entries are tensor coordinate coefficients in units of 10⁻⁹ at the reference exit. They exclude the common ε⁵. They are neither the measured curvature nor error bounds.

## Why only two modes split

The two alternatives have identical data through cubic order. At fourth order their means and second harmonics agree. Their difference is confined to the fourth harmonic. The linear fourth-order propagation preserves this mode because the lower-order forcing cancels. In the fifth-order tensor equation it multiplies the leading wave at mode one. Products give modes three and five only. A separate fifth-order tensor difference in mode three evolves diagonally at this order. With identical initial fundamental pairs there is no source for a fundamental difference.

At the cut the fourth-order warp difference is zero. Let δβ be the fourth-mode lapse difference and δj the difference in shift divergence. With leading coordinate A and physical momentum v, the fifth-mode differences in the velocity and flux projections are

    δvelocity₅ = v δβ/2 + A δj/8
    δflux₅ = −q A G δβ/2 + v δj/8.

Here q is the squared physical fundamental wavenumber and G is the derivative of the lapse-dependent gradient factor at unit lapse. The canonical momentum rate is five times the flux projection divided by the momentum unit per background volume.

## Replay

Run `python quintic.py "$HOME/Code" tensor5` from this directory with the [quintic dependencies](QUINTIC.md), repository history and the committed exit-budget.txt. [Source](tensor_five.py) · [Output](tensor-five.txt). Each row contains solver, tensor grid size, history, coordinate and canonical momentum for modes one, three and five in that order, then the fifth-order curvature and scaled slope of mode three.

DOP853 with 16 tensor grid points and Radau with 32 reproduce the same coefficients within the scripted tolerances. Both use the existing fourth-order scalar source projection. The code checks the cut formulas above, compares against the earlier 20-variable system and extracts the fifth-order terms from the unexpanded local flux and velocity on a complex contour at nine events per leg plus the bounce. The checks share the action, gauge and background. They do not test convergence of a nonlinear spacetime solution.

Next, the sixth-order scalar source must include both tensor products of first with fifth and third with third order, together with the lower-order metric terms. Only modes two and four of those scalar corrections can multiply the leading wave to reach mode three at seventh order.
