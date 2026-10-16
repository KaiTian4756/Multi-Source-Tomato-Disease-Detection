#!/usr/bin/env python3
"""Residual-duplicate audit of the group split.

Reviewer comment #1 (Reviewer 3) does not stop at "split at the level of source images": it adds
that 28 source images are duplicated on disk under ``- 副本`` ("copy") filenames and that some of
them straddle the splits *even under filename-based grouping*, so de-duplication is required as well.

The published split assigns a group key of ``(source, stem after removing ONE copy marker)``. For
files whose names carry **chained** copy markers — ``internetTLM(23) - 副本 - 副本`` next to
``internetTLM(23)`` — that leaves several distinct groups for one photograph, and groups are placed
independently, so a copy can still land in a different split.

This script quantifies the remainder. It needs nothing but ``manifest.csv``.

    python check_residual_duplicates.py manifests/manifest.csv [--csv out.csv]

Exit code is 0 always: this is an audit, not a gate. The numbers it prints belong in the paper's
limitations section.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# All copy markers are removed here, repeatedly, in contrast to the single-marker removal used to
# build the published groups.
_COPY = re.compile(r"\s*[-_]\s*(?:copy|副本)$", re.IGNORECASE)
# unanchored, for merely detecting that a name carries a copy marker anywhere
_COPY_ANY = re.compile(r"副本|(?:^|[-_\s])copy(?:[-_\s]|$)", re.IGNORECASE)
_AUG = re.compile(r"(?:_aug\d+)+$", re.IGNORECASE)
_TAIL = re.compile(r"_\d$")


def deep_normalise(stem: str) -> str:
    """Remove *every* augment/index/copy marker so that all copies of one photograph share a key."""
    s = stem
    while True:
        before = s
        s = _AUG.sub("", s)
        s = _TAIL.sub("", s)
        s = _COPY.sub("", s, count=1)
        if s == before:
            break
    return s.strip().rstrip("-_ ").strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--csv", type=Path, help="write the affected files to this CSV")
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.manifest, encoding="utf-8")))
    total = len(rows)
    per_split = Counter(r["new_split"] for r in rows)

    by_deep = defaultdict(list)
    for r in rows:
        by_deep[deep_normalise(Path(r["image"]).stem)].append(r)

    split_of_key = {k: {r["new_split"] for r in v} for k, v in by_deep.items()}
    group_of_key = {k: {r["source_group"] for r in v} for k, v in by_deep.items()}

    multi_group = {k: v for k, v in group_of_key.items() if len(v) > 1}
    leaking = {k: v for k, v in split_of_key.items() if len(v) > 1}

    copied = [r for r in rows if _COPY_ANY.search(Path(r["image"]).stem)]
    copied_groups = {r["source_group"] for r in copied}

    print(f"[audit] manifest                 : {args.manifest}  ({total} images)")
    for split in ("train", "val", "test"):
        print(f"[audit] {split:<5} images            : {per_split[split]}")
    print(f"[audit] files carrying a copy marker           : {len(copied)} "
          f"({len(copied) / total:.2%}) in {len(copied_groups)} groups")
    print(f"[audit] photographs split into >1 group        : {len(multi_group)} keys, "
          f"{sum(len(by_deep[k]) for k in multi_group)} images")
    print(f"[audit] photographs whose copies CROSS splits  : {len(leaking)} keys, "
          f"{sum(len(by_deep[k]) for k in leaking)} images")

    n_test_leak = sum(1 for k in leaking for r in by_deep[k] if r["new_split"] == "test")
    if per_split["test"]:
        print(f"[audit] of those, images in the TEST split     : {n_test_leak} "
              f"({n_test_leak / per_split['test']:.2%} of the test split)")

    for key in sorted(leaking):
        members = by_deep[key]
        print(f"\n[audit] {key}")
        print(f"        groups : {sorted(group_of_key[key])}")
        print(f"        splits : {sorted(split_of_key[key])}")
        for split in ("train", "val", "test"):
            names = sorted(r["image"] for r in members if r["new_split"] == split)
            if names:
                print(f"        {split:<5}: {len(names)} file(s) e.g. {', '.join(names[:4])}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["deep_key", "source", "source_group", "new_split", "original_split", "image"])
            for key in sorted(leaking):
                for r in sorted(by_deep[key], key=lambda x: (x["new_split"], x["image"])):
                    w.writerow([key, r["source"], r["source_group"], r["new_split"],
                                r["original_split"], r["image"]])
        print(f"\n[audit] affected files written to {args.csv}")

    print("\n[audit] Interpretation: the published split guarantees that no *recorded* source group "
          "crosses a split,\n         but chained copy markers created a handful of extra groups. "
          "De-duplicating by perceptual hash,\n         or grouping by deep_normalise(), removes the "
          "remainder. See docs/LIMITATIONS.md §1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
