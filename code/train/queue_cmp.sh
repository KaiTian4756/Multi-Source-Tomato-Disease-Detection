#!/bin/bash
# 对比模型（YOLOv8n/9t/10n/11n）× 3 seeds 训练+测试队列（group_split_v5，协议与 Phase 2 完全一致）
# YOLOv12n 基线三 seed 已在 Phase 2 完成，不在本队列内。
# 已完成（有 best.pt）的 run 自动跳过，可安全重跑续跑。
cd /home/tiankai/ultralytics-main
PY=/root/miniconda3/envs/yolo/bin/python
LOGDIR=runs_group_split_v5/logs
mkdir -p "$LOGDIR"

# ---- 等待器：mona seed2 重跑仍在占卡，轮询至无任何 train_one.py 进程再启动 ----
echo "[WAIT] $(date '+%F %T') 等待现有训练进程结束..."
while pgrep -f "train_one.py" > /dev/null; do
  sleep 120
done
echo "[WAIT-END] $(date '+%F %T') GPU 已空，启动对比模型队列"

run_job() {
  local model=$1 name=$2 seed=$3
  if [ -f "runs_group_split_v5/$name/weights/best.pt" ]; then
    echo "[SKIP] $name 已存在 best.pt"
  else
    echo "[START] $name $(date '+%F %T')"
    $PY train_one.py --model "$model" --name "$name" --seed "$seed" > "$LOGDIR/$name.log" 2>&1
    ec=$?
    echo "[END] $name $(date '+%F %T') exit=$ec"
    if [ $ec -ne 0 ]; then
      echo "[FAIL] $name 退出码 $ec，队列中止，请检查 $LOGDIR/$name.log"
      exit $ec
    fi
  fi
  # 训练完成（或跳过）后立即做 test 评估
  if [ -f "runs_group_split_v5/${name}_test_summary.txt" ]; then
    echo "[SKIP-EVAL] $name 已有 test_summary"
  else
    echo "[EVAL] $name $(date '+%F %T')"
    EVAL_BATCH=64 $PY eval_seed_test.py "$name" >> "$LOGDIR/eval_cmp.log" 2>&1
    echo "[EVAL-END] $name exit=$?"
  fi
}

for seed in 0 1 2; do
  run_job ultralytics/cfg/models/v8/yolov8.yaml    yolov8n_seed${seed}_b128_diskcache  $seed
  run_job ultralytics/cfg/models/v9/yolov9t.yaml   yolov9t_seed${seed}_b128_diskcache $seed
  run_job ultralytics/cfg/models/v10/yolov10n.yaml yolov10n_seed${seed}_b128_diskcache $seed
  run_job ultralytics/cfg/models/11/yolo11.yaml    yolo11n_seed${seed}_b128_diskcache $seed
done

echo "[CMP-ALL-DONE] $(date '+%F %T')"
