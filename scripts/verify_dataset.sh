#!/usr/bin/env bash
# Verify a local copy of TomatoIIT_group_split_v5 against its checksum list and its own manifests.
#
#   bash scripts/verify_dataset.sh <dataset_root> [SHA256SUMS.images.txt]
#
# Checks:
#   1. every payload file matches the recorded SHA-256 (and nothing is missing)
#   2. the per-split file counts equal the audit report
#   3. the split is internally consistent: image / label / XML triples, no group crossing a split,
#      ratios, and the grouping rule itself
#
# Requires only python3 for checks 2-3; `sha256sum` for check 1.
set -euo pipefail

DATASET="${1:?usage: verify_dataset.sh <dataset_root> [SHA256SUMS.images.txt]}"
DATASET="$(cd "$DATASET" && pwd)"
SUMS="${2:-}"
# Resolve before the checksum subshell changes directory.
if [[ -n "$SUMS" && -f "$SUMS" ]]; then
  SUMS="$(cd "$(dirname "$SUMS")" && pwd)/$(basename "$SUMS")"
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$DATASET/manifest.csv"
[[ -f "$MANIFEST" ]] || MANIFEST="$DATASET/manifests/manifest.csv"

echo "== dataset: $DATASET"

missing=0
if [[ -n "$SUMS" && -f "$SUMS" ]]; then
  echo
  echo "== 1/3 checksums"
  ( cd "$DATASET" && sha256sum -c --quiet "$SUMS" ) && echo "   all files verified" \
    || { echo "   MISMATCH or missing file" >&2; missing=1; }
else
  echo
  echo "== 1/3 checksums: skipped (pass SHA256SUMS.images.txt to enable)"
fi

echo
echo "== 2/3 counts vs audit_report.json"
python3 - "$DATASET" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
audit_path = root / "audit_report.json"
if not audit_path.exists():
    audit_path = root / "manifests" / "audit_report.json"
audit = json.load(open(audit_path, encoding="utf-8"))
ok = True
for split, expected in audit["splits"].items():
    for kind, ext in (("images", None), ("labels", ".txt"), ("annotations", ".xml")):
        d = root / kind / split
        n = sum(1 for f in d.iterdir() if f.is_file() and f.suffix != ".npy") if d.is_dir() else 0
        flag = "ok" if n == expected[kind] else "MISMATCH"
        if flag != "ok":
            ok = False
        print(f"   {split:<5} {kind:<12} {n:>6} (expected {expected[kind]:>6}) {flag}")
print(f"   all_sets_match in audit: {audit.get('all_sets_match')}")
print("   RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
PY

echo
echo "== 3/3 split consistency (grouping rule + no group crossing a split)"
python3 "$REPO_ROOT/data/make_group_split.py" --validate-manifest "$MANIFEST"

echo
echo "== residual-duplicate audit (informational; see docs/LIMITATIONS.md §1)"
python3 "$REPO_ROOT/data/check_residual_duplicates.py" "$MANIFEST"

if [[ "$missing" == "1" ]]; then
  echo
  echo "VERIFY FAILED (checksum stage)" >&2
  exit 1
fi
echo
echo "VERIFY OK"
