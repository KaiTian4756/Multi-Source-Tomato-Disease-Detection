#!/bin/bash
cd /home/tiankai/ultralytics-main
PY=/root/miniconda3/envs/yolo/bin/python
LOGDIR=runs_group_split_v5/logs
mkdir -p "$LOGDIR"
CFG=ultralytics/cfg/models/12

run_job() {
  local model=$1 name=$2 seed=$3
  echo "[START] $name $(date '+%F %T')"
  $PY train_one.py --model "$model" --name "$name" --seed "$seed" > "$LOGDIR/$name.log" 2>&1
  ec=$?
  echo "[END] $name $(date '+%F %T') exit=$ec"
  if [ $ec -ne 0 ]; then
    echo "[FAIL] $name 退出码 $ec，队列中止"
    exit $ec
  fi
}

run_job $CFG/yolo12-A2C2f-Mona.yaml mona_yolov12n_seed1_b128_diskcache_rerun 1
run_job $CFG/yolo12-A2C2f-Mona.yaml mona_yolov12n_seed2_b128_diskcache_rerun 2
echo "[RERUN-ALL-DONE] $(date '+%F %T')"
