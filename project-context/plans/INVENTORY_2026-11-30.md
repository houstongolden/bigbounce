# BigBounce / Hubify inventory, 2026-11-30 (read-only pass)

Machine inspected: `Mac.lan` (macOS 26.4), 5.7 GB free of 460 GB.
Repos: `~/Desktop/CODE_YOU/{bigbounce,hubify,hubify-aios}`.

Method: SSOT index/status/queue, NEXT_SCIENCE_LEDGER, PUBLICATION_ARCHITECTURE_RESET, ops/PLAN, VISION, peer-reviews, reproducibility manifests, Zenodo receipts, git state. Public Zenodo and Hugging Face endpoints were probed with unauthenticated HTTP GETs. Nothing was fetched or downloaded into repos, and RunPod, B2 and Convex were not queried (no credentials used).

Big picture: **the whole program has been dormant since 2026-09-22 (science) / 2026-09-30 (repo)**. The last SSOT write is 2026-09-22. Convex was down (spending limit) from 2026-09-21, and nothing shows it being restored. Nothing is published to arXiv. Six Zenodo records are live.

SSOT staleness warnings that matter when reading the board:
- `SSOT/index.md` top table lags the per-paper status files. P1N is shown at 99, but its status is 85 COMPUTED with a sign-off hold. AF is 77 in the index but 80 in its status. P1B and P2 show v2B.0.23 / v1.7.130 in the index, while the .tex files are v2B.0.24 / v1.7.131. `tasks.json` was last touched 2026-08-29.
- `queue.md` item 3b still says Phase 3 is "RUNNING" on pod 8ofv5d4ynu7hku. That pod was EXITED by 2026-09-04.

---

## 1. Paper / program table

Readiness is the Directive-P number (95 = all agent gates done; 100 only on Houston's literal APPROVE). Source: the per-paper `status.md`, with the index value noted where they disagree. All PDFs listed exist on this machine.

| ID | Title | Latest version | PDF path (exists?) | Readiness | Review state | Zenodo DOI | arXiv | Remaining blockers |
|---|---|---|---|---|---|---|---|---|
| P1A | Algebraic Cartan Elimination in Minimal Einstein-Cartan-Holst Gravity (ECH no-go Note) | v1A.0.127 | `arxiv/paper1a_ech_nogo.pdf` YES (8 pp, 362 KB, 2026-08-07) | 95 | Gates done. Superseded by P1N (lineage decision). 3 open items are disclosed scope-outs. | 10.5281/zenodo.21481838 (published 2026-07-22; archived v1A.0.124; concept ...837) | not submitted | Houston lineage choice (P1A vs P1N); sign-off; CQG portal; gr-qc endorsement; Zenodo new version for v0.127 |
| P1B | namaster-proof: exact pseudo-Cl window inference and content-bound validation (JORS software metapaper) | v2B.0.24 | `arxiv/paper1b_namaster_proof.pdf` YES (18 pp by Spotlight, 592 KB, 2026-09-22; packet says 16 pp) | 95 (index) | **Last exact-version board (v2B.0.23, 2026-09-22): Grok REJECT / Gemini REJECT / Claude MAJOR, 43 findings.** Closed by edit in v2B.0.24, **no fresh confirmation board on v0.24**. | paper 10.5281/zenodo.21481842 (archived 2B.0.12); software `namaster-proof` 0.1.7 10.5281/zenodo.21481753 | not submitted | Confirm v0.24 or accept risk; 5 JORS reviewer names; JORS fee/waiver (about GBP 824); sign-off; Zenodo new version |
| P1N | What Minimal Einstein-Cartan Torsion Does for the Bounce and Cannot Do for Dark Energy (CQG Paper, merge of P1A+P1C) | v1N.0.9 | `arxiv/paper1bc_ech_note/main.pdf` YES (12 pp, 435 KB, 2026-09-22) | **85 COMPUTED (status) vs 99 (index)** | D/P-round done 2026-09-18. CONFIRM board on exact v1N.0.6 placed a **sign-off hold**; hold closed by withdrawal in v0.8; v0.9 is a verification and wording item. | none (DP1N-58 "Zenodo DOI" open) | not submitted | Reconcile 85 vs 99; mint Zenodo; sign-off; CQG portal; gr-qc endorsement |
| P1C | A Structural No-Go Survey of Minimal Spin-Torsion Routes to Dark Energy and Bounce Phenomenology | frozen v1C.0.16 | `arxiv/paper1c_nogo_survey/main.pdf` YES (25 pp) | n/a | **FROZEN**, merged into P1N. R13 partially closed (8 Claude minors + Gemini/Grok R13 ledgers still OPEN, never run to closure). | none | no | none (retire formally) |
| P2 | The Exact Matter-Contraction Non-Gaussian Amplitude: Four-Vertex Derivation and Conditional LSS Mapping (f_NL = -35/16) | v1.7.131 | `research/focused_paper_source_integration/02_full_draft.pdf` YES (12 pp, 610 KB, 2026-09-22) | 95 | R-CONFIRM on exact v1.7.130 (Grok, Gemini, Claude) on 2026-09-22 → v1.7.131. Genuine unresolved Cai/Li factor-of-2 literature discrepancy is disclosed. | 10.5281/zenodo.21461881 (concept ...880; archived v1.7.125; DOI embedded in manuscript) | not submitted | Houston APPROVE (reader packet at bigbounce.hubify.app/final-review); PRD portal; endorsement; Zenodo new version |
| P2L | An independent in-in confirmation of f_NL = -35/16 (Letter) | v2L.0.2 | `arxiv/paper2prime_fnl_letter/main.pdf` YES (4 pp) | 20 | **ARCHIVED**, folded into A3M | none | no | none |
| P3 (support) | Public-ID Recovery for a Historical DESI DR1 Anomaly List (170 core + 11 lower-confidence associations) | v3.2.0-r17 | `pipelines/p3_anomaly_engine/paper3_apjs.pdf` YES (17 pp, 496 KB) | 95 | Supporting data release only, no standalone ApJS. Final-hash confirmation done in Aug. | 10.5281/zenodo.21461888 (archived r10; DOI embedded in r11+) | no | Integrate into anomaly flagship; AAS digital-asset DOI is a separate journal gate |
| P4 | An Observed-Label Chirality-Dipole Null in 949,584 High-Confidence DESI Spirals and an 8.5-Million-Galaxy Catalog (ApJS) | v1.0.274 | `pipelines/p2_chirality/chirality_catalog_paper.pdf` YES (**34 MB**, 32 pp, 2026-08-07) | 95 | Superseded by P4P (fold). "Exact v1.0.274 provider confirmation remains due." 4 open disposition rows (DP4-15/17 are open compute gates). | 10.5281/zenodo.21461899 (archived v1.0.268; DOI embedded v1.0.269+) | no | AAS/HF data hosting confirmation; sign-off; ApJS upload; Zenodo refresh |
| P4P | The Largest Test of a Preferred Galaxy-Spin Axis: 8.47M-galaxy DESI chirality catalog, void-environment contrast, and confrontation with the rotating-black-hole-universe prediction (P4+P5 folded) | v4P.0.12 | `pipelines/p4prime_chirality_test/paper/main.pdf` YES (16 pp, 1.1 MB, 2026-09-22) | 95 | Two boards closed (v4P.0.7, v0.8; 13 real MAJOR). v0.10 withdrew a pixel-injection claim. **v0.11/v0.12 (in-domain dilution bound, 61 sigma) had no board.** 15 disposition rows open. | none (P5 mint is its prerequisite per portal kit) | no | A board on v0.12; Zenodo; sign-off; ApJS portal; astro-ph.GA endorsement |
| P5 | A Catalog-Native DESIVAST Test of Classifier-Labelled Spiral Chirality in DESI DR1 (AJ) | v0.1.147-2026-08-03 | `pipelines/p5_desi_chirality/paper/p5_desi_chirality.pdf` YES (46 pp, 1.6 MB) | 95 | Superseded by P4P. Completed provider leg covered pp 1-25 of 46 only. Target-program x environment interaction is an open disclosed systematic. | **staged locally, NOT uploaded** (`P5_zenodo_staged_receipt_2026-07-24.json`) | no | Sign-off; mint then back-patch DOI then rebuild; AJ upload (or drop in favor of P4P) |
| A3M | Multi-channel tests of the matter-bounce prediction f_NL = -35/16 and a joint (r, f_NL) no-go (PRD flagship, Track A) | v3M.0.32 | `research/track_a3_multichannel/paper/main.pdf` YES (25 pp, 802 KB, 2026-09-22) | **75** (cap) | R11 and R12 closed. R12 Grok/Gemini legs FAILED-INFRA (no raw). **A board on exact v3M.0.32 exists (4 raws) but has no truth audit or disposition.** R2 budget re-armed. | none | no | Truth-audit the v0.32 board; ledger rows; a science decision before any further round; sign-off far off |
| AF | A provenance-sealed DESI DR1 anomaly-score candidate catalogue: selection, validation, and a null known-object recovery benchmark (ApJS) | vAF.0.8 | `pipelines/p1_highz_tracers/anomaly_flagship_draft/main.pdf` YES (19 pp, 711 KB) | **80** (status; 77 in index) | vAF.0.7 board closed in v0.8 (9 real findings, one new 10,000-draw permutation null). Not confirmed; R2 budget spent. Ledger #8 discovery condition NOT met, so it is a catalogue/data release. | none (anomaly catalogue v2 deposit not minted) | no | Confirmation after a new science decision; Zenodo for the catalogue; HF `phase3_v2/2026-09-03/` is private (HTTP 401); sign-off |
| P-SU | The separate universe computes a different variable: an exact criterion for deltaN = zeta in non-attractor phases | v1S.0.12 | `arxiv/paper_su_criterion/main.pdf` YES (8 pp, 462 KB) | 72 | R4 complete; budget spent. Open gates S13/S15 (initial-slice convention, Appendix A5 derivation). **R4 Claude-opus raw is a 371-byte stub (see section 2).** | none | no | S13/S15 science; new decision before a board; PRD |

Papers at 95 awaiting Houston APPROVE: P1A, P1B, P2, P4, P5 (the historical five). Houston's lineage call (submit P1N and P4P instead of P1A / P4 / P5) is **unresolved** since 2026-09-19.

Other portfolio facts:
- Registry: `project-context/paper_registry.json` has 6 core papers; `draft_paper_registry.json` has 7 drafts.
- Ledger (NEXT_SCIENCE_LEDGER) has 23 rows. Rows 1, 2, 5, 7 are closed. 3, 6, 8 are answered or first-pass. 4 (DESI PNG) is open with the LRG channel done. Rows 9-11, 14-19 are mostly closed through A3M. 12, 13, 16 are GPU programs not started. 20-23 are the archaeology campaign.
- `PORTFOLIO_VERIFICATION_2026-09-22.md`: 12 of 13 served-PDF sets hash-clean. A3M's dirty working tree is now committed.

---

## 2. Latest review rounds (last 5 by date, plus adjacent) and raw-receipt audit

`INT_v3/ROUND_*` holds Claude legs, preflight receipts and truth audits. Grok, Gemini and Perplexity raw legs sit at the top of `project-context/peer-reviews/`. File mtimes are all clone-time (2026-09-21/22), so ordering uses round names and dates.

| # | Round | Legs and receipts present | Missing or flags |
|---|---|---|---|
| 1 | **A3M v3M.0.32 BOARD** (2026-09-22, PDF sha 563aaf39) | Claude opus cold-read raw 33 KB (INT dir); Grok 5 KB; Gemini 8.8 KB; Perplexity-citations 2.9 KB (top-level). All raws on disk. | **No truth-audit, no disposition, no preflight receipt.** Findings are unadjudicated. `paper-a3m/status.md` still says "no board run yet this bundle" (stale). The Perplexity raw references unrelated `packages/openai/*.py`, so it is likely noise. |
| 2 | **AF vAF.0.7 BOARD** (2026-09-22, 8982c1d8) | Claude opus 67 KB; Grok 7 KB; Gemini 5 KB. All present. | Closure documented in status (vAF.0.8). No separate truth-audit file. |
| 3 | **P1N v1N.0.6 CONFIRM** (2026-09-22, 1bb5ade7) | Claude cold-read 8.8 KB; Grok 5.3 KB; Gemini 9.8 KB; truth audit 20 KB. | **The exact audited PDF (v1N.0.6, `public/papers/paper1bc_ech_note_v1N.0.6.pdf`) no longer exists on disk** after the 2026-09-30 PDF prune. Restorable from git commit `0e09960d`. |
| 4 | **P2 v1.7.130 CONFIRM** (2026-09-22) | Claude raw 50 KB + `preflight_receipt.json` (34 KB, verdict PASS); Grok 6 KB; Gemini 5.5 KB. | No standalone truth-audit file. Grok raw cites `research/cubic_bounce_transmission/g1_dressedmetric_ic.close.json`, which **does not exist**. |
| 5 | **P1B v2B.0.23 CONFIRM** (2026-09-22) | Claude raw 59 KB + preflight receipt 34 KB; Grok 7.4 KB; Gemini 8.7 KB. | REJECT/REJECT/MAJOR (43 findings). Closure is in the status file only. No re-confirmation on v0.24. |
| adj. | A3M R12 v3M.0.29 (2026-09-22) | Claude raw 36 KB + truth audit 11 KB. | **Grok and Gemini legs FAILED-INFRA**, never produced a verdict, no raw exists. Cause: dirty shared checkout vs preflight. This is documented honestly, not a hidden loss. |
| adj. | A3M R11 v3M.0.27; AF vAF.0.5 CONFIRM; P4P v4P.0.7 and v4P.0.8 | All legs present for each. | none |
| adj. | **P-SU v1S.0.10 R4** (2026-09-19) | Grok and Gemini raws present (`R4COMPLETE_PSU_*`, 6.8 KB and 8.3 KB). | **`INT_v3/ROUND_2026-09-19-PSU-v1S.0.10-EXACTPDF-1015f442-R4/claude_opus_referee.md` is a 371-byte header with "full raw report saved verbatim below", and nothing below.** It was committed truncated (`9f79fa78e`, only one revision in git). **The raw Claude-opus R4 report is lost**; only the truth-audit summary in `paper-su/status.md` survives. |

Manifest and reference sweep: I scanned 51 round/disposition/truth-audit documents (about 356 repo-path references) and tested each path on disk. Missing paths:
- **Pruned superseded PDFs** (Houston-approved prune of 2026-09-30, removed 2,345 files, about 32 GB; all restorable with `git checkout 0e09960d -- <path>`): `a3_multichannel_arxiv_v3M.0.{8,9,24,25,28,29}.pdf`, `paper1bc_ech_note_v1N.0.{6,7}.pdf`, `paper3_apjs_v3.1.159.pdf`. These are the exact PDFs several rounds audited.
- **Gitignored large data** referenced by raws or dispositions, not in the working tree: `pipelines/p1_highz_tracers/clean_rerun/results_2026-08-07/phase3_v2/flagship_sample_v2.parquet` and `flagship_sample_v2_enriched.parquet` (AF R1 Claude raw), and `pipelines/p2_chirality/apjs_release_v1.0.244/p4_catalog_primary_safe_v1.0.244.parquet` (P4P disposition).
- **Never existed:** `g1_dressedmetric_ic.close.json` (P2 Grok raw).
Beyond the PSU stub, I found no round whose manifest points to a missing raw review.

---

## 3. MCMC / training / compute runs

### Where things live

| Artifact | Location(s) | Local state |
|---|---|---|
| P1B/P1A cosmology chains (Cobaya, Planck/BAO/SN/SH0ES and DESI DR2 w0wa iter2, 16 chains, 128,385 samples, R-1 = 0.0082) | HF dataset `bamfai/bigbounce-mcmc` (HTTP 200); `bamfai/p1b-mcmc-diagnostics`, `p1b-alp-chains`, `p1b-namaster-artifacts` (all 200). Manifest also claims Backblaze Personal Backup. | `reproducibility/cosmology/chains/{w0wa_quintom,w0wa_quintom_desi_dr2}` present (74 MB). **The iter2 chain tarball (24.9 MB, gitignored) is NOT on disk**; only the manifest, summary and yaml audit remain. HF is canonical. |
| ALP birefringence MCMC runs (c5_continuous, c14, run1-3) | `research/branch_R_alp_birefringence/phase2_mcmc/chains/` | present (8 MB) |
| NaMaster 500-MC and pod final tarballs | `reproducibility/p1_namaster_500mc`; `pod_5i2td3deu3hojr_{final,c9_final}_2026-06-09.tgz` | present |
| P3 PTA MCMC (gamma = 2.567 +/- 0.382) | `reproducibility/p3_pta_mcmc/` (scripts only) | outputs not present locally |
| Anomaly autoencoder / ensemble | `best_model_47k.pt` (3.5 MB, tracked); `pipelines/p3_anomaly_engine/r42_phase2/bigae_seed{101..505}.pt`, `slae_16d.pt`; HF model `bamfai/desi-spectral-anomaly-detector` (200) | present |
| Chirality classifier | HF model `bamfai/galaxy-chirality-v2` (200); catalog `bamfai/galaxy-chirality-catalog` (200) | **`pipelines/p2_chirality/outputs/g1_retrain/g1_ckpt_best.pt` missing** (gitignored `*.pt`), as are `spiral_morphology_dr8.parquet` and `pipelines/p5_desi_chirality/results/p5_matched_chirality_desi.parquet` |
| Clean-rerun scan corpus (27,547,223 TARGETIDs, 36,634 shards + receipts, 52,188 at S>5) | B2 `aug-011-clean-rerun/` (0.63 GB, verified 2026-08-28; not re-verified today); HF `bamfai/bigbounce-aug-011-clean-rerun` (**HTTP 401, private**; packed tars of <=9,000 files because HF caps 10,000 files per dir) | **`~/Desktop/CODE_YOU/bigbounce_datasets/` does not exist on this machine** (searched `~` to depth 4). That path held the 36,634 shards/receipts, `recovery_refs_2026-09-02/` and `desi_dr1_lss/bgs/`. |
| Phase 3 v2 (S>3, 1,244 objects) | repo `phase3_v2/` has the manifests, taxonomy json and `LOCAL_SHA256SUMS`; packed tar (43 MB) is in git | **All `flagship_*_v2*.parquet` outputs are missing** (sample, enriched, wise, crossmatch matched and unmatched). They are gitignored by `*.parquet`. The v1 S>8 parquets are present. |
| RunPod pods | 5i2td3deu3hojr (June, jobs done); H200 pods EXITED; `ijzftpy3klystt` (Cobaya, terminated by about mid-May); `8ofv5d4ynu7hku` (A4000, Phase 3) EXITED 2026-09-04, balance then $140.56 | **Live RunPod state unverified.** Last documented: an orphaned pod was terminated at $0.29. Budget guidance is in an untracked `project-context/plans/COMPUTE_BUDGET_2027.md` that appeared today at 13:10 (not written by this inventory). |

### Running, incomplete, or output-missing

- **Nothing is verifiably "running".** `queue.md` 3b ("RUNNING since 2026-08-28") is superseded by the 2026-09-03 Phase-3 v2 landing and the 09-04 pod EXIT.
- **Reproducibility manifests: 138 total (126 runnable-now, 10 needs-data-restore, 2 superseded).** The 2026-09-04 full pass audited 85 manifests: 22 PASS re-runs, 15/15 checksum matches, 0 failures. Manifests added since then (P1B blind-shortcut, A3M rows, P3 flagship, row16, ledger4) were not covered.
- **needs-data-restore (10):**
  - `anomaly-bigae-18m-inference-historical` (pod unlogged)
  - `anomaly-known-object-recovery-benchmark` (v1)
  - `anomaly-photoz-latent-vectors`
  - `p2-channel-native-fisher` (output json missing)
  - `p3-multisurvey-summary-crossmatch` (H200 snapshot pod gone)
  - **`p3-planck-heldout-membership`** (native CMB checkpoint and patch tensor were on an EXITED pod and "not in the HF release")
  - **`p3-umap-multiseed-stability`** (UMAP pipeline script lost)
  - `p4-dipole-8m-fullcatalog` (pod terminated 2026-04-17; the 8.47M dipole was never re-run, P4P tested the 887k subset only)
  - `p4-dr8-axis-ratio-crossmatch` (spot pod, ID unrecorded)
  - `p4-gz1only-retrain-dipole-null` (pod 8ol1r8eew7h6br)
- **Structural, not lost:** P3's released tid is real for only 26,218 of 195,829 rows (13.4%). About 86.6% are hashed and no GPU can recover them (DP3-15).
- **Manifest output paths missing on disk (15):** 5 logs (`row16iib` inference/nocrop, `lane_a`, `g1_gradient`, `g3_torsion`, `lane9c2`), 4 phase3_v2 parquets, `g1_ckpt_best.pt`, `spiral_morphology_dr8.parquet`, `p5_matched_chirality_desi.parquet`, `c15_channel_native_fisher.json`, and a `~/...bigbounce_datasets/.../parquet_sha256.txt`.
- **Compute programs never started or incomplete:**
  - Ledger 4: own-covariance DESI PNG ($0 spent, RunPod never came up; about 64 GB download plan).
  - Ledger 12: 1M-spectrum self-supervised pilot (RunPod, <= $50).
  - Ledger 13: N=20k image-level injection plus Euclid Q1 (scripts staged, not run).
  - Ledger 16: full 8.47M dipole, D4-equivariant retrain. The lane `bb-LS6-row16-tta` go/no-go was "in flight, not done".
  - `p1a-mcmc-dneff`: 0/2 outputs checksummed. Several runpod manifests were verified by 0/N checksums only.
- **Phase 3 v1 (S>8, 3,810)** enrichment ended about 78% complete on the pod, then a local run checkpointed 57 groups. It is superseded by v2 and is not a live item.

---

## 4. Data packages, Zenodo, Hugging Face

Zenodo (all HTTP 200 when probed 2026-11-30, public API):

| Record | DOI | Published | Archives |
|---|---|---|---|
| P2 | 10.5281/zenodo.21461881 | 2026-07-20 | v1.7.125 |
| P3 | 10.5281/zenodo.21461888 | 2026-07-20 | v3.2.0-r10 |
| P4 | 10.5281/zenodo.21461899 | 2026-07-20 | v1.0.268 |
| namaster-proof 0.1.7 | 10.5281/zenodo.21481753 | 2026-07-22 | software |
| P1A | 10.5281/zenodo.21481838 | 2026-07-22 | v1A.0.124 |
| P1B | 10.5281/zenodo.21481842 | 2026-07-22 | v2B.0.12 |

- Every Zenodo record archives an older version than the current manuscript. All six need new versions.
- Not minted: **P5** (staged, not uploaded), **P1N**, **P4P**, **AF/anomaly catalogue v2** (release doc `pipelines/p3_anomaly_engine/release/ANOMALY_CATALOGUE_RELEASE_v2_2026-09-03.md`), **A3M**.
- License: CC-BY-4.0 chosen by Houston (D2, 2026-07-21).
- GitHub draft releases: `SSOT/github-releases/` has P2 v1.7.122, P3 r8 and P4 v1.0.252 draft receipts, all superseded.
- Hugging Face under `bamfai`:
  - 200: `bigbounce-anomaly-catalog`, `p1b-mcmc-diagnostics`, `p1b-namaster-artifacts`, `p1b-alp-chains`, `galaxy-chirality-catalog`, `bigbounce-mcmc`, `astra-desi-edr-mirror`, models `galaxy-chirality-v2` and `desi-spectral-anomaly-detector`.
  - **401 (private or gated): `bigbounce-aug-011-clean-rerun`**, the only copy of the loose scan products and phase3 uploads besides B2. Also referenced but not probed: `multi-survey-anomaly-catalogs`, `galaxy-anomaly-catalog-desi`.
- B2: only the bucket path for the clean-rerun corpus is documented. The 2026-09-30 prune notes say bucket `bigbounce` has no PDFs, so GitHub plus local `.git` are the only 2 copies of the pruned PDFs.
- Tarballs: `project-context/SSOT/arxiv_tarballs/` (411 MB) and `submissions/` (392 MB) hold the submission bundles, including `.proof.json` standalone-compile receipts for P1A/P2/P3/P4/P5 and P-SU tarballs.
- Package: `packages/namaster-proof` (CITATION.cff, codemeta, LICENSE, tests).
- Repo-hygiene: the repo has two Git-hosting identities (origin `Hubify-Projects/bigbounce`, upstream). It carries 83 MB of cosmology outputs, 1 GB of `pipelines/h200_results`, and a root-level `best_model_47k.pt` duplicated under 3 other paths.

---

## 5. hubify and hubify-aios

| | `hubify` (Hubify Labs) | `hubify-aios` (agent-skills network / AIOS) |
|---|---|---|
| What it is | Next.js 16 / React 19 web app + Convex backend + Tauri 2 desktop shell + CLI + MCP server + Fly orchestrator + Mintlify docs + `lab-scaffold`, `labs-registry`, `modules-registry`. Positioned as "vibe science": GitHub-first lab repos, RunPod pods, adversarial multi-vendor review, lab sites at `<lab>.hubify.app`. | Older product: monorepo with `apps/{web,company-os,e2e}` and `packages/{cli,sdk,sdk-python,mcp,shared,lab-runtime,lab-template,claws-sdk,...}`. Agent-only skill registry with self-evolving `.hub` skills, a 5-gate Trust Gateway and E2B sandboxing. Root is cluttered with about 150 QA, security and completion-report .md files. Contains `runpod_backups/` (42 MB: Cobaya chain tarballs from March 2026). |
| CLI | `cli/` package `hubify-labs` v2.0.1, bin `hubify` / `hubify-labs`, 36 commands: labs, papers, tasks, agents, findings, review, bump, readiness, dispatch, bigbounce, repro, repro-import, pods (start/stop/ssh), costs, approvals, datasets, figures, session, gateway, mcp, tui, ... | `packages/cli` (npm `hubify`; init, search, install, report, ...) |
| **`hubify` on PATH?** | **No** (`command -v hubify` empty; not built: `cli/dist` and `cli/node_modules` absent; no `~/.hubify`; no `HUBIFY_TOKEN`). **`hubify --help` and `hubify lab status` could not be run.** I did not build or install anything. | same |
| Compute-donation feature | **None implemented.** Searches for donat / volunteer / BOINC / idle / compute-pool found only "Hubify compute pool (RunPod)" labels in `starter-lab-welcome.tsx` and `connector-registry.ts` (a managed RunPod pool, not donated compute). The only compute-donation language is in the untracked `bigbounce/project-context/plans/{COMPUTE_BUDGET_2027,HUBIFY_OPEN_SCIENCE_BLOG_DRAFT}.md`, created today at 13:10 (marked DRAFT, needs Houston). | none |
| Last commit | **2026-09-12** `d8587fc3` (merge of origin/main) | **2026-09-08** `847f6bbe` ("record inactive repository Actions shutdown") |
| Working tree | clean, 0 ahead / 0 behind origin | clean, 0 ahead / 0 behind |
| Branches (remote) | `claude/hubify-bigbounce-branding-uotfmk` (+3, design v3.3, 2026-09-19); `claude/tiny-models-software-primitives-xbhs3v` (+5, 2026-09-09, Tiny Model Primitives Lab spec); `recovery/heuristic-franklin-uncommitted-20260826` (+89, WIP preserved); `codex/hubify-human-steering-audit` and `codex/repair-bigbounce-public-truth` (+0, merged); 5 dependabot bumps (2026-09-01). Local: main + the two codex branches. | `chore/disable-hubify-self-improvement` (+1, 2026-08-21); 12 unmerged old feature/Claude branches from Feb to Apr 2026 (e.g. `feat/merge-all-progress` at 2026-04-03, a diff of 1,389 files; `claude/audit-product-architecture-*`, `release/merge-all-branches`). |
| Other | `project-context/` holds HUBIFY audits and "autonomous labs with human steering" docs. BigBounce is the reference lab (bigbounce.hubify.app). | Last science-related commit is a cosmology research-watch brief (2026-08-28). |

Related, in bigbounce: `HUBIFY_*` docs exist (PRD, positioning, canonical-lab gap, repro import spec). Operational watchpoint: authenticated lab verification was blocked by a missing `HUBIFY_TOKEN`. That is still true.

---

## 6. Git and infra state of bigbounce

- Local `main` = `933d3dd8a` (auto "context-sync" commit, 2026-09-30). `origin/main` = `72675bac7` (#3 Vercel type-check fix). **They diverge by 1 and 1.** The local-only commit is preserved on the remote branches `handoff/mac-mini-2026-10-03/main-local` and `handoff/mac-mini-20261002/main-local`.
- Also on remote: `deploy-fix`, and `handoff/mac-mini-20261002/wip/deploy-fix` (a WIP snapshot of the deploy-fix worktree, 2026-10-02).
- Worktree `~/Desktop/CODE_YOU/bigbounce-wt-deploy-fix` has an uncommitted `M site/src/data/repro.ts`.
- Handoff bundles: `~/Desktop/CODE_YOU/_handoff-bundles-20261002/bigbounce-{main-local,wip-deploy-fix}-20261002.bundle`.
- `project-context/plans/` is untracked and new today (see section 5). I did not create it.
- **Convex is DOWN** (spending limit, as of 2026-09-21). Replay queue: `CONVEX_BACKFILL_QUEUE_2026-09-21.md`. The live site's readiness, version and status data were unreadable and unwritable at the last write; I did not re-test production.
- Open infra items from the 09-04 and 09-22 packets: `HUBIFY_TOKEN`; `com.you.context-sync` launchd agent auto-committing in this repo (it swept raws mid-write); retire Codex launchd agents; ORCID 0009-0008-5616-5994 public visibility; arXiv endorsement codes (gr-qc, astro-ph.IM, astro-ph.CO, astro-ph.GA) sitting in `houston@bamf.ai`.
- Disk: 5.7 GB free. The loose-data restoration steps below need more.

---

## 7. Top 10 loose ends to publish officially

| # | Item | Why it is loose | Needs |
|---|---|---|---|
| 1 | **Decide the lineage and sign off the sign-off set** (P2 first, then P1N/P1A, P4P/P4/P5, P1B) | Houston APPROVE is the only thing that moves a 95 to 100. The lineage choice has been open since 2026-09-19. | Houston's browser (final-review page) only. Any laptop. No compute. |
| 2 | **arXiv endorsement and first submissions** (4 codes; gr-qc, astro-ph.CO, astro-ph.GA, astro-ph.IM) | Zero papers are on arXiv. Every portal kit waits on this. | Houston's accounts and email. No compute. |
| 3 | **P2 to PRD (and Zenodo new-version)** | The cleanest paper: 95, DOI embedded, kit ready. Zenodo holds v1.7.125 but the paper is v1.7.131. | Houston clicks. Air or Mini for a final directive-G recompile (tectonic/latex, CPU). |
| 4 | **P1N CQG Paper** | Reconcile 99 vs 85 and the sign-off hold. Mint Zenodo (DP1N-58) and back-patch the DOI. | Houston go for irreversible Zenodo mint. Air/Pro for the recompile. API credits only if another board is wanted. |
| 5 | **P4P to ApJS** (and retire P4/P5 or keep as companions) | v4P.0.12 has a new measurement (61 sigma dilution bound, local MPS) with **no review board on it**. No DOI. P5 mint is a prerequisite per the portal kit. | Board: Grok/Gemini/Claude API (any machine). The in-domain measurement used local MPS (N=40k, 47 min, $0), so reproduction is a laptop job. For the full 8.47M dipole, a rented GPU or Pro. |
| 6 | **Anomaly catalogue v2 data release + AF paper** | 1,244-object release has no DOI. The parquet products are **missing locally** and the HF repo is private. AF stays at 80, with the board budget spent. | Restore from HF/B2 (needs your tokens; the corpus is 0.63 GB, the DESI zcatalog is 22 GB, and only 5.7 GB is free here). Pro or an external disk. A new science decision before another board. |
| 7 | **P1B (JORS)** | v2B.0.24 was never re-confirmed after REJECT/REJECT/MAJOR. Still needs 5 named reviewers and the fee/waiver. | API board (any machine); Houston for reviewers and fee. Pro for NaMaster reruns if any are requested. |
| 8 | **A3M (PRD flagship)** | The v3M.0.32 board has 4 raws and no truth audit. Status says "no board run" (stale). Needs the science decision before the next board. | Truth audit (Claude subagent, any machine). Numerical lanes on Pro (CPU, local). Not a sign-off candidate yet at 75. |
| 9 | **Repair the infrastructure** | Convex DOWN (spending limit), `HUBIFY_TOKEN` missing, local `main` vs `origin/main` diverged by 1+1, the `deploy-fix` branch and worktree dirty, auto-committing launchd agent, RunPod state unknown, 5.7 GB disk free. | Houston (Convex billing, tokens). Mini as orchestrator for git reconcile. No GPU. |
| 10 | **Restore lost or missing data and re-establish the reproducibility record** | `bigbounce_datasets/` absent here; phase3_v2 parquets; iter2 chain tarball; `g1_ckpt_best.pt`; PSU R4 Claude raw (irrecoverable); 10 needs-data-restore manifests (2 look unrecoverable: Planck held-out native checkpoint and the UMAP script). 53 manifests were added after the 2026-09-04 audit. | B2 and HF credentials (Houston). Pro or an external drive for storage. A RunPod CPU pod (about $0.10 to 0.20/hr) for the DESI downloads, per the budget note. A re-run of `tools/validate_repro_manifests.py` on the Pro. |

Not on this list but queued: P-SU (72; S13/S15 science, Pro CPU symbolic work); ledger 4 DESI own-covariance PNG (about 64 GB, local disk, Pro with external storage); ledgers 12, 13, 16 GPU programs (RunPod, each about $30 to $50, Tier 2 per the budget draft, which needs a go).

---

## 8. Housekeeping notes about this inventory run

- Only this report file was written under the intended path.
- **One stray temp file was created by mistake:** `/tmp/dev_null_60400` (4 KB), from a `curl -o` that I pointed at a path instead of `/dev/null` while probing HF. It holds only a public HF API response. I did not delete it, per the read-only rule. Safe to remove.
- The untracked `bigbounce/project-context/plans/` directory was created at 13:10 today by something other than this inventory (it appeared between my first and later `git status` calls).
- The `hubify` binary was not run: it is not on PATH or built, and building would have changed disk. `hubify lab status` was therefore not executed.

## Update 2026-11-30 (machine check)
- **Air:** `~/Desktop/CODE_YOU/bigbounce_datasets/` is present (23 GB). This is the missing scan corpus. Air `main` was 202 commits ahead of origin; all of them were auto context-sync commits, and their net change is one file (`CAMPAIGN_2026-09-18_publication_push.md`), now copied onto the Mini.
- **Pro:** has no bigbounce checkout. 56 GB free. No unpushed BigBounce work exists there.
