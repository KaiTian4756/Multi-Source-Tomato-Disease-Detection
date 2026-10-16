# Reproducing the results

## 0. Prerequisites

* 1 GPU with ≥ 24 GB VRAM (the runs used `batch=128`, `imgsz=640`, AMP on)
* Python 3.10, PyTorch 2.5, CUDA 12.x — `requirements.txt`
* ≈ 20 GB of free disk for the dataset, plus ~10 GB per concurrent run for checkpoints
* One 300-epoch run takes roughly 24 h; the full 24-run YOLOv12n ablation takes ≈ 3 weeks on a single
  GPU (several runs early-stop well before epoch 300; the observed range was 101–300 epochs)

## 1. Framework and source changes

```bash
pip install ultralytics==8.3.108
git clone <this-repo> && cd DyT-YOLOv12n
bash scripts/apply_custom_modules.sh
```

`apply_custom_modules.sh` locates the installed `ultralytics` package and applies
`code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch` with
`git -c core.autocrlf=false apply -p1`. Without `core.autocrlf=false` on Windows the patch is applied
with CRLF line endings and the resulting files differ from the reference tree.

Sanity check before spending GPU time (≈ 10 s):

```bash
python code/tools/smoke_dyt.py          # builds the DyT model, prints parameters/GFLOPs, forwards a tensor
python code/tools/smoke_ablation.py     # same for DFFN / Mona / combinations / BN / LN / RMSNorm
python code/tools/verify_pickle.py      # every custom class must be importable from the module (pickle safety)
```

## 2. Dataset

Download and verify the split as described in `docs/DATASET.md`, then point the YAML at it. The
training scripts read the container-path YAML:

```
/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml
```

Two constants are hard-coded in the scripts (shipped verbatim as provenance). Adjust them for your
environment, or keep the same layout:

| File | Constant | Value on the reference machine |
|---|---|---|
| `code/train/train_one.py` | `data=` | `/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml` |
| `code/train/train_one.py` | `project=` | `runs_group_split_v5` |
| `code/eval/eval_test.py`, `code/eval/eval_seed_test.py` | `BASE`, `DATA` | `…/ultralytics-main/runs_group_split_v5`, dataset YAML above |
| `code/eval/fps_bench.py` | input | run directory passed on the command line |

`code/train/train_one.py` must be launched from the directory that contains the `ultralytics` package
the patched code lives in, because the model YAMLs reference the custom block names.

## 3. Training a single run

```bash
cd <repo-root>
CUDA_VISIBLE_DEVICES=0 python code/train/train_one.py \
    --model configs/models/yolo12-A2C2f-DFFN-DYT-Mona.yaml \
    --name  dfdym_yolov12n_seed0_b128_diskcache \
    --seed  0
```

Outputs land in `runs_group_split_v5/<name>/`: `weights/best.pt`, `weights/last.pt`,
`results.csv` (one row per epoch), `results.png`, `confusion_matrix*.png`, `args.yaml`.

## 4. Test-split evaluation (the numbers in the paper)

```bash
python code/eval/eval_seed_test.py dfdym_yolov12n_seed0_b128_diskcache
```

Writes `runs_group_split_v5/<name>_test_summary.txt` (per-class P, R, mAP50, mAP50-95),
`<name>_test_metrics.json` and `<name>_test_eval/` (PR / P / R / F1 curves, confusion matrices).

Both `val` and `test` metrics in the paper come from `best.pt` of the corresponding run — `val` from
the fitness-best epoch of `results.csv`, `test` from an independent inference pass over the held-out
split. Full tables: `results/summary/`.

## 5. Efficiency numbers

```bash
python code/tools/wrapup_params.py         # parameters + GFLOPs for every run -> logs/params_gflops.csv
python code/eval/fps_bench.py runs_group_split_v5/<run> [more runs ...]   # -> logs/fps_results.csv
```

`fps_bench.py` deliberately measures **inference only** (no letterboxing, no NMS), which is stated in
the paper. End-to-end pipeline FPS will be lower; both must not be mixed.

## 6. Reading the shipped results without re-training

Everything reported is in `results/`:

```
results/runs_group_split_v5/<run>/results.csv                     one row per epoch
results/runs_group_split_v5/<run>/args.yaml                       the exact hyper-parameters used
results/runs_group_split_v5/<run>/results.png                     training curves
results/runs_group_split_v5/<run>_test_summary.txt                per-class AP on the test split
results/runs_group_split_v5/<run>_test_metrics.json               same, machine-readable
results/runs_group_split_v5/<run>_test_eval/{PR,P,R,F1}_curve.png evaluation curves
results/runs_group_split_v5/logs/{fps_results,params_gflops}.csv  efficiency table
results/summary/*.md                                              aggregated tables and statistics
results/_aborted_runs/                                            evidence for the OOM-killed run
```

`results/summary/phase2_wrapup.md`, `three_seed_integration.md` and `paired_delta_analysis.md` contain
the seed-wise tables, paired deltas and t-tests that the paper quotes.

## 7. Reproducibility caveats

* `deterministic=True` was set for every run, but cuDNN cannot guarantee bit-identical training on
  different hardware/driver combinations; expect small (sub-0.1 pt) deviations rather than exact
  equality.
* The reference machine was a single container with a fixed dataset cache (`cache=disk`). Cache layout
  does not affect the metrics.
* Per-run wall-clock (`time` column in `results.csv`) is hardware specific.
