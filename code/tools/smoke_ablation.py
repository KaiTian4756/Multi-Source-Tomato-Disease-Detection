# 冒烟测试：稿件中的 6 个 YOLOv12n 变体逐一构建 + 前向 + 参数量统计
# 预期参数量（Table 4）：DFFN~2.55M, Mona~2.90M, DF-DY~2.55M, DY-M~2.90M, DF-M~2.91M, DF-DY-M~2.91M
import torch
from ultralytics import YOLO

MODELS = [
    "yolo12-A2C2f-DFFN.yaml",
    "yolo12-A2C2f-Mona.yaml",
    "yolo12-A2C2f-DFFN-DYT.yaml",
    "yolo12-A2C2f-DYT-Mona.yaml",
    "yolo12-A2C2f-DFFN-Mona.yaml",
    "yolo12-A2C2f-DFFN-DYT-Mona.yaml",
]

for name in MODELS:
    path = f"ultralytics/cfg/models/12/{name}"
    try:
        m = YOLO(path)
        n = sum(p.numel() for p in m.model.parameters())
        x = torch.randn(1, 3, 640, 640)
        with torch.no_grad():
            y = m.model(x)
        print(f"[OK]   {name:38s} params={n/1e6:.3f}M")
    except Exception as e:
        print(f"[FAIL] {name:38s} {type(e).__name__}: {e}")
