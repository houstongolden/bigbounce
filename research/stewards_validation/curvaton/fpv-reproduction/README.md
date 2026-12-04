# One-pivot two-field scalar reproduction

At the released comoving pivot, evolving the two-field equations with the authors' simultaneous seed gives final curvature power within 0.084% of their saved result. On the same background, independently normalized vacuum columns give 34.70% less power. This tests the initial quantum-state prescription for a particular effective LQC model. No BigBounce parameter or observational likelihood was fitted.

| Scalar power at proper time +10¹² | Value |
|---|---:|
| Authors' saved simultaneous-seed result | 2.11846554 × 10⁻⁹ |
| Independent implementation, simultaneous seed | 2.11669168 × 10⁻⁹ |
| Initial φ column alone | 0.10565880 × 10⁻⁹ |
| Initial ψ column alone | 1.27652362 × 10⁻⁹ |
| Sum of independent-column powers | 1.38218243 × 10⁻⁹ |

**What the release computes.** The unmodified notebook assigns kTestS=kPivot (line 104401); the pivot evaluates to 5.437100977647855 × 10⁻²⁹. The NDSolve producing perturbTestQ assigns both Q fields the same complex Hankel amplitude and proper-time derivative (104433–104468). PSR is k³|R|²/(2π²) (104076). The final pivot output directly evaluates PSR[tf,kTestS] with perturbTestQ (121045–121061). There is no second statistically independent column in this specific output. The separate kSuperS diagnostic uses another mode. The notebook file SHA-256 is f782b38599406872f904d41e7b45dcb17747c262a877cc1f8739fa0a6a9809f5. [Primary notebook and exact revision](https://github.com/EFrion/Quasi-Dust-Ekpyrotic-Bouncing-Model/tree/59aacf3139232cb057f04fbb81ad052b6ed015db)

**Calculation.** Tables I–II give a quasi-dust scalar and an ekpyrotic scalar, with γ=0.2375, ε=0.0029, U₀=0.75, α=30, β=5 and bounce energy ratio f=2.1×10⁻¹⁵. At a=1, φ=0, pψ=0 we solve for positive ψ and pφ from the potentials and critical density. The code evolves the background outwards to both t=±10¹², using z=asinh(t). Near the bounce it evolves λb directly. Outside that interval it uses the Hamiltonian constraint and the contracting or expanding branch. It evolves Q and dQ/dz with the full symmetric mixing matrix, retaining the factor 9 in the off-diagonal kinetic term and 18 in both diagonal terms printed in Eqs. (27–29). The inverse momentum substitutions follow Eqs. (30–31). [Background, perturbations and initial state, Secs. II and III](https://arxiv.org/html/2509.06148v1#S3)

At the initial slice the computed w is −0.00290260002858. The initial complex amplitude q follows Eqs. (43), (48), (53–54), with its proper-time derivative including the derivative of 1/a. All runs use that same q. Two columns have initial amplitudes (q,0) and (0,q); the third carries (q,q) as a linearity check. A common q is scaled out during integration and restored in Eq. (32). Independent vacuum oscillators contribute |Rφ|²+|Rψ|². The simultaneous seed contributes |Rφ+Rψ|² and retains the interference term. No factor of two is applied to either result.

**Numerical limits.** Three DOP853 relative tolerances from 3×10⁻⁹ to 3×10⁻¹¹, and an RK45 run with a fourfold wider bounce chart, satisfy the script's 2×10⁻⁶ relative convergence gate for both powers. Directly evolved simultaneous R agrees with the sum of the two evolved column amplitudes to better than 10⁻¹³ relative. This is double-precision step-size and integrator testing. The residual 0.0837% against the saved Mathematica output exceeds internal convergence. Its source was not identified. Our η₀ is 678.6614 versus 678.7434 in the authors' saved diagnostic; this is a useful intermediate comparison. A full spectrum, tensor-to-scalar ratio and competing BigBounce scalar transfer are outside this one-mode result.

Run `python evolve.py` with Python, NumPy and SciPy. The program requires no notebook, network connection or data download. propagation.json records all four runs.

The published journal article reports the rounded pivot amplitude 2.118 × 10⁻⁹ at k=5.44 × 10⁻²⁹ in Section 3.3. The higher-precision reference above is the saved notebook output. [Frion, Pascual and Vidotto, Classical and Quantum Gravity 43, 055012 (2026)](https://doi.org/10.1088/1361-6382/ae3423)
