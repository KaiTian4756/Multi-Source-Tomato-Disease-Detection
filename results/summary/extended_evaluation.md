# Extended multi-seed evaluation (seeds 3 and 4)

This file supports Tables 5 and 6 of the manuscript. Two additional seeds were run for YOLOv12n, DFFN+Mona and DFFN+DyT+Mona with the queue `../../code/train/queue_seed45.sh`; all hyperparameters except the seed are identical to the initial three-seed experiments.

## New runs (best.pt, independent test inference, imgsz 640)

| Run | P | R | mAP@50 | mAP@50–95 | Status |
|---|---|---|---|---|---|
| baseline seed 3 | 0.5801 | 0.5199 | 0.5547 | 0.3695 | valid |
| baseline seed 4 | 0.0035 | 0.0158 | 0.0029 | 0.0008 | excluded |
| DFFN+Mona seed 3 | 0.6006 | 0.5711 | 0.5774 | 0.3772 | valid |
| DFFN+Mona seed 4 | 0.5736 | 0.6014 | 0.5731 | 0.3792 | valid |
| DFFN+DyT+Mona seed 3 | 0.5930 | 0.5923 | 0.5711 | 0.3728 | valid |
| DFFN+DyT+Mona seed 4 | 0.6246 | 0.5699 | 0.5769 | 0.3823 | valid |

The excluded baseline seed-4 run completed with exit code 0 but its validation losses became non-finite from epoch 2 onward (100 of 101 epochs contained NaN); the fitness-best checkpoint came from epoch 1 and produced mAP@50 = 0.0029. It is excluded from all means and matched comparisons reported in the manuscript.

## Five-run and valid-run summaries

| Configuration | s0 | s1 | s2 | s3 | s4 | Mean ± SD (five runs) |
|---|---|---|---|---|---|---|
| Baseline mAP@50 | 0.5620 | 0.5552 | 0.5556 | 0.5547 | 0.0029† | 0.4461 ± 0.2478† |
| DFFN+Mona mAP@50 | 0.5952 | 0.5541 | 0.6007 | 0.5774 | 0.5731 | 0.5801 ± 0.0186 |
| DFFN+DyT+Mona mAP@50 | 0.5789 | 0.5961 | 0.5676 | 0.5711 | 0.5769 | 0.5781 ± 0.0110 |
| Baseline mAP@50–95 | 0.3630 | 0.3652 | 0.3650 | 0.3695 | 0.0008† | 0.2927 ± 0.1632† |
| DFFN+Mona mAP@50–95 | 0.3951 | 0.3617 | 0.4006 | 0.3772 | 0.3792 | 0.3828 ± 0.0155 |
| DFFN+DyT+Mona mAP@50–95 | 0.3797 | 0.3880 | 0.3786 | 0.3728 | 0.3823 | 0.3803 ± 0.0055 |

`†` excluded point; the manuscript reports the four valid baseline runs (0.5569 ± 0.0034 / 0.3657 ± 0.0027).

## Seed-matched paired differences (valid seeds 0–3)

| Comparison | Metric | Per-seed Δ (pp) | Mean ± SD (pp) | Positive runs |
|---|---|---|---|---|
| DFFN+DyT+Mona − baseline | mAP@50 | +1.69 / +4.09 / +1.20 / +1.64 | +2.15 ± 1.31 | 4/4 |
| DFFN+DyT+Mona − baseline | mAP@50–95 | +1.67 / +2.28 / +1.36 / +0.33 | +1.41 ± 0.82 | 4/4 |

The manuscript treats these descriptively: consistent direction across four matched runs and between-run variability are reported, but no small-sample significance ranking is claimed.

## Notes

- Raw seed-3/4 artifacts (`args.yaml`, `results.csv`, validation curves, confusion matrices and per-class test summaries) are shipped under `../runs_group_split_v5/{run}/`; checkpoints and montage images are excluded as for the other runs. The statistics code is `../../code/tools/seed45_stats.py`.
- Table 6 of the manuscript is computed from the per-class test outputs of these four matched baseline/DFFN+DyT+Mona pairs.
- Mona did not diverge on seeds 3 or 4; its divergence remains a seed-dependent event observed in the initial three-seed ablation.
