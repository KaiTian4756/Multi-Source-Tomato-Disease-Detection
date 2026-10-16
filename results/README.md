# `results/` — every number reported in the paper

Layout mirrors the training machine, so a path in the logs can be mapped 1:1 onto a file here.

```
runs_group_split_v5/
  <run>/results.csv                 one row per epoch: losses, val P/R/mAP50/mAP50-95, lr, wall time
  <run>/args.yaml                   the exact hyper-parameters of that run (ultralytics dump)
  <run>/results.png                 training curves
  <run>/confusion_matrix*.png       val split confusion matrix (normalised + raw)
  <run>_test_summary.txt            per-class P / R / mAP50 / mAP50-95 on the TEST split
  <run>_test_metrics.json           the same, machine-readable, incl. `fitness`
  <run>_test_eval/                  test-split PR / P / R / F1 curves and confusion matrices
  logs/fps_results.csv              FPS benchmark (see code/eval/fps_bench.py for the protocol)
  logs/params_gflops.csv            parameters and GFLOPs for every run
summary/                            aggregated tables used in the manuscript
_aborted_runs/                      evidence for the OOM-killed comparison run (not used in any table)
```

## What was deliberately left out

* `weights/*.pt` (≈ 1.7 GB) — the checkpoints are not needed to audit the numbers, and they are
  regenerable by re-running training.
* `train_batch*.jpg`, `val_batch*.jpg`, `labels.jpg`, `labels_correlogram.jpg` (≈ 250 MB of montages).
* `logs/*.log` (≈ 200 MB of per-epoch training logs).
* the `*.npy` disk-cache artefacts (see `docs/DATASET.md` §3).

## Naming and format caveats

* Seed 0 uses a **short tag** (`dyt_test_summary.txt`), seeds 1–2 use the **full run name**
  (`dyt_yolov12n_seed1_b128_diskcache_test_summary.txt`). This is a historical artefact of the two
  evaluation scripts.
* Two column layouts occur in `*_test_summary.txt`. Files produced from the ultralytics verbose table
  look like `all  2242  21124  0.615  0.548  0.57  0.38` (images, instances, P, R, mAP50,
  mAP50-95); files produced by `eval_test.py` / `eval_seed_test.py` look like
  `all  0.5888  0.5981  0.5789  0.3797` (P, R, mAP50, mAP50-95). Parse `*_test_metrics.json`
  instead of the text file whenever possible.
* `dffn_yolov12n_seed0_*` and `dfm_yolov12n_seed0_*` are the superseded first implementations.
  They are shipped for provenance but excluded from every table — see `docs/EXPERIMENTS.md`.
* Layer counts: `results.csv` for the aborted (`exit=137`) run stops at epoch 237; it is kept in
  `_aborted_runs/` so that nobody mistakes it for a complete run.

## Cross-check performed on this snapshot

The `all` rows of eight `*_test_summary.txt` files (dfdym seed 0/1/2, dyt seed 0, baseline seed 0 and
seed 2, mona seed 1, dfm_v2 seed 2) were compared against the aggregated tables in `summary/`:
**8/8 exact matches** to 4 decimal places on both mAP50 and mAP50-95.

## Aggregated tables

| File | Content |
|---|---|
| `summary/phase2_wrapup.md` | Phase 2 wrap-up: what was run, what diverged, and the conclusions that survive the noise floor |
| `summary/three_seed_integration.md` | per-seed val and test tables, per-seed deltas, and the key readings |
| `summary/paired_delta_analysis.md` | paired per-seed deltas vs baseline with SD and t statistics |
| `summary/ablation_val_test_summary.md` | per-run val / test / efficiency summary, seed 0 snapshot |
| `summary/cmp_queue_progress.md` | comparison-queue status, including the OOM incident and its handling |
