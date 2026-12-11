# DyT-YOLOv12n — TomatoIIT detection experiments

Experiment code, configuration, dataset manifests and results for the paper:

> **DyT-YOLOv12n: A Lightweight Detector for Tomato Leaf Diseases in Complex Field Scenes**

This repository is the reproducibility package for the revised manuscript. It contains **only what is needed to audit and
re-run the experiments**: the custom normalization/ablation modules, the model configs, the leak-free data split
manifest, the training/evaluation scripts, and every numerical result reported in the paper.

---

## 1. What changed relative to the rejected submission

The previous submission trained on the original `TomatoIIT` split, in which augmented copies of the same source image
were spread across the training and test splits. A reviewer measured this leakage (test set 93.4% duplicates of
training images). This package replaces it with a **source-aware group split (`group_split_v5`)** and re-runs every
configuration with **3 seeds**:

| Issue raised in review | Response in this package |
|---|---|
| Augmented images leaked across splits; metrics invalid | `group_split_v5`: source images grouped, groups assigned whole; `cross_split_groups = 0` verified over 22,536 images. **Residue disclosed:** 21 of 2,242 test images (0.94 %) still have copies in train because of chained `- 副本` names — see `docs/LIMITATIONS.md` §1 |
| Single run, no significance | 3 seeds (`seed 0/1/2`) for every configuration; paired deltas + t-test in `results/summary/` |
| Missing normalization baseline | `configs/models/yolo12-A2C2f-{BN,LN,RMSNorm}.yaml` provided (Phase 3, not yet trained — see `docs/EXPERIMENTS.md`) |
| Unverifiable FPS protocol | `code/eval/fps_bench.py`: batch=1, FP32, inference only, 100 warm-up + 500 timed iterations, mean±SD |
| Class ↔ acquisition-domain confound | acquisition source recorded per image in the manifests (`internet` / `in-house` / `Tomato-Village`) |
| Repository unavailability | this repository |

## 2. Repository layout

```
code/patches/     unified diff of the 5 files touched in ultralytics 8.3.108 (the only source changes)
code/train/       training entry point and the two job queues that produced all runs
code/eval/        test-split evaluation and the FPS benchmark
code/tools/       smoke tests, parameter/GFLOPs collection, cache verification
configs/models/   YOLOv12n-x.yaml variants (DyT, DFFN, Mona, combinations, BN/LN/RMSNorm)
configs/data/     dataset yaml files (container / host / relative-path variants)
data/manifests/   manifest.csv (per image), group_manifest.csv (per group), audit_report.json, empty_labels.csv
data/              make_group_split.py — protocol reconstruction of the group split (with self-verification)
results/          per-run args.yaml, results.csv, curves, test-split per-class metrics; summary reports
docs/             EXPERIMENTS.md, REPRODUCE.md, DATASET.md, REVIEWER_RESPONSE.md, LIMITATIONS.md
scripts/          apply_custom_modules.sh, pack_dataset.sh, fetch_dataset.sh, verify_dataset.sh
```

## 3. Headline results (group_split_v5, 3 seeds)

Training uses `epochs=300, patience=100, batch=128, imgsz=640, SGD, seed∈{0,1,2}, deterministic=True`; `best.pt` is
selected by fitness `0.1·mAP50 + 0.9·mAP50-95`. Test metrics are obtained by evaluating `best.pt` on the held-out test
split (2,242 images, 21,124 instances) at `imgsz=640` with ultralytics default thresholds.

### 3.1 val split (fitness-best epoch), mean ± SD over 3 seeds

| Configuration | mAP50 | mAP50-95 |
|---|---|---|
| YOLOv12n baseline | 0.6093 ± 0.0178 | 0.3906 ± 0.0090 |
| + DyT | 0.6358 ± 0.0063 | 0.4184 ± 0.0054 |
| + DFFN | 0.6323 ± 0.0213 | 0.4057 ± 0.0254 |
| + Mona | 0.2196 ± 0.3494 † | 0.1391 ± 0.2291 † |
| + DFFN + DyT | 0.6249 ± 0.0172 | 0.4025 ± 0.0167 |
| + DyT + Mona | 0.6308 ± 0.0130 | 0.4159 ± 0.0146 |
| + DFFN + Mona | 0.6446 ± 0.0057 | 0.4109 ± 0.0038 |
| + DFFN + DyT + Mona | **0.6525 ± 0.0209** | **0.4245 ± 0.0188** |

† Mona diverges under AMP on seeds 1 and 2 (see `docs/LIMITATIONS.md`); its mean is meaningless and is reported only
for completeness.

### 3.2 test split (independent inference with `best.pt`), mean ± SD over 3 seeds

| Configuration | mAP50 | mAP50-95 |
|---|---|---|
| YOLOv12n baseline | 0.5576 ± 0.0038 | 0.3644 ± 0.0012 |
| + DyT | 0.5645 ± 0.0047 | 0.3698 ± 0.0091 |
| + DFFN | 0.5651 ± 0.0156 | 0.3718 ± 0.0101 |
| + Mona | 0.1902 ± 0.2964 † | 0.1206 ± 0.1962 † |
| + DFFN + DyT | 0.5652 ± 0.0192 | 0.3744 ± 0.0137 |
| + DyT + Mona | 0.5607 ± 0.0099 | 0.3658 ± 0.0090 |
| + DFFN + Mona | 0.5833 ± 0.0255 | **0.3858 ± 0.0211** |
| + DFFN + DyT + Mona | **0.5809 ± 0.0144** | 0.3821 ± 0.0051 |

### 3.3 What the 3-seed protocol actually supports

The baseline test-split spread (SD = 0.38 pt mAP50) sets the noise floor: a single-point difference below ≈0.76 pt
mAP50 (2×SD) cannot support a claim. Under that criterion:

- **DyT**: ΔmAP50 = +0.80 / +0.64 / +0.64 pt across seeds 0/1/2 — same sign in 3/3 seeds, but the magnitude is at the
  noise floor. Described as *small and seed-consistent*, not a significant gain.
- **DFFN+DyT+Mona**: ΔmAP50-95 = +1.67 / +2.28 / +1.36 pt, 3/3 same sign, SD 0.47, paired t = 6.55 (p < 0.05, t₀.₀₂₅,₂ = 4.303) —
  the only configuration with a statistically significant gain, and it is concentrated at stricter IoU thresholds.
- **DFFN+Mona** has the highest test mean mAP50 (+2.57 pt) but is **not** seed-consistent (Δ = +3.32 / −0.11 / +4.51 pt,
  t = 1.86). Its lead must always be quoted with the per-seed deltas.
- Single modules (DFFN, DFFN+DyT, DyT+Mona) all fall inside the noise floor.

Full tables, per-seed deltas, per-class AP and the statistical tests are in `results/summary/`.

## 4. Quick start

```bash
# 1. Ultralytics 8.3.108 + this repository's source changes
pip install ultralytics==8.3.108
git clone https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection.git && cd Multi-Source-Tomato-Disease-Detection
bash scripts/apply_custom_modules.sh          # applies code/patches/*.patch to the installed ultralytics tree

# 2. Dataset (~15 GB; 8 x 2 GB volumes hosted as Release assets)
#    https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset
bash scripts/fetch_dataset.sh /path/to/datasets

# 3. Train one configuration (300 epochs, ~24 h on one RTX 4090-class GPU)
python code/train/train_one.py --model configs/models/yolo12-A2C2f-DFFN-DYT-Mona.yaml \
                               --name dfdym_yolov12n_seed0_b128_diskcache --seed 0

# 4. Evaluate on the held-out test split (per-class AP + confusion matrix)
python code/eval/eval_seed_test.py dfdym_yolov12n_seed0_b128_diskcache

# 5. FPS under the reported protocol
python code/eval/fps_bench.py runs_group_split_v5/dfdym_yolov12n_seed0_b128_diskcache
```

`code/train/train_one.py` and `code/eval/*` contain the absolute paths of the original machine
(`/home/tiankai/yolov10-main/datasets/...`, `runs_group_split_v5/`). They are shipped verbatim as experiment
provenance; adjust the two constants (dataset yaml, output project) for your environment. `docs/REPRODUCE.md` lists
them.

## 5. Data

`TomatoIIT_group_split_v5` — 22,536 images, 2,949 source groups, 15 labels, split 18,036 / 2,258 / 2,242
(train/val/test), `cross_split_groups = 0`. Grouping rule, audit trail, residual-duplicate audit and
download instructions: `docs/DATASET.md` and `docs/LIMITATIONS.md` §1. Per-image and per-group
assignments are shipped in `data/manifests/`, so the split can be re-derived and verified without
downloading the images:

```bash
python data/make_group_split.py --validate-manifest data/manifests/manifest.csv   # 22,536/22,536 PASS
python data/check_residual_duplicates.py data/manifests/manifest.csv             # residual duplication audit
```

> The dataset itself is derived from TomatoIIT. It is **not** stored in the git tree; the 14.9 GB payload is
> distributed as eight 2 GB volumes (15,002,880,000 B) in the [`v1.0.0-dataset` Release](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset),
> together with `SHA256SUMS.images.txt` (67,608 entries), `FILELIST.txt` and `METADATA.txt`. See `docs/DATASET.md`.

## 6. Environment

- Python 3.10, PyTorch 2.5, torchvision 0.21, CUDA 12.x, single GPU with ≥24 GB VRAM (`batch=128`, `imgsz=640`)
- `ultralytics==8.3.108` (AGPL-3.0) — the exact upstream version the patch is generated against
- See `requirements.txt`

## 7. License and attribution

This work is a derivative of [Ultralytics](https://github.com/ultralytics/ultralytics) (release 8.3.108) and is
therefore distributed under the **GNU Affero General Public License v3.0** — see `LICENSE`. The files listed in
`code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch` are the only modifications to upstream code; all other
files in this repository are original to this work. Upstream copyright notices are retained in the patched files.

## 8. Citation

`CITATION.cff` — please cite the paper (and, if you use the split, note that it is derived from TomatoIIT).
