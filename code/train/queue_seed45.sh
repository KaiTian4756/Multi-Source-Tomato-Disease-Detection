#!/bin/bash
# 补 seed 队列（seed3/seed4 -> n=5）—— 4xA100 并行版（协议与 queue_phase3_parallel.sh / queue_batchsweep.sh 完全一致）
#
# 目的：裁决「三模块叠加 dfdym vs 两模块 dfm_v2」并把 dfdym 的 m95 从 B 级证据推向更稳显著性。
# 设计：baseline / dfm_v2 / dfdym 各补 seed3、seed4 = 6 个新 run；
#       除 seed 外全部超参与既有 run 逐字一致（300 ep、patience 100、batch 128、cache=disk、
#       workers=0、AMP、imgsz=640、SGD、lr0/lrf 默认、close_mosaic=10、deterministic）。
# 模型 yaml 已与 GitHub 仓库（= .221 服务器版本）逐字节核对 md5 一致。
#
# 纪律（与 queue_phase3_parallel.sh 相同）：
#   1. 分卡直接把物理卡号传给训练脚本的 --device（不用 CUDA_VISIBLE_DEVICES）
#   2. 每个 run 训练完立即做 test 评估（eval_seed_test.py）
#   3. 已有 best.pt 的 run 自动跳过，可安全重复执行
#   4. 目录已存在但无 best.pt -> 中止该 run（防止 exist_ok=False 生成 name2 导致评估错目录）
#
# 用法：nohup setsid ./queue_seed45.sh > runs_group_split_v5/logs/queue_seed45.log 2>&1 &
set -u
cd /home/tiankai/ultralytics-main || exit 1
PY=/home/tiankai/venvs/yolo/bin/python
LOGDIR=runs_group_split_v5/logs
RUNROOT=runs_group_split_v5
mkdir -p "$LOGDIR"

run_job() {  # $1=gpu $2=model $3=name $4=seed
  local dev=$1 model=$2 name=$3 seed=$4
  if [ -f "$RUNROOT/$name/weights/best.pt" ]; then
    echo "[SKIP] $name (best.pt exists) gpu=$dev"
  else
    if [ -d "$RUNROOT/$name" ]; then
      echo "[FAIL] $name 目录已存在但无 best.pt，为防止 name2 错位，跳过训练，请人工核查"
      return 1
    fi
    echo "[START] $name seed=$seed gpu=$dev $(date '+%F %T')"
    $PY train_one.py --model "$model" --name "$name" \
        --seed "$seed" --device "$dev" > "$LOGDIR/$name.log" 2>&1
    local ec=$?
    echo "[END] $name exit=$ec $(date '+%F %T')"
    if [ $ec -ne 0 ]; then
      echo "[FAIL] $name 退出码 $ec，该卡后续任务继续，请检查 $LOGDIR/$name.log"
      return $ec
    fi
  fi
  if [ ! -f "$RUNROOT/${name}_test_summary.txt" ]; then
    echo "[EVAL] $name gpu=$dev $(date '+%F %T')"
    EVAL_DEVICE=$dev EVAL_BATCH=64 $PY eval_seed_test.py "$name" >> "$LOGDIR/eval_seed45.log" 2>&1
    echo "[EVAL-END] $name exit=$? $(date '+%F %T')"
  fi
  return 0
}

worker() {  # $1=gpu  其余为 "model|name|seed"
  local dev=$1; shift
  for spec in "$@"; do
    IFS='|' read -r m n s <<< "$spec"
    run_job "$dev" "$m" "$n" "$s" || true
  done
  echo "[WORKER-DONE] gpu=$dev $(date '+%F %T')"
}

MBASE=ultralytics/cfg/models/12/yolo12.yaml
MDFDYM=ultralytics/cfg/models/12/yolo12-A2C2f-DFFN-DYT-Mona.yaml
MDFM=ultralytics/cfg/models/12/yolo12-A2C2f-DFFN-Mona.yaml

# 6 run 分配：GPU0/GPU2 各串 2 个，GPU1/GPU3 各 1 个；预计总跨度约 40 h
worker 0 "$MBASE|baseline_yolov12n_seed3_b128_diskcache|3" "$MDFM|dfm_v2_yolov12n_seed4_b128_diskcache|4" &
worker 1 "$MDFDYM|dfdym_yolov12n_seed3_b128_diskcache|3" &
worker 2 "$MDFM|dfm_v2_yolov12n_seed3_b128_diskcache|3" "$MDFDYM|dfdym_yolov12n_seed4_b128_diskcache|4" &
worker 3 "$MBASE|baseline_yolov12n_seed4_b128_diskcache|4" &
wait
echo "[SEED45-ALL-DONE] $(date '+%F %T')"
