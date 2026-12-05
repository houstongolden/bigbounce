/**
 * The approved 2026-11-30 lineup (project-context/PAPER_LINEAGE_2026-08-05.md,
 * "Decision 2026-11-30") and the plain-English understanding layer for each
 * work. Editorial content lives here; live state (versions, reviews, findings)
 * comes from the data layer in src/lib/data.
 *
 * Every number below is quoted from the manuscript PDF named in `pdf`, or from
 * project-context/plans/SCIENCE_AUDIT_2026-12.md. Nothing here is a placeholder.
 */

export type LineupRole =
  | "lead"
  | "second"
  | "conditional"
  | "note"
  | "software"
  | "data-release"
  | "folded"
  | "retired";

export type Figure = { src: string; caption: string; alt: string };
export type Term = { term: string; meaning: string };

export type Work = {
  slug: string; // matches papers.slug in Supabase / Convex
  code: string;
  title: string;
  plainTitle: string;
  role: LineupRole;
  rank: number | null;
  venue: string;
  verdict: string;
  version: string;
  pages: number;
  pdf: string;
  sourcePath: string; // repo path of the manuscript source
  foldedInto?: string;
  oneLiner: string;
  plain: string[];
  whyItMatters: string;
  known: string[];
  unknown: string[];
  nextScience: string[];
  keyNumbers: { value: string; label: string }[];
  figures: Figure[];
  glossary: Term[];
  package: { label: string; href: string }[];
  models?: { label: string; href: string }[];
};

const GH = "https://github.com/Hubify-Projects/bigbounce/tree/main/";

export const ROLE_LABEL: Record<LineupRole, string> = {
  lead: "Lead paper",
  second: "Second paper",
  conditional: "Conditional",
  note: "arXiv note",
  software: "Software release",
  "data-release": "Data release",
  folded: "Folded",
  retired: "Retired as standalone",
};

const sharedGlossary: Record<string, Term> = {
  fnl: {
    term: "f_NL",
    meaning:
      "A single number for how lopsided the early-universe ripples are. Zero means perfectly bell-curve (Gaussian) ripples.",
  },
  squeezed: {
    term: "Squeezed limit",
    meaning:
      "Comparing one very long ripple with two short ones. Different origins of the universe leave different signatures here.",
  },
  r: {
    term: "r (tensor-to-scalar ratio)",
    meaning:
      "How strong primordial gravitational waves are compared with density ripples. Telescopes (BICEP/Keck) limit it to below about 0.036.",
  },
  bounce: {
    term: "Bounce",
    meaning: "A universe that contracts, reaches a smallest size, and re-expands, instead of starting at a singular Big Bang.",
  },
  spherex: {
    term: "SPHEREx",
    meaning: "A NASA all-sky survey telescope. Its pre-launch forecast sensitivity to f_NL is about 0.87.",
  },
  cs: {
    term: "Sound speed c_s",
    meaning: "How fast pressure waves move in the field driving the contraction. Lowering it trades gravitational waves for lopsidedness.",
  },
};

export const works: Work[] = [
  {
    slug: "paper-a3m",
    code: "A3M",
    title:
      "The matter-bounce bispectrum: the exact amplitude f_NL = −35/16, its passage through the bounce, and why tensor-viable variants lose the signal",
    plainTitle: "Does the simplest bouncing universe leave a fingerprint we can measure?",
    role: "lead",
    rank: 1,
    venue: "JCAP (PRD alternative)",
    verdict: "v3M.1.2: the post-bounce value is now derived: exactly −5/4 for any time-symmetric bounce (Appendix C); next: JCAP format, fresh review board.",
    version: "v3M.1.2",
    pages: 14,
    pdf: "/papers/a3_multichannel_arxiv_v3M.1.2.pdf",
    sourcePath: "research/track_a3_multichannel/paper/main.tex",
    oneLiner:
      "A universe that shrank like dust before bouncing predicts a lopsidedness of exactly −35/16. Every version that survives today's gravitational-wave limits hides that signal.",
    plain: [
      "If the universe contracted before it expanded, the ripples that later grew into galaxies should be slightly lopsided in a specific way. Theory fixes the size: f_NL = −35/16, about −2.19. The simplest inflation model predicts nearly zero.",
      "The paper re-derives that number vertex by vertex and confirms it is half the value printed in the famous 2009 calculation. It then follows the signal through three explicit bounce models: on one it comes out at −1.25, on the other two only a range is known so far.",
      "The hard part: the simplest bounce also makes far too many gravitational waves. For matter with a constant sound speed, r = 24·c_s. Wherever the calculation is under control, the gravitational-wave limit alone rules the model out (and Planck also rules out c_s between 0.08 and 0.525). The only surviving corner is a very small sound speed (below about 0.0015), and nothing we have computed rules that corner in or out.",
    ],
    whyItMatters:
      "SPHEREx is measuring f_NL now and nothing has been published yet. Knowing which bounce models SPHEREx can separate from inflation turns a vague bet into a test with a date on it.",
    known: [
      "The corrected squeezed amplitude is −35/16 (three independent routes agree).",
      "The simplest single-field matter bounce at constant sound speed overproduces gravitational waves.",
      "A curvaton-type repair dilutes the signal by (r/24)², roughly one millionth.",
      "After the bounce the amplitude is −1.25 on all three backgrounds studied; on two of them it is a finite part of a divergent integral.",
    ],
    unknown: [
      "Why the post-bounce amplitude is −1.25 on all three backgrounds; there is no derivation yet.",
      "Whether the low sound-speed region is excluded by anything beyond perturbative breakdown.",
      "What f_NL the tensor-viable bounce models of Akama et al. predict for SPHEREx.",
      "What fixes the time-asymmetric continuation parameter that moves the polynomial-background value by 0.38 per unit.",
      "Akama et al. and Li et al. print different sound-speed dependence; disclosed in the paper.",
    ],
    nextScience: [
      "Derive the common post-bounce value −1.25 and test it on a bounce whose expansion is not dust.",
      "Strong-coupling argument for the low sound-speed region, or state two exclusions with a named gap.",
      "Squeezed f_NL in the tensor-viable branch and ekpyrotic conversion, tabulated against SPHEREx.",
    ],
    keyNumbers: [
      { value: "−35/16", label: "squeezed f_NL of a dust contraction" },
      { value: "−1.25", label: "after the bounce, Quintin-type background" },
      { value: "~670×", label: "r above the BICEP/Keck limit" },
      { value: "~10⁻⁶", label: "curvaton dilution (r/24)²" },
    ],
    figures: [
      {
        src: "/figures/a3m/fig1_shape_function.png",
        alt: "Bispectrum shape B_NL versus k_L/k_S flattening to −35/16 in the squeezed limit",
        caption:
          "The exact four-vertex shape. As the long ripple gets longer (left), the amplitude settles on −35/16.",
      },
      {
        src: "/figures/a3m/fig5_inflation_comparison.png",
        alt: "Comparison of the matter-bounce amplitude with inflationary predictions",
        caption: "The bounce amplitude against single-field inflation, the comparison SPHEREx is built to make.",
      },
      {
        src: "/figures/a3m/sigw_nhz_from_lab_spectrum_2026_09_04.png",
        alt: "Induced gravitational-wave spectrum against pulsar-timing sensitivity",
        caption: "Channel I, a null: gravitational waves induced by this spectrum sit far below pulsar-timing reach.",
      },
      {
        src: "/figures/a3m/pbh_compaction_fnl.png",
        alt: "Primordial black hole compaction criterion versus f_NL",
        caption: "Channel II, a null: the compaction-function criterion for primordial black holes.",
      },
    ],
    glossary: [sharedGlossary.fnl, sharedGlossary.squeezed, sharedGlossary.r, sharedGlossary.bounce, sharedGlossary.cs, sharedGlossary.spherex],
    package: [
      { label: "Manuscript source", href: GH + "research/track_a3_multichannel/paper" },
      { label: "Computation outputs", href: GH + "research/track_a3_multichannel/outputs" },
      { label: "P2 derivation (folded in)", href: GH + "research/focused_paper_source_integration" },
    ],
  },
  {
    slug: "paper-2",
    code: "P2",
    title: "The exact matter-contraction amplitude, f_NL = −35/16",
    plainTitle: "Fixing a factor of two in a famous calculation",
    role: "folded",
    rank: null,
    venue: "Folded into A3M",
    foldedInto: "paper-a3m",
    verdict: "Fold into A3M as its derivation section and appendix.",
    version: "v1.7.131",
    pages: 12,
    pdf: "/papers/02_full_draft_v1.7.131.pdf",
    sourcePath: "research/focused_paper_source_integration/02_full_draft.tex",
    oneLiner: "The 2009 amplitude of −35/8 is twice too big. The slip is in one normalization step; the right value is −35/16.",
    plain: [
      "Re-summing the four cubic vertices of Cai et al. 2009 gives −35/16, not the printed −35/8. The slip sits in the amplitude normalization.",
      "The corrected value already follows from Li, Quintin, Wang and Cai (2016), so this is a confirmation and a clean-up rather than a discovery. The record is still inconsistent: a 2016 review prints −35/8.",
    ],
    whyItMatters: "A forecast built on the wrong number would ask SPHEREx to look for a signal twice as large as the theory predicts.",
    known: ["−35/16 is correct at unit sound speed.", "The slip is located in the amplitude step."],
    unknown: ["How much of the amplitude survives the bounce; A3M finds it roughly halved or worse."],
    nextScience: ["Becomes the derivation section of A3M; no standalone submission."],
    keyNumbers: [
      { value: "−35/16", label: "corrected amplitude" },
      { value: "−35/8", label: "value printed in 2009" },
    ],
    figures: [
      {
        src: "/figures/a3m/fig1_shape_function.png",
        alt: "Bispectrum shape function",
        caption: "The four-vertex shape function converging to −35/16.",
      },
    ],
    glossary: [sharedGlossary.fnl, sharedGlossary.squeezed],
    package: [{ label: "Manuscript source", href: GH + "research/focused_paper_source_integration" }],
  },
  {
    slug: "paper-2l",
    code: "P2L",
    title: "An independent confirmation of f_NL = −35/16 for matter-dominated contraction",
    plainTitle: "The letter version of P2",
    role: "folded",
    rank: null,
    venue: "Folded into A3M",
    foldedInto: "paper-a3m",
    verdict: "A rescoped letter of P2; its content lives in A3M.",
    version: "v2L.0.2",
    pages: 4,
    pdf: "/papers/paper2prime_fnl_letter_v2L.0.2.pdf",
    sourcePath: "arxiv/paper2prime_fnl_letter",
    oneLiner: "A short letter confirming −35/16 independently. Superseded by the A3M + P2 paper.",
    plain: ["Its derivation is part of the lead paper."],
    whyItMatters: "Kept for provenance.",
    known: [],
    unknown: [],
    nextScience: [],
    keyNumbers: [],
    figures: [],
    glossary: [],
    package: [],
  },
  {
    slug: "paper-4p",
    code: "P4P",
    title: "A galaxy-spin axis test in 8.47 million DESI Legacy galaxies",
    plainTitle: "Do galaxies prefer to spin one way?",
    role: "second",
    rank: 2,
    venue: "MNRAS or Open Journal of Astrophysics",
    verdict: "Calibrate the released-view errors and test physical dipole recovery before relying on a physical limit.",
    version: "v4P.0.12",
    pages: 16,
    pdf: "/papers/paper4prime_chirality_test_v4P.0.12.pdf",
    sourcePath: "pipelines/p4prime_chirality_test/paper/main.tex",
    oneLiner:
      "Among 887,472 spirals in the primary test, the observed classifier labels showed no significant dipole.",
    plain: [
      "One bounce idea says our universe formed inside a spinning black hole, so galaxies should slightly prefer one spin direction along one line in the sky. A few researchers report seeing this, including in 2025 James Webb images.",
      "The lab labelled 8.47 million DESI Legacy galaxies by computer and tested the 887,472 clearest spirals. No preferred direction, and no difference between galaxies in voids and elsewhere. This agrees with two independent teams.",
      "Turn an image upside down and the classifier changes its handedness label about a third of the time, among high-confidence objects called spirals in both views. That measures disagreement between views. The error rate in the original view and the physical dipole sensitivity remain open.",
    ],
    whyItMatters:
      "Spin-axis claims keep making headlines. A large, open catalogue with a stated sensitivity is what lets anyone check the next one.",
    known: [
      "No significant dipole in the observed labels. A planted label dipole of about 0.98% is detected with 95% power.",
      "No void versus non-void difference.",
      "Agrees with Patel and Desmond (2024) and Iye et al.",
    ],
    unknown: [
      "The released-view class-specific errors and abstention, and how they change physical dipole recovery.",
      "The origin of a ~7σ dipole-like moment in a second estimator on a wider footprint.",
      "Why the DES-only fit exceeds the stated limit.",
    ],
    nextScience: [
      "Measure the released-view errors against independent chirality references and record abstention across the sky.",
      "Inject known physical dipoles through the observed sample selection and measure end-to-end recovery.",
    ],
    keyNumbers: [
      { value: "8.47M", label: "galaxies labelled" },
      { value: "887,472", label: "high-confidence spirals tested" },
      { value: "0.98%", label: "observed-label sensitivity at 95% detection power" },
      { value: "34%", label: "180° disagreement among high-confidence objects labelled spiral in both views" },
    ],
    figures: [
      {
        src: "/figures/p4p/fig_sky_map.png",
        alt: "Mollweide sky map of clockwise minus counter-clockwise galaxy fraction",
        caption: "Handedness asymmetry across the sky for all 8.47M galaxies. Noise, no axis.",
      },
      {
        src: "/figures/p4p/fig_injection_recovery.png",
        alt: "Injection-recovery curve",
        caption: "Observed-label injection and recovery: how large a planted dipole the test can find.",
      },
      {
        src: "/figures/p4p/fig_p5_cw_by_env_bar.png",
        alt: "Clockwise fraction by cosmic-web environment",
        caption: "Clockwise fraction by cosmic-web environment: voids look like everywhere else.",
      },
    ],
    glossary: [
      { term: "Chirality", meaning: "Handedness: whether a spiral galaxy's arms wind clockwise or counter-clockwise as seen from Earth." },
      { term: "Dipole", meaning: "A pattern with one preferred direction on the sky, stronger on one side and weaker on the opposite side." },
      { term: "Injection-recovery", meaning: "Planting a fake signal of known size in the data and checking that the pipeline finds it." },
      { term: "Void", meaning: "A huge, nearly empty region between the filaments of galaxies." },
    ],
    package: [
      { label: "Manuscript source", href: GH + "pipelines/p4prime_chirality_test" },
      { label: "Rotation audit and reproduction", href: GH + "research/p4p_rotation_review_20261205" },
      { label: "Galaxy Zoo winding and abstention audit", href: GH + "research/p4p_calibration_20261205" },
      { label: "Catalogue pipeline (P4)", href: GH + "pipelines/p2_chirality" },
    ],
    models: [{ label: "Chirality classifier (Hugging Face)", href: "https://huggingface.co/bamfai/galaxy-chirality-v2" }],
  },
  {
    slug: "paper-su",
    code: "P-SU",
    title: "The separate universe computes a different variable",
    plainTitle: "When a popular shortcut gives the wrong answer",
    role: "conditional",
    rank: 3,
    venue: "JCAP, if the numerical check passes",
    verdict: "Submit only if an independent numerical check reproduces −5 against −35/16.",
    version: "v1S.0.13",
    pages: 8,
    pdf: "/papers/paper_su_criterion_v1S.0.13.pdf",
    sourcePath: "arxiv/paper_su_criterion/main.tex",
    oneLiner:
      "The δN shortcut evaluates a different variable than the full calculation whenever the long ripple is still growing. For a dust contraction it gives −5 where the full answer is −35/16.",
    plain: [
      "Physicists often compute lopsidedness with a shortcut: treat each patch of the universe as its own little universe (the separate-universe or δN method). It is known to fail for inflation with an ultra-slow-roll phase.",
      "This note gives one integral, I, that says when the shortcut and the full calculation agree. In a contracting universe they disagree at order one: −5 versus −35/16.",
    ],
    whyItMatters: "If correct it is the most original theory result in the program, and it affects anyone using δN outside standard inflation.",
    known: ["The criterion is stated explicitly.", "The three values (−15/8, −5, −55/16) are now related by exact maps."],
    unknown: ["An independent numerical check that does not share the derivation's algebra.", "Two open derivation gates (S13, S15)."],
    nextScience: ["Integrate the second-order equations numerically for a dust contraction, with ultra-slow-roll as a control."],
    keyNumbers: [
      { value: "−5", label: "δN shortcut" },
      { value: "−35/16", label: "full in-in result" },
      { value: "8", label: "pages" },
    ],
    figures: [
      {
        src: "/figures/psu/fig_lambda_fmap.png",
        alt: "Linear rescaling lambda(w) and the f_NL map",
        caption: "The rescaling λ(w) = (1 − w)/2 and how it maps the amplitude across equations of state.",
      },
    ],
    glossary: [
      { term: "δN formalism", meaning: "Computing fluctuations from how much each local patch expands, as if it were its own universe." },
      { term: "Ultra-slow roll", meaning: "A phase of inflation where the field nearly stops; a known case where δN breaks." },
      sharedGlossary.fnl,
    ],
    package: [{ label: "Manuscript source", href: GH + "arxiv/paper_su_criterion" }],
  },
  {
    slug: "paper-1n",
    code: "P1N",
    title: "What minimal Einstein–Cartan torsion does for the bounce and cannot do for dark energy",
    plainTitle: "Can spin-twisted gravity explain dark energy? No.",
    role: "note",
    rank: null,
    venue: "arXiv (gr-qc) note",
    verdict: "Shorten to an arXiv note once the equation-of-state question is settled.",
    version: "v1N.0.9",
    pages: 12,
    pdf: "/papers/paper1bc_ech_note_v1N.0.9.pdf",
    sourcePath: "arxiv/paper1bc_ech_note/main.tex",
    oneLiner: "Minimal torsion leaves one spin-spin contact term. It cannot form a condensate here, and four routes to dark energy close.",
    plain: [
      "In Einstein–Cartan gravity, spin can twist spacetime (torsion). Removing torsion from the equations leaves one extra spin-spin interaction.",
      "The note shows that interaction cannot condense in the stated approximation, and closes four routes from torsion to dark energy. Most of the maths is textbook and several arguments are informal; it is a tidy summary, not a new result.",
    ],
    whyItMatters: "It narrows the black-hole-universe idea: whatever drives the bounce, it does not also explain the accelerating expansion.",
    known: ["Torsion vanishes for spinless matter at every classical order.", "The four dark-energy routes close within the stated class."],
    unknown: ["The sign of pressure of the contact term, which sets whether it can bounce."],
    nextScience: ["Resolve the equation of state, then state the closure as a theorem over a named class."],
    keyNumbers: [
      { value: "1", label: "contact term after eliminating torsion" },
      { value: "14", label: "arguments, 2 derived" },
    ],
    figures: [],
    glossary: [
      { term: "Torsion", meaning: "A twist in spacetime produced by the spin of matter, allowed in Einstein–Cartan gravity." },
      { term: "Immirzi parameter", meaning: "A free constant from loop quantum gravity that sets the strength of the contact term." },
    ],
    package: [{ label: "Manuscript source", href: GH + "arxiv/paper1bc_ech_note" }],
  },
  {
    slug: "paper-1b",
    code: "P1B",
    title: "namaster-proof: receipts for rotated polarisation spectra",
    plainTitle: "Software that proves a calculation was not faked by a shortcut",
    role: "software",
    rank: null,
    venue: "Software DOI (optional JOSS)",
    verdict: "Keep the software and its Zenodo DOI; a short JOSS paper at most.",
    version: "v2B.0.24",
    pages: 18,
    pdf: "/papers/paper1b_namaster_proof_v2B.0.24.pdf",
    sourcePath: "arxiv/paper1b_namaster_proof.tex",
    oneLiner: "A small Python layer that evaluates a rotated spectrum through the full bandpower window and writes tamper-evident receipts.",
    plain: [
      "When a computation takes a shortcut, the answer can look right and still be wrong. namaster-proof runs the full calculation and writes a receipt that records what was done.",
      "A blind test shows which shortcuts the receipts catch. Fabricated metadata escapes every rule, a limit the paper states up front.",
    ],
    whyItMatters: "Agent-run science needs checks a reader can verify without trusting the agent.",
    known: ["Detects the computational shortcuts in its blind test."],
    unknown: ["Outside users; the guarantee needs an unmodified harness."],
    nextScience: ["Release as software with a DOI."],
    keyNumbers: [{ value: "0 of 6", label: "fabricated-metadata cases caught (stated limit)" }],
    figures: [
      {
        src: "/figures/p1b/fig_namaster_recovery.png",
        alt: "Recovered versus injected spectrum",
        caption: "Recovery of a rotated spectrum through the full bandpower window.",
      },
    ],
    glossary: [{ term: "Bandpower window", meaning: "How a measured spectrum mixes neighbouring scales; skipping it is a common shortcut." }],
    package: [{ label: "Manuscript source", href: GH + "arxiv" }],
  },
  {
    slug: "paper-af",
    code: "AF",
    title: "The DESI DR1 anomaly-score catalogue",
    plainTitle: "Hunting for strange objects in 27 million spectra",
    role: "data-release",
    rank: null,
    venue: "Zenodo data release",
    verdict: "Release as data with a DOI; retire the journal paper unless a self-supervised rerun finds a real class.",
    version: "vAF.0.8",
    pages: 19,
    pdf: "/papers/anomaly_flagship_vAF.0.8.pdf",
    sourcePath: "pipelines/p1_highz_tracers/anomaly_flagship_draft/main.tex",
    oneLiner: "1,244 DESI spectra flagged by an autoencoder. The score mostly tracks a blue-arm instrument residual. No discovery is claimed.",
    plain: [
      "An autoencoder learned what ordinary DESI spectra look like and flagged the 1,244 it could not reproduce.",
      "Most of the score comes from a residual in the blue spectrograph arm at fixed observed wavelength: a calibration effect, not unusual objects. It is a carefully documented list with a full provenance chain.",
    ],
    whyItMatters: "A documented null with provenance stops the next search from mistaking the same instrument quirk for physics.",
    known: ["The score is dominated by the blue-arm residual.", "No known class is recovered at the pre-declared bar."],
    unknown: ["Whether a self-supervised model on the full population finds a real class."],
    nextScience: ["Self-supervised model on the full science-target population with a public embedding (≤ $50)."],
    keyNumbers: [
      { value: "1,244", label: "flagged spectra" },
      { value: "0", label: "discoveries claimed" },
    ],
    figures: [
      { src: "/figures/af/fig_score_distribution.png", alt: "Anomaly score distribution", caption: "Distribution of anomaly scores." },
      { src: "/figures/af/fig_band_residuals.png", alt: "Residuals by spectrograph band", caption: "Residual by spectrograph arm: the blue arm dominates." },
      { src: "/figures/af/fig_sky_distribution.png", alt: "Sky distribution of flagged spectra", caption: "Where the flagged spectra sit on the sky." },
    ],
    glossary: [{ term: "Autoencoder", meaning: "A network that compresses and rebuilds data; things it rebuilds badly are flagged as unusual." }],
    package: [{ label: "Pipeline and draft", href: GH + "pipelines/p1_highz_tracers" }],
  },
  {
    slug: "paper-1a",
    code: "P1A",
    title: "ECH algebraic note",
    plainTitle: "Superseded by P1N",
    role: "retired",
    rank: null,
    venue: "Zenodo record kept",
    foldedInto: "paper-1n",
    verdict: "Retired as a standalone; superseded by P1N.",
    version: "v1A.0.127",
    pages: 8,
    pdf: "/papers/paper1a_ech_nogo_v1A.0.127.pdf",
    sourcePath: "arxiv",
    oneLiner: "States that its identities are standard and its contribution is consolidation.",
    plain: ["Its content lives in P1N. The record is kept; nothing is deleted."],
    whyItMatters: "Kept for provenance.",
    known: [],
    unknown: [],
    nextScience: [],
    keyNumbers: [],
    figures: [],
    glossary: [],
    package: [],
  },
  {
    slug: "paper-4",
    code: "P4",
    title: "Chirality catalogue",
    plainTitle: "The parent catalogue of P4P",
    role: "retired",
    rank: null,
    venue: "Catalogue DOI is the data citation",
    foldedInto: "paper-4p",
    verdict: "Folded into P4P.",
    version: "v1.0.274",
    pages: 32,
    pdf: "/papers/chirality_catalog_paper_v1.0.274.pdf",
    sourcePath: "pipelines/p2_chirality",
    oneLiner: "The 8.5M-galaxy catalogue behind P4P.",
    plain: ["Its catalogue DOI is the data citation for P4P."],
    whyItMatters: "Kept for provenance.",
    known: [],
    unknown: [],
    nextScience: [],
    keyNumbers: [],
    figures: [],
    glossary: [],
    package: [],
  },
  {
    slug: "paper-5",
    code: "P5",
    title: "DESI void chirality test",
    plainTitle: "Now one section of P4P",
    role: "retired",
    rank: null,
    venue: "Folded into P4P",
    foldedInto: "paper-4p",
    verdict: "Kept as one section of P4P.",
    version: "v0.1.147",
    pages: 46,
    pdf: "/papers/p5_desi_chirality_v0.1.147-2026-08-03.pdf",
    sourcePath: "pipelines/p5_desi_chirality/paper",
    oneLiner: "A post-hoc null on classifier labels in voids.",
    plain: ["Its void comparison lives in P4P."],
    whyItMatters: "Kept for provenance.",
    known: [],
    unknown: [],
    nextScience: [],
    keyNumbers: [],
    figures: [],
    glossary: [],
    package: [],
  },
  {
    slug: "paper-3",
    code: "P3",
    title: "DESI DR1 public-ID recovery",
    plainTitle: "Data-release support",
    role: "retired",
    rank: null,
    venue: "Data-release support",
    verdict: "Retired as a paper.",
    version: "v3.2.0-r17",
    pages: 17,
    pdf: "/papers/paper3_apjs_v3.2.0-r17.pdf",
    sourcePath: "pipelines/p3_anomaly_engine",
    oneLiner: "Recovers 181 public identifiers for a historical list of 190,015 clusters; no purity claim.",
    plain: ["Supports the data releases; not a journal paper."],
    whyItMatters: "Kept for provenance.",
    known: [],
    unknown: [],
    nextScience: [],
    keyNumbers: [],
    figures: [],
    glossary: [],
    package: [],
  },
];

export const activeWorks = works.filter((w) => w.role !== "retired" && w.role !== "folded");
export const getWork = (slug: string) => works.find((w) => w.slug === slug);

export const programSummary = {
  question: "Did the universe begin at the Big Bang, or did it shrink first and bounce back?",
  established: [
    "The corrected amplitude is −35/16 (about −2.2).",
    "The simplest bounce models are ruled out, and the standard repair hides the signal.",
    "No preferred galaxy spin direction larger than roughly 1 to 2 percent.",
    "Minimal torsion does not give dark energy, within the cases examined.",
  ],
  notEstablished: [
    "That the universe bounced. Nothing here is evidence for a bounce.",
    "That it did not. Nothing here rules a bounce out either.",
    "That any bounce model surviving today's limits makes a prediction SPHEREx can test. That is the next calculation.",
  ],
  decision: { date: "2026-11-30", quote: "Approve lineup", source: "project-context/PAPER_LINEAGE_2026-08-05.md" },
};
