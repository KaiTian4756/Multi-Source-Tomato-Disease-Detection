# Limitations and disclosed defects

This file lists everything that constrains the claims, including problems we found in our own
pipeline. Reviewer 3 explicitly criticised the previous submission for unstated contradictions; the
remedy is to state the weaknesses here rather than let a reviewer find them.

## 1. Residual duplicates after the group split (⚠️ affects 0.94 % of the test split)

The published split guarantees that **no recorded source group crosses a split boundary**
(`cross_split_groups = 0`, verified over all 22,536 images). Reviewer 3, however, asked for more than
filename-based grouping: 174 files carry a `- 副本` ("copy") marker, and some of those duplicates are
chained (`X`, `X - 副本`, `X - 副本 - 副本`). The split assigned a group key using **one** copy-marker
removal, so a chain produces several groups that are then placed independently.

Audit result (`python data/check_residual_duplicates.py data/manifests/manifest.csv`):

| Quantity | Value |
|---|---|
| Files carrying a copy marker | 174 (0.77 %), in 25 groups |
| Photographs split into more than one group | 5 keys, 110 images |
| Photographs whose copies **cross** a split | **2 keys, 49 images** |
| Of those, images inside the **test** split | **21 (0.94 % of the 2,242 test images)** |

Affected photographs: `internetTLM(23)` (7 test images + 21 train images) and `internetTSL(10)`
(14 test images + 7 train images). The full file list is in
`data/manifests/residual_duplicate_audit.csv`.

Consequences and honest framing:

* The leak-free claim in the paper holds **at the level of the grouping rule actually used** and is
  independent of this residue for 99.06 % of the test set; it does not hold for those 21 images.
* 21 images out of 2,242 cannot explain the differences reported between configurations — the
  baseline/test spread alone is 0.38 pt mAP50 — but the residue must be disclosed, and the
  remediation is cheap.
* **Remediation:** group by `deep_normalise()` (all copy markers removed, see
  `data/check_residual_duplicates.py`) or, as the reviewer asks, apply perceptual-hash de-duplication
  over the whole dataset. Either change moves 49 images between splits and requires re-running the
  affected evaluations. **Not yet applied** — no run in this repository was trained on it.
* Perceptual-hash de-duplication has **not** been performed. Filename analysis cannot see duplicates
  that were re-encoded under unrelated names, so the 21-image figure is a lower bound on the true
  duplication rate.

## 2. Mona diverges under AMP on 2 of 3 seeds

`Mona` (a visual-adapter module) trains normally on seed 0 (`best.pt` at epoch 168, test mAP50 =
0.5321) but diverges on seeds 1 and 2: gradients overflow from epoch 5 / epoch 2 onward, the losses
(box/cls/dfl) become `nan` and stay `nan` until the early-stop trigger 100 epochs later, and mAP50
collapses to ≈ 0.03 / 0.003.

The two diverged runs were re-executed independently and reproduced **bit-for-bit** the same failure
(same first divergent epoch, same best-epoch metrics, same early-stop epoch), so this is a
deterministic property of the configuration on this dataset, not a flaky-machine artefact.
Both the original and the re-run directories are shipped.

Root cause (identified, not yet fixed): the shared `apply_init` helper leaves the RMSNorm/Mona
`nn.init.zeros_` default in place, freezing that branch's `weight` at zero, while the GroupNorm bias
initial gradient scales as `1/var` and explodes under AMP. Mona's three-seed mean (0.1902 ± 0.2964)
is therefore **meaningless** and is printed only for completeness; Mona rows must not enter any
conclusion, and the paper states this explicitly.

## 3. Phase 3 (BN / LN / RMSNorm) has not been run

The YAMLs and the queue entries exist, but no run has been executed, so no number in the current
manuscript comes from them. **Before launching:** `apply_init` sets RMSNorm's weight with
`nn.init.zeros_`, which freezes that branch (same defect as §2). The initialization must be corrected
and re-validated with `code/tools/smoke_ablation.py` first, otherwise the RMSNorm row will be a
constant function and its result meaningless.

## 4. val is not a valid basis for conclusions

Baseline val mAP50 spread over 3 seeds is 0.0178 (1.78 pt), 4.7× the test-split spread (0.0038). The
same configuration can therefore appear to beat another on val while losing on test. Use val for
training monitoring only. All ablation conclusions in this repository are computed on the **test**
split with paired comparisons; the minimum detectable effect is ≈ 0.76 pt mAP50 (2×SD of the baseline).

## 5. Statistical power

Three seeds give a paired t-test critical value of 4.303 at α = 0.05, which is reachable only by a
consistent, sizeable effect. Two configurations pass: `DFFN+DyT+Mona` on mAP50-95 (Δ = +1.67 / +2.28 /
+1.36 pt, t = 6.55) is significant; `DyT` on mAP50 (Δ = +0.80 / +0.64 / +0.64 pt, t = 13.00) is
seed-consistent but its magnitude (0.69 pt) sits at the noise floor and is described as *small*, not
significant. `DFFN+Mona` has the largest mean gain (+2.57 pt mAP50) but fails the test (t = 1.86,
seed 1 is negative); its lead must always be quoted together with the per-seed deltas. More seeds
would raise power — Reviewer 2 asked for 5-fold cross-validation, which this package does not provide.

## 6. Efficiency numbers measure inference only

`fps_bench.py` times the model forward pass alone: batch 1, FP32, PyTorch eager, no letterboxing, no
NMS, no host-side data transfer. It is a fair comparison *between models*, but it is not an
end-to-end pipeline throughput and it was measured on a data-centre GPU (see below). The previous
submission's "345 → 500 FPS from adding a normalization layer" claim is not reproducible as an
end-to-end result and is not carried into the revision.

## 7. Edge-device deployment has not been benchmarked

All measurements come from a single A800 80 GB GPU. Claims about "resource-constrained" or on-site
deployment cannot be supported by that hardware, which Reviewer 3 (comment #10) correctly rejected.
No embedded benchmark (e.g. Jetson Orin) is included here.

## 8. Other reviewer items not covered by this package

* **Non-YOLO baseline / tomato-specific baselines** (Reviewer 3 #9: RT-DETR-R18, Gehlot et al. upon
  their official splits) — the queue in `code/train/queue_cmp.sh` covers YOLOv8n/9t/10n/11n only, and
  is still running.
* **Cross-dataset generalisation** (PlantVillage / PlantDoc), noise/illumination robustness,
  AP_small/AP_medium/AP_large stratification — not performed.
* **Failure-case analysis** — not performed.
* **Class ↔ acquisition-domain confounding** (Reviewer 3 #2): the splits no longer mix acquisitions
  wrongly, and `manifest.csv` records the acquisition source per image, but several classes still
  originate predominantly from one source. A leave-one-source-out evaluation has not been run.
* **Chained copies / dataset integrity** (Reviewer 3 #11): the 149 image/label name mismatches of the
  original release are resolved in this split by construction (image, label and XML counts match
  exactly in every partition: 18,036 / 2,258 / 2,242), and the 109 empty label files are documented in
  `empty_labels.csv`. The augmentation asymmetry (in-house/internet images exist only as 7 augmented
  copies, Tomato-Village keeps the original plus 7 copies) is inherited from the source data and has
  not been normalised.
