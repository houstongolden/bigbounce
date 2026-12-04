# BigBounce science audit, December 2026

Written 2026-11-30 as a skeptical outside read of the portfolio. Analysis only: no paper was edited, no compute was run, no review round was run, nothing was committed.

## Bottom line

Nothing in the portfolio should be submitted as it stands today. Two papers are worth finishing and sending first, and a third is worth sending if one independent check passes.

| Order | Paper | What to do | Venue |
|---|---|---|---|
| 1 | A3M with P2 folded in | Rebuild as one 12 to 15 page paper, then submit | JCAP (PRD is the alternative) |
| 2 | P4P | Fix the classifier weakness and rerun the test, then submit | MNRAS or Open Journal of Astrophysics (ApJS if led by the catalogue) |
| 3 | P-SU | Submit only after a numerical check confirms the central number | JCAP |

Everything else is folded, downgraded to a data or software release, or retired from the journal track. The verdicts are in the table at the end of the per-paper section.

The hardest finding for the vision: the lab's own work shows that the flagship signal (f_NL = -35/16) is not an observable test of a bounce in any version of the model that survives the gravitational-wave limit. That is a real result and worth publishing, but it is a negative one, and the positive next step is a different calculation (see paper 1 below).

## What I did and did not check

- Read: the inventory, the compute budget, VISION, the science ledger head, the September novelty audit and portfolio decision, the status file for each live paper, and the title, abstract, section list and selected sections of all eleven manuscripts.
- Read the latest referee raws where they bear on reception, including the three unaudited reports on A3M v3M.0.32.
- Searched the literature today and confirmed these records on arXiv: 1908.10663, 2502.14850, 1612.02036, 1508.04141, 2404.06617, 2502.18781, 2410.15269, 2506.17376, 2404.03779, gr-qc/0505081, hep-th/0609066, 1102.5667, 1406.4119, 2108.06175, 2212.05977, 2311.03281, 2506.23571, 2408.09964.
- Not done: I did not re-derive any equation or rerun any script. Statements about what a calculation gives are the lab's own, taken from the manuscripts and status files. Where I rely on the lab's September novelty audit for a literature fact rather than my own search, I say so.
- I grepped each manuscript for key prior work. "Not cited" below means the author name and arXiv number do not appear in the .tex or .bib.

## Per-paper audit

### P2: the exact matter-contraction amplitude, f_NL = -35/16 (v1.7.131, 12 pp)

**Contribution.** A careful re-summation of the four cubic vertices of Cai et al. 2009 (arXiv:0903.0631) showing that the squeezed amplitude of a matter-dominated contraction is -35/16, not the printed -35/8, with the slip located in the amplitude step. A second part maps the number onto a published SPHEREx forecast and gets between 0.4 and 3.5 sigma depending on what is assumed about galaxy bias.

**Novelty.** Low. The corrected value is already in print: it follows from Li, Quintin, Wang and Cai (arXiv:1612.02036) at unit sound speed, and my search found it listed as -35/16 in a 2016 paper on bouncing cosmologies (arXiv:1610.00938). The 2016 review by Brandenberger and Peter (arXiv:1603.05834) still prints -35/8, so the record is inconsistent and pinning it down has some value. Yi-Fu Cai is an author of both the original and the corrected formula, so the likely referees already know.

**Referee reception.** "Correct, but the right value has been in the literature since 2017." Expect a request to shorten to a brief note. Two further problems a matter-bounce referee will raise:
- The body never states that this background predicts a tensor-to-scalar ratio of 24 and is excluded (the known no-go of arXiv:1508.04141 and 1612.02036). The lab's own A3M says so plainly.
- The SPHEREx numbers assume the amplitude passes through the bounce unchanged. A3M finds it is roughly halved or worse. The two papers contradict each other.

**Pushed to its limit?** As a standalone, yes. More polish will not raise its value.

**Verdict: fold into A3M** as its derivation section and appendix. If something must go out within two weeks, a 4 to 6 page note without the SPHEREx significance figures is defensible, but then A3M must cite it and not repeat it. Do not publish both in their current form.

### A3M: multi-channel tests and the joint (r, f_NL) no-go (v3M.0.32, 25 pp)

**Contribution.** The one paper that carries the lab's question. It has four parts:
- An independent confirmation of -35/16.
- The passage of that amplitude through three explicit bounce models: one number (-1.25) on one background and wide brackets on the other two.
- A quantified statement that a single-field matter bounce at constant sound speed cannot satisfy both the gravitational-wave limit and the non-Gaussianity limit.
- The observation that the standard fix (a curvaton-type second field) dilutes the signal by (r/24)^2, about a millionth.

Three further channels (pulsar timing, primordial black holes, DESI clustering) are reported as nulls.

**Novelty.** Medium, and narrower than the title says.
- The no-go itself is Quintin et al. 2015 and Li et al. 2016. The lab adds current numbers and the gap between the two allowed windows.
- Akama, Hirano and Kobayashi (arXiv:1908.10663, PRD 101, 043529) show the no-go is evaded in more general scalar-tensor theories, and Akama (arXiv:2502.14850) reports a viable region. **Neither is cited.** A referee will ask for both on the first page.
- Also not cited: Gao, Lilley and Peter on excess non-Gaussianity produced by the bounce itself (arXiv:1406.4119), and the Planck bispectrum tests of bouncing models (arXiv:2108.06175, 2212.05977).
- The curvaton dilution statement looks new. The lab's September audit found no prior statement of it, and I found none either.
- Each null channel has prior treatment (for example arXiv:2404.03779 for black holes and induced gravitational waves).

**Referee reception.** The lab's own September board on this exact PDF gave REJECT (Grok), minor-to-major (Gemini) and MAJOR REVISIONS (Claude), and those reports were never adjudicated. I read them. The substantive points are right:
- The "joint" exclusion is not joint. Where the non-Gaussianity calculation is under control, the gravitational-wave limit alone excludes the model. Where the gravitational-wave limit is satisfied, the paper disowns its own non-Gaussianity number as outside perturbative control. That region is excluded by nothing computed here.
- The cubic term is not computed on two of the three backgrounds, so the transmitted amplitude there is a bracket spanning a factor of ten.
- The text is full of internal history ("superseded", "earlier draft"), which all three referees flagged.
- 25 pages for this content is too long, and the three nulls are computed for a background the paper itself excludes.

**Pushed to its limit?** No. This is where effort pays.

**Next science, all local CPU on the Pro, $0 (Tier 0):**
1. Compute the cubic term on the LQC and polynomial backgrounds so the transmitted amplitude is a number on all three.
2. Supply a strong-coupling argument for the low sound-speed region, or restate the result as two separate exclusions with a named gap.
3. The positive direction: compute the squeezed f_NL in the tensor-viable branch that Akama et al. identify, and in ekpyrotic entropic conversion, and tabulate each against SPHEREx's projected sensitivity of order 1 (the pre-launch forecast arXiv:1412.4872 gives 0.87). "Which surviving bounce models does SPHEREx separate from single-field inflation" is timely, since no SPHEREx f_NL result has been published yet, and it is the first version of the flagship question that can return a yes.
4. Cut the pulsar-timing and black-hole sections to a short table or an appendix.

**Verdict: strengthen, then submit.** Three to six weeks of desk work.

### P-SU: the separate universe computes a different variable (v1S.0.12, 8 pp)

**Contribution.** A claim that the standard shortcut for computing non-Gaussianity (the separate-universe or delta-N method) evaluates a different variable from the one used in the full calculation whenever the long-wavelength perturbation is still growing, with an explicit criterion (a single integral I) for when the two agree. For a matter contraction the mismatch is of order one: delta-N gives -5 where the full calculation gives -35/16.

**Novelty.** The best in the theory lane, if correct. Breakdown of the separate-universe picture is established for inflation with an ultra-slow-roll phase (arXiv:2110.11720, 2311.03281, 2506.23571) and extended delta-N formalisms exist (arXiv:2408.09964, 2602.00902). I found nothing for a contracting phase. The paper positions itself against this literature in detail.

**Referee reception.** Expert and exacting. Three concerns:
- The ledger shows the central reconciliation was declared open, adjudicated, found not reconciled and re-adjudicated several times in September. A derivation with that history needs a check that does not share its algebra.
- Two derivation gates (S13, S15) are open, and one consistency limit is listed as "not computed here".
- The raw text of the last Claude referee report is lost (a 371-byte stub), so that round cannot be re-read.

**Pushed to its limit?** No.

**Next science (local CPU, $0):** a direct numerical integration of the second-order equations for a dust contraction, in both variables, with the ultra-slow-roll case reproduced as a control. Then close S13 and S15.

**Verdict: strengthen, then submit.** If the numerical check disagrees, it stays an appendix of A3M.

### P1N: what minimal Einstein-Cartan torsion does for the bounce and cannot do for dark energy (v1N.0.9, 12 pp)

**Contribution.** A consolidation: eliminating torsion from the minimal Einstein-Cartan-Holst action leaves one spin-spin contact term; that term cannot form a condensate in the stated approximation; torsion vanishes for spinless matter at every classical order; and fourteen arguments close four routes from torsion to dark energy.

**Novelty.** Low.
- The contact term and its dependence on the Immirzi parameter are Perez and Rovelli (gr-qc/0505081, PRD 73, 044013) and Freidel, Minic and Takeuchi. The paper cites the latter but **not Perez and Rovelli**, which is the standard reference.
- Condensate formation from this interaction was studied by Alexander and Vaid (hep-th/0609066) and proposed as dark energy by Poplawski (arXiv:1102.5667). The paper's own rebuttal of Poplawski's proposal was withdrawn in v1N.0.8.
- The abstract says only two of the fourteen constraints are derived; the rest are "argued or self-labelled heuristics".
- The vanishing of torsion without spin is textbook.

**Referee reception.** Weak. The title promises a statement about the bounce, but the conclusions say the paper "does not independently establish the sign of pressure of that term". The September board placed a sign-off hold on exactly this point (the equation of state was inconsistent with the standard spin-fluid result), and the hold was closed by withdrawing the claim, not by resolving it. A CQG referee will read it as a review with heuristics.

**Pushed to its limit?** No, and the limit is modest.

**Next science (local, $0):** resolve the equation-of-state question properly, then state the dark-energy closure as a theorem over a named class with its escape routes listed.

**Verdict: fold.** Post a shortened version to arXiv (gr-qc) as a note once the equation-of-state point is settled. Not one of the first three.

### P4P: the galaxy-spin axis test (v4P.0.12, 16 pp)

**Contribution.** A machine-labelled handedness catalogue of 8.47 million DESI Legacy galaxies, a dipole test on 887,472 high-confidence spirals that finds nothing (95% sensitivity near 1% on the labels), and a void versus non-void comparison that also finds nothing. It frames the null against Poplawski's rotating black-hole-universe idea.

**Novelty.** Medium. Patel and Desmond (arXiv:2404.06617, MNRAS 534, 1553) already found no anisotropy across the public datasets, and Iye et al. did so for SDSS. This is an independent dataset and pipeline that agrees with them. The catalogue is the durable product. The claims being tested are still live: Shamir's JWST paper (arXiv:2502.18781) drew wide press in 2025, and his HSC analysis (arXiv:2410.15269) is not cited here.

**Referee reception.** Mixed. The manuscript is honest about its weaknesses, and they are serious:
- The classifier disagrees with itself on 34% of high-confidence spirals when the image is rotated by 180 degrees. The physical sensitivity is therefore no better than 1.63%, not 0.98%.
- A second estimator on a wider footprint gives a dipole-like moment at about 7 sigma, attributed to systematics.
- The null is not stable when one imaging region is removed; the DES-only fit exceeds the stated limit.
- The model being "confronted" predicts no amplitude, and the abstract concedes that the two largest comparison samples fall below the floor under one reading.
- The title says "largest test", but the tested sample is smaller than Shamir's 1.3 million.
- The latest version, with the corrected sensitivity, has had no review.

**Pushed to its limit?** No. This is the paper most improved by compute.

**Next science:**
1. Retrain or wrap the classifier so its answer does not change under rotation (ledger row 16). RunPod, about $30 to $50, Tier 1.
2. Rerun the dipole on the full high-confidence sample with the fixed classifier. About 17 hours on the Pro at the measured local rate, $0.
3. Inject a known handedness signal at the image level and recover it through the whole pipeline (ledger row 13). RunPod, about $30 to $50, Tier 2 as a named closure.
4. Explain the 7 sigma harmonic moment and the DES instability, or cut the footprint to where the test is stable.
5. Retitle around the catalogue and the null.

Note that the retrain checkpoint `g1_ckpt_best.pt` is missing locally; the published classifier on Hugging Face is intact.

**Verdict: strengthen, then submit.** Total paid compute about $60 to $150.

### P1B: namaster-proof (v2B.0.24, 18 pp)

**Contribution.** A small Python layer that evaluates a rotated polarisation spectrum through the full bandpower window and writes tamper-evident receipts, with a blind test of which computational shortcuts the receipts catch.

**Novelty.** Narrow but real as a tool; the paper relates itself to in-toto and SLSA. It does not cite showyourwork (arXiv:2110.06271). The abstract states its own limit: fabricated metadata escapes every rule (0 of 3, 0 of 5, 0 of 6, 0 of 6), and the guarantee depends on an unmodified harness.

**Referee reception.** The last exact-version board was REJECT, REJECT, MAJOR with 43 findings, and the edited version was never re-reviewed. There is no evidence of outside users. JORS also needs five named reviewers and a fee of about GBP 824.

**Pushed to its limit?** As a paper, yes.

**Verdict: fold.** Keep the software and its Zenodo DOI. If a paper is wanted, a short JOSS submission is the right size. Not one of the first three.

### AF: the DESI DR1 anomaly-score catalogue (vAF.0.8, 19 pp)

**Contribution.** A catalogue of 1,244 DESI spectra flagged by an autoencoder, with a full provenance chain and a recovery benchmark.

**Novelty and what it found.** The abstract opens with "No discovery is claimed". Its own results say the score is almost entirely explained by the blue spectrograph arm's residual, concentrated at fixed observed wavelength, which points to calibration and not to unusual objects. The benchmark recovers no known class at its pre-declared bar. Prior work has done more with less: Nicolaou et al. (arXiv:2506.17376, MNRAS 2026) used a variational autoencoder with human-in-the-loop curation on about 200,000 DESI spectra and separated artefacts from physical outliers. The lab's portfolio notes also name Liang and Melchior 2023 as a prior; I did not verify that paper today.

**Referee reception.** "This is a data release with a null benchmark." Grok rejected the last version. The output files are also missing on this machine and the Hugging Face copy is private.

**Pushed to its limit?** No, but more polish on this detector will not help.

**Next science:** a self-supervised model on the full science-target population with a public embedding (ledger row 12; RunPod, up to $50, Tier 1). A confirmed unusual class from that would be a paper.

**Verdict: fold into a data release** (Zenodo DOI, short research note at most). Retire the journal paper unless row 12 produces a real class.

### Folded papers

| Paper | What it is | Verdict |
|---|---|---|
| P1A (ECH no-go note, 8 pp) | States that its identities are standard and its contribution is consolidation | Retire as a standalone; superseded by P1N. Keep the Zenodo record. |
| P4 (chirality catalogue, 32 pp) | The parent of P4P. Reports that the historical classifier accuracy is not reproducible under honest ingestion | Keep folded into P4P. Its catalogue DOI is the data citation. |
| P5 (void test, 46 pp) | A post-hoc, not preregistered null on classifier labels, by its own description | Keep folded as one section of P4P. Do not mint or submit separately. |
| P3 (public-ID recovery, 17 pp) | Recovers 181 public identifiers for a historical list of 190,015 clusters; makes no purity claim | Data-release support only. Retire as a paper. |

### Verdict summary

| Paper | Evidence grade of its main claim | Verdict |
|---|---|---|
| P2 | Strong (three routes agree on -35/16); forecast part weak | Fold into A3M |
| A3M | Amplitude strong; transmission partial; "joint" no-go overstated | Strengthen, then submit |
| P-SU | Unverified by an independent method | Strengthen, then submit |
| P1N | Standard results sound; bounce claim withdrawn; most constraints heuristic | Fold to an arXiv note |
| P4P | Null on labels solid; physical sensitivity weak (classifier) | Strengthen, then submit |
| P1B | Tool works within a stated narrow threat model | Fold (software DOI, optional JOSS) |
| AF | Null; score tracks an instrument residual | Fold into a data release |
| P1A, P4, P5, P3 | See table above | Retire as standalone papers |

## Recommended lineup

**1. The matter-bounce paper (A3M + P2).** One paper, 12 to 15 pages, titled by what it shows: the exact amplitude, what survives the bounce, and why tensor-viable versions lose the signal. Add the missing citations, drop "joint" unless the low sound-speed gap is closed, and add the surviving-models table against SPHEREx. JCAP is the natural home, since the papers it corrects and extends appeared there; PRD is the alternative and the existing portal kit targets it. Cost: $0.

**2. The galaxy-spin paper (P4P).** Submit after the rotation-stable classifier, the full-sample rerun and the image-level injection. MNRAS is where the debate lives (Patel and Desmond; Shamir). The Open Journal of Astrophysics is a credible alternative. ApJS fits if the catalogue leads. I did not check current publication charges for any of these. Cost: about $60 to $150.

**3. The separate-universe note (P-SU), conditional.** Submit to JCAP only if the independent numerical check reproduces -5 against -35/16. Cost: $0.

Order of work: paper 1 desk work and the P4P compute can run in parallel, since they share nothing. P-SU's numerical check is a few days on the Pro and decides whether it is a paper at all.

What this lineup leaves out on purpose: review rounds on unchanged text. A3M has had twelve, P2 more. The open items on every paper above are science or scope, not wording.

## What the whole program actually says (plain English, for Houston)

**The question.** Did the universe begin at the Big Bang, or did it shrink first and bounce back? The standard story is a beginning followed by a burst of very fast expansion called inflation. Your bet is that a bounce is the better story. The program's job was to find something in real data that could tell the two apart.

**Idea one: a fingerprint in how galaxies cluster.** If the universe shrank before it bounced, the tiny ripples that later grew into galaxies should carry a specific lopsidedness. Theory gives it a number: about minus 2.2. Inflation's simplest version predicts nearly zero. A new space telescope, SPHEREx, is measuring this now, and no result has been published yet.

What the lab found:
- The number in the famous 2009 paper was twice too big. The right value is minus 2.2. Other physicists had already quietly published the right value, so this is a confirmation and a clean-up, not a discovery.
- The simplest shrinking universe has a second, fatal problem that was already known: it predicts far more gravitational waves than telescopes allow, hundreds of times too many. The lab re-derived this with today's limits.
- The usual repair for that problem works, but it waters the fingerprint down to about a millionth of its size. Nobody will ever see that. This piece appears to be new.
- So in every version checked so far, either the model is ruled out, or the fingerprint is invisible. The lab's signature test does not, today, test the bounce.

That is a real finding, and it is honest. It is also not what you hoped for. What is still open: other physicists have shown there are more elaborate bounce models that dodge the gravitational-wave problem. Nobody has worked out what fingerprint those predict for SPHEREx. That is the next calculation, and it is the first one that could come back positive.

**Idea two: do galaxies spin around a preferred direction?** One bounce idea says our universe formed inside a spinning black hole, so galaxies should slightly prefer one spin direction along one line in the sky. A few researchers have claimed to see this, including in James Webb images that made the news in 2025.

What the lab found: it labelled 8.5 million galaxies by computer and tested about 890,000 of the clearest ones. No preferred direction. This agrees with two independent teams who also found nothing. Two honest caveats:
- The theory never said how strong the effect should be, so "nothing found" cannot kill it. It only says the effect is not large.
- The computer labeller is unreliable in a specific way: turn a picture upside down and it changes its answer about a third of the time. That blunts the test. It is fixable for under $150 of rented computing.

**Idea three: can the same physics explain dark energy?** The spin-based gravity theory behind that black-hole bounce might also have explained why the universe's expansion is speeding up. The lab's answer is no, by several separate arguments. Most of the maths was already in textbooks, and several of the arguments are informal. The paper also had to withdraw its own claim about how this physics produces a bounce. It is a tidy summary, not a new result.

**Idea four: hunt for strange objects.** A program scanned 27 million DESI spectra for anything unusual. It mostly flagged an instrument quirk in the blue part of the detector, and it failed its own pre-set test for finding known oddballs. It is a carefully documented list, with no discovery.

**Two side products.** A piece of mathematics about a common calculation shortcut, which may be the most original thing here but has not been independently checked. And a small software tool that proves a calculation was not faked by a shortcut; it works, within narrow limits it states itself.

**What is established.**
- The corrected number, minus 2.2.
- The simplest bounce models are ruled out, and the standard repair hides the signal.
- No preferred galaxy spin direction larger than roughly 1 to 2 percent.
- This form of torsion does not give dark energy, within the cases examined.

**What is not established.**
- That the universe bounced. Nothing here is evidence for a bounce.
- That the universe did not bounce. Nothing here rules it out either.
- That any bounce model which survives today's limits makes a prediction SPHEREx can test. That is the open question worth your next six weeks.

**The honest summary.** In one year the program found no evidence for a bounce. It did careful, checkable work that closed several doors and confirmed other people's results. Two of those results are worth publishing now that they are finished properly, and one new calculation could turn the flagship question from "no" into "we will know when SPHEREx reports".
