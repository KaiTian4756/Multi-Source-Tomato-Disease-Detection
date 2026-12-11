# Reproducing the reported results

## 0. Prerequisites

* Ubuntu 24.04; one NVIDIA A100 80 GB GPU per run (four GPUs were used for the extended queue)
* Python 3.11.13, PyTorch 2.5.1, CUDA 12.x — see `requirements.txt`
* ≈ 20 GB free disk for the dataset plus ≈ 10 GB per run for checkpoints
* A 300-epoch run takes roughly one to two days; several runs early-stop before epoch 300

## 1. Framework and source changes

```bash
pip install ultralytics==8.3.108
git clone https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection.git
cd Multi-Source-Tomato-Disease-Detection
bash scripts/apply_custom_modules.sh
```

`apply_custom_modules.sh` applies `code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch` with `git -c core.autocrlf=false apply -p1`. Without `core.autocrlf=false` on Windows the patch acquires CRLF endings and the resulting files differ from the reference tree.

Sanity checks before spending GPU time:

```bash
python code/tools/smoke_dyt.py
python code/tools/smoke_ablation.py
python code/tools/verify_pickle.py
```

## 2. Dataset

```bash
bash scripts/fetch_dataset.sh /path/to/datasets
bash scripts/verify_dataset.sh /path/to/datasets/TomatoIIT_group_split_v5
```

The training scripts read the container-path YAML hard-coded as
`/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml`.
Adjust that constant and the output `project=` in `code/train/train_one.py`, plus `BASE`/`DATA` in the evaluation scripts, for your filesystem. Launch training from the directory containing the patched `ultralytics` package.

## 3. Training

```bash
python code/train/train_one.py --model configs/models/yolo12-A2C2f-DFFN-DYT-Mona.yaml \
    --name dfdym_yolov12n_seed0_b128_diskcache --seed 0
```

The three queues reproduce the reported experiment blocks:

| Queue | Manuscript table |
|---|---|
| `code/train/queue_ablation.sh` | Table 4 (initial three-seed ablation) |
| `code/train/queue_cmp.sh` | Table 3 (compact YOLO detectors) |
| `code/train/queue_seed45.sh` | Tables 5–6 (extended seeds 3 and 4) |

All queues skip a run whose `weights/best.pt` already exists. Each run writes `results.csv`, `args.yaml`, `results.png` and confusion matrices under `runs_group_split_v5/<name>/`.

## 4. Evaluation and statistics

```bash
python code/eval/eval_seed_test.py dfdym_yolov12n_seed0_b128_diskcache
python code/tools/wrapup_params.py
python code/tools/seed45_stats.py
```

Evaluation writes `<name>_test_summary.txt` (per-class P/R/mAP) and `<name>_test_metrics.json`. `wrapup_params.py` writes `params_gflops.csv`; `seed45_stats.py` recomputes the extended-evaluation means, SDs and paired differences from `results/summary/extended_evaluation.md`.

## 5. Qualitative figures

Figs. 9–10 were generated from the selected `dfdym_yolov12n_seed0_b128_diskcache` checkpoint: Fig. 9 overlays detection boxes on held-out test images; Fig. 10 averages the final neck feature tensor across channels and overlays the resulting response map. These are channel-averaged activation maps, not gradient-based attribution.

## 6. Reading the shipped results

```
results/runs_group_split_v5/<run>/results.csv                 one row per epoch
results/runs_group_split_v5/<run>/args.yaml                   exact hyperparameters
results/runs_group_split_v5/<run>_test_summary.txt            per-class test metrics
results/runs_group_split_v5/<run>_test_metrics.json           machine-readable version
results/runs_group_split_v5/<run>_test_eval/                  PR/P/R/F1 curves
results/runs_group_split_v5/logs/params_gflops.csv            complexity table
results/summary/manuscript_tables.md                          Tables 3–6
results/summary/extended_evaluation.md                        Tables 5–6 evidence
```

Seed 0 uses short test-summary tags and later seeds use full run names; this is a historical artefact of the two evaluation scripts. Parse the `*_test_metrics.json` files when possible.

## 7. Caveats

`deterministic=True` was set for every run, but cuDNN cannot guarantee bit-identical results across hardware and driver versions. Per-run wall-clock times in `results.csv` are hardware specific. The raw seed-3/4 training directories remain on the reference server; their integrated metrics and statistics are shipped as described in `results/summary/extended_evaluation.md`.
