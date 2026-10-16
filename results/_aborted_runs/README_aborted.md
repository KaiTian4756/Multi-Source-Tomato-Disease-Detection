# 中止 run 归档说明

## yolov9t_seed0_b128_diskcache_*_ep237_oom_<TS>

- **中止时间**：2026-10-15 13:16:26 UTC
- **中止原因**：宿主机级 OOM Killer 强杀训练进程（exit=137 / SIGKILL）。
  证据：容器 cgroup `/sys/fs/cgroup/memory.events` → `oom_kill 1`；
  Docker `State.OOMKilled=true`；queue_cmp.log 记录 `1204 Killed`。
  旁证：猝死前 6 个 epoch 单 ep 耗时由 ~390 s 飙至 1049 s（swap 抖动）。
- **中止进度**：ep237/300，均值 473.0 s/ep，累计 112103 s
- **fitness-best**：ep231（mAP50=0.60033 / mAP50-95=0.38743 / fitness=0.40872）
- **训练健康性**：全程 train box/cls/dfl 无 nan；仅 ep1/ep3 val/cls=inf（良性热身）
- **处置决定（用户 2026-10-16 批准，方案 B）**：将本目录移出活动 runs 目录，
  由 queue_cmp.sh 重跑完整 300 ep，以保证 12 个对比 run 协议一致。
- **保留原因**：备查 / 可作为「宿主 OOM 影响」的附录证据；不可删除。
