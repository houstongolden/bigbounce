# P1B release checklist -- namaster-proof software DOI (Zenodo new version 0.1.8)

Nothing has been uploaded or published. All steps below are for Houston.

1. **Apply the version bump** from the repo root: `git apply -p2 project-context/release_kits/P1B/version_bump_0.1.7_to_0.1.8.patch`; commit (`chore(namaster-proof): release 0.1.8`) and push to main.
2. **Verify the archive reproduces:** `python3 project-context/release_kits/P1B/make_software_archive.py /tmp/np.tar.gz && shasum -a 256 /tmp/np.tar.gz`; the hash must equal the `namaster-proof-0.1.8.tar.gz` row in `ARTIFACTS.md`. If the release date moves from 2026-11-30, edit the date in `CITATION.cff` and `codemeta.json`, regenerate, and replace the kit's archive.
3. Run the tests in a clean venv: `python -m pip install ./packages/namaster-proof pytest && pytest packages/namaster-proof/tests` (expected per the manuscript: 39 pass, 2 skipped standalone). Not run by the kit builder.
4. Zenodo: open record 10.5281/zenodo.21481753 > **New version**. Delete the old file, upload `namaster-proof-0.1.8.tar.gz` and `namaster-proof-blind-test-supplement-0.1.8.tar.gz`.
5. Fill the form from `zenodo_software_metadata.json` (version 0.1.8; license **MIT**; related identifiers as listed). Keep the creator ORCID 0009-0008-5616-5994.
6. Confirm the license choice: the brief asked for CC BY 4.0, but the package `LICENSE` and the paper both say MIT for the software, so the metadata uses MIT. CC BY 4.0 stays on the paper record.
7. Publish; copy the new version DOI. Update `site/src/data/repro.ts` and `tools/paper_deposit_config.json` (software DOI entry) and add a `site/src/data/reviewTimeline.ts` entry (standing site-sync rule).
8. **Optional, blocked until edited:** a new version of the paper record 10.5281/zenodo.21481842 with `paper1b_namaster_proof_v2B.0.24.pdf`. Before publishing it, remove the phrase at `arxiv/paper1b_namaster_proof.tex` line 618 ("not the 24/24 an earlier draft misreported"), which narrates a past error (directive Q1), then recompile, bump the revision and refresh the tarball and PDF mirrors per directive G. Also update the paper's Archive paragraph (it currently says 0.1.7 and calls the follow-on deposit planned).
