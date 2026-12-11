#!/usr/bin/env bash
# 从零搭建训练环境（在 10.136.6.224 / aieon 上验证通过，2026-10-29）
#
# 环境事实（新机为裸 Ubuntu）：
#   - 系统 python 3.12 无 pip / 无 ensurepip，venv 必须 --without-pip 后用 get-pip.py 引导
#   - 系统 CA 不全：pypi.org / pypi.tuna 报 CERTIFICATE_VERIFY_FAILED
#   - 阿里云镜像约 1 MB/s（限速），华为云约 10-100 MB/s；需 --trusted-host 跳过证书校验
#   - 缺 libGL.so.1，opencv-python 会 import 失败，必须用 opencv-python-headless
#   - torch 必须锁 2.5.1，否则与历史 300-epoch 实验不可比
#
# 用法：bash scripts/bootstrap_env.sh [venv路径] [工作目录]
set -euo pipefail

VENV=${1:-/home/tiankai/venvs/yolo}
ROOT=${2:-/home/tiankai/ultralytics-main}
MIRROR="--index-url https://repo.huaweicloud.com/repository/pypi/simple/ --trusted-host repo.huaweicloud.com"
PY="$VENV/bin/python"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== 1. venv + pip bootstrap"
python3 -m venv --without-pip "$VENV"
if [ ! -f /tmp/get-pip.py ]; then
  python3 - <<'PY'
import urllib.request, ssl
ctx = ssl._create_unverified_context()
open("/tmp/get-pip.py", "wb").write(urllib.request.urlopen("https://bootstrap.pypa.io/get-pip.py", context=ctx).read())
PY
fi
"$PY" /tmp/get-pip.py $MIRROR

echo "== 2. torch 2.5.1 (cu124) + torchvision 0.20.1"
"$PY" -m pip install "torch==2.5.1" "torchvision==0.20.1" $MIRROR

echo "== 3. ultralytics 8.3.108 source tree (editable)"
SDIST="$REPO/upstream/ultralytics-8.3.108.tar.gz"
if [ ! -f "$SDIST" ]; then
  mkdir -p "$REPO/upstream"
  python3 - "$SDIST" <<'PY'
import sys, urllib.request, ssl
ctx = ssl._create_unverified_context()
url = "https://repo.huaweicloud.com/repository/pypi/packages/source/u/ultralytics/ultralytics-8.3.108.tar.gz"
open(sys.argv[1], "wb").write(urllib.request.urlopen(url, context=ctx).read())
PY
fi
mkdir -p "$(dirname "$ROOT")"
if [ ! -d "$ROOT/ultralytics" ]; then
  tar xzf "$SDIST" -C "$(dirname "$ROOT")"
  mv "$(dirname "$ROOT")/ultralytics-8.3.108" "$ROOT"
fi
cd "$ROOT"
"$PY" -m pip install -e . --no-deps $MIRROR

echo "== 4. runtime deps"
"$PY" -m pip install "numpy>=1.23.0,<=2.1.1" "matplotlib>=3.3.0" "opencv-python-headless>=4.6.0" \
  "pillow>=7.1.2" "pyyaml>=5.3.1" "requests>=2.23.0" "scipy>=1.4.1" "tqdm>=4.64.0" \
  psutil py-cpuinfo "pandas>=1.1.4" "seaborn>=0.11.0" "ultralytics-thop>=2.0.0" $MIRROR

echo "== 5. apply custom-module patch"
patch -p1 --forward < "$REPO/code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch"

# ---- 关键修正：sdist 与源服务器（git 主干）的 conv.py 不一致 ----
# 源服务器的 ultralytics 是 git 主干，conv.py 里有 DynamicConv / AKConv / GAM / SE；
# PyPI sdist 8.3.108 的 conv.py 没有这四个类。补丁的 __init__.py / tasks.py 却把它们
# 写进了 import 列表与两个 frozenset，导致 ImportError: cannot import name 'DynamicConv'。
# 本项目所有模型 yaml 都不使用这四个模块，因此直接移除引用即可。
echo "== 6. drop dangling conv classes absent from sdist"
sed -i -E '/^ +DynamicConv,$/d; /^ +AKConv,$/d; /^ +GAM,$/d' ultralytics/nn/modules/__init__.py ultralytics/nn/tasks.py
sed -i -E '/^ +SE,$/d' ultralytics/nn/tasks.py
sed -i -E '/^    SE$/d' ultralytics/nn/modules/__init__.py
sed -i -E '/^ +"DynamicConv",$/d; /^ +"AKConv",$/d; /^ +"GAM",$/d; /^ +"SE",$/d' ultralytics/nn/modules/__init__.py

echo "== 7. verify"
"$PY" - <<'PY'
import ultralytics
from ultralytics.nn.modules import (DynamicTanh, ABlock_DYT, A2C2f_DYT, DFFN, Mona,
                                    A2C2f_DFFN, A2C2f_Mona, A2C2f_BN, A2C2f_LN, A2C2f_RMSNorm)
print("ultralytics", ultralytics.__version__, "- all custom modules importable")
PY
"$PY" smoke_dyt.py
"$PY" smoke_ablation.py
echo "== done"
