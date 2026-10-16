"""Params/GFLOPs 统计：对指定 run 的 best.pt 输出 layers/params/GFLOPs。
用法: python wrapup_params.py <run目录1> ...
输出: runs_group_split_v5/logs/params_gflops.csv
"""
import sys
import csv
from ultralytics import YOLO

rows = []
for run_dir in sys.argv[1:]:
    name = run_dir.rstrip("/").split("/")[-1]
    m = YOLO(f"{run_dir}/weights/best.pt")
    info = m.info(detailed=False, verbose=True)  # [layers, params, grads, GFLOPs]（verbose=False 时本版本返回 None）
    layers, params, gflops = info[0], info[1], info[3]
    rows.append((name, layers, params, gflops))
    print(f"{name}: layers={layers} params={params} GFLOPs={gflops}", flush=True)
with open("runs_group_split_v5/logs/params_gflops.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["run", "layers", "params", "GFLOPs"])
    w.writerows(rows)
print("已写入 runs_group_split_v5/logs/params_gflops.csv", flush=True)
