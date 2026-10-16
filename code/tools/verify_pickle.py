# 验证修复：9 个变体模型全部可构建 + 可 pickle（torch.save 整个模型到内存buffer再读回）
# 这是此前崩溃的直接原因，必须在重启队列前全部通过
import io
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

ok = 0
for name in MODELS:
    path = f"ultralytics/cfg/models/12/{name}"
    try:
        m = YOLO(path)
        buf = io.BytesIO()
        torch.save(m.model, buf)          # 模拟 checkpoint 保存（整模型 pickle）
        buf.seek(0)
        torch.load(buf, weights_only=False)  # 再读回验证
        n = sum(p.numel() for p in m.model.parameters())
        print(f"[OK]   {name:38s} params={n/1e6:.3f}M pickle通过")
        ok += 1
    except Exception as e:
        print(f"[FAIL] {name:38s} {type(e).__name__}: {e}")
print(f"=== {ok}/{len(MODELS)} 通过 ===")
