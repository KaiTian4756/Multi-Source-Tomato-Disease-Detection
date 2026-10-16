# 单个消融 run 的训练器：参数化 model/name/seed，其余超参与 baseline 完全一致
# 用法: python train_one.py --model <yaml路径> --name <run名> --seed <0|1|2>
import argparse
from ultralytics import YOLO

parser = argparse.ArgumentParser()
parser.add_argument("--model", required=True, help="模型 yaml 路径（相对 ultralytics-main 根目录）")
parser.add_argument("--name", required=True, help="run 名称，如 dffn_yolov12n_seed0_b128_diskcache")
parser.add_argument("--seed", type=int, required=True, help="随机种子")
args = parser.parse_args()

if __name__ == "__main__":
    model = YOLO(args.model)
    model.train(
        data="/home/tiankai/yolov10-main/datasets/TomatoIIT_group_split_v5/tomatoIIT_group_split_container.yaml",
        epochs=300,
        patience=100,
        batch=128,
        imgsz=640,
        save=True,
        save_period=50,
        cache="disk",          # 复用基线已生成的磁盘缓存
        workers=0,
        device=0,
        project="runs_group_split_v5",
        name=args.name,
        exist_ok=False,
        pretrained=False,
        optimizer="SGD",
        verbose=True,
        seed=args.seed,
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
