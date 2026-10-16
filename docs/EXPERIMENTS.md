# Experiment inventory

All runs share **one** protocol. Differences between rows are only the model YAML and the seed.

```
data       : tomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml
epochs     : 300            patience: 100 (early stop)   save_period: 50
batch      : 128            imgsz   : 640                cache: disk
optimizer  : SGD            cos_lr  : False              close_mosaic: 10
amp        : True           deterministic: True          pretrained: False
seed       : 0, 1, 2 (three independent runs per configuration)
best.pt    : selected by fitness = 0.1 · mAP50 + 0.9 · mAP50-95
test eval  : best.pt on the held-out test split, imgsz 640, ultralytics default conf/iou thresholds
FPS        : batch 1, FP32, inference only, 100 warm-up + 500 timed iterations, mean ± SD
```

## 1. Model configurations

`configs/models/` — all are `yolo12.yaml` with the A2C2f block replaced by a variant:

| Config file | Ablation row | Short tag | Result directory prefix |
|---|---|---|---|
| `yolo12.yaml` (upstream) | YOLOv12n baseline | `baseline` | `baseline_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DYT.yaml` | + DyT | `dyt` | `dyt_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DFFN.yaml` | + DFFN | `dffn_v2` | `dffn_v2_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-Mona.yaml` | + Mona | `mona` | `mona_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DFFN-DYT.yaml` | + DFFN + DyT | `dfdy` | `dfdy_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DYT-Mona.yaml` | + DyT + Mona | `dym` | `dym_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DFFN-Mona.yaml` | + DFFN + Mona | `dfm_v2` | `dfm_v2_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-DFFN-DYT-Mona.yaml` | + DFFN + DyT + Mona | `dfdym` | `dfdym_yolov12n_seed*_b128_diskcache` |
| `yolo12-A2C2f-BN.yaml` | normalization baseline (BatchNorm) | `bn` | *not trained yet* (Phase 3) |
| `yolo12-A2C2f-LN.yaml` | normalization baseline (LayerNorm) | `ln` | *not trained yet* (Phase 3) |
| `yolo12-A2C2f-RMSNorm.yaml` | normalization baseline (RMSNorm) | `rmsnorm` | *not trained yet* (Phase 3) |

The BN / LN / RMSNorm variants place the normalization layer in **exactly** the position where DyT
sits, so the comparison isolates the normalization function itself.

### Naming caveat

`dffn_yolov12n_seed0_b128_diskcache` and `dfm_yolov12n_seed0_b128_diskcache` are the **first** DFFN /
DFFN+Mona implementations, which were superseded (their blocks were later renamed `dffn_v2` /
`dfm_v2` after a fix). Their `results.csv` files are kept for provenance only and are **excluded** from
every table in the paper. Any table row labelled "DFFN" or "DFFN+Mona" refers to the `*_v2` runs.

The seed-0 test summaries use the short tag (`dyt_test_summary.txt`) while seeds 1–2 use the full run
name (`dyt_yolov12n_seed1_b128_diskcache_test_summary.txt`) — a historical artefact of the evaluation
scripts; both conventions are shipped as-is. Every run has a `*_test_metrics.json` counterpart with
the same content in machine-readable form.

## 2. Phase 2 — YOLOv12n ablation, 3 seeds (24 runs)

| # | Configuration | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| 1 | baseline | ✅ | ✅ | ✅ |
| 2 | DyT | ✅ | ✅ | ✅ |
| 3 | DFFN | ✅ | ✅ | ✅ |
| 4 | Mona | ✅ * | ✅ * | ✅ * |
| 5 | DFFN + DyT | ✅ | ✅ | ✅ |
| 6 | DyT + Mona | ✅ | ✅ | ✅ |
| 7 | DFFN + Mona | ✅ | ✅ | ✅ |
| 8 | DFFN + DyT + Mona | ✅ | ✅ | ✅ |

\* Mona converged only on seed 0; seeds 1 and 2 diverged under AMP. The diverged pairs were re-run
independently (`mona_yolov12n_seed1_b128_diskcache_rerun`, `…_seed2_…_rerun`) and reproduced the
divergence bit-for-bit (identical divergent epoch, identical best metrics, identical early-stop
epoch), which shows the failure is a deterministic property of that configuration — not a flaky
infrastructure problem. See `LIMITATIONS.md`.

## 3. Comparison queue — other detectors (12 runs, in progress)

Requested by the reviewer's "the baseline is too narrow" comment: YOLOv8n / YOLOv9t / YOLOv10n /
YOLOv11n × 3 seeds, identical protocol, each followed by an automatic test-split evaluation.

| Run | Status |
|---|---|
| `yolov8n_seed0_b128_diskcache` | training + test complete |
| `yolov9t_seed0_b128_diskcache` | **first attempt aborted at epoch 237** (host-level OOM kill, `exit=137`), archived under `results/_aborted_runs/`; currently being retrained from scratch for the full 300 epochs |
| remaining 10 runs | queued |

Because a partially trained run would break protocol comparability, the aborted directory was moved
aside rather than reused, and `results/_aborted_runs/README_aborted.md` records the evidence
(`State.OOMKilled=true`, `memory.events: oom_kill 1`, best metrics at epoch 231). No result in the
paper is computed from it.

## 4. Phase 3 — normalization baselines (9 runs, not started)

`bn` / `ln` / `rmsnorm` × 3 seeds are defined in `queue_ablation.sh` and the YAMLs are ready, but the
runs have not been executed. They are **not** part of any number reported in the current manuscript.
Before launching them, note the known defect described in `LIMITATIONS.md` §3: the shared `apply_init`
helper leaves RMSNorm's `weight` at zeros, which freezes that branch; the initialization must be fixed
first or the RMSNorm row will be meaningless.

## 5. Legacy runs (not used)

`baseline_yolov12n_seed0_{b128,b64,b128_w4,w0}` and `smoke_yolov12n_seed0` are early
hyper-parameter/batching trials from before the protocol was frozen. They are shipped for completeness
and are excluded from all tables.
