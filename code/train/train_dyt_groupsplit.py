# DyT-YOLOv12n 在 group_split_v5 无泄漏划分上的训练脚本
# 超参与 baseline_yolov12n_seed0_b128_diskcache 完全一致（见其 args.yaml），仅更换模型配置
from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO("ultralytics/cfg/models/12/yolo12-A2C2f-DYT.yaml")
    model.train(
        data="/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml",
        epochs=300,
        patience=100,
        batch=128,
        imgsz=640,
        save=True,
        save_period=50,
        cache="disk",
        workers=0,
        device=0,
        project="runs_group_split_v5",
        name="dyt_yolov12n_seed0_b128_diskcache",
        exist_ok=False,
        pretrained=False,
        optimizer="SGD",
        verbose=True,
        seed=0,
        deterministic=True,
        single_cls=False,
        rect=False,
        cos_lr=False,
        close_mosaic=10,
        resume=False,
        amp=True,
        fraction=1.0,
        val=True,
        split="val",
        save_json=False,
        iou=0.7,
        max_det=300,
        plots=True,
    )
