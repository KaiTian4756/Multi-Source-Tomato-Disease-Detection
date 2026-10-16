"""对已完成消融 run 的 best.pt 在 test split 上评估，输出逐类指标表。
用法（容器内）: python eval_test.py [tag1 tag2 ...]
默认评估 mona/dfdy/dym/dffn/dfm（baseline、dyt 此前已评估过）。
口径与 baseline/dyt 一致：imgsz=640, batch=16, ultralytics 默认 conf/iou 阈值。
"""
import os
import sys
import json
from ultralytics import YOLO

BASE = "/home/tiankai/ultralytics-main/runs_group_split_v5"
DATA = "/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml"
DEFAULT_RUNS = ["mona", "dfdy", "dym", "dffn", "dfm"]
# 推理 batch 只影响速度，不影响指标（BN 用 running stats，前向确定性）；
# 训练并行时显存紧张，用 EVAL_BATCH 环境变量控制，默认 64。
BATCH = int(os.environ.get("EVAL_BATCH", "64"))


def eval_one(tag):
    run = f"{tag}_yolov12n_seed0_b128_diskcache"
    w = f"{BASE}/{run}/weights/best.pt"
    if not os.path.exists(w):
        print(f"[SKIP] {run} 无 best.pt", flush=True)
        return
    print(f"\n{'=' * 70}\n[EVAL] {run}\n{'=' * 70}", flush=True)
    model = YOLO(w)
    m = model.val(
        data=DATA, split="test", imgsz=640, batch=BATCH, device=0, workers=0,
        project=BASE, name=f"{tag}_test_eval", exist_ok=True, plots=True, verbose=True,
    )
    rd = m.results_dict
    names = m.names
    out = []
    hdr = f"{'Class':>8} {'P':>8} {'R':>8} {'mAP50':>8} {'mAP50-95':>9}"
    out.append(hdr)
    out.append("-" * len(hdr))
    out.append(
        f"{'all':>8} {rd['metrics/precision(B)']:>8.4f} {rd['metrics/recall(B)']:>8.4f} "
        f"{rd['metrics/mAP50(B)']:>8.4f} {rd['metrics/mAP50-95(B)']:>9.4f}"
    )
    for i, cname in names.items():
        p, r, ap50, ap = m.box.class_result(i)
        out.append(f"{cname:>8} {p:>8.4f} {r:>8.4f} {ap50:>8.4f} {ap:>9.4f}")
    txt = "\n".join(out)
    with open(f"{BASE}/{tag}_test_summary.txt", "w") as f:
        f.write(txt + "\n")
    print(txt, flush=True)
    with open(f"{BASE}/{tag}_test_metrics.json", "w") as f:
        json.dump(
            {
                "all": {k: float(v) for k, v in rd.items()},
                "per_class": {names[i]: [float(x) for x in m.box.class_result(i)] for i in names},
            },
            f,
            indent=2,
        )


if __name__ == "__main__":
    tags = sys.argv[1:] or DEFAULT_RUNS
    for t in tags:
        try:
            eval_one(t)
        except Exception as e:  # 单个 run 失败不阻塞其余
            print(f"[FAIL] {t}: {type(e).__name__}: {e}", flush=True)
