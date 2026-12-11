# Limitations

This file mirrors §3.6 of manuscript1211 and discloses the constraints on the reported claims.

## 1. Long-tailed class distribution

The 206,840 boxes are unevenly distributed: leaf miner damage (LM) accounts for 107,199 instances (≈51.8 %), while tomato target spot (TTS) has 49 boxes in the full dataset and TSM/TTS have seven test instances each. Per-class estimates for rare categories are therefore unstable and are excluded from substantive interpretation in Table 6.

## 2. Category–source confounding

The categories are not balanced across the three acquisition sources; nutrient deficiencies, for example, originate predominantly from Tomato-Village. The acquisition source is recorded per image in `data/manifests/manifest.csv`, so the confound is measurable, but a leave-one-source-out evaluation was not performed.

## 3. Residual near-duplicates (0.94 % of the test split)

The split assigns identified source groups as wholes (`cross_split_groups = 0` over 22,536 images). Filename-based grouping removes only one `- 副本` copy marker, so chained copy names can form separate groups that land in different splits. A perceptual-hash audit found a small number of near-duplicate matches: 21 of 2,242 test images (0.94 %) have copies in the training split. The supplementary audit is in `data/manifests/residual_duplicate_audit.csv`. This is a lower bound, and full visual deduplication is left to future releases.

## 4. Numerical failures in training

The standalone Mona configuration converged on seed 0 only; two initial runs diverged under mixed precision and are not reported as results. In the extended evaluation, baseline seed 4 completed with exit code 0 but its validation losses became non-finite from epoch 2 onward (100 of 101 epochs contained NaN); its best checkpoint reached mAP@50 = 0.0029 and was excluded from every summary and matched comparison. Such cases were checked by inspecting training logs and final test outputs before inclusion.

## 5. Validation is not a basis for conclusions

Validation metrics are used only for checkpoint selection. The baseline validation spread is larger than its test spread, and all reported comparisons use the held-out test split. Means, SDs and seed-matched differences are reported descriptively; the manuscript does not rely on small-sample significance rankings.

## 6. Model complexity and deployment

Parameter counts and GFLOPs are measured at 640 × 640 on a data-centre GPU. Adding DFFN+DyT+Mona increases parameters by 13.3 % (2.571 M → 2.912 M) and GFLOPs by 1.5 % (6.5 → 6.6). Inference latency, memory footprint and real-time behaviour on embedded hardware (e.g. Jetson or mobile NPUs) were not benchmarked and must be assessed before deployment claims are made.

## 7. Scope of the evaluation

The study covers the three sources integrated here and compact YOLO-family detectors. Cross-dataset generalisation, RT-DETR or tomato-specific baselines, AP by object size, noise/illumination robustness and a leave-one-source-out study were not performed. The heatmaps in Figs. 9–10 are channel-averaged feature responses, not gradient-based attributions.
