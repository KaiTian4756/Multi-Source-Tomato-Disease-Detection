# Manuscript → evidence map

This package follows **manuscript1211.docx**: *Multi-Source Tomato Disease Detection: Dataset Development and an Enhanced YOLOv12n with DFFN, DyT, and Mona*. Every retained experiment and every number quoted in the manuscript is mapped below.

| Manuscript item | Where to audit it |
|---|---|
| Table 1 — source composition, 22,536 images / 206,840 boxes | `data/manifests/audit_report.json`, `data/manifests/manifest.csv`, `docs/DATASET.md` |
| Table 2 — boxes-per-image distribution | `data/manifests/manifest.csv` (`boxes` column) |
| §2.2 augmentation and 109 empty-label images | `data/manifests/empty_labels.csv`, `docs/DATASET.md` |
| §2.6 training protocol | `code/train/train_one.py`, `code/train/queue_ablation.sh`, `code/train/queue_cmp.sh`, `code/train/queue_seed45.sh` |
| Table 3 — compact YOLO detector comparison | `results/summary/manuscript_tables.md`, `results/runs_group_split_v5/*_test_metrics.json` |
| Table 4 — three-seed module ablation and complexity | `results/summary/manuscript_tables.md`, `results/runs_group_split_v5/logs/params_gflops.csv` |
| Table 5 — extended evaluation (seeds 0–4) | `results/summary/extended_evaluation.md`, `code/tools/seed45_stats.py` |
| Table 6 — class-wise AP differences (four matched runs) | `results/summary/extended_evaluation.md`, per-class `*_test_summary.txt` |
| Figs. 9–10 — detections and channel-averaged heatmaps | `docs/REPRODUCE.md` §5; generated from `dfdym_yolov12n_seed0_b128_diskcache` |
| §3.6 limitations | `docs/LIMITATIONS.md` |
| Data availability | [`v1.0.0-dataset` Release](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset); `docs/DATASET.md` |

The manuscript's Data Availability line still points to the former repository (`DyT-YOLOv12n`). This package is published at `KaiTian4756/Multi-Source-Tomato-Disease-Detection`; the manuscript text itself was not modified as part of this packaging step.

## Deliberately not shipped

Experiments absent from the manuscript were removed from the package: BN/LN/RMSNorm normalization baselines, the inference-only FPS benchmark, superseded DFFN/Mona implementations, smoke/legacy hyper-parameter trials, the aborted OOM run, and the reviewer-response document written for the earlier rejected submission.
