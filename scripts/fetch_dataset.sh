#!/usr/bin/env bash
# Download TomatoIIT_group_split_v5 from the release assets of this repository and verify it.
#
#   bash scripts/fetch_dataset.sh <dest_dir> [--repo owner/name] [--tag TAG]
#
# Defaults: repo = the origin remote of this clone, tag = v1.0.0-dataset.
# Requires the GitHub CLI (`gh`) for authenticated downloads; falls back to plain HTTPS asset URLs
# for public repositories.
set -euo pipefail

DEST="${1:?usage: fetch_dataset.sh <dest_dir> [--repo owner/name] [--tag TAG]}"
shift || true

REPO=""
TAG="v1.0.0-dataset"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo) REPO="$2"; shift 2 ;;
    --tag)  TAG="$2";  shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -z "$REPO" ]]; then
  REPO="$(git -C "$REPO_ROOT" remote get-url origin 2>/dev/null \
          | sed -E 's#(git@|https://)github.com[:/]##; s#\.git$##')" || true
fi
[[ -n "$REPO" ]] || { echo "cannot determine the repository; pass --repo owner/name" >&2; exit 1; }

mkdir -p "$DEST"
DEST="$(cd "$DEST" && pwd)"
mkdir -p "$DEST/_download"
cd "$DEST/_download"

echo "== repo: $REPO  tag: $TAG"
echo "== dest: $DEST"

if command -v gh >/dev/null 2>&1; then
  gh release download "$TAG" --repo "$REPO" --clobber \
     --pattern 'tomatoIIT_group_split_v5.tar*' \
     --pattern 'SHA256SUMS.images.txt' \
     --pattern 'FILELIST.txt' \
     --pattern 'METADATA.txt'
else
  echo "gh not found; falling back to HTTPS asset URLs"
  BASE="https://github.com/$REPO/releases/download/$TAG"
  for asset in SHA256SUMS.images.txt FILELIST.txt METADATA.txt; do
    curl -fsSL -O "$BASE/$asset"
  done
  # GitHub does not publish a machine-readable asset listing to anonymous clients; the volume names
  # are deterministic, so fetch until a part is missing.
  curl -fsSL -O "$BASE/tomatoIIT_group_split_v5.tar" 2>/dev/null || true
  if [[ ! -f tomatoIIT_group_split_v5.tar ]]; then
    for i in $(seq -w 0 99); do
      if curl -fsSL -O "$BASE/tomatoIIT_group_split_v5.tar.part-$i" 2>/dev/null; then
        echo "   fetched part-$i"
      else
        break
      fi
    done
  fi
fi

ls -la

echo
echo "== reassembling"
if compgen -G "tomatoIIT_group_split_v5.tar.part-*" > /dev/null; then
  cat tomatoIIT_group_split_v5.tar.part-* > tomatoIIT_group_split_v5.tar
fi
[[ -f tomatoIIT_group_split_v5.tar ]] || { echo "no archive downloaded" >&2; exit 1; }

echo "== extracting into $DEST"
tar -xf tomatoIIT_group_split_v5.tar -C "$DEST"

echo
echo "== verifying"
bash "$REPO_ROOT/scripts/verify_dataset.sh" "$DEST/TomatoIIT_group_split_v5" "SHA256SUMS.images.txt"

echo
echo "dataset ready at $DEST/TomatoIIT_group_split_v5"
echo "point configs/data/tomatoIIT_group_split_container.yaml at it before training."
