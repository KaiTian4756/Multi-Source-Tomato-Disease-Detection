# `results/` — evidence for the manuscript

The layout mirrors the training machine so that a path in a log maps 1:1 onto a file here. Only experiments retained in manuscript1211 are shipped.

```
runs_group_split_v5/
  <run>/results.csv                 one row per epoch: losses, val P/R/mAP, lr, wall time
  <run>/args.yaml                   exact hyperparameters dumped by Ultralytics
  <run>/results.png                 training curves
  <run>/confusion_matrix*.png       validation confusion matrices
  <run>_test_summary.txt            per-class P/R/mAP@50/mAP@50-95 on the TEST split
  <run>_test_metrics.json           same, machine-readable
  <run>_test_eval/                  test-split PR/P/R/F1 curves and confusion matrices
  logs/params_gflops.csv            parameters and GFLOPs for every configuration
summary/
  manuscript_tables.md              Tables 3–6 as reported in the manuscript
  extended_evaluation.md            seeds 3–4 evidence for Tables 5–6
```

## Included runs

* Initial three-seed ablation (8 configurations, Table 4), including the single converged Mona run.
* Compact YOLO detector comparison (YOLOv8n/9t/10n/11n, YOLOv12n and DFFN+DyT+Mona, Table 3).
* Extended seeds 3 and 4 for baseline, DFFN+Mona and DFFN+DyT+Mona (Tables 5–6), with raw artifacts in `runs_group_split_v5/` and a consolidated view in `summary/extended_evaluation.md`.

Excluded from the manuscript and therefore not shipped: BN/LN/RMSNorm normalization baselines, the inference-only FPS benchmark, superseded DFFN/Mona implementations, smoke/legacy hyper-parameter trials and the aborted OOM run.

## Format caveats

* Seed 0 uses short test-summary tags (`dyt_test_summary.txt`), later seeds use full run names. Both conventions are shipped as-is; prefer `*_test_metrics.json` when parsing.
* Two column layouts occur in the text summaries: ultralytics-style rows (`images, instances, P, R, mAP50, mAP50-95`) and evaluation-script rows (`P, R, mAP50, mAP50-95`). The JSON files use a single schema.
* `logs/params_gflops.csv` is the source of the complexity numbers in Table 4.
* The excluded baseline seed-4 run and the two diverged Mona runs are described in `../docs/LIMITATIONS.md`; their per-run artifacts are not included.
