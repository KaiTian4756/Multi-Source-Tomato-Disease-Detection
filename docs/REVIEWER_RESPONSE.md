# Reviewer comment → evidence map

Reviewers of the rejected submission (Scientific Reports, submission e33074e3): the Editorial Board
Member, Reviewer 2 and Reviewer 3. This table maps every item to the artefact in this repository that
answers it, and states honestly what is still open. Status legend: ✅ addressed · 🟡 partially
addressed · ❌ not addressed by this package.

## Editorial Board Member

| Item | Status | Evidence / comment |
|---|---|---|
| Contribution clarity: is the innovation the module or the application? | 🟡 | Reader-facing answer belongs in the manuscript. This package makes the engineering contribution auditable: the split construction, its verification (`data/make_group_split.py --validate-manifest`) and the dataset card are separate from the model results (`results/summary/`). |
| Lacks extensive benchmarking on state-of-the-art models | 🟡 | `code/train/queue_cmp.sh`: YOLOv8n/9t/10n/11n × 3 seeds, identical protocol, 1 of 12 finished so far. Non-YOLO (RT-DETR) not included — see `LIMITATIONS.md` §8. |
| Lacks extensive benchmarking on datasets | ❌ | Cross-dataset runs (PlantVillage / PlantDoc) not performed. |
| Statistical consistency reporting | ✅ | 3 seeds per configuration; paired deltas and t-tests in `results/summary/three_seed_integration.md` and `paired_delta_analysis.md`; noise floor quantified (2×SD of the baseline = 0.76 pt mAP50). |
| Validation methodology | ✅ | Group split with `cross_split_groups = 0`; held-out test split never used for model selection; residual duplicates quantified and disclosed (`LIMITATIONS.md` §1). |

## Reviewer 3

| # | Comment (abridged) | Status | Evidence |
|---|---|---|---|
| 1 | Split performed after augmentation → every metric invalid; 2,106/2,255 test images (93.4%) are augmented copies of training images; val 100% affected; 28 duplicated source images (174 files) under `-副本`, some straddling splits; requires source-level splitting and pHash de-duplication | ✅ / 🟡 | New split at source level: 22,536 images in 2,949 source groups, **0 groups crossing splits** (`data/manifests/audit_report.json`, re-verified offline by `make_group_split.py --validate-manifest`: 22,536/22,536 images reproduce the grouping rule). The 93.4 % figure is eliminated by construction. **🟡 Residual:** chained copy markers still put 21 test images (0.94 %) next to train copies; pHash de-duplication not yet run — quantified in `data/manifests/residual_duplicate_audit.csv`, discussed in `LIMITATIONS.md` §1. |
| 2 | Each class from a single sub-dataset → class confounded with acquisition domain; needs leave-one-source-out or domain-confusion analysis | 🟡 | Acquisition source (`internet` / `in-house` / `Tomato-Village`) is now recorded per image and per group in `manifest.csv` / `group_manifest.csv`, so the confound is measurable. The confound itself is **not** removed, and no leave-one-source-out evaluation was run. |
| 3 | Per-class AP missing despite 2,188:1 imbalance; single-digit test support (TSM 4, TTS 5); augmentation does not fix imbalance | ✅ | Per-class P/R/mAP50/mAP50-95 with instance counts for **every** run: `results/runs_group_split_v5/*_test_summary.txt` and `*_test_metrics.json`. Rare classes flagged as unusable for ranking in `LIMITATIONS.md` (in the new split TSM and TTS have 7 instances each in test). |
| 4 | Table 4 (2.88 M) contradicts Table 5 (2.51 M); 2.88 M equals the DF-M / DF-DY-M value | ✅ | Parameter counts are taken from the runs themselves (`code/tools/wrapup_params.py` → `results/runs_group_split_v5/logs/params_gflops.csv`), not transcribed. DyT adds no parameters, and the discarded configurations are no longer presented as the final model. |
| 5 | "45 % speed-up from adding a normalization layer" not credible; FPS protocol missing; DyT described as replacing LayerNorm/RMSNorm although Figure 9 shows an ABlock containing neither | ✅ | Protocol fully specified and scripted: `code/eval/fps_bench.py` (batch 1, FP32, inference only, 100 warm-up + 500 timed iterations, mean ± SD), results in `logs/fps_results.csv`. No speed-up claim is carried over. |
| 6 | DyT location contradictory (neck vs backbone); "enhances feature fusion / training stability" asserted without evidence | 🟡 | The insertion point is defined exactly by the shipped YAMLs (`configs/models/yolo12-A2C2f-DYT.yaml` → `ABlock_DYT` in `A2C2f`), and `code/patches/` shows precisely where the module sits. Training-curve evidence (loss/gradient behaviour) is available per run (`results/runs_group_split_v5/*/results.png`, `results.csv`) but a dedicated stability analysis has not been written. |
| 7 | Single run only; 0.912 vs 0.907 is below seed variation; requires 3–5 seeds with mean ± SD / CI | ✅ | 3 seeds for all 8 configurations (24 runs). Mean ± SD, paired per-seed deltas, and a paired t-test (critical t = 4.303 at α = 0.05, n = 3) in `results/summary/`. Consequence stated plainly: only `DFFN+DyT+Mona` (ΔmAP50-95, t = 6.55) is statistically significant. |
| 8 | Method section presents DFFN/Mona as contributions although both are discarded; "still enhance the detection speed" contradicted by 286 FPS | ✅ | This package keeps them as ablation rows only (`docs/EXPERIMENTS.md` shows them labelled as swapped-in variants of the A2C2f block, with the `_v2` naming caveat) and reports their actual behaviour, including divergence for Mona. No speed claim for them. |
| 9 | Baseline too narrow; add RT-DETR-R18 and tomato-specific methods (esp. Gehlot et al. on their official splits); report AP_small/medium/large and AP by density bin | 🟡 | YOLOv8n/9t/10n/11n × 3 seeds running (`code/train/queue_cmp.sh`; progress in `results/summary/cmp_queue_progress.md`). RT-DETR-R18, Gehlot et al. baselines and AP_small/medium/large **not** included. |
| 10 | 500 FPS on an A800 cannot support "resource-constrained / on-site detection" claims | ❌ | No edge-device benchmark in this package. The hardware used for every measurement is stated (`LIMITATIONS.md` §6–7); the deployment claims must be removed or re-measured. |
| 11 | Dataset integrity: 149 image/label name mismatches; 109 empty labels; augmentation asymmetry between subsets | 🟡 | The new split rebuilds images/labels/XML as matched triples (counts identical in every partition: 18,036 / 2,258 / 2,242) and lists the 109 empty labels in `empty_labels.csv` for inspection. The augmentation asymmetry is inherited from the source data and is **not** corrected — stated in `LIMITATIONS.md` §8. |
| 12 | Repository contains only `labels.txt`; no code, configs or weights → not reproducible; licensing basis for redistributed images unstated | 🟡 | This repository supplies the code, the exact upstream version, the patch, all configs, every result file and the split manifests. Weights and images are distributed via the channels in `docs/DATASET.md` (size/licence constraints for the third-party images must still be documented in the manuscript by the authors). |
| 13 | Must declare overlap with the authors' previous work (Kai Tian et al. [5]) | ❌ | Manuscript-level statement; not something this repository can settle. `manifest.csv` records the original partition of every image, which is what the overlap statement needs. |
| Add. | Table 1 unusable / Table 2 TH inconsistency / "seven augmentations" lists six | ❌ | Manuscript-level corrections. The augmentation inventory of the released data is in `docs/DATASET.md` §4 and `LIMITATIONS.md` §8. |

## Reviewer 2

| Item | Status | Evidence |
|---|---|---|
| State that DFFN / DyT / Mona are pre-existing published modules; reformulate 2–3 contributions | 🟡 | `code/patches/` makes the provenance explicit: `dyt.py` cites Zhu et al. (2025) and records that the code was ported unchanged; `ablation_modules.py` ports DFFN and Mona from the authors' earlier codebase. Manuscript framing remains to be written. |
| Complete per-category sample counts; class-imbalance countermeasures | ✅ | Exact class instance counts per split in `data/manifests/audit_report.json` (`class_counts`), including the 2,188:1 imbalance; no resampling/loss weighting was used, and this is now visible data rather than an implicit choice. |
| Lesion-size distribution, illumination/occlusion proportions | ❌ | Not computed. Box coordinates are available in `labels/` if desired. |
| 5-fold cross-validation; ablation with/without augmentation | ❌ | Not performed. |
| Domain shift across multi-source datasets | 🟡 | Source per image is recorded (see R3 #2); analysis not performed. |
| improve documentation of the public dataset repository | ✅ | `docs/DATASET.md` + `data/README.md` + machine-readable manifests and audit report. |
| Report per-class P/R/AP and small-sample behaviour | ✅ | Same artefacts as R3 #3. |
| Standard deviations from repeated runs + significance tests | ✅ | Same artefacts as R3 #7. |
| FPS on embedded edge devices | ❌ | Not performed (see R3 #10). |
| Tomato-specific / agricultural SOTA baselines | ❌ | Only generic YOLO-family baselines are in the queue. |
| Failure-case analysis | ❌ | Not performed. |
| Cross-dataset generalisation; noise/illumination robustness | ❌ | Not performed. |
| Reference formatting and English polishing | ❌ | Manuscript-level. |

## Summary of what this package settles

Fully addressed: R3 #1 (at the group level), #3, #4, #5, #7, #8; R2's per-class, statistics and
documentation items.

Still open, and explicitly disclosed: residual duplicate 0.94 % of the test split (R3 #1, second half),
leave-one-source-out (R3 #2), RT-DETR / tomato-specific baselines and AP stratification (R3 #9), edge
deployment (R3 #10, R2), pHash de-duplication, 5-fold CV, cross-dataset generalisation, failure-case
analysis, and all manuscript-level items (#11 part 2, #12 licensing text, #13, additional points).
