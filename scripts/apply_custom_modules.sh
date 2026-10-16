#!/usr/bin/env bash
# Apply the custom modules of this work to the installed ultralytics 8.3.108 tree.
#
# The patch touches 5 files only (2 new, 3 modified). It must be applied with core.autocrlf=false,
# otherwise the resulting files get CRLF line endings and differ from the reference tree.
#
#   bash scripts/apply_custom_modules.sh [path/to/ultralytics-package]
#
# With no argument the script locates the installed package next to the first `ultralytics` import
# found on sys.path.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PATCH="$REPO_ROOT/code/patches/0001-custom-modules-vs-ultralytics-8.3.108.patch"

if [[ ! -f "$PATCH" ]]; then
  echo "patch not found: $PATCH" >&2
  exit 1
fi

if [[ $# -ge 1 ]]; then
  PKG_ROOT="$1"
else
  PKG_ROOT="$(python - <<'PY'
import importlib.util, pathlib, sys
spec = importlib.util.find_spec("ultralytics")
if spec is None or not spec.origin:
    sys.exit("ultralytics is not importable - pip install ultralytics==8.3.108 first")
print(pathlib.Path(spec.origin).parent)
PY
)"
fi

echo "target package: $PKG_ROOT"

VERSION="$(python - <<PY
import re
head = open("$PKG_ROOT/__init__.py", encoding="utf-8").read()
m = re.search(r'__version__\s*=\s*"([^"]+)"', head)
print(m.group(1) if m else "unknown")
PY
)"
echo "detected version: $VERSION"
if [[ "$VERSION" != "8.3.108" ]]; then
  echo "WARNING: the patch was generated against 8.3.108; applying to $VERSION may fail or mis-merge." >&2
fi

if [[ -d "$PKG_ROOT/../.git" || -d "$PKG_ROOT/.git" ]]; then
  git -C "$PKG_ROOT" -c core.autocrlf=false apply --check -p1 --directory=. "$PATCH" 2>/dev/null \
    || true
fi

# `-p1` strips the leading `a/`/`b/` so the patch must be applied from the directory that contains
# `ultralytics/`, not from inside it.
cd "$(dirname "$PKG_ROOT")"
git -c core.autocrlf=false apply -p1 --verbose "$PATCH" 2>/dev/null \
  || patch -p1 --forward < "$PATCH"

echo
echo "applied. verifying the new modules import cleanly:"
python - <<'PY'
from ultralytics.nn.modules import (DynamicTanh, ABlock_DYT, A2C2f_DYT, DFFN, Mona,
                                    A2C2f_DFFN, A2C2f_Mona, A2C2f_BN, A2C2f_LN, A2C2f_RMSNorm)
print("  ok: all custom modules importable")
PY
echo
echo "next: python code/tools/smoke_dyt.py  &&  python code/tools/smoke_ablation.py"
