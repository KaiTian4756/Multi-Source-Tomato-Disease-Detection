#!/bin/bash
# 表5消融 + 归一化基线训练队列：23 个 run 串行执行
# 已完成（有 best.pt）的 run 自动跳过，容器重启后可安全重跑本脚本续跑
cd /home/tiankai/ultralytics-main
PY=/root/miniconda3/envs/yolo/bin/python
LOGDIR=runs_group_split_v5/logs
mkdir -p "$LOGDIR"

run_job() {
  local model=$1 name=$2 seed=$3
  if [ -f "runs_group_split_v5/$name/weights/best.pt" ]; then
    echo "[SKIP] $name 已存在 best.pt"
    return
  fi
  echo "[START] $name $(date '+%F %T')"
  $PY train_one.py --model "$model" --name "$name" --seed "$seed" > "$LOGDIR/$name.log" 2>&1
  ec=$?
  echo "[END] $name $(date '+%F %T') exit=$ec"
  if [ $ec -ne 0 ]; then
    echo "[FAIL] $name 退出码 $ec，队列中止，请检查 $LOGDIR/$name.log"
    exit $ec
  fi
}

CFG=ultralytics/cfg/models/12

# ---- Phase 1: 表5缺失配置的 seed 0（6 runs）----
run_job $CFG/yolo12-A2C2f-DFFN.yaml          dffn_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-Mona.yaml          mona_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-DFFN-DYT.yaml      dfdy_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-DYT-Mona.yaml      dym_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-DFFN-Mona.yaml     dfm_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-DFFN-DYT-Mona.yaml dfdym_yolov12n_seed0_b128_diskcache 0

# ---- Phase 2: 关键4配置补 seed 1/2（8 runs；baseline 与 DyT 的 seed0 已完成）----
run_job yolo12.yaml                          baseline_yolov12n_seed1_b128_diskcache 1
run_job yolo12.yaml                          baseline_yolov12n_seed2_b128_diskcache 2
run_job $CFG/yolo12-A2C2f-DYT.yaml           dyt_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-DYT.yaml           dyt_yolov12n_seed2_b128_diskcache 2
run_job $CFG/yolo12-A2C2f-DFFN.yaml          dffn_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-DFFN.yaml          dffn_yolov12n_seed2_b128_diskcache 2
run_job $CFG/yolo12-A2C2f-Mona.yaml          mona_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-Mona.yaml          mona_yolov12n_seed2_b128_diskcache 2

# ---- Phase 3: 归一化基线 × 3 seeds（9 runs）----
run_job $CFG/yolo12-A2C2f-BN.yaml            bn_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-BN.yaml            bn_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-BN.yaml            bn_yolov12n_seed2_b128_diskcache 2
run_job $CFG/yolo12-A2C2f-LN.yaml            ln_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-LN.yaml            ln_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-LN.yaml            ln_yolov12n_seed2_b128_diskcache 2
run_job $CFG/yolo12-A2C2f-RMSNorm.yaml       rmsnorm_yolov12n_seed0_b128_diskcache 0
run_job $CFG/yolo12-A2C2f-RMSNorm.yaml       rmsnorm_yolov12n_seed1_b128_diskcache 1
run_job $CFG/yolo12-A2C2f-RMSNorm.yaml       rmsnorm_yolov12n_seed2_b128_diskcache 2

echo "[QUEUE-ALL-DONE] $(date '+%F %T')"
