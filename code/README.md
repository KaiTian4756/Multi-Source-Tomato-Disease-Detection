# `code/` — experiment code

Scripts are shipped as provenance from the reference machine and contain its absolute paths; see `../docs/REPRODUCE.md` for the constants to adjust.

## `patches/`

`0001-custom-modules-vs-ultralytics-8.3.108.patch` is the complete set of source changes to [Ultralytics](https://github.com/ultralytics/ultralytics) 8.3.108:

| File | Change |
|---|---|
| `ultralytics/nn/modules/dyt.py` | new — `DynamicTanh`, `ABlock_DYT`, `A2C2f_DYT` (DyT, Zhu et al. 2025) |
| `ultralytics/nn/modules/ablation_modules.py` | new — `DFFN`, `Mona` and their `ABlock_*` / `A2C2f_*` variants used in the manuscript |
| `ultralytics/nn/modules/__init__.py` | exports the new modules |
| `ultralytics/nn/tasks.py` | registers the new blocks in the YAML parser |
| `ultralytics/nn/modules/block.py` | removes a stray debug print from `A2C2f.forward` |

The patch applies cleanly with `git -c core.autocrlf=false apply -p1` and reproduces the training tree byte for byte. `../scripts/apply_custom_modules.sh` automates this.

## `train/`

| Script | Role |
|---|---|
| `train_one.py` | single-run trainer with a fixed protocol; only `--model`, `--name`, `--seed` vary |
| `queue_ablation.sh` | initial three-seed YOLOv12n ablation (manuscript Table 4) |
| `queue_cmp.sh` | compact YOLO detector comparison, three seeds each (Table 3) |
| `queue_seed45.sh` | extended seeds 3 and 4 for baseline, DFFN+Mona and DFFN+DyT+Mona (Tables 5–6) |
| `train_dyt_groupsplit.py` | the original seed-0 DyT run, kept for historical provenance |

## `eval/`

| Script | Role |
|---|---|
| `eval_test.py` | test-split evaluation for the short-tag seed-0 runs |
| `eval_seed_test.py` | test-split evaluation taking the full run name; used for later seeds and the comparison queue |

Both write per-class P/R/mAP in `*_test_summary.txt` and `*_test_metrics.json`.

## `tools/`

| Script | Role |
|---|---|
| `smoke_dyt.py`, `smoke_ablation.py` | build each manuscript configuration and verify a forward pass |
| `verify_pickle.py` | verifies that custom classes are importable at module level (checkpoint pickle safety) |
| `wrapup_params.py` | collects parameter counts and GFLOPs into `logs/params_gflops.csv` |
| `seed45_stats.py` | recomputes the extended-evaluation means, SDs and paired differences |
