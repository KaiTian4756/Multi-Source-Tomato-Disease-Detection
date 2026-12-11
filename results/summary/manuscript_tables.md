# Manuscript Tables 3–6 — transcribed values

All values are test-split results from `best.pt`, FP32, 640 × 640. Full precision machine-readable data are in `../runs_group_split_v5/*_test_metrics.json`.

## Table 3 — compact YOLO detectors (three seeds)

| Model | mAP@50 | mAP@50–95 | ΔmAP@50 (pp) | ΔmAP@50–95 (pp) |
|---|---|---|---|---|
| YOLOv12n | 0.5576 ± 0.0038 | 0.3644 ± 0.0012 | — | — |
| YOLOv8n | 0.5753 ± 0.0107 | 0.3868 ± 0.0099 | +1.77 | +2.24 |
| YOLOv9t | 0.5362 ± 0.0286 | 0.3598 ± 0.0238 | −2.14 | −0.46 |
| YOLOv10n | 0.5393 ± 0.0321 | 0.3503 ± 0.0211 | −1.83 | −1.41 |
| YOLO11n | 0.5305 ± 0.0143 | 0.3349 ± 0.0158 | −2.71 | −2.95 |
| DFFN+DyT+Mona | 0.5809 ± 0.0144 | 0.3821 ± 0.0051 | +2.33 | +1.77 |

## Table 4 — YOLOv12n module configurations (initial three seeds)

| Configuration | Valid runs | Precision | Recall | mAP@50 | mAP@50–95 | GFLOPs | Params (M) |
|---|---|---|---|---|---|---|---|
| YOLOv12n baseline | 3 | 0.5693 ± 0.0339 | 0.5562 ± 0.0221 | 0.5576 ± 0.0038 | 0.3644 ± 0.0012 | 6.5 | 2.571 |
| DFFN | 3 | 0.5894 ± 0.0419 | 0.5678 ± 0.0130 | 0.5651 ± 0.0156 | 0.3718 ± 0.0101 | 6.0 | 2.552 |
| DyT | 3 | 0.5993 ± 0.0302 | 0.5458 ± 0.0079 | 0.5645 ± 0.0047 | 0.3698 ± 0.0091 | 6.0 | 2.544 |
| Mona | 1 | 0.5849 | 0.4852 | 0.5321 | 0.3470 | 6.6 | 2.904 |
| DFFN+DyT | 3 | 0.6016 ± 0.0485 | 0.5494 ± 0.0348 | 0.5652 ± 0.0192 | 0.3744 ± 0.0137 | 6.0 | 2.552 |
| DyT+Mona | 3 | 0.5753 ± 0.0434 | 0.5707 ± 0.0058 | 0.5607 ± 0.0099 | 0.3658 ± 0.0090 | 6.6 | 2.904 |
| DFFN+Mona | 3 | 0.5857 ± 0.0529 | 0.5830 ± 0.0046 | 0.5833 ± 0.0255 | 0.3858 ± 0.0211 | 6.6 | 2.912 |
| DFFN+DyT+Mona | 3 | 0.5870 ± 0.0274 | 0.5999 ± 0.0076 | 0.5809 ± 0.0144 | 0.3821 ± 0.0051 | 6.6 | 2.912 |

`†` in the manuscript marks the single converged Mona run; no SD is reported for it. Complexity source: `../runs_group_split_v5/logs/params_gflops.csv`.

## Table 5 — extended evaluation

| Configuration | N | mAP@50 | mAP@50–95 |
|---|---|---|---|
| YOLOv12n baseline | 4 | 0.5569 ± 0.0034 | 0.3657 ± 0.0027 |
| DFFN+Mona | 5 | 0.5801 ± 0.0186 | 0.3828 ± 0.0155 |
| DFFN+DyT+Mona | 5 | 0.5781 ± 0.0110 | 0.3803 ± 0.0055 |

Four valid matched runs give paired gains of +2.15 ± 1.31 pp (mAP@50) and +1.41 ± 0.82 pp (mAP@50–95) for DFFN+DyT+Mona. See `extended_evaluation.md`.

## Table 6 — class-wise AP differences (four matched runs)

| Class | Test instances | ΔAP@50 (pp) | Positive / 4 | ΔAP@50–95 (pp) | Positive / 4 |
|---|---|---|---|---|---|
| TEB | 48 | +12.4 | 4/4 | +9.3 | 4/4 |
| ND | 180 | +8.9 | 4/4 | +2.8 | 4/4 |
| PD | 110 | +6.2 | 3/4 | +3.6 | 4/4 |
| TLB | 457 | +3.8 | 4/4 | +1.7 | 4/4 |
| LM | 11,606 | +1.2 | 4/4 | +1.1 | 4/4 |
| MD | 1,296 | +1.5 | 3/4 | +1.0 | 3/4 |
| TSWV | 2,959 | +0.9 | 3/4 | +0.7 | 3/4 |
| TMV | 1,507 | +1.0 | 3/4 | +0.6 | 2/4 |
| TBS | 35 | +0.5 | 2/4 | +0.5 | 3/4 |
| TYLCV | 1,271 | +1.8 | 3/4 | −0.1 | 1/4 |
| TH | 1,552 | −1.3 | 1/4 | −0.9 | 1/4 |
| TLM | 35 | +4.7 | 4/4 | +7.1 | 4/4 |
| TSLS | 54 | +1.7 | 4/4 | +2.4 | 3/4 |
| TSM* | 7 | −18.4 | 0/4 | −15.3 | 0/4 |
| TTS* | 7 | +7.5 | 3/4 | +6.6 | 3/4 |

`*` Seven test instances; excluded from substantive interpretation. Among the other 13 classes, 11 had positive AP@50 differences in at least three of four runs.
