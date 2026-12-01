# P1B / namaster-proof artifact list (software 0.1.8)

Paths relative to the repository root; every file was verified present when this kit was built.
The package source at HEAD is still 0.1.7; the 0.1.8 archive already contains the bumped files and is reproduced by `make_software_archive.py` once the patch is committed.

| File | Role | SHA-256 | Bytes |
|---|---|---|---|
| `project-context/release_kits/P1B/namaster-proof-0.1.8.tar.gz` | software archive to upload (built from the committed tree plus the version-bump patch) | `44478f4e59c3187da39e9721eac1982dd396305e86b09152cd0c6882574a921d` | 16989 |
| `project-context/release_kits/P1B/namaster-proof-blind-test-supplement-0.1.8.tar.gz` | blind-test supplement archive (frozen rules, preregistrations, runners, sealed/public data, PyMaster cross-check) | `418e9bb7aa84e7a53448a7d0b9b1b914e731e4818c4cc5b3e1fe8d614d2c9293` | 335698 |
| `project-context/release_kits/P1B/version_bump_0.1.7_to_0.1.8.patch` | apply with `git apply -p2` from the repo root | `e7748f20ec49949833b5328cbc59de8485479243c06797f2a8e8946af5f07da8` | 2269 |
| `project-context/release_kits/P1B/make_software_archive.py` | deterministic rebuild script for the software archive | `1ad2a803f329e36229e766b3c1dcb9a0d6eff486b2bca136ffb8c9fbcfd7b3ad` | 992 |
| `project-context/release_kits/P1B/zenodo_software_metadata.json` | Zenodo software metadata | `43287ca82017225dd9edaed729ff80f186bec04f69e10b4180ea2ce740ac3ad7` | 3883 |
| `project-context/release_kits/P1B/paper1b_namaster_proof_v2B.0.25.pdf` | OPTIONAL describing paper PDF (see CHECKLIST step 8) | `47ee36240d966204011742ea093c9eade9b8c19d136ea322957868bba3e283aa` | 591968 |
| `arxiv/paper1b_namaster_proof.pdf` | paper PDF at its repository path (identical to the kit copy) | `47ee36240d966204011742ea093c9eade9b8c19d136ea322957868bba3e283aa` | 591968 |
| `project-context/SSOT/arxiv_tarballs/paper1b_namaster_proof_arxiv_v2B.0.25.tar.gz` | paper source bundle | `3a464928905163d3111fafec066385ec196f840984c4ebb047edba7c4f1e7419` | 30357 |
| `packages/namaster-proof/LICENSE` | MIT license text | `f27578cb61270f6066ebdeb538de1fbaf02f1b0d719a723a38ccd4f8b99cd7a3` | 1071 |
| `packages/namaster-proof/CITATION.cff` | citation metadata (still 0.1.7 until the patch is applied) | `b3b5cc811008b23df89937b46f819d2cef3f9d27ea20b54c635929188124abe9` | 406 |
| `packages/namaster-proof/codemeta.json` | CodeMeta (still 0.1.7 until the patch is applied) | `a3872f9085e1a03f02cdfc3d698e261308ea909ce2e32dd5c26cf6cd39dd779d` | 1270 |
| `packages/namaster-proof/pyproject.toml` | package metadata (still 0.1.7 until the patch is applied) | `ccb9a2aca8d14c77cb4e8de5e48c976f01676903fbaaada799575d21b85214f5` | 1062 |
| `reproducibility/manifests/experiments/p1b-pymaster-crosscheck-2026-09-05.json` | cross-check manifest | `f9e5f34d72a8724fbba0ecd33965bc6a943be19c19fc490047d8c11db39cb149` | 3942 |
