# queue_cmp 对比模型队列 — 巡检报告（含故障告警）

**报告时间**：2026-10-16 01:04 UTC（北京 09:04）｜**复检与恢复：01:45 UTC（北京 09:45）**
**巡检对象**：`runs_group_split_v5/logs/queue_cmp.log`（YOLOv8n / YOLOv9t / YOLOv10n / YOLO11n × seed 0/1/2 = 12 run）
**容器**：`32ec51949339`（yolo12improve，Up 自 2026-10-12 02:26 UTC）
**本报告替代物**：`cmp_three_seed_summary.md`（未生成 — `[CMP-ALL-DONE]` 未触发）

---

## 〇、恢复执行记录（2026-10-16 01:45 UTC — 用户批准方案 B）

**状态：已恢复。队列自 2026-10-16 01:45:43 UTC 重新运行，GPU 已投入。**

| 步骤 | 操作 | 结果 |
|---|---|---|
| 1 | 归档中止的 run 目录 | `mv runs_group_split_v5/yolov9t_seed0_b128_diskcache` → `_aborted_runs/yolov9t_seed0_b128_diskcache_ep237_oom_20261016_014532`（63 M，含 `best.pt` / `last.pt` / epoch{0,50,100,150,200}.pt，逐项校验一致；附 `README_aborted.md` 记录中止原因与指标） |
| 2 | 启动队列 | `setsid nohup ./queue_cmp.sh > runs_group_split_v5/logs/queue_cmp_resume.log 2>&1 &` |
| 3 | 验证 | `queue_cmp.sh` PID 1838（PPID=1，已脱离终端）、`train_one.py` PID 1846；GPU 显存 22 256 MiB；新 run 目录 01:46 生成；日志 `Starting training for 300 epochs...` |

**恢复日志实际内容**：

```
[WAIT] 2026-10-16 01:45:43 等待现有训练进程结束...
[WAIT-END] 2026-10-16 01:45:43 GPU 已空，启动对比模型队列
[SKIP] yolov8n_seed0_b128_diskcache 已存在 best.pt
[SKIP-EVAL] yolov8n_seed0_b128_diskcache 已有 test_summary
[START] yolov9t_seed0_b128_diskcache 2026-10-16 01:45:43
```

即：`yolov8n_seed0` 按预期被跳过（不重训、不重评），`yolov9t_seed0` 从零重训 300 ep。

> ### ⚠️ 变更：日志文件已分裂
> 恢复实例的 stdout 重定向到 **`runs_group_split_v5/logs/queue_cmp_resume.log`**，因此：
> - `queue_cmp.log` — **已冻结**在故障点，不再更新（保留现场，勿据此判断进度）；
> - `queue_cmp_resume.log` — **自 2026-10-16 01:45:43 起的唯一活动进度文件**。
>
> 后续巡检必须读取 **两个文件**：历史标记查 `queue_cmp.log`，当前进度查 `queue_cmp_resume.log`。

**剩余工作量**：11 个 run（含正在训练的 `v9t_s0` 重训 + 10 个未启动）。
**预计完成**：乐观 **10-26** / 中位 **10-28** / 保守 **10-30**（较不重训方案顺延约 1.6 天，即 `v9t_s0` 重训的代价）。

---


## 一、结论先行

> **队列已于 2026-10-15 13:16:26 UTC 异常中止，至今（10-16 01:04 UTC）已停摆 11 小时 48 分。**
> 中止原因：`yolov9t_seed0_b128_diskcache` 训练进程被**内核 OOM Killer 强杀**（exit=137 / SIGKILL），队列脚本按设计 `exit` 退出，后续 10 个 run 全部未启动。
> **GPU 当前完全空闲**（A800 80GB，显存占用 208 MiB，利用率 0%），无任何 `train_one.py` 进程。
> **本次未对任何训练脚本、配置或产物做任何修改**（严格遵守既有纪律）。

---

## 二、队列标记统计

| 标记 | 计数 | 说明 |
|---|---|---|
| `[START]` | 2 | 仅 v8n_s0、v9t_s0 启动过 |
| `[END]` | 2 | 均异常/正常结束各一 |
| `[EVAL]` / `[EVAL-END]` | 1 / 1 | 仅 v8n_s0 完成 test |
| `[SKIP]` | 0 | — |
| **`[FAIL]`** | **1** | **v9t_s0 exit=137** |
| `[CMP-ALL-DONE]` | 0 | 未收官 |

## 三、12 个 run 逐项状态

| # | run 名 | 状态 | 详情 |
|---|---|---|---|
| 1 | `yolov8n_seed0_b128_diskcache` | ✅ 完成 + test | 10-14 05:25:05 UTC，exit=0，19.35 h |
| 2 | `yolov9t_seed0_b128_diskcache` | ⛔ **OOM 中止** | **ep237/300**，10-15 13:16:26 UTC，exit=137 |
| 3 | `yolov10n_seed0_b128_diskcache` | ⬜ 未启动 | 队列中止后从未运行 |
| 4 | `yolo11n_seed0_b128_diskcache` | ⬜ 未启动 | 同上 |
| 5 | `yolov8n_seed1_b128_diskcache` | ⬜ 未启动 | 同上 |
| 6 | `yolov9t_seed1_b128_diskcache` | ⬜ 未启动 | 同上 |
| 7 | `yolov10n_seed1_b128_diskcache` | ⬜ 未启动 | 同上 |
| 8 | `yolo11n_seed1_b128_diskcache` | ⬜ 未启动 | 同上 |
| 9 | `yolov8n_seed2_b128_diskcache` | ⬜ 未启动 | 同上 |
| 10 | `yolov9t_seed2_b128_diskcache` | ⬜ 未启动 | 同上 |
| 11 | `yolov10n_seed2_b128_diskcache` | ⬜ 未启动 | 同上 |
| 12 | `yolo11n_seed2_b128_diskcache` | ⬜ 未启动 | 同上 |

**进度：完成 1/12（含 test），中止 1/12，未启动 10/12。**

## 四、关键时间线

| 时间（UTC） | 事件 |
|---|---|
| 2026-10-13 10:03:58 | `[START]` yolov8n_seed0 |
| 2026-10-14 05:25:05 | `[END]` yolov8n_seed0 exit=0（耗时 19.35 h） |
| 2026-10-14 05:25:05 | `[EVAL]` → `[EVAL-END]` exit=0 |
| 2026-10-14 05:27:32 | `[START]` yolov9t_seed0 |
| 2026-10-15 11:14:49 | v9t `best.pt` 最后一次更新（best = ep231） |
| 2026-10-15 12:36:13 | v9t `results.csv` 写入 ep237 后停止 |
| 2026-10-15 12:56:48 | v9t 训练日志最后一次写入（此后 20 min 静默） |
| **2026-10-15 13:16:26** | **v9t 进程被 Killed，`[END] exit=137` → `[FAIL]` → 队列中止** |
| 2026-10-16 01:04 | 本次巡检：无进程、GPU 空闲，已停摆 11 h 48 m |

## 五、已完成的 test 指标（1/12）

| run | P | R | mAP50 | mAP50-95 |
|---|---|---|---|---|
| `yolov8n_seed0` | 0.5943 | 0.5598 | **0.5721** | **0.3817** |

**对照 YOLOv12n 基线（三 seed，group_split_v5，test）**：mAP50 = 0.5576 ± 0.0038、mAP50-95 = 0.3644 ± 0.0012。
→ yolov8n_seed0 单点高出 **+1.45 pt（mAP50）/ +1.73 pt（mAP50-95）**。
（n=1，且单点差值 1.45 pt 远大于基线噪声下限 0.76 pt，但仍须待 3 seed 齐备后按 model×seed 计算 mean±SD 方可定论。）

## 六、异常与根因分析

### 6.1 直接证据（确凿）

| 证据 | 内容 |
|---|---|
| 队列日志 | `queue_cmp.sh: line 17: 1204 Killed  $PY train_one.py …`；`[END] … exit=137` |
| 退出码 | 137 = 128 + 9 = **SIGKILL** |
| 容器 cgroup | `/sys/fs/cgroup/memory.events` → **`oom_kill 1`**（唯一一次 OOM 击杀） |
| Docker 状态 | `State.OOMKilled = true` |
| GPU | 无显存泄漏，当前 208 MiB（空闲） |

**判定：非代码 Bug、非显存 OOM、非断电；为宿主机级内存耗尽导致的内核 OOM 击杀。**

### 6.2 旁证（与内存压力假设一致）

1. **猝死前 6 个 epoch 单 ep 耗时异常飙升**：391 s → 694 → 895 → **1049** → 682 → 783 → 781 s/ep（此前稳定 ~380-430 s/ep），符合 swap 抖动 / 内存回收的特征。
2. **宿主机 swap 已消耗 3 GiB / 7 GiB**，说明确实发生过真实内存压力。
3. **同宿主机存在大内存租户**：`oh-build` 容器当前占用 **46.3 GiB**；`gitlab` 5.6 GiB、`kaihongos-vm` 4.1 GiB。容器 `memory.max` 为 `max`（无限制），因此 OOM 判定发生在宿主机层面，与同租户内存竞争直接相关。
4. 宿主机当前内存已回落（251 GiB 总量 / 226 GiB 可用）——即压力是**瞬时突发**，非持续占用。

**未能取得**：`/var/log/kern.log` 中 OOM 击杀明细行（文件权限 `syslog:adm 640`，当前账号 `tiankai` 无免密 sudo）。但 cgroup `oom_kill` 计数器 + exit 137 已足以定论，无需该行。

### 6.3 训练本身健康性

| run | train loss nan epoch | val/cls 异常 | 判定 |
|---|---|---|---|
| `yolov8n_seed0` | 0 | ep1-3 为 `inf`（良性热身） | 健康 |
| `yolov9t_seed0` | **0** | ep1 / ep3 为 `inf`（良性热身） | **训练过程健康**，仅被外部 OOM 打断 |

- v9t_s0 全程 train box/cls/dfl 无 nan/inf；ep226-237 mAP50 稳定在 **0.599-0.600** 平台期，mAP50-95 ≈ 0.387，属正常收敛末端。
- fitness-best = **ep231**（mAP50 = 0.60033 / mAP50-95 = 0.38743 / fitness = 0.40872），`best.pt` 已存在（10-15 11:14:49 落盘）。
- 轻微信号：val/cls_loss 由 1.5048（ep226）缓升至 1.52158（ep237），属平台期正常缓升。
- 均值 473.0 s/ep（≈ 7.9 min/ep），237 ep 累计 112103 s。
- 若按 patience=100 计，best 231 → 早停点 ep331 > 300，即该 run 本应跑满 300 ep，**尚余 63 ep 未跑**。

## 七、重跑续跑的隐患（请务必注意）

`queue_cmp.sh` 的门控逻辑为「已存在 `best.pt` 即 `[SKIP]`」：

```
if [ -f "runs_group_split_v5/$name/weights/best.pt" ]; then echo "[SKIP] $name 已存在 best.pt"
```

由于 `yolov9t_seed0/weights/best.pt` **已存在**，若原样重跑 `queue_cmp.sh`：

1. `yolov9t_seed0` 会被判为 `[SKIP]`，**其剩余 63 个 epoch 永久缺失**；
2. 但因 `yolov9t_seed0_b128_diskcache_test_summary.txt` 不存在，脚本仍会补跑其 test 评估；
3. 结果：`yolov9t_seed0` 将以 **237 ep** 的产物参与最终 mean±SD，而其余 run 按 300 ep / 早停 —— **协议不一致，构成审稿人可攻击的方法学漏洞**。

**可行的处理选项（等待用户决策，本次未执行任何操作）**：

| 选项 | 做法 | 代价 | 可行性 |
|---|---|---|---|
| A | 接受 237 ep 的 v9t_s0（评估即用），在论文中注明该 run 因宿主 OOM 提前终止 | 零成本，但协议不齐 | ✅ 可直接执行 |
| B | 将 `runs_group_split_v5/yolov9t_seed0_b128_diskcache` 整体移出（保留备份），重跑该 run 300 ep | **+37~39 h**（实测 473 s/ep × 300，非先前粗估 20-32 h），协议统一 | ✅ 可直接执行 |
| C | 从 `last.pt`（ep237）续训至 300 ep | +8 h | ❌ **已排除** |

> **C 已排除的依据**：`train_one.py` 中 `resume=False` 为**硬编码参数**（与 `amp=True`、`epochs=300`、`patience=100`、`batch=128`、`cache="disk"`、`workers=0`、`deterministic=True` 等同列）。选择 C 必须修改训练脚本，直接违反既有「不得修改训练脚本与训练配置」纪律。除非用户明确批准改代码，否则 C 不可行。
>
> **B 的执行顺序要求**：必须在重启队列**之前**完成目录搬移。若先重启，脚本会立即对 237 ep 的 `best.pt` 补跑 test 并在 `runs_group_split_v5/`（**run 目录之外**）生成 `yolov9t_seed0_b128_diskcache_test_summary.txt`；此后即使重训出新的 300 ep `best.pt`，该旧 summary 仍会命中 `[SKIP-EVAL]`，导致「新权重 + 旧指标」错配。

## 八、时间与成本评估

- 队列已实际运行 **2 天 3 小时 12 分**（10-13 10:03:58 → 10-15 13:16:26），产出 1 个完成 run。
- **本次因故障净损失约 11.8 小时**（且仍在持续扩大）。
- 若立即恢复队列，剩余 10 个 run（+v9t 处置）：

| 情景 | 单 run 时长 | 剩余 10 run | 预计 `[CMP-ALL-DONE]` |
|---|---|---|---|
| 乐观（n-scale 收敛快，~19 h/run） | 19 h | ≈ 7.9 天 | 约 **10-24** |
| 中位（~24 h/run） | 24 h | ≈ 10.0 天 | 约 **10-26** |
| 保守（~30 h/run） | 30 h | ≈ 12.5 天 | 约 **10-29** |
| 另加重跑 v9t_s0（选项 B） | +20-32 h | — | 再推迟 1-1.3 天 |

**注**：以上均以「用户立即决定恢复」为前提；每延迟 1 天，完成时间同步顺延 1 天。

## 九、恢复可行性预检（2026-10-16 01:40 UTC 复核，全部通过）

| 检查项 | 结果 | 判定 |
|---|---|---|
| 解释器 | `/root/miniconda3/envs/yolo/bin/python` → Python 3.11.13 / torch 2.5.1 / CUDA True / A800 80GB PCIe | ✅ |
| 队列脚本 | `queue_cmp.sh` 权限 `0755`（可执行），2.0 KB，mtime 10-13 07:59 | ✅ |
| 训练/评估脚本 | `train_one.py`、`eval_seed_test.py` 均在位 | ✅ |
| 模型 yaml | `v8/yolov8.yaml`、`v9/yolov9t.yaml`、`v10/yolov10n.yaml`、`11/yolo11.yaml` 四者齐备 | ✅ |
| 数据集 yaml | `tomatoIIT_group_split_container.yaml` 在位（nc=15，15 类番茄病害） | ✅ |
| 划分规模 | train 36072 图 / val 4516 图（2258 标注实例）/ test 2242 图 | ✅ |
| 磁盘 | `/home/tiankai` 11 T 中已用 1.8 T，余 **8.6 T** | ✅ |
| GPU | 208 MiB / 0%（完全空闲） | ✅ |
| 宿主内存 | 可用 226 GiB（swap 仍占 3/7 GiB） | ✅ |
| 残留进程 | 无 `train_one.py` / `queue_cmp.sh` | ✅ |
| 恢复日志 | `queue_cmp_resume.log` 不存在（确认未擅自重启） | — |

**结论：环境侧无任何阻塞项，只要完成 v9t_s0 的决策即可立即恢复。**

## 十、建议的下一步（供用户决策）

1. **先决定 v9t_s0 的处置（A / B）**。C 已排除。
   - **推荐 B**：本队列的全部意义在于回应审稿人「基线太窄、方法论不严」的质疑，协议一致性是其价值所在；代价 1.6 天约占全程 10 天的 16%，可接受，且可免去论文中的额外脚注。
   - **若工期紧张可选 A**：`best.pt` 取自 ep231，其后 12 个 epoch 的 mAP50 已在 0.599-0.600 平台化，截断对最优权重的实际影响有限（对 3-seed 均值的理论下偏约 0.07-0.13 pt，低于基线噪声 0.38 pt）；但需在论文中注明。
2. **恢复前核查宿主机内存水位**。本次 OOM 为宿主层瞬时突发（`oh-build` 稳定占 46.3 GiB、`gitlab` 5.6 GiB、`kaihongos-vm` 4.1 GiB；宿主 load average 16.4 而 GPU 空闲）。注意 `queue_cmp.sh` 为 **fail-fast** 设计，任一次 OOM 都会再次造成整队终止。
3. **恢复命令**（在容器内执行，待用户批准）：

```bash
# 方案 B 前置（仅在选 B 时执行；保留备份以便追溯）
cd /home/tiankai/ultralytics-main
mv runs_group_split_v5/yolov9t_seed0_b128_diskcache \
   runs_group_split_v5/_aborted_v9t_s0_ep237_oom_$(date +%Y%m%d_%H%M%S)

# 恢复队列（A / B 通用）
cd /home/tiankai/ultralytics-main && nohup ./queue_cmp.sh \
   > runs_group_split_v5/logs/queue_cmp_resume.log 2>&1 &
```

4. 本自动化巡检节奏维持每日一次；**无需转 PAUSED**（队列尚未收官，仍需持续监控）。

---

*预检脚本：`.workbuddy/tmp_cmp_preflight.sh` ~ `tmp_cmp_preflight3.sh`*
*生成脚本：`.workbuddy/tmp_cmp_chk3a.sh` ~ `tmp_cmp_chk3e.sh`（执行器 `.workbuddy/run_chk.py`）*
