# FPS 统一测量协议（回应 R3 第 5 条）：
#   batch=1, FP32, 仅模型推理（不含预处理/NMS）, 100 次预热 + 500 次计时, 报 mean±SD
# 用法: python fps_bench.py <run目录1> [run目录2 ...]
# 输出: 每个 run 的 FPS 行 + 末尾汇总表, 结果写入 runs_group_split_v5/logs/fps_results.csv
import sys
import time
import csv
import numpy as np
import torch
from ultralytics import YOLO

WARMUP = 100   # 预热迭代数（不计时）
TIMED = 500    # 计时迭代数
IMGSZ = 640    # 与训练/评测输入一致

def bench(run_dir):
    # 加载该 run 的最优权重
    model = YOLO(f"{run_dir}/weights/best.pt")
    net = model.model.cuda().eval().float()   # FP32
    x = torch.randn(1, 3, IMGSZ, IMGSZ, device="cuda")
    with torch.no_grad():
        for _ in range(WARMUP):               # 预热，排除 cudnn autotune/初始化影响
            net(x)
        torch.cuda.synchronize()
        times = []
        for _ in range(TIMED):                # 逐次计时（含 synchronize，单次真实时延）
            t0 = time.perf_counter()
            net(x)
            torch.cuda.synchronize()
            times.append(time.perf_counter() - t0)
    times = np.array(times) * 1000            # ms
    fps = 1000.0 / times
    return fps.mean(), fps.std(), times.mean()

if __name__ == "__main__":
    rows = []
    for run_dir in sys.argv[1:]:
        name = run_dir.rstrip("/").split("/")[-1]
        mean_fps, std_fps, mean_ms = bench(run_dir)
        print(f"{name}: FPS={mean_fps:.1f}±{std_fps:.1f} (inference {mean_ms:.2f} ms/img)")
        rows.append((name, f"{mean_fps:.1f}", f"{std_fps:.1f}", f"{mean_ms:.2f}"))
    with open("runs_group_split_v5/logs/fps_results.csv", "a", newline="") as f:
        w = csv.writer(f)
        if f.tell() == 0:
            w.writerow(["run", "fps_mean", "fps_std", "ms_per_img"])
        w.writerows(rows)
    print("已追加到 runs_group_split_v5/logs/fps_results.csv")
