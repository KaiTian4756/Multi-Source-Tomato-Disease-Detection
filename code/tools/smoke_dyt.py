# 冒烟测试：分别构建基线 yolo12.yaml 与移植的 yolo12-A2C2f-DYT.yaml，
# 校验前向传播、参数量、GFLOPs，确认移植正确并得到真实参数量（回应 R3 表4/表5 矛盾）。
import torch
from ultralytics import YOLO
from ultralytics.utils.torch_utils import get_flops

for name in ["yolo12.yaml", "ultralytics/cfg/models/12/yolo12-A2C2f-DYT.yaml"]:
    m = YOLO(name)
    n_params = sum(p.numel() for p in m.model.parameters())
    try:
        flops = get_flops(m.model, imgsz=640)
    except Exception as e:
        flops = f"测量失败: {e}"
    x = torch.randn(1, 3, 640, 640)
    with torch.no_grad():
        y = m.model(x)
    out = len(y) if isinstance(y, (list, tuple)) else y.shape
    print(f"[OK] {name}")
    print(f"     params = {n_params:,} ({n_params/1e6:.3f}M), GFLOPs = {flops}, forward outputs = {out}")
