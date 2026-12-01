# P4P rotation inconsistency: diagnosis (2026-11-30)

Scope: diagnosis only. No paid compute, paper not edited. Measured on the MacBook Air (Apple silicon, CPU only, 8 threads).

## Bottom line

The 34% figure is real and reproduces. It is not a bug in the test. The released classifier's CW/CCW output is mostly a mirror-symmetric (parity-even) signal, and the released label keeps only the small parity-odd remainder after flip averaging. That remainder is unstable under rotation. Rotation averaging and rotation-augmented retraining each recover only a little. Rotation-consistency should not be the thing to fix; a ground-truth-anchored sensitivity test (image-level injection) should replace it.

## 1. The 34% figure: where it comes from

- Paper: `pipelines/p4prime_chirality_test/paper/main.tex` (about lines 1087-1130): "contradicts itself for 34.0% of spirals handed a lossless 180 degree rotation", 40.0% over right-angle rotations, giving `D <= 0.5998`, `A95_phys >= 1.63%`.
- Producer: `pipelines/p4prime_chirality_test/row16_indomain_d180_2026_09_22/` (`run_indomain_rotations.py`, `s1_indomain_dilution.py`, results in `s1_indomain_dilution.json`, probabilities in `indomain_probs.npz`, md5 `338895d80b3f0ae3bd1b44e1d52c401e`).
- Definition: `d(theta) = P(L(0) != L(theta) | both non-NS)`, with `L = argmax` of the released flip-averaged ("equivariant") triple. Sample: 40,000 galaxies from Smith42/galaxies @ bdd1b063 (512 px, 0.262"/px, the classifier's own inference imagery), lossless PIL transposes, no crop. 34.0% is the `primary_hc` row (N=4,579) at 180 degrees. All catalogue spirals give 43.9%.
- Re-derived from the stored array on the Air (`python3 an_npz.py indomain_probs.npz`): TTA d(90/180/270) = 0.4762 / 0.4387 / 0.4750 on all drawn galaxies, matching the JSON.
- Model: `bamfai/galaxy-chirality-v2` `chirality_model_v2_best.pt` @ 237d021c (ViT-S/16, val_acc 0.9369, epoch 79). It was not cached on the Air; the pinned revision was fetched by `huggingface_hub` for this test (about 88 MB). Local checkpoint also present on the Air only: `pipelines/p2_chirality/outputs/g1_retrain/g1_ckpt_best.pt` (GZ1 retrain, rotation-augmented, val_acc 0.9931; keys are `model.enc.*` and `model.head.head.*`).

## 2. Fresh measurement (Air CPU, 2,000 catalogue spirals)

Scripts on the Air: `~/p4p_rot_diag_infer.py` (inference), `~/p4p_rot_diag_an.py` (analysis), `~/p4p_gzdesi_check.py`; outputs in `~/p4p_rot_diag/` (`diag_probs.npz`, `diag_results.json`, `diag_manifest.json`). Command: `python3 ~/p4p_rot_diag_infer.py` then `python3 ~/p4p_rot_diag_an.py p4p_rot_diag/diag_probs.npz p4p_rot_diag/diag_results.json`.

Sample: seed 20261130 (independent of the lane's 20260922), 25 shards x 3 row groups of Smith42/galaxies @ bdd1b063; first 2,000 galaxies the released catalogue (`p4_catalog_primary_safe_v1.0.244.parquet`) calls spiral; 5,090 scanned; 551 are `primary_hc`; 0.58 GB streamed, nothing written to disk. 8 passes per galaxy per model (identity and mirror, at 0/90/180/270 degrees), 32,000 forward passes, 2,218 s wall.

d = fraction of galaxies whose label changes, among those non-NS in both views. Agreement = 1 - d.

| quantity (v2, released) | all 2,000 spirals | primary_hc (N=551) |
|---|---|---|
| released label (flip-averaged), 90 deg: d | 0.456 (agreement 0.544) | 0.393 (0.607) |
| released label, 180 deg: d | 0.441 (0.559) | 0.352 (0.648) |
| released label, 270 deg: d | 0.475 (0.525) | 0.408 (0.592) |
| raw single pass (no TTA), 180 deg: d | 0.210 | 0.331 |
| mirror flip, released label: swap identity | exact (residual 0.0, swap fraction 1.0) | same |
| mirror flip, raw single pass: P(L(MI) = swap L(I)) | 0.250 (chance would be 0.5) | 0.796 |

Standard errors are about 0.012 (all) and 0.022 (hc) from the binomial; the 180-degree values agree with the 40,000-galaxy lane (0.4387 and 0.3401).

Same 2,000 galaxies, the rotation-augmented retrain (g1): released-label d(180) = 0.365 (hc 0.279), raw d(180) = 0.157, raw mirror swap = 0.246.

## 3. Cause

1. A rotation by 180 degrees is a valid invariance test, and mirror averaging is exact by construction (identity residual 0.0). So the test is sound and the arithmetic is correct. The disagreement is the classifier's.
2. The released model barely reads handedness. On the stored 40,000 galaxies, `corr(p_cw(I), p_ccw(MI))` = 0.078 (1.0 would be mirror-equivariant), and the raw label stays the same under mirroring for 72.2% of spirals. On the full catalogue the earlier A100 run measured P(mirror flips CW/CCW) = 0.2303 over 3.3 million pairs and `g_img = -0.4534` (`pipelines/p2_chirality/outputs/canonical_provenance/e2e_fullrun/RUN_SUMMARY.md`). On this fresh draw the raw mirror swap rate is 0.250.
3. Mirror averaging cancels the parity-even part exactly and leaves the parity-odd part. The parity-even part dominates the raw score: std even 0.762 vs odd 0.437 (all spirals). The surviving label depends on orientation: the correlation of the odd score between 0 and 180 degrees is only 0.244, and 0.17 at 90/270 (40,000-galaxy array). The `primary_hc` cut is selected on the 0-degree odd score itself, which is why hc looks better (0.35) and why its raw mirror swap is 0.80: it picks the images where the odd part happens to dominate. That is regression to the mean, not stability.
4. Training: the released checkpoint matches `train_v2_fast.py`: fixed-orientation tensors, flip-consistency loss, no rotation augmentation (its own T2 check only reports raw agreement). A different script, `train_chirality_v2.py`, advertises 0 to 360 degree rotation augmentation but is not the one that produced these weights. The training domain also differs: the model was trained on `mwalmsley/gz_desi` images, and inference ran on Smith42 512 px images (134 arcsec field, per the 2026-09-22 note). On the first 400 gz_desi rows (unlabelled, classifier-selected, indicative only) the released label gives d(180) = 0.245 and raw mirror swap 0.61, versus 0.44 and 0.25 in the Smith42 domain. So a domain shift plausibly contributes, but even in-domain the odd signal is far from rotation-stable.
5. Rotation augmentation alone does not fix it: g1, trained with random rotation, still gives released-label d(180) = 0.365 (all) and raw mirror swap 0.246.

## 4. Fix options, evaluated

- Test-time rotation averaging over the existing checkpoint: makes the label rotation-invariant by construction (d = 0 on the averaging group), so rotation self-disagreement stops being a useful measure. The honest check is split-half repeatability: label from the {0,180} views against label from the {90,270} views. Measured: v2 d = 0.455 (all), 0.359 (hc); g1 d = 0.427 (all), 0.341 (hc). Averaging two views barely reduces disagreement, so the stable handedness content is small. This agrees with the 2026-09-21 lane's "WRONG-LEVER" result (D4 recovers 21 +/- 1% of the gap; measured on out-of-domain cutouts with a 106 px crop; not re-measured in-domain here beyond the split-half above).
- Retrain with rotation augmentation: g1 already is that, and it helps the raw score but not the released label (above). A retrain only pays if the training data carry real handedness signal. The CE-ResNet spirals that made up about two thirds of the historical set are lost (`g1_retrain/PROVENANCE.md`).
- Corrected test (recommended): stop using rotation self-agreement as the dilution bound. Use the planned image-level injection (ledger row 13): inject a known handedness reversal that preserves position angle, and recover it through the whole pipeline. That measures transfer efficiency directly with ground truth. Report the label null at its true effective sensitivity, and cite rotation self-agreement only as a diagnostic.

## 5. Cost and time (estimates, nothing launched)

Anchors recorded in the repo: A100 80GB at $1.19/hr; the full 8,474,531-galaxy, 2-pass sweep took 10.45 h, about $12.44, at 330-365 galaxies/s; H100 about $3.59/hr (`project-context/plans/COMPUTE_BUDGET_2027.md`). g1 retrain: about 49 s per epoch, 62 epochs, about 51 min for 8,637 images (hardware not recorded in the log).

- Full-catalogue rerun with an 8-pass rotation-averaged label: 4x the passes of the 2-pass run. Scaling the measured throughput gives about 27 h, about $32 on an A100. It could be less if the original run was JPEG-decode-bound and rotations are applied on the GPU after one decode. Untested.
- Retrain: GPU time is small (order 1 to 3 h, about $1 to $11), but it first needs a larger labelled set, which is the real cost and is not available today.
- Local alternative: the lane measured 17 h on the Pro for the 887,472 high-confidence set, at $0.
- Image-level injection plus recovery, per the audit: about $30 to $50, Tier 2.

## 6. Caveats

- The Air run has no ground-truth handedness; disagreement could include some real signal. The conclusion is about stability, not accuracy.
- gz_desi check is 400 unlabelled rows, one sample.
- Not verified: whether the gz_desi vs Smith42 field-of-view difference alone explains the loss of mirror equivariance. A zoom-matched test (crop Smith42 to the gz_desi field) would settle it; cost is minutes on the Air.
