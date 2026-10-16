# `code/` — experiment code

Everything here is shipped **verbatim from the machine that produced the results**, as provenance.
The scripts contain the absolute paths of that machine; see `../docs/REPRODUCE.md` for the two
constants you have to adjust.

## `patches/`

`0001-custom-modules-vs-ultralytics-8.3.108.patch` — the complete set of source changes made to
[Ultralytics](https://github.com/ultralytics/ultralytics) **8.3.108**, i.e. the only upstream code
that is not stock:

| File | Change |
|---|---|
| `ultralytics/nn/modules/dyt.py` | **new** — `DynamicTanh`, `ABlock_DYT`, `A2C2f_DYT` (DyT, Zhu et al. 2025) |
| `ultralytics/nn/modules/ablation_modules.py` | **new** — `DFFN` (+ `FrequencyGate`), `Mona` (+ `MonaOp`, `LayerNorm2d`), `RMSNorm`, and the `ABlock_*` / `A2C2f_*` variants for every ablation row, plus the BN / LN / RMSNorm normalization baselines |
| `ultralytics/nn/modules/__init__.py` | exports the new modules (27 lines) |
| `ultralytics/nn/tasks.py` | registers the new blocks in the parser and in `parse_model` (57 lines) |
| `ultralytics/nn/modules/block.py` | removes one stray debug `print` in `A2C2f.forward` that produced multi-GB training logs (1 line) |

The patch was generated with `core.autocrlf=false` and applies cleanly:

```bash
git -c core.autocrlf=false apply --check -p1 code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch
```

Applying it to a pristine 8.3.108 tree reproduces the training tree **byte for byte** (verified with
`cmp` on all five files). `../scripts/apply_custom_modules.sh` does this automatically.

## `train/`

| Script | Role |
|---|---|
| `train_one.py` | single-run trainer. All hyper-parameters are hard-coded so that **every** ablation row and every seed trains under an identical protocol: `epochs=300, patience=100, batch=128, imgsz=640, cache=disk, workers=0, pretrained=False, optimizer=SGD, cos_lr=False, close_mosaic=10, amp=True, deterministic=True`. Only `--model`, `--name`, `--seed` vary. |
| `queue_ablation.sh` | the queue that produced the 24 YOLOv12n-family runs: 6 seed-0 rows, then seed 1/2 for the key configurations (Phase 2), then the 9 BN/LN/RMSNorm runs (Phase 3, see `../docs/EXPERIMENTS.md`). Skips any run that already has `weights/best.pt`, so it is safe to re-launch. |
| `queue_cmp.sh` | the comparison queue: YOLOv8n / YOLOv9t / YOLOv10n / YOLOv11n × 3 seeds = 12 runs, identical protocol, followed by an automatic test-split evaluation of each run. |
| `rerun_mona.sh` | re-runs the two diverged Mona seeds to demonstrate that the divergence is deterministic. |
| `train_dyt_groupsplit.py` | the first DyT run (seed 0) on the new split, kept for the historical record. |

## `eval/`

| Script | Role |
|---|---|
| `eval_test.py` | evaluates a run's `best.pt` on the **test** split and writes the per-class AP table (`*_test_summary.txt`) and machine-readable metrics (`*_test_metrics.json`). Used for the seed-0 rows (short run tags). |
| `eval_seed_test.py` | the same evaluation, taking the full run name on the command line, so it works for seeds 1 and 2 and for the comparison queue. |
| `fps_bench.py` | the FPS protocol reported in the paper: batch = 1, FP32, **model inference only** (no pre/post-processing, no NMS), 100 warm-up iterations, 500 timed iterations, mean ± SD. Writes `logs/fps_results.csv`. |

Inference batch size only affects speed, not the metrics (BN uses running statistics; the forward pass
is deterministic), so `EVAL_BATCH` is left configurable for memory reasons.

## `tools/`

| Script | Role |
|---|---|
| `smoke_dyt.py`, `smoke_ablation.py` | build one model of each variant and print parameter count / GFLOPs / forward-pass check. Used to validate the port before starting a 24-hour run. |
| `verify_pickle.py` | verifies that every custom module class is defined at **module level** (a factory-generated local class cannot be pickled, which would break `torch.save` of the checkpoint). |
| `wrapup_params.py` | collects parameter counts and GFLOPs over all runs into `logs/params_gflops.csv` for the efficiency table. |
