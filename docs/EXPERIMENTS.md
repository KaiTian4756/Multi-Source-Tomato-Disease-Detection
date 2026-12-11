# Experiment inventory (manuscript1211)

All runs share one protocol. Differences between configurations are only the model YAML and the random seed.

```
data        : TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml
epochs      : 300        patience : 100 (early stop)      pretrained : False
batch       : 128        imgsz    : 640                   cache      : disk
optimizer   : SGD        lr0      : 0.01                  momentum   : 0.9
weight_decay: 0.0005     AMP      : True                  deterministic : True
checkpoint  : best.pt by fitness = 0.1·mAP@50 + 0.9·mAP@50-95
test eval   : best.pt on held-out test split, FP32, imgsz 640
```

Hardware: Ubuntu 24.04, four NVIDIA A100 80 GB GPUs, one GPU per run; Python 3.11.13, PyTorch 2.5.1, Ultralytics 8.3.108 plus the shipped patch.

## 1. Model configurations

| Config file | Manuscript label | Short tag |
|---|---|---|
| `yolo12.yaml` | YOLOv12n baseline | `baseline` |
| `yolo12-A2C2f-DYT.yaml` | DyT | `dyt` |
| `yolo12-A2C2f-DFFN.yaml` | DFFN | `dffn_v2` |
| `yolo12-A2C2f-Mona.yaml` | Mona | `mona` |
| `yolo12-A2C2f-DFFN-DYT.yaml` | DFFN+DyT | `dfdy` |
| `yolo12-A2C2f-DYT-Mona.yaml` | DyT+Mona | `dym` |
| `yolo12-A2C2f-DFFN-Mona.yaml` | DFFN+Mona | `dfm_v2` |
| `yolo12-A2C2f-DFFN-DYT-Mona.yaml` | DFFN+DyT+Mona | `dfdym` |

The `_v2` tags mark the corrected DFFN and DFFN+Mona implementations; the superseded first implementations are not shipped.

## 2. Initial three-seed ablation (Table 4)

Queue `code/train/queue_ablation.sh`. Seeds 0, 1 and 2 were attempted for all eight configurations, giving 24 runs. The standalone Mona configuration produced one converged run (seed 0); seeds 1 and 2 diverged under AMP and are not reported as results. Every other configuration has three valid runs.

## 3. Compact YOLO detector comparison (Table 3)

Queue `code/train/queue_cmp.sh`. YOLOv8n, YOLOv9t, YOLOv10n and YOLO11n were trained under the identical protocol with seeds 0, 1 and 2, alongside YOLOv12n and DFFN+DyT+Mona. All four comparators use the stock Ultralytics definitions; no custom YAML is required.

## 4. Extended evaluation (Tables 5 and 6)

Queue `code/train/queue_seed45.sh`. Two additional seeds (3 and 4) were run for YOLOv12n, DFFN+Mona and DFFN+DyT+Mona. Six runs were launched; five were valid. Baseline seed 4 was excluded because its validation losses became non-finite and the test mAP@50 of its best checkpoint was 0.0029. The manuscript therefore reports four valid baseline runs and five valid runs for each modified configuration.

Seed-matched paired differences use the four valid baseline seeds (0–3). Class-wise AP differences in Table 6 are computed from these four matched pairs. See `results/summary/extended_evaluation.md` and `code/tools/seed45_stats.py`.

## 5. Complexity

`results/runs_group_split_v5/logs/params_gflops.csv` records trainable parameters and GFLOPs at 640 × 640 for every configuration. The baseline has 2.571 M parameters / 6.5 GFLOPs and the selected DFFN+DyT+Mona model 2.912 M / 6.6 GFLOPs (13.3 % more parameters, 1.5 % more computation).

## 6. Not part of this manuscript

The following were removed from the package: BN/LN/RMSNorm normalization baselines, the inference-only FPS benchmark, early hyper-parameter/batching trials, the aborted OOM run, and the reviewer-response document prepared for an earlier submission.
