"""对指定 run 名（完整名，含 seed）的 best.pt 在 test split 上评估。

与 eval_test.py 口径完全一致：imgsz=640, split=test, ultralytics 默认 conf/iou 阈值，
仅把 run 名改为显式传入，以支持 seed1 / seed2 的 run。

用法（容器内）: python eval_seed_test.py <run_name> [<run_name> ...]
产物（runs_group_split_v5/）: {run_name}_test_summary.txt / _test_metrics.json / {run_name}_test_eval/
"""
import json
import os
import sys

from ultralytics import YOLO

BASE = "/home/tiankai/ultralytics-main/runs_group_split_v5"
DATA = "/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml"
BATCH = int(os.environ.get("EVAL_BATCH", "64"))


def eval_one(run):
    w = f"{BASE}/{run}/weights/best.pt"
    if not os.path.exists(w):
        print(f"[SKIP] {run} 无 best.pt", flush=True)
        return
    print(f"\n{'=' * 70}\n[EVAL] {run}\n{'=' * 70}", flush=True)
    model = YOLO(w)
    m = model.val(
        data=DATA, split="test", imgsz=640, batch=BATCH, device=0, workers=0,
        project=BASE, name=f"{run}_test_eval", exist_ok=True, plots=True, verbose=True,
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
    with open(f"{BASE}/{run}_test_summary.txt", "w") as f:
        f.write(txt + "\n")
    print(txt, flush=True)
    with open(f"{BASE}/{run}_test_metrics.json", "w") as f:
        json.dump(
            {
                "all": {k: float(v) for k, v in rd.items()},
                "per_class": {names[i]: [float(x) for x in m.box.class_result(i)] for i in names},
            },
            f,
            indent=2,
        )


if __name__ == "__main__":
    runs = sys.argv[1:]
    if not runs:
        print("用法: python eval_seed_test.py <run_name> [...]", flush=True)
        sys.exit(1)
    for r in runs:
        try:
            eval_one(r)
        except Exception as e:  # 单个 run 失败不阻塞其余
            print(f"[FAIL] {r}: {type(e).__name__}: {e}", flush=True)
    print("[ALL-DONE]", flush=True)
