# Resolving the curvaton's phase at the onset of decay

In this quadratic, constant-rate decay model, resolving the first oscillations increases the linear plateau-to-curvature transfer from **20.33887 to 26.95917**, a factor of **1.32550** at the same exit energy. The exit velocity derivative changes sign. Starting a pressureless-fluid approximation at H=m loses information about the relative phase of field and velocity perturbations.

**Initial slice.** Use the τ=1 row of the [smooth mass-onset benchmark](../vector-source/mass-onset.json). Its velocity is differentiated in units of the matched H₀, so multiply by H₀/m=3. With x=σ/M and v=σ̇/(mM), this gives (x,v)=(0.0197537134,−0.00243756783), corresponding to phase atan2(v,x)=−0.1227773 and energy amplitude 0.01990354. The perturbation direction per unit dimensionless plateau amplitude is (0.98757119,−0.12158516). Set the fiducial radiation density to 1−(x²+v²)/6 in units of 3M²m², so H=m initially. Every varied solution has the same initial scale factor and radiation density; its local H follows Friedmann. Both methods start with exactly the same energy and use the [original constant Γ/m](../continuous_decay.py), 1.9246933634×10⁻⁹. The upstream onset used prescribed radiation expansion; including the spectator in Friedmann starts on this matching slice.

**Evolution and conservation.** With t in units of m⁻¹, h=H/m, R=ρᵣ/(3M²m²), and d=Γ/m, evolve x′=v, v′=−(3h+d)v−x, R′=−4hR+dv²/3 and N′=h. Friedmann gives h²=R+(x²+v²)/6. The decay terms cancel exactly in the sum: (h²)′=−4hR−hv², equivalently h′=−2R−v²/2. An independent Raychaudhuri integration agreed with Friedmann to 4×10⁻¹¹ relatively on the fiducial trajectory. This assumes immediate thermalization into radiation and no temperature dependence of Γ.

At each chosen positive turning point, hand the exact scalar energy, radiation and scale factor to the continuous-decay fluid equations. The averaged equations use ⟨v²⟩=⟨x²+v²⟩/2. The match conserves instantaneous total energy. Tracking the same turning point per perturbed solution includes shifts in its time and accumulated expansion. Derivatives are evaluated on the final uniform-density radiation slice via one quarter of the log final comoving radiation energy. The remaining matter-to-radiation ratio is below 10⁻²⁰ at N=14. A dust-only control reproduces the historical Nₓ=20.42481 for a 0.02 energy amplitude. Keeping that exact historical energy and the measured exit phase in a separate control gives transfer ratio 1.32289.

| Start of averaging | m/H | Nₓ | Nᵥ | Plateau derivative |
|---|---:|---:|---:|---:|
| At exit | 1 | 20.28664 | −2.50333 | 20.33887 |
| First positive maximum | 14.81 | 28.70252 | 11.97535 | 26.88976 |
| 50th maximum | 630.31 | 28.77444 | 11.98883 | 26.95915 |
| 100th maximum | 1257.86 | 28.77447 | 11.98885 | 26.95917 |

Halving the fourth-order finite-difference step and tightening the ODE tolerance fivefold changes either final gradient coordinate by less than 10⁻⁷. At fixed upstream plateau power this direction would increase the final scalar power by a factor of 1.757. To supply the entire A_s=2.09890×10⁻⁹ on its own, it would require plateau rms 1.69938×10⁻⁶ per logarithmic interval, versus 2.25252×10⁻⁶ for immediate averaging. An actual normalization requires the pivot-scale covariance of fields and velocities on the initial flat slice, its mapping from the contracting mode, and any radiation, adiabatic or correlated contributions. This transfer calculation does not determine that covariance or a bounce viability bound.

[Executable](resolve.py) · [Unrounded values and tolerance checks](results.json) · [Original pivot assumptions](../vector-source/pivot-matching.md). Run `python resolve.py` with NumPy and SciPy.

## Which wavelengths can use the measured decay transfer?

On the limiting [dust plateau](../vector-source/dust-bounce-transfer.md), the dimensionless spectator rms is 1/(6Mt_B). Matching the entire scalar amplitude A_s=2.09890×10⁻⁹ with the measured derivative 26.95917 gives **Mt_B=98,075.26**. With two conserved [Einstein–Hilbert tensor helicities](../vector-source/tensor-density.md) on the same vacuum plateau, r=8/(26.95917)²=**0.0110072**. These values require the selected pivot to remain superhorizon throughout conversion and to receive the entire scalar signal from this mode.

On the fiducial trajectory H=Γ occurs **10.466749 e-folds after H=m**. Matching the resolved evolution at oscillation 50 instead of 100 shifted that epoch by 1.26×10⁻⁶ e-folds. This is a timescale during continuous decay. From the prescribed radiation transition at U=1000, m t_B=2U/[9(1+U²)] and a_osc/a_B=√3(1+U²)^(1/3). Consequently (aH)t_B/a_B=2.60232×10⁻⁶ at H=Γ. The [finite flux band](../entropy-flux-transfer/protocol.md) has k/(aH)=115.28 to 11,528.18 then. Every sampled band mode is already inside the horizon. Applying the homogeneous δN derivative to that band would require a finite-wavelength evolution through decay. The separate-universe normalization instead applies to sufficiently longer modes, subject to independently identifying the cosmological pivot.

[Event calculation](horizon.py) · [Numerical receipt](horizon.json).
