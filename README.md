# Multi-Source Tomato Disease Detection: Dataset Development and an Enhanced YOLOv12n with DFFN, DyT, and Mona

This is the reproducibility package for the manuscript **"Multi-Source Tomato Disease Detection: Dataset Development and an Enhanced YOLOv12n with DFFN, DyT, and Mona"** (version 2026-12-11). It contains the source-group-aware data split, the custom modules as a patch against Ultralytics 8.3.108, the training/evaluation scripts, and the per-run evidence behind Tables 3–6 of the manuscript.

Repository: https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection
Dataset: [`v1.0.0-dataset` Release](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset)

---

## 1. What is reported in the manuscript

| Manuscript section | Evidence in this repository |
|---|---|
| Table 3 — compact YOLO detectors (three seeds) | `results/runs_group_split_v5/{yolov8n, ...}*`, `results/summary/manuscript_tables.md` |
| Table 4 — initial three-seed architectural ablation | `configs/models/yolo12*.yaml`, `results/runs_group_split_v5/*_seed{0,1,2}_*`, `results/runs_group_split_v5/logs/params_gflops.csv` |
| Table 5 — extended multi-seed evaluation (seeds 0–4) | `code/train/queue_seed45.sh`, `results/summary/extended_evaluation.md` |
| Table 6 — class-wise AP differences (four matched runs) | per-class `*_test_summary.txt` / `*_test_metrics.json`, `results/summary/extended_evaluation.md` |
| Figs. 9–10 — qualitative detections and heatmaps | generated from the selected DFFN+DyT+Mona run; see `docs/REPRODUCE.md` §5 |

No experiment outside these sections is shipped. In particular, the BN/LN/RMSNorm normalization baselines and the inference-only FPS benchmark are **not** part of this manuscript and have been removed from the package.

## 2. Dataset

`TomatoIIT_group_split_v5` combines in-house, Internet-sourced and Tomato-Village images:

| Property | Value |
|---|---|
| Processed images | 22,536 (18,036 train / 2,258 val / 2,242 test) |
| Annotated bounding boxes | 206,840 (28,128 before offline augmentation) |
| Categories | 15 (`nc=15`; class 14 = TYLCV) |
| Source-image groups | 2,949 (871 in-house, 282 Internet, 1,796 Tomato-Village); no identified group crosses a split |
| Empty-label background images | 109, retained on purpose |
| Payload | 15,002,880,000 B in eight 2 GB Release volumes |

The dataset is derived from TomatoIIT and is **not** in the git tree. Download and verify it with:

```bash
git clone https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection.git
cd Multi-Source-Tomato-Disease-Detection
bash scripts/fetch_dataset.sh /path/to/datasets
```

See `docs/DATASET.md` for the Release assets, the grouping rule, the 0.94 % residual near-duplicate disclosure, and the checksums.

## 3. Headline results

Initial three-seed evaluation (test split, mean ± SD):

| Configuration | mAP@50 | mAP@50–95 |
|---|---|---|
| YOLOv12n baseline | 0.5576 ± 0.0038 | 0.3644 ± 0.0012 |
| DFFN | 0.5651 ± 0.0156 | 0.3718 ± 0.0101 |
| DyT | 0.5645 ± 0.0047 | 0.3698 ± 0.0091 |
| Mona (one valid run) | 0.5321 | 0.3470 |
| DFFN + DyT | 0.5652 ± 0.0192 | 0.3744 ± 0.0137 |
| DyT + Mona | 0.5607 ± 0.0099 | 0.3658 ± 0.0090 |
| DFFN + Mona | 0.5833 ± 0.0255 | 0.3858 ± 0.0211 |
| DFFN + DyT + Mona | **0.5809 ± 0.0144** | **0.3821 ± 0.0051** |

Extended evaluation (seeds 0–4; baseline has four valid runs, modified configurations five):

| Configuration | N | mAP@50 | mAP@50–95 |
|---|---|---|---|
| YOLOv12n baseline | 4 | 0.5569 ± 0.0034 | 0.3657 ± 0.0027 |
| DFFN + Mona | 5 | 0.5801 ± 0.0186 | 0.3828 ± 0.0155 |
| DFFN + DyT + Mona | 5 | 0.5781 ± 0.0110 | 0.3803 ± 0.0055 |

Using the four valid matched runs, DFFN+DyT+Mona showed positive paired differences in every run, averaging +2.15 ± 1.31 pp (mAP@50) and +1.41 ± 0.82 pp (mAP@50–95). It also had lower between-run SD than DFFN+Mona while keeping the same complexity (2.912 M parameters, 6.6 GFLOPs). One baseline run (seed 4) was excluded: its validation losses became non-finite and its test mAP@50 was 0.0029. Results are reported descriptively; the manuscript does not use small-sample significance rankings.

## 4. Quick start

```bash
pip install ultralytics==8.3.108
git clone https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection.git
cd Multi-Source-Tomato-Disease-Detection
bash scripts/apply_custom_modules.sh

bash scripts/fetch_dataset.sh /path/to/datasets
bash scripts/verify_dataset.sh /path/to/datasets/TomatoIIT_group_split_v5

python code/train/train_one.py --model configs/models/yolo12-A2C2f-DFFN-DYT-Mona.yaml \
                               --name dfdym_yolov12n_seed0_b128_diskcache --seed 0
python code/eval/eval_seed_test.py dfdym_yolov12n_seed0_b128_diskcache
```

The training scripts retain the absolute paths of the reference machine as provenance; adjust the two constants listed in `docs/REPRODUCE.md` for your environment.

## 5. Repository layout

```
code/patches/     unified diff of the five files changed in ultralytics 8.3.108
code/train/       trainer and the three queues that produced the reported runs
code/eval/        test-split evaluation scripts
code/tools/       smoke tests, parameter/GFLOPs collection, statistics
configs/models/   YOLOv12n variants used in Tables 3–5
configs/data/     dataset YAML variants
data/             split manifests, grouping rule and residual-duplicate audit
results/          per-run args.yaml, curves, test metrics, summary tables
docs/             DATASET, EXPERIMENTS, LIMITATIONS, REPRODUCE, MANUSCRIPT_MAP
scripts/          patch application, dataset download/verification/packaging
```

## 6. Environment

Ubuntu 24.04; four NVIDIA A100 80 GB GPUs (one GPU per run); Python 3.11.13; PyTorch 2.5.1; Ultralytics 8.3.108 with the shipped patch; `pretrained=False`, 640 × 640 input, SGD, batch 128, 300 epochs, patience 100, AMP on, `deterministic=True`.

## 7. License and attribution

Derivative of [Ultralytics](https://github.com/ultralytics/ultralytics) 8.3.108, distributed under **GNU AGPL v3.0** (`LICENSE`). DFFN, DyT and Mona are previously published modules; see `CITATION.cff` and `docs/MANUSCRIPT_MAP.md` for provenance.
