#!/usr/bin/env bash
# Build the distributable dataset archive (+ checksums) for TomatoIIT_group_split_v5.
#
#   bash scripts/pack_dataset.sh <dataset_root> <output_dir> [volume_size_mb]
#
# Produces in <output_dir>:
#   tomatoIIT_group_split_v5.tar[.part-NN]   the payload (images, labels, annotations, manifests)
#   SHA256SUMS.images.txt                    SHA-256 of every payload file (ship this with the data)
#   FILELIST.txt                             relative path + size + line count of every payload file
#   METADATA.txt                             counts, ratios, group audit summary
#
# The dataset directory is only read. ultralytics disk-cache artefacts (*.npy), checkpoints and
# editor/OS clutter are excluded - see docs/DATASET.md §3 for why the *.npy files must never be
# published.
#
# With a volume size the archive is split into fixed-size parts (e.g. 2000 MB, the GitHub Release
# asset limit). Join them again with:  cat tomatoIIT_group_split_v5.tar.part-* > dataset.tar
set -euo pipefail

DATASET="${1:?usage: pack_dataset.sh <dataset_root> <output_dir> [volume_size_mb]}"
OUTDIR="${2:?usage: pack_dataset.sh <dataset_root> <output_dir> [volume_size_mb]}"
VOLUME_MB="${3:-0}"

DATASET="$(cd "$DATASET" && pwd)"
mkdir -p "$OUTDIR"
OUTDIR="$(cd "$OUTDIR" && pwd)"
ARCHIVE="$OUTDIR/tomatoIIT_group_split_v5.tar"

EXCLUDES=(
  -name '*.npy' -o -name '*.cache' -o -name '*.pt' -o -name '*.pth'
  -o -name '__pycache__' -o -name '.DS_Store' -o -name 'Thumbs.db'
)

echo "== dataset : $DATASET"
echo "== output  : $OUTDIR"

echo
echo "== 1/4 payload census"
( cd "$DATASET" && for split in train val test; do
    n=$(find "images/$split" -maxdepth 1 -type f ! -name '*.npy' | wc -l)
    echo "   images/$split: $n"
  done )

echo
echo "== 2/4 SHA-256 of every payload file"
( cd "$DATASET" && find images labels annotations -type f ! "${EXCLUDES[@]}" -print0 \
    | sort -z | xargs -0 sha256sum ) > "$OUTDIR/SHA256SUMS.images.txt"
echo "   $(wc -l < "$OUTDIR/SHA256SUMS.images.txt") files hashed"

echo
echo "== 3/4 file list"
( cd "$DATASET" && find images labels annotations -type f ! "${EXCLUDES[@]}" -printf '%s\t%p\n' \
    | sort -k2 ) > "$OUTDIR/FILELIST.txt"
echo "   sizes recorded"

echo
echo "== 4/4 archive"
rm -f "$ARCHIVE" "$ARCHIVE".part-*
tar -C "$DATASET" \
    --exclude='*.npy' --exclude='*.cache' --exclude='*.pt' --exclude='*.pth' \
    --exclude='__pycache__' --exclude='.DS_Store' --exclude='Thumbs.db' \
    -cf "$ARCHIVE" .

{
  echo "TomatoIIT_group_split_v5"
  echo "created        : $(date -Iseconds)"
  echo "source         : $DATASET"
  python3 - "$DATASET" <<'PY'
import csv, json, sys
from pathlib import Path
root = Path(sys.argv[1])
audit_path = root / "audit_report.json"
if audit_path.exists():
    a = json.load(open(audit_path, encoding="utf-8"))
    print(f"seed           : {a.get('seed')}")
    print(f"images         : {a.get('records')}   groups: {a.get('groups')}")
    print(f"cross split gr : {a.get('cross_split_groups')}")
    for split, c in a.get("split_counts", {}).items():
        print(f"  {split:<5}      : {c['images']} images / {c['labels']} labels / {c['annotations']} xml"
              f" (empty labels: {c['empty_labels']})")
for name in ("manifest.csv", "group_manifest.csv", "empty_labels.csv"):
    p = root / name
    if p.exists():
        with open(p, encoding="utf-8") as fh:
            print(f"{name:<15}: {sum(1 for _ in fh) - 1} rows")
PY
  echo "payload note   : *.npy disk-cache files are excluded by design (docs/DATASET.md §3)"
} > "$OUTDIR/METADATA.txt"
cat "$OUTDIR/METADATA.txt"

if [[ "$VOLUME_MB" != "0" ]]; then
  echo
  echo "== splitting into ${VOLUME_MB} MB volumes"
  split -b "${VOLUME_MB}M" -d -a 2 "$ARCHIVE" "$ARCHIVE.part-"
  rm -f "$ARCHIVE"
  ls -la "$ARCHIVE".part-*
  echo
  echo "join with:  cat $(basename "$ARCHIVE").part-* > $(basename "$ARCHIVE")"
else
  ls -la "$ARCHIVE"
fi

echo
echo "upload candidates:"
echo "  $(basename "$ARCHIVE")*  SHA256SUMS.images.txt  FILELIST.txt  METADATA.txt"
