# 冒烟测试：9 个消融/归一化基线模型逐一构建 + 前向 + 参数量统计
# 预期参数量对照表5：DFFN~2.52M, Mona~2.87M, DF-DY~2.52M, DY-M~2.87M, DF-M~2.88M, DF-DY-M~2.88M
import torch
from ultralytics import YOLO

MODELS = [
    "yolo12-A2C2f-DFFN.yaml",
    "yolo12-A2C2f-Mona.yaml",
    "yolo12-A2C2f-DFFN-DYT.yaml",
    "yolo12-A2C2f-DYT-Mona.yaml",
    "yolo12-A2C2f-DFFN-Mona.yaml",
    "yolo12-A2C2f-DFFN-DYT-Mona.yaml",
    "yolo12-A2C2f-BN.yaml",
    "yolo12-A2C2f-LN.yaml",
    "yolo12-A2C2f-RMSNorm.yaml",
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
