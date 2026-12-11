# Which incoming data amplify the finite-start response?

Use the same linear wave at the matching surface, with zero, gradual, or specified higher-order initial data. At fixed linear wave the four higher-order coordinates evolve by an affine equation. Propagate the full source and the ramp-minus-full source separately. Propagate each of the four local boundary coordinates as a separate source-free column. Add the common later forcing exactly once. This separates a change of initial data from the change of source onset. The columns are signed contributions in the chosen canonical frame. They are not independent physical fractions.

## A scalar resonance correction to the local seed

In the exactly kinetic-shear exterior let proper time be negative, volume grow as $|t|$ into the past, and $K$ scale as $|t|^{-p}$. Then $D=(1-p)/(2t)$ with $p<1$. After the carrier phase is removed, the leading resonant scalar source envelope $F$ varies as $|t|^{-(1+p)/2}$. It follows that $d(F/D)/dt=F$. Set the additive homogeneous coefficient of this particular primitive to zero as a boundary convention.

The corresponding oscillatory scalar amplitude is equal and opposite to the anti-mode particular amplitude. Their momenta add. With both temporal conjugates present, the sum gives $Z=0$ and $u P_t=(K^2 A^2-v^2)/(4D)$, where $P_t$ is the shifted scalar momentum and $u$ is the unit divided by volume. This cancels the highest-order direct lapse term at the start. Use zero leading tensor coordinates in that seed and keep the usual full source thereafter. A separate Codex algebra review reproduced the normalization and the conjugate sum.

The primitive grows toward the past. Setting its additive coefficient to zero is a specification of the test. It does not define a convergent retarded solution from infinity or select a physical state. Compare it here only on the modeled finite near-kinetic exterior.

## Finite-model result

The table reports the maximum over the matched phase of the absolute change in the exit cubic coefficient when moving the start from −6.5 to −8. Each phase map uses the same four calibration phases, with 1.88 radians held out. The gradual preparation uses a quintic source ramp of width 0.16 in the scalar clock. The leading seed uses the frozen anti-mode scalar and forced third-harmonic tensor terms. The scalar correction uses the kinetic-shear convention described above.

| (k/k_0) | Abrupt | Gradual | Leading seed | Scalar correction | Gradual / corrected |
|---:|---:|---:|---:|---:|---:|
| 0.80 | 15,915.32 | 9,997.78 | 860,651.76 | 331.91 | 30.12 |
| 0.82 | 15,650.73 | 10,233.02 | 904,916.31 | 205.61 | 49.77 |

At the held-out phase the largest signed contribution in magnitude comes from the old seed's scalar amplitude at 0.80 (+1,755,056), and from its tensor momentum at 0.82 (+924,088). These rankings are phase-specific. Across the fitted phase maps the scalar-amplitude column has the greatest maximum change for both wavenumbers.

The corrected 0.80 phase map has one real projective root at −6.5 and three at −8. The 0.82 map has one at both starts. The improvement in the maximum coefficient change therefore does not establish stable phase-zero counts. The calculation covers one model, two starts and two nearby wavenumbers. The complete higher-order incoming state and convergence toward the remote exterior remain open.

![Finite-start sensitivity and signed boundary contributions](cubic-exterior-boundary.png)

## Reproduce

Run from this directory with NumPy and SciPy available. Matplotlib is needed to regenerate the figure.

```sh
python cubic_exterior_boundary.py > boundary-rows.jsonl
python summarize_cubic_exterior_boundary.py boundary-rows.jsonl > boundary-summary.json
python check_cubic_exterior_boundary.py --clock -6.5 --rtol 1e-13 > boundary-direct-shallow.jsonl
python check_cubic_exterior_boundary.py --clock -8 --rtol 1e-9 > boundary-direct-earlier.jsonl
python check_cubic_exterior_boundary.py --clock -8 --rtol 3e-11 > boundary-direct-earlier-tight.jsonl
python plot_cubic_exterior_boundary.py boundary-summary.json boundary.png
```

The [archived result](cubic-exterior-boundary.json) includes the four-coordinate contributions, fitted phase maps, root locations, and validation errors. The direct check evolves each held-out corrected state through the shifted equations and then the original reduced equations, independently of the six-column recombination.

## Direct earlier-start verification

At the held-out phase 1.88, the separate direct integration at −8 returned 15.31787194 and 631.34413799 at relative tolerance \(10^{-9}\). Tightening the exterior tolerance to \(3\times10^{-11}\) gave 15.31788914 and 631.34413900 at 0.80 and 0.82 respectively. Both tighter replays agreed with the shared-column result within \(2.70\times10^{-6}\) coefficient units. Their matching-wave discrepancies were below \(5.3\times10^{-10}\) in the norm of the stored linear coordinates. The comparison evaluates the same finite-start convention and two wavelengths.

## How close is a curve to changing its number of roots?

Write the exit coefficient as (C(	heta)) in the first and third real Fourier harmonics. At a fixed phase, a repeated root requires (C=C'=0). In harmonic coefficient space the two constraint rows are orthogonal, with squared lengths 2 and 10. The least squared coefficient perturbation at that phase is (C^2/2+(C')^2/10). Minimize over a half turn by checking the roots of (C') and of the difference between the first and third harmonic, since the derivative of the objective is (C'(C+C''/5)). Division by the squared norm of the original coefficients expresses the result as a relative squared RMS phase-curve distance. The code checks the projected repeated-root constraints directly and compares each analytic minimum with an independent dense phase grid.

| (k/k_0) | Start | Abrupt | Gradual | Leading seed | Scalar correction |
|---:|---:|---:|---:|---:|---:|
| 0.80 | −6.5 | 12.70% | 3.32% | 68.50% | 24.99% |
| 0.80 | −8 | 1.10% | 3.43% | 69.96% | 7.35% |
| 0.82 | −6.5 | 0.71% | 3.44% | 68.00% | 4.09% |
| 0.82 | −8 | 9.91% | 3.29% | 69.22% | 23.09% |

The 0.80 corrected endpoints sit on different sides of the repeated-root set, with both a finite margin and a smaller absolute coefficient excursion than gradual preparation. At 0.82 both corrected endpoints have one root, while the abrupt pair changes from one to three. In coefficient space the straight chord between the 0.80 abrupt endpoints passes through a one-root region even though both endpoints have three. Chord fractions describe interpolation of the endpoint coefficient vectors. Actual intermediate start clocks require separate integrations.

The nearest repeated root is double for all 12 abrupt, leading-seed, and corrected curves. In each case the root count differs just below and above the computed perturbation. All four gradual-onset curves instead reach a triple root first. The straight perturbation reaches that triple root from a one-root curve and continues into another one-root curve. Small signed slope perturbations at the triple root recover both one- and three-root curves.

The [root-margin archive](cubic-boundary-root-margin.json) includes all 16 projections and the chord events. To reproduce it, run `python cubic_boundary_root_margin.py cubic-exterior-boundary.json`.

## Two direct implementations of the finite boundary convention

At the held-out phase of 1.88 radians, the particular-form replay integrates all four combinations of start clock (−6.5 and −8) and wavenumber ratio (0.80 and 0.82). It evaluates the shifted source with regrouped scalar particular terms and takes the exterior solve in segments. The original-form replay evaluates the direct shifted six-state equation. Both apply the same finite-start scalar convention and then run the reduced equations to the exit.

| Start | Wavenumber ratio | Particular form | Original form | Earlier tight replay |
|---:|---:|---:|---:|---:|
| −6.5 | 0.80 | −244.74595416 | −244.74595425 | |
| −6.5 | 0.82 | 432.47033238 | 432.47033229 | |
| −8 | 0.80 | 15.31788986 | 15.31788995 | 15.31788914 |
| −8 | 0.82 | 631.34413871 | Pending | 631.34413900 |

The three available direct pairs differ by at most \(9.52\times10^{-8}\) coefficient units. At the two earlier-start wavenumbers, the particular-form values differ from the archived tighter replay by at most \(7.29\times10^{-7}\). These tests check numerical agreement for one prescribed boundary state. Selecting the physical incoming state and establishing convergence toward the remote exterior require separate evidence.

Replay the inexpensive comparison with the archived outputs:

```sh
python compare_cubic_resonant_replays.py cubic-exterior-boundary.json \
  cubic-resonant-particular-replay.json cubic-resonant-original-replay.jsonl
```

The full integrations are in `replay_cubic_particular_form.py` and `replay_cubic_original_form.py`. They require NumPy and SciPy. See the [comparison archive](cubic-resonant-replay-comparison.json) for unrounded values and errors.

## Sensitivity to the missing incoming tensor state

Starting from the scalar-corrected curve \(C_0\), keep both scalar coordinates fixed. Add \(\lambda(T_a+T_p)\), where \(T_a\) and \(T_p\) are the archived amplitude and momentum contributions from the leading frozen tensor seed. The same dimensionless multiplier applies to both tensor coordinates at both starts. Thus \(\lambda=0\) keeps the corrected state and \(\lambda=1\) adds the whole frozen tensor seed to it. The fixed-wave evolution is affine in those coordinates, so the archived columns give this continuation without additional integration.

For each phase curve write \(C_\lambda=a x^3+b x^2y+c xy^2+d y^3\), with \((x,y)=(\cos\theta,\sin\theta)\). Its projective root count changes only at a zero of the binary cubic discriminant, a quartic in \(\lambda\). Solve for the real discriminant zeros, then count the phase roots directly inside each interval. A separate 65-digit bisection calculation using the depressed-cubic discriminant reproduced all eight crossings to within \(2.2\times 10^{-18}\) in the multiplier for the stored coefficients.

| Start | Wavenumber ratio | Roots at zero | Closest negative crossing | Closest positive crossing |
|---:|---:|---:|---:|---:|
| −6.5 | 0.80 | 1 | −2.496 × 10⁻³ | None |
| −8 | 0.80 | 3 | −1.180 × 10⁻⁴ | +4.260 × 10⁻⁵ |
| −6.5 | 0.82 | 1 | −1.413 × 10⁻⁴ | None |
| −8 | 0.82 | 1 | −2.678 × 10⁻⁴ | None |

At ratio 0.80, restoring just \(5\times10^{-5}\) of the frozen tensor seed leaves one root at −6.5 and reduces the −8 curve from three roots to one. At the same multiplier the maximum between-start coefficient change is 298.62, down from 331.91 with the tensor increment set to zero. A smaller coefficient excursion can therefore coexist with a change in phase topology. The scale here measures one prescribed direction relative to the archived seed. The calculation places no prior on its amplitude, assigns no uncertainty to the physical incoming solution, and gives no bound on tensor perturbations in other directions.

Reproduce the [numerical archive](cubic-tensor-seed-sensitivity.json) with `python cubic_tensor_seed_sensitivity.py cubic-exterior-boundary.json`.

## Which temporal harmonic should enter the tensor seed?

At the corrected scalar boundary, set \(Z=0\) and \(u\widetilde P=(K^2A^2-v^2)/(4D)\). With \(C=y^2/2\) and axial expansion rate \(\ell=H+2s\), the scalar constraints on that slice give

\[
N_2=\frac{\ell vA}{4C},\qquad
\xi_2=\frac{K^2 A^2-v^2}{4D}-\frac{v A}{4}\left(1+\frac{\ell^2}{C}\right).
\]

Here \(N_2\) is the lapse perturbation and \(\xi_2\) is the shift divergence. The third spatial harmonic has canonical pair \((a_3,p_3)\). At frozen background, use \(m_3=u p_3\) and positive temporal projection \(Q_+=(a_3+m_3/(3iK))/2\). If \(F_a,F_m\) are its proper-time sources in these two coordinates, then \([F_a+F_m/(3iK)]/2\) is the drive of \(Q_+\).

Insert the positive-frequency input \(A=z\), \(v=iKz\) for the coefficient of \(z^3\). The drive of \(Q_+\) is

\[
 z^3\left[\frac{K^2}{8}\left(\frac{1}{D}-\frac{\ell}{C}\right)
           -\frac{iK}{16}\left(1+\frac{\ell^2}{C}\right)\right].
\]

The spatial third harmonic is driven at its own positive temporal frequency. The negative temporal tensor projection has zero drive at the positive third frequency for the frozen input. The lapse term proportional to \(\ell/C\) contributes at the same order as the shift term proportional to \(1/D\). In the exact kinetic exterior, \(C=D(D+2\ell)\), so the real bracket is proportional to \((D+\ell)/[D(D+2\ell)]\).

An independent real-phase Fourier projection of the original source functions reproduced the closed form to within \(6.0\times10^{-13}\) of the leading term on the 12 sampled slices. Including the first linear WKB velocity correction changed the projected coefficient relative to the leading term by at most 0.312% across the entire sample and by at most 0.018% at −8. For the old tensor seed, \(v^2+K^2A^2\) is phase-independent in the frozen limit. Its positive tensor projection contains only the negative fundamental temporal frequency. The numerical third-to-fundamental amplitude ratio is below \(3.1\times10^{-16}\) on these slices. Thus the seed direction from the previous sensitivity test and the leading resonant drive have different temporal harmonics.

If the prescribed scalar relation holds exactly throughout a kinetic-shear exterior, the resonant envelope in the adiabatically normalized tensor variable \(\sqrt{3K/u}\,Q_+\) scales as \(K/(VD)\). This uses \(z\propto(VK)^{-1/2}\) in magnitude. With \(VD\) constant and \(K\propto |t|^{-p}\), its phase-matched primitive grows as \(|t|^{1-p}\) for \(p<1\). The primitive leaves a free homogeneous coefficient.

The leading asymptotic of the scalar momentum alone is insufficient to apply this result to the coupled exterior. A residual \(m\) in \(u\widetilde P\) changes the lapse by \(Dm/C\), and a residual \(Z\) changes the shift by \((J/D+\delta)Z\), with \(J=\ell\delta+4K^2\) and \(\delta=\ell-D\). For a positive-frequency linear wave, the resulting change in the positive tensor source is

\[
z\left[\left(\frac{iKD}{2C}+\frac{1-\ell D/C}{4}\right)m
+\frac{J/D+\delta}{4}Z\right].
\]

The \(m=Kz^2\) test changes the source by 3.22 times its leading value in magnitude on the sampled slices, even though this residual is one order smaller in \(D/K\) than the prescribed scalar momentum. The \(Z=z^2\) test changes the source by 9.56 times that value. These are normalized response directions. Their physical coefficients require a coupled scalar solution. An independent Codex/Astra review checked the phase signs and identified the scalar residual as a leading-order dependency. No tensor seed has been propagated through the bounce in this check. [Case 1 action](https://arxiv.org/abs/2002.08269v2)

Reproduce the [12-slice archive](cubic-tensor-resonant-source.json) with `python cubic_tensor_resonant_source.py`.

## The leading tensor drive cancels in the coupled scalar expansion

The instantaneous projection above holds the scalar state at its earlier prescribed value. A co-rotating scalar state that satisfies the equations through the next necessary order has a different momentum. Write the positive temporal part of the linear tensor mode as \(z\), with \(\dot z=(iK-D)z\) to first adiabatic order. In the exact kinetic-shear exterior, \(\dot D=-3HD\), \(\dot K=-\ell K\), and \(C=D(D+2\ell)\). Use the bounded scalar ansatz

\[
Z=gz^2,\qquad u\widetilde P=\left(\frac{K^2}{2D}+iK\beta\right)z^2,
\qquad
\beta=\frac{3+\ell/D}{4}+\frac{2Cg}{D^2},
\]

where \(g\) is slowly varying at this order. The proper-time scalar momentum equation at order \(K^2 z^2\) gives \(-\ell/(2D)-2\beta=-(D+2\ell)/(2D)-1-4Cg/D^2\). The scalar curvature equation at order \(Kz^2\) gives \(2g=(D^2/C)(\beta-1/2)-(1-D\ell/C)/4\). Both yield the same \(\beta\) and leave \(g\) free at this order.

The leading lapse and shift are then \(N_2=iKz^2(1+8g)/(4D)\) and \(\xi_2=K^2z^2(1+8g)/(2D)\). The two contributions to the positive third-harmonic tensor source, \(iKzN_2/2\) and \(z\xi_2/4\), cancel exactly at order \(K^2 z^3/D\). This holds for the slowly varying bounded co-rotating family, including \(Z=0\) at this order. The previous power-law primitive obtained from imposing the earlier scalar state therefore cannot be used as the leading coupled tensor seed. A separate Pro Codex/Astra calculation independently reproduced the cancellation and the freedom in \(g\).

We substituted the truncated ansatz into the original scalar and tensor source equations on six modeled exterior slices at each of two wavenumbers. For each slice we used \(g=-0.5,0,0.5\). Across all 36 cases the third-frequency tensor source is 0.022%–1.693% of the earlier leading coefficient. With \(g=0\), it is 0.196%–0.201% at −6.5 and 0.0343%–0.0351% at −8. Real-phase Fourier projection agrees with direct evaluation of the complex coefficient to \(1.5\times10^{-12}\), in units of the previous leading source. On an exact kinetic background, doubling \(K/|D|\) from 1,000 to 2,000 reduces the normalized source and both normalized scalar substitution defects by about half in all nine shear and curvature combinations.

The measured finite remainder belongs to the truncated ansatz. Its size alone does not give the next-order coupled source. [Case 1 action](https://arxiv.org/html/2002.08269v2#S4.SS1)

### Next order on the exact kinetic branch

The linear Riccati equation gives \(\dot z/z=iK-D+iD^2/(2K)\) through this order. Let \(Z=(g+ih/K)z^2\) and add \(n z^2\) to \(u\widetilde P\) above. Write \(R=C/D^2\) and \(S=n+2Rh\). At order unity in the curvature equation and order \(iK\) in the momentum equation, respectively,

\[
S=R[\dot g-(\ell+D)g]-(D+\ell)/4,
\qquad S=-R[\dot g+(\ell-D)g]-(D+\ell)/4.
\]

It follows that \(\dot g=Dg\) and \(S=-R\ell g-(D+\ell)/4\). In the tensor projection, the order-\(iK\) coefficient becomes \(g/2\). The individual \(n\) and \(h\) terms enter only through \(S\). Thus choosing \(g=0\) cancels both orders in the positive co-rotating channel. For \(p<1\), a nonzero \(g\) grows as \(|t|^{(1-p)/2}\) toward the past, even though \(Z\) can decay. Requiring bounded normalized \(g\) in the remote past is a boundary condition that selects the zero branch in this sector.

On that branch the remaining formal source is \(O(Dz^3)\). If this estimate is uniform in the kinetic exterior, its normalized envelope is \(O(D/(VK))\), which is integrable at past infinity for \(p<1\). That statement concerns this one channel and depends on the remainder estimate. It does not select the other temporal sectors or the free tensor mode, and it does not establish an incoming state for the full bounce. A second independent Pro Codex/Astra calculation verified the two scalar compatibility equations and the tensor coefficient.

The exact-background numerical check uses 27 choices of \(\ell/D\), \(g\), and \(h/D\) at both \(K/|D|=1000\) and 2000. At 2000 the maximum difference between the projected source divided by \(iKz^3\) and \(g/2\) is \(5.26\times10^{-4}\). Doubling \(K/|D|\) reduces the normalized tensor discrepancy and both scalar substitution defects by at least 47% in these cases, up to numerical roundoff. This evaluates truncated states in the local equations. It does not evolve those states through the bounce.

The [modeled-slice check and exact-scaling controls](cubic-coupled-source-cancellation.json) replay with `python cubic_coupled_source_cancellation.py`.

## An exact scalar particular state and a dressed tensor seed

On the exact kinetic-shear background the scalar equations admit a closed particular state for an arbitrary real linear solution \((A,v)\). Let \(m=u\widetilde P\). Set

\[
Z=0,\qquad m=\frac{K^2A^2-v^2+(D+\ell)Av}{4D}.
\]

The constraints give \(N_2=Av/(4D)\), \(\xi_2=(K^2A^2-v^2)/(4D)\), and \(\dot Z=0\). Differentiating this \(m\) with \(\dot v=-3Hv-K^2A\), \(\dot D=-3HD\), and \(\dot\ell=-3H\ell\) gives

\[
4D\dot m=(D-2\ell)K^2A^2+(3D+2\ell)v^2+
 [4K^2-3H(D+\ell)]Av.
\]

Substitution into the original momentum equation gives the same expression. This scalar particular state includes the zero-temporal-frequency mode of the spatial harmonic \(2k\). It can coexist with separately specified free scalar modes. Let \(E=v^2+K^2A^2\). The proper-time tensor sources in \((a_3,m_3=up_3)\) become \((AE,-3vE)/(16D)\).

With \(Q_\pm=(a_3\pm m_3/(3iK))/2\), the time-dependent equations have diagonal entries \(\pm3iK-D\) and coupling \(+D\) to the opposite branch. The source is \(F_\pm=E[A\mp v/(iK)]/(32D)\). Let \(z\) be the positive temporal component of \(A\), normalized by \(\dot z/z=iK-D+iD^2/(2K)+\cdots\).

- At the positive third temporal harmonic, \(F_+\sim-Dz^3/16\) and \(F_-\sim-iKz^3/8\). The opposite tensor branch gives \(Q_-^{(+3)}\sim-z^3/48\), which changes the effective positive drive to \(-Dz^3/12\). The corresponding particular solution is \(Q_+^{(+3)}\sim z^3/24\). Its normalized amplitude decays as \((VK)^{-1}\) into the exact kinetic past for \(p<1\).
- For the negative fundamental temporal harmonic, use \(S=|z|^2\bar z\). The sources through order \(K\) are \(F_+/S=K^2/(4D)-iK/8\) and \(F_-/S=iK/4\). The frequency mismatch in the positive tensor branch is \(-4iK\). The leading mixed particular coefficient is \(iK/(16D)\), whose logarithmic time derivative is \(2D\). Retaining this derivative and the coupling between tensor branches gives \(Q_+^{(-1)}/S=iK/(16D)+1/32\) and \(Q_-^{(-1)}/S=5/32\) through order unity.

The mixed normalized particular amplitude approaches a nonzero scale when \(VD\) is constant, and its mismatch phase continues to oscillate toward the past. The leading undressed improper past integral therefore has no ordinary endpoint limit. Subtracting the explicit oscillatory particular term and specifying the residual homogeneous amplitude is a different boundary prescription. The real finite seed uses both formulas and their reality-related conjugates with zero additional free modes. This choice is a diagnostic and needs testing in the modeled exterior where the background is only approximately kinetic.

A separate Codex/Astra calculation checked the exact scalar solution, projector coupling, and both mixed coefficients. All 96 rational substitutions passed. Local real-phase Fourier checks at \(K/|D|=100,200,400,800\) showed that each normalized tensor substitution defect falls by approximately half per doubling. The largest deviation of \(C/[D(D+2\ell)]\) from unity on the six sampled modeled slices is \(1.88\times10^{-4}\). The algebraic and Fourier checks do not propagate the dressed state through the bounce. [Background model](https://arxiv.org/html/2002.08269v2#S4.SS1)

Reproduce the [exact identities and spectral checks](cubic-exact-kinetic-seed.json) with `python cubic_exact_kinetic_seed.py`.

## Two-start transport of the dressed seed

We used the exact kinetic scalar particular state and the truncated tensor dressing as incoming data in the modeled exterior. Each pair uses the same matched linear phase and wavenumber at both starts. We integrated the original shifted exterior equations, undid the scalar momentum shift at the match, and evolved the reduced equations to the same exit. These runs set both extra homogeneous contributions to zero. The earlier scalar prescription in the comparison uses the same (k/k_0=0.80) and phase 1.88.

| Wavenumber ratio | Phase | Exterior relative tolerance | Exit at −6.5 | Exit at −8 | Absolute start difference |
|---:|---:|---:|---:|---:|---:|
| 0.80 | 1.88 | \(3\times10^{-9}\) | 34.28461049 | 34.28628378 | 0.00167328 |
| 0.80 | 1.88 | \(3\times10^{-10}\) | 34.28461399 | 34.28629432 | 0.00168032 |
| 0.82 | 1.35 | \(3\times10^{-9}\) | 101.87347742 | 101.86927222 | 0.00420520 |

At the first phase and wavenumber the start difference drops from 260.06384 with the earlier scalar prescription to 0.00168032 with the dressed seed. The largest change at either endpoint when tightening the dressed run is \(1.06\times10^{-5}\). The second wavenumber and phase give a separate two-start check at one tolerance. These tests cover two individual phases and a finite interval. They do not establish uniform phase-map agreement or the stability of its phase-zero count.

![At phase 1.88, the earlier scalar prescription changes the exit coefficient by 260.06 between starts. The dressed seed changes it by 0.00168.](cubic-dressed-seed.png)

Use the archived [first pair](cubic-dressed-seed-pilot.jsonl), [tighter pair](cubic-dressed-seed-tight.jsonl), and [second phase](cubic-dressed-seed-phase135.jsonl). Replay with NumPy and SciPy installed.

```sh
python replay_cubic_dressed_seed.py > pilot.jsonl
python replay_cubic_dressed_seed.py --rtol 3e-10 > tight.jsonl
python replay_cubic_dressed_seed.py --factor 0.82 --theta 1.35 > phase135.jsonl
python plot_cubic_dressed_seed.py cubic-resonant-particular-replay.json pilot.jsonl tight.jsonl comparison.png
```

## Full phase comparison at two wavenumbers

At each start and wavenumber, phases \(0,\pi/2,\pi/4,-\pi/4\) determine the cubic \(a\cos^3\theta+b\cos^2\theta\sin\theta+c\cos\theta\sin^2\theta+d\sin^3\theta\). The fixed-wave equations and dressed seed are homogeneous cubic in the matched linear quadratures. The earlier held-out transports are outside the calibration phases. We find the maximum difference analytically over a half-turn and check it against a dense phase grid. An independent Codex/Astra fit, cubic discriminant check, and finer phase scan reproduced the first-wavenumber result.

| Wavenumber ratio | Earlier scalar maximum start difference | Dressed maximum start difference | Earlier scalar zero counts | Dressed zero counts |
|---:|---:|---:|---:|---:|
| 0.80 | 331.91368 | 0.00420830 | 1 → 3 | 1 → 1 |
| 0.82 | 205.61493 | 0.00472492 | 1 → 1 | 1 → 1 |

The fitted dressed zero moves by \(1.14\times10^{-5}\) radians at 0.80 and \(1.20\times10^{-5}\) radians at 0.82. Direct integrations at the earlier start on either side of each fitted zero give:

| Wavenumber ratio | Lower phase | Exit at lower phase | Upper phase | Exit at upper phase |
|---:|---:|---:|---:|---:|
| 0.80 | 2.090024 | +0.310108 | 2.092024 | −0.311721 |
| 0.82 | 1.147158 | −0.325062 | 1.149158 | +0.326750 |

These are sign brackets of the earlier-start crossings. Both are wider than the respective fitted displacement between the two starts. The minimum perturbation of fitted harmonic coefficients that produces a repeated root is 3.10%–3.22% in relative RMS. This measures distance in phase-curve space. Physical uncertainty remains open.

At 0.80, the held-out phase 1.88 differs from the fitted maps by at most \(9.43\times10^{-8}\) at matching tolerance and \(1.07\times10^{-5}\) in the tighter integrations. At 0.82, the held-out phase 1.35 differs by at most \(1.77\times10^{-8}\). These comparisons establish the phase curves and zero counts at the two modeled start clocks and selected wavenumbers. Intermediate start times and continuation past the modeled exterior need separate checks.

![Dressed phase curves with held-out diamonds, earlier scalar curves, and signed differences of dressed exit coefficients between the two starts.](cubic-dressed-phase-maps.png)

The calibration records and phase summaries are archived for [0.80](cubic-dressed-phase-summary-080.json) and [0.82](cubic-dressed-phase-summary-082.json), together with the direct sign checks at [0.80](cubic-dressed-root-bracket-080.jsonl) and [0.82](cubic-dressed-root-bracket-082.jsonl). Reproduce the fits and comparison figure with:

```sh
python scan_cubic_dressed_phase_map.py 0.8 > phase080.jsonl
python scan_cubic_dressed_phase_map.py 0.82 > phase082.jsonl
python summarize_cubic_dressed_phase_map.py cubic-exterior-boundary.json phase080.jsonl cubic-dressed-seed-tight.jsonl > summary080.json
python summarize_cubic_dressed_phase_map.py cubic-exterior-boundary.json phase082.jsonl cubic-dressed-seed-phase135.jsonl > summary082.json
python plot_cubic_dressed_phase_maps.py cubic-exterior-boundary.json phase-maps.png summary080.json summary082.json
python check_cubic_dressed_root.py 0.8 2.0910240443332633
python check_cubic_dressed_root.py 0.82 1.1481580698475662
```

### A third start for the held-out phases

We extended the background ODE integration to −8.25 before evolving the two held-out cases from this third start. The original and extended material functions agree on the overlapping clocks −8, −7.5, and −6.5 to `rtol=1e-10, atol=1e-16` in the stored background and constraint coordinates. At −8.25 the fractional kinetic constraint discrepancy \(|C/[D(D+2\ell)]-1|\) is \(1.10\times10^{-6}\).

| Wavenumber ratio | Phase | Exterior relative tolerance | Exit at −8 | Exit at −8.25 | Absolute change |
|---:|---:|---:|---:|---:|---:|
| 0.80 | 1.88 | \(3\times10^{-10}\) | 34.28629432 | 34.28632973 | \(3.54\times10^{-5}\) |
| 0.82 | 1.35 | \(3\times10^{-9}\) | 101.86927222 | 101.86916830 | \(1.04\times10^{-4}\) |

Each third-start output uses the same solver tolerance, wavelength, and matched phase as its −8 comparison. The third start extends only the two held-out cases. The full maps still use starts −6.5 and −8, and the new changes include the remaining numerical error at the stated tolerances. [0.80 run](cubic-dressed-seed-third-start-080.jsonl) · [0.82 run](cubic-dressed-seed-third-start-082.jsonl)

```sh
python replay_cubic_dressed_seed.py --clock=-8.25 --rtol 3e-10
python replay_cubic_dressed_seed.py --clock=-8.25 --factor 0.82 --theta 1.35
```

## How much free incoming data can change the result?

Keep the same linear trajectory and dressed particular solution. At each incoming clock transport four homogeneous perturbations in the two scalar and two tensor coordinates. Define \(m=u\,\Delta\widetilde P\) and \(m_3=u\,\Delta p_3\). The velocity-scaled local coordinates are

\[
\left(\Delta Z,\;\frac{D^2m/C+\delta\Delta Z}{2K},\;\Delta a_3,\;\frac{m_3}{3K}\right).
\]

Divide the scalar pair by \(s^2\) and the tensor pair by \(s^3\), where \(s=\sqrt{v^2+K^2A^2}/(2K)\) for the incoming linear wave. The second scalar coordinate uses the exact scalar velocity difference at fixed wave. The last coordinate is the velocity quadrature of a pure tensor perturbation. These scales define the Euclidean norm used here. They are local to each clock and do not identify the same free mode at different starts.

At wavenumber ratio 0.80 and phase 1.88 the tight dressed exit gap between −6.5 and −8 is 0.00168032. Since transport is affine in the higher-order incoming state at fixed linear wave, the projection of the four homogeneous columns gives the exact linear response of the modeled equations. The following minimum amplitudes use the measured local gradient and perturb one start at a time.

| Start | Scalar gain | Tensor gain | Scalar-only amplitude to match the small gap | Tensor-only amplitude to match the small gap | Combined amplitude to cancel the entire exit coefficient |
|---:|---:|---:|---:|---:|---:|
| −6.5 | 1597.66 | 2.66851 | \(1.052\times10^{-6}\) | \(6.297\times10^{-4}\) | 0.02146 |
| −8 | 2319.80 | 0.468390 | \(7.243\times10^{-7}\) | \(3.587\times10^{-3}\) | 0.01478 |
| −8.25 | 1240.37 | 0.350523 | \(1.355\times10^{-6}\) | \(4.794\times10^{-3}\) | 0.02764 |

A gain is the Euclidean norm of the two exit sensitivities in the indicated local pair. The gap threshold is the gap divided by that gain. No prior or bound on physical incoming perturbations is assumed. Small agreement across starts for the chosen dressed state is therefore distinct from insensitivity to independently specified free data. The results are at one phase and wavenumber, and do not give a phase-map root bound under free perturbations.

The new directions reproduce the earlier archived seed columns at −6.5 and −8 after changing basis. At −8 the initial `3e-9` solve exceeded the preset agreement tolerance in two archived projections. Tightening to `3e-11` passed the same test, with maximum absolute difference 0.0147 across columns that reach about two million in the old normalization. Independent Codex/Astra inversion of the old columns gives combined gains 1597.663 and 2319.802, matching the fresh transport at the stated precision. The −8.25 gain is a fresh transport without a matching old column archive.

Replay the [three local response rows](cubic-dressed-free-mode-response.jsonl) with:

```sh
python cubic_dressed_free_modes.py cubic-exterior-boundary.json --clock=-6.5 --rtol 3e-9
python cubic_dressed_free_modes.py cubic-exterior-boundary.json --clock=-8 --clock=-8.25 --rtol 3e-11
```

## Carry the same free modes across starts

The one-start sensitivity test above defines a separate local frame at each clock. To hold the incoming perturbation fixed across clocks, define four modes at the common slice −6.5. Reconstruct the complex linear amplitude \(z\) at that slice. The scalar coordinate and its velocity divided by \(2K\) use \((\Re z^2,-\Im z^2)\) and \((\Im z^2,\Re z^2)\). The tensor coordinate and its pure-tensor velocity divided by \(3K\) use the corresponding pairs for \(z^3\). This is a specified four-parameter family with coefficients held fixed as the input phase changes.

At \(k/k_0=0.80\) and the held-out phase 1.88, carry each mode backward to −8 and −8.25, then independently forward to the match and exit. Their exit response agrees with transport straight from −6.5 to within \(2.38\times10^{-6}\) and \(5.98\times10^{-6}\) coefficient units, respectively, per unit mode amplitude. This checks transport composition for the same perturbations. Adding a common transported mode gives the same shift to each exit curve in the fixed-wave affine system, up to numerical transport error.

We fitted each mode response as a homogeneous cubic using the four calibration phases. The largest error against the direct phase-1.88 response is \(4.14\times10^{-7}\). At each phase the smallest perturbation producing a double zero solves two linear constraints, requiring the exit coefficient and its phase derivative to vanish. Searching over the phase and checking stationary points in two tangent charts gives critical Euclidean amplitudes of 0.01554123 for the −6.5 dressed curve and 0.01554043 for the −8 dressed curve in this reference mode basis. For both fits the root count is one at 99% of the critical amplitude and three at 101%. At −8 the new pair is near 89.28° and 92.38° at 101%. There is no probability assigned to these amplitudes, and other free-mode families can have different thresholds.

![At 101 percent of the critical amplitude, a new zero pair appears near 91 degrees in the modeled exit curve.](cubic-dressed-common-free-modes.png)

Two direct dressed-state integrations at −6.5 test the fitted tangent phase. The exits at 99% and 101% of the critical amplitude are \(+0.316370\) and \(-0.316376\). Both agree with the fitted values within \(3.0\times10^{-6}\) coefficient units. The direct sign change checks the fit at the center of the predicted new pair.

The [shared transport and phase fits](cubic-dressed-common-free-modes.json), [independent tangent-chart check](cubic-dressed-common-free-mode-check.json), and [direct transition checks](cubic-dressed-common-free-mode-transition.jsonl) replay with:

```sh
python cubic_common_free_modes.py cubic-dressed-phase-summary-080.json > common-modes.json
python verify_cubic_common_free_modes.py common-modes.json cubic-dressed-phase-summary-080.json
python plot_cubic_common_free_modes.py common-modes.json cubic-dressed-phase-summary-080.json common-modes.png
python check_cubic_common_mode_transition.py common-modes.json cubic-dressed-phase-summary-080.json
```

### Repeat at wavenumber ratio 0.82

With the same reference mode construction and a held-out phase of 1.35, the largest exit-response differences after round trips via −8 and −8.25 are `6.11e-6` and `1.00e-5` coefficient units per unit mode amplitude. The four-phase response fits predict the held-out response within `2.30e-7` coefficient units.

The critical norms are 0.01300362 for the −6.5 fit and 0.01300332 for the −8 fit. The independent tangent-chart check agrees with both values within `1.55e-14`. As at wavenumber ratio 0.80, each fit has one zero at 99% of its critical amplitude and three at 101%. For the −6.5 fit, full-state integration at the predicted tangent phase of about 37.2° gives −0.310472 and +0.310477 at these two amplitudes. Both values agree with the fits within `2.73e-6` coefficient units.

![At wavenumber ratio 0.82, the exit curve develops a new pair of zeros near 37 degrees as the incoming mode amplitude increases.](cubic-dressed-common-free-modes-082.png)

The critical norm is smaller at 0.82 than at 0.80 for the two tested starts and this reference basis. The calculation fixes the background and mode family. It neither bounds the threshold over wavenumber nor constrains the physical distribution of incoming data.

The [shared transport and fits](cubic-dressed-common-free-modes-082.json), [independent minimization](cubic-dressed-common-free-mode-check-082.json), and [direct sign checks](cubic-dressed-common-free-mode-transition-082.jsonl) replay with:

```sh
python cubic_common_free_modes.py cubic-dressed-phase-summary-082.json > common-modes-082.json
python verify_cubic_common_free_modes.py common-modes-082.json cubic-dressed-phase-summary-082.json
python plot_cubic_common_free_modes.py common-modes-082.json cubic-dressed-phase-summary-082.json common-modes-082.png
python check_cubic_common_mode_transition.py common-modes-082.json cubic-dressed-phase-summary-082.json
```

### Separate the scalar and tensor directions

Set either the tensor or the scalar pair to zero at the common reference slice. In each tangent chart the two remaining amplitudes that produce a repeated phase zero solve a two-by-two system. Cramer's rule writes the squared amplitude as a polynomial numerator divided by the squared determinant. Evaluate all stationary points and the chart endpoints. At the two rank-deficient scalar phases for ratio 0.80, the value and slope constraints are incompatible for both starts, with relative residual greater than 0.79 in the chart. They therefore provide no finite-amplitude candidate.

| Wavenumber ratio | Start | Scalar-only norm | Tensor-only norm | Tensor/scalar ratio |
|---:|---:|---:|---:|---:|
| 0.80 | −6.5 | 0.0155412462 | 11.7888857 | 758.55 |
| 0.80 | −8.0 | 0.0155404410 | 11.7883880 | 758.56 |
| 0.82 | −6.5 | 0.0130036256 | 11.7429958 | 903.06 |
| 0.82 | −8.0 | 0.0130033304 | 11.7427435 | 903.06 |

The scalar-only norm is within 0.86 parts per million of the full four-mode minimum in all four cases. All eight restricted fits change from one to three zeros between 99% and 101% of the respective critical amplitude. An independent Codex/Astra calculation agrees on the two-chart minima, changes in zero count, and incompatible rank losses.

Direct integrations at −6.5 with the tensor pair held at zero give \(+0.316370\) and \(-0.316376\) at ratio 0.80 and \(-0.310472\) and \(+0.310477\) at ratio 0.82. All four agree with the phase fits within `2.93e-6` coefficient units. The paired tests isolate the sensitivity of this cubic response to the specified incoming scalar family. The large tensor-only amplitudes are thresholds of the fitted model in its stated norm. Establishing physical perturbation bounds would require a prescription for the incoming state and a validity check at those amplitudes.

Replay the [0.80 subspace calculation](cubic-dressed-mode-subspaces-080.json), [0.82 subspace calculation](cubic-dressed-mode-subspaces-082.json), and direct scalar-only [0.80](cubic-dressed-scalar-transition-080.jsonl) and [0.82](cubic-dressed-scalar-transition-082.jsonl) integrations with:

```sh
python check_cubic_free_mode_subspaces.py cubic-dressed-common-free-modes.json cubic-dressed-phase-summary-080.json > subspaces-080.json
python check_cubic_free_mode_subspaces.py cubic-dressed-common-free-modes-082.json cubic-dressed-phase-summary-082.json > subspaces-082.json
python check_cubic_common_mode_transition.py cubic-dressed-common-free-modes.json cubic-dressed-phase-summary-080.json --scalar-subspace subspaces-080.json
python check_cubic_common_mode_transition.py cubic-dressed-common-free-modes-082.json cubic-dressed-phase-summary-082.json --scalar-subspace subspaces-082.json
```

### Select the scalar state by its relative past hierarchy

In the exact kinetic exterior, let \((Z_f,\widetilde P_f)\) be the difference from the exact scalar particular state. With constant momentum unit \(u_0\), define \(b=u_0D^2/(VC)\). The shifted free equations give \(\dot Z_f=\delta Z_f+b\widetilde P_f\) and \(b\dot{\widetilde P}_f=-(4K^2+\delta^2)Z_f-\delta b\widetilde P_f\). Since \(C=D(D+2\ell)\) and \(D\), \(\ell\) and \(\delta\) all scale as \(1/V\), \(\dot b/b=-3H\) and \(\dot\delta=-3H\delta\). Eliminating the free momentum gives

\[
\ddot Z_f+3H\dot Z_f+4K^2 Z_f=0.
\]

Put \(\tau=t_\star-t>0\), \(V\propto\tau\), and \(K=\kappa\tau^{-p}\), with \(p<1\). Then \(x=2\kappa\tau^{1-p}/(1-p)\) takes the equation to Bessel order zero. The two free solutions are \(J_0(x)\) and \(Y_0(x)\). Both decay absolutely as \(x^{-1/2}\). Their associated velocity quadratures are \(J_1(x)\) and \(Y_1(x)\), since \(\dot Z_f/(2K)=-\partial_x Z_f\). The linear tensor satisfies the same equation with \(K^2\) in place of \(4K^2\), so its squared envelope \(s^2=[A^2+(\dot A/K)^2]/4\) decays as \(x^{-1}\). For every nonzero real combination of the scalar Bessel solutions, the ratio

\[
\frac{\sqrt{Z_f^2+[\dot Z_f/(2K)]^2}}{s^2}
\]

grows as \(\sqrt{x}\) toward the exact kinetic past. The two quadratures give this growth even when \(Z_f\) passes through zero. Thus absolute decay leaves both free scalar modes, while a uniformly bounded hierarchy relative to the squared linear envelope selects the unique scalar particular state in this formal exact exterior. Independent Codex/Astra reproduced the eliminated equation and endpoint argument. [Bessel asymptotics](https://dlmf.nist.gov/10.17)

The relative hierarchy is a boundary assumption in the chosen perturbation variables. Establishing it from a physical incoming state requires controlling the approach to the kinetic exterior and justifying the perturbative hierarchy and choice of variables there. This argument treats the scalar sector and leaves the tensor dressing and its boundary condition open. An interacting quantum-vacuum prescription would require a separately justified construction. [In-in initial conditions](https://arxiv.org/abs/0904.4207)

#### A finite-past tolerance on the modeled background

Transport the two scalar reference modes backward at the archived held-out phase for each wavenumber. At any earlier slice the matrix \(M\) maps the two constant reference coefficients to \((Z_f,\dot Z_f/(2K))/s^2\). If a proposed incoming prescription imposes a uniform phase cap \(\eta\) on this local norm, then at the witness phase \(\lVert c\rVert\leq\eta/\sigma_{\min}(M)\). Comparing this bound with the smaller scalar-only repeated-root threshold of the two dressed maps gives a sufficient strict upper limit on \(\eta\) for preserving their fitted zero counts. It applies to constant coefficients in the prescribed scalar family with the reference tensor coefficients fixed.

| Wavenumber ratio | Witness phase | Minimum amplification at −8.25 | Estimated limiting cap at −8.25 |
|---:|---:|---:|---:|
| 0.80 | 1.88 | 2.760388 | 4.2898% |
| 0.82 | 1.35 | 2.760340 | 3.5894% |

Across the four slices the measured minimum amplification differs by at most 0.11% from the leading estimate \(\sqrt{(VK)/(VK)_{-6.5}}\). The model's kinetic constraint defect at −8.25 is about \(1.10\times10^{-6}\). These results quantify the condition an incoming prescription would need to satisfy. No physical cap has been inferred for the modeled exterior.

![The relative scalar amplification rises from about one at −6.5 to 2.76 at −8.25. The scalar caps sufficient for preserving the fitted zero count at −8.25 are below 4.29 percent and 3.59 percent at the two wavenumbers.](cubic-dressed-scalar-hierarchy.png)

Replay the [0.80 transport receipt](cubic-dressed-scalar-hierarchy-080.json) and [0.82 transport receipt](cubic-dressed-scalar-hierarchy-082.json) with:

```sh
python check_cubic_scalar_incoming_hierarchy.py cubic-dressed-common-free-modes.json cubic-dressed-mode-subspaces-080.json > hierarchy-080.json
python check_cubic_scalar_incoming_hierarchy.py cubic-dressed-common-free-modes-082.json cubic-dressed-mode-subspaces-082.json > hierarchy-082.json
python plot_cubic_scalar_incoming_hierarchy.py hierarchy-080.json hierarchy-082.json hierarchy.png
```

### Exact kinetic tensor subtraction

Keep the selected scalar particular state. Use the linear-wave argument \(x=K\tau/(1-p)=-K/(2D)\), half the argument of the scalar Bessel functions above, and let \(B=A'\), \(S=A^2+B^2\) and \(M=m_3/K\). Primes denote differentiation in \(x\). The proper-time sources \((AE,-3vE)/(16D)\), with \(v=-KB\) and \(E=K^2S\), give

\[
a_3'=-M+\frac{xAS}{8},\qquad
M'=-\frac Mx+9a_3+\frac{3xBS}{8},\qquad
a_3''+\frac{a_3'}x+9a_3=\frac{A^3-xBS}{4}.
\]

Using \(B'=-A-B/x\), direct substitution gives the exact local particular solution

\[
a_*=-\frac{xA^2B}{8}=-\frac{A^2v}{16D},\qquad
M_*=\frac{3xAB^2}{8}.
\]

The difference from this particular solution is exactly homogeneous: \(c_3J_0(3x)+d_3Y_0(3x)\). All such additions decay absolutely. The polynomial particular already contains a leading third-frequency term, so zero homogeneous coefficients relative to this polynomial are a different boundary choice from the earlier oscillatory subtraction.

To implement the earlier subtraction exactly, write \(A=c_1J_0(x)+d_1Y_0(x)\), \(c_1+i d_1=R e^{i\alpha}\), and \(\vartheta=x-\pi/4-\alpha\). At leading order \(a_*\) is proportional to \((\sin\vartheta+\sin3\vartheta)/\sqrt{x}\), while \(M_*/3\) is proportional to \((\cos\vartheta-\cos3\vartheta)/\sqrt{x}\) with the same coefficient. The fixed homogeneous correction

\[
\frac{\sqrt{3}}{16\pi}\left[\Re\big[(c_1+i d_1)^3\big] J_0(3x)
+\Im\big[(c_1+i d_1)^3\big] Y_0(3x)\right]
\]

uses the real and imaginary parts of the cubed complex coefficient and cancels the third-frequency term in both quadratures. After subtracting the remaining leading fundamental term, a residual of order \(x^{-3/2}\) is possible and unique. Every additional nonzero homogeneous wave would introduce an \(x^{-1/2}\) third-frequency residual. This selects a classical tensor state on the exact kinetic exterior under the stated subtraction and the chosen scalar boundary condition. [Bessel asymptotics](https://dlmf.nist.gov/10.17)

Independent Codex/Astra derived the exact polynomial state and identified the distinction between the two subtraction choices. Thirty-six exact rational substitutions check the coupled first-order equations. In a grid of 64 linear phases at each doubling from \(x=40\) to \(1280\), the maximum \(\sqrt{x}\)-normalized difference from the original truncated dressing drops from \(1.07\times10^{-5}\) to \(1.05\times10^{-8}\), consistent with \(x^{-2}\) decay on the sampled grid.

![The largest normalized difference between the exact and truncated tensor seeds falls approximately as the inverse square of the kinetic phase argument.](cubic-exact-kinetic-tensor-convergence.png)

An independent integration of the exact-kinetic first-order equations from \(x=40\) to \(640\) verifies the closed-form seed to \(1.85\times10^{-13}\) in its two quadratures. On the modeled background, six direct runs compare this seed with the archived truncated seed at the same phases and tolerances. The largest absolute exit shift is \(3.16\times10^{-4}\). From −8 to −8.25 the same-tolerance exit shifts are \(+3.61\times10^{-5}\) and \(-8.76\times10^{-5}\) for ratios 0.80 and 0.82 respectively.

The seed replacements differ only in the cubic tensor coordinates. A homogeneous tensor adjoint therefore carries their exit difference independently of the scalar response. Fitting these corrections at the four calibration phases and adding them to the truncated phase maps gives the following results. The adjoint-predicted shifts match the four direct held-out differences within \(4.34\times10^{-8}\) in exit coefficient units.

| Wavenumber ratio | Largest phase-map correction | Truncated between-start gap | Exact-seed between-start gap | Exact-seed zero counts at −6.5 and −8 |
|---:|---:|---:|---:|:---:|
| 0.80 | 0.00041146 | 0.00420830 | 0.00380278 | 1, 1 |
| 0.82 | 0.00140388 | 0.00472492 | 0.00398160 | 1, 1 |

The exact-kinetic seed preserves the fitted zero counts and reduces both between-start gaps in this model. Its boundary prescription is still conditional on the selected scalar state and on extending the kinetic asymptotic conditions to the physical incoming solution. Only two phases have a direct third-start check.

The following commands reproduce the exact kinetic checks, direct runs, and phase-map corrections. [Checks](cubic-exact-kinetic-tensor-check.json) · [0.80 runs](cubic-dressed-bessel-tensor-080.jsonl) · [0.82 runs](cubic-dressed-bessel-tensor-082.jsonl) · [0.80 phase map](cubic-dressed-bessel-tensor-phase-080.json) · [0.82 phase map](cubic-dressed-bessel-tensor-phase-082.json)

```sh
python cubic_exact_kinetic_tensor.py --plot tensor-convergence.png
python replay_cubic_dressed_seed.py --bessel-tensor --factor 0.80 --theta 1.88 --rtol 3e-10 --clock -6.5 --clock -8 --clock -8.25
python replay_cubic_dressed_seed.py --bessel-tensor --factor 0.82 --theta 1.35 --rtol 3e-9 --clock -6.5 --clock -8 --clock -8.25
python check_cubic_bessel_tensor_phase_map.py cubic-dressed-phase-summary-080.json cubic-dressed-bessel-tensor-080.jsonl
python check_cubic_bessel_tensor_phase_map.py cubic-dressed-phase-summary-082.json cubic-dressed-bessel-tensor-082.jsonl
```

#### A separate wavenumber at ratio 0.84

We ran the exact kinetic tensor seed at both starts and the four calibration phases, with phase 1.2 reserved for a direct check at each start. The two cubic fits each have one phase zero. The zeros lie at 12.01352° and 12.01414°, separated by about 0.00061° between starts. The largest held-out absolute error is \(7.01\times10^{-8}\), and the maximum between-start exit gap is 0.00409077 coefficient units. The normalized RMS distances to a repeated root are 3.1142% and 3.1140%. Independent Codex/Astra reproduced the roots, held-out differences, and the between-start maximum. This extends the tested cases to a third discrete wavenumber.

The exact seed, held-out runs, and fitted phase map can be reproduced with the archived commands. [Ten direct integrations](cubic-dressed-bessel-grid-084.jsonl) · [Fitted phase map](cubic-dressed-bessel-phase-084.json)

```sh
python scan_cubic_dressed_phase_map.py 0.84 --bessel-tensor --held-out-phase 1.2 > grid-084.jsonl
python summarize_cubic_bessel_tensor_grid.py grid-084.jsonl 1.2
```

#### Phase alignment and an interpolation margin

Represent each cubic in the orthogonal harmonic basis \((\cos\theta,\sin\theta,\cos3\theta,\sin3\theta)\). Align the first harmonic to a positive cosine and divide the four coefficients by their Euclidean norm. The phase shift rotates the third harmonic by three times the first-harmonic phase. The coefficient normalization makes Euclidean differences equal to relative RMS curve differences. Both operations preserve the number of projective zeros.

Use the aligned 0.80 curve at −6.5 as the reference. If \(m\) is its distance to a repeated zero and \(d\) is its largest distance to any sampled aligned shape, then every convex combination of the samples lies within distance \(d\) of that reference. When \(d<m\), any aligned curve less than \(m-d\) from the hull has the reference zero count. This follows because the ball of radius \(m\) contains no repeated zero, so continuous paths within it cannot change the count. Independent Codex/Astra verified the phase rotation and the strict inequality. The argument bounds an interpolation error that would be sufficient. It does not estimate the error of the physical curves at unsampled wavenumbers.

We added direct grids at ratios 0.78 and 0.81, respectively below and between the previous samples. Each grid has four calibration phases and an independent phase of 1.2 at both starts. All four new curves retain one zero. Their maximum held-out error is \(1.03\times10^{-7}\).

| Wavenumber ratio | Zero at −6.5 | Zero at −8 | Maximum between-start exit difference |
|---:|---:|---:|---:|
| 0.78 | 174.03549° | 174.03605° | 0.00362106 |
| 0.81 | 3.04910° | 3.04969° | 0.00370844 |

Across the ten exact-seed fits from 0.78, 0.80, 0.81, 0.82, and 0.84, the furthest normalized aligned shape is 0.7464% of the reference RMS away. The reference repeated-zero margin is 3.2214%, leaving a 2.4750% relative RMS allowance above the sampled hull. The two 0.80 and two 0.82 fits use the checked tensor adjoint corrections described above. The other six fits use direct integrations. A bound on the aligned interpolation error of the physical curves between samples is still required for a continuous-wavenumber result.

![The five phase curves vary strongly in their matched zero angle but nearly overlap after aligning their first harmonics.](cubic-dressed-bessel-phase-shapes.png)

The raw grids, fits, and shape comparison are archived. [0.78 runs](cubic-dressed-bessel-grid-078.jsonl) · [0.78 fit](cubic-dressed-bessel-phase-078.json) · [0.81 runs](cubic-dressed-bessel-grid-081.jsonl) · [0.81 fit](cubic-dressed-bessel-phase-081.json) · [Aligned shapes](cubic-dressed-bessel-phase-shapes.json)

```sh
python scan_cubic_dressed_phase_map.py 0.78 --bessel-tensor --held-out-phase 1.2 > grid-078.jsonl
python scan_cubic_dressed_phase_map.py 0.81 --bessel-tensor --held-out-phase 1.2 > grid-081.jsonl
python summarize_cubic_bessel_tensor_grid.py grid-078.jsonl 1.2 > phase-078.json
python summarize_cubic_bessel_tensor_grid.py grid-081.jsonl 1.2 > phase-081.json
python compare_cubic_bessel_phase_shapes.py phase-078.json cubic-dressed-bessel-tensor-phase-080.json phase-081.json cubic-dressed-bessel-tensor-phase-082.json cubic-dressed-bessel-phase-084.json > shapes.json
python plot_cubic_bessel_phase_shapes.py shapes.json phase-shapes.png
```

#### Direct midpoint tests and a sufficient curvature criterion

At 0.79 and 0.83, another twenty direct exact-seed integrations sample four calibration phases and one held-out phase at each start. All four fits have one real projective root. The maximum held-out error is \(1.23\times10^{-7}\) in exit coefficient units. An independent harmonic fit recovered all four roots and agreed with the reported held-out errors to within \(1.2\times10^{-13}\).

| Midpoint | Roots at −6.5 and −8 (rad modulo π) | Maximum between-start exit difference | Largest aligned RMS difference from the original chord midpoint |
|---:|---:|---:|---:|
| 0.79 | 0.99166246, 0.99167327 | 0.00374345 | 0.13276% |
| 0.83 | 2.24882808, 2.24883793 | 0.00376021 | 0.09395% |

The largest observed chord error uses 5.36% of the 2.4750% RMS allowance. The seven wavenumbers have a maximum adjacent separation of 0.01. If the aligned coefficient curve is twice continuously differentiable and its first harmonic remains nonzero on each bracket, the interpolation remainder is bounded by \(Mh^2/8\), where \(M\) bounds the RMS norm of the second derivative with respect to the dimensionless wavenumber ratio and \(h\) is the bracket width. A uniform bound strictly below 1980 in these units would suffice for one zero on the sampled interval on each start. The measured midpoint errors give lower bounds on the maximum curvature in the original wider brackets. A uniform upper bound has yet to be established.

[0.79 runs](cubic-dressed-bessel-grid-079.jsonl) · [0.79 fit](cubic-dressed-bessel-phase-079.json) · [0.83 runs](cubic-dressed-bessel-grid-083.jsonl) · [0.83 fit](cubic-dressed-bessel-phase-083.json) · [Seven-point shapes](cubic-dressed-bessel-phase-shapes-seven.json) · [Interpolation check](cubic-dressed-bessel-phase-interpolation.json)

```sh
python scan_cubic_dressed_phase_map.py 0.79 --bessel-tensor --held-out-phase 1.2 > grid-079.jsonl
python scan_cubic_dressed_phase_map.py 0.83 --bessel-tensor --held-out-phase 1.2 > grid-083.jsonl
python summarize_cubic_bessel_tensor_grid.py grid-079.jsonl 1.2 > phase-079.json
python summarize_cubic_bessel_tensor_grid.py grid-083.jsonl 1.2 > phase-083.json
python compare_cubic_bessel_phase_shapes.py cubic-dressed-bessel-phase-078.json phase-079.json cubic-dressed-bessel-tensor-phase-080.json cubic-dressed-bessel-phase-081.json cubic-dressed-bessel-tensor-phase-082.json phase-083.json cubic-dressed-bessel-phase-084.json > shapes-seven.json
python check_cubic_bessel_phase_interpolation.py shapes-seven.json
```
