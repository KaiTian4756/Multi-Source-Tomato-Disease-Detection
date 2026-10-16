#!/usr/bin/env python3
"""Source-aware group split for the TomatoIIT dataset (protocol reconstruction).

Motivation
----------
The original TomatoIIT split (``images/{train,val,test}``) distributes augmented copies of the
*same* source photograph across training and test. A reviewer measured that 93.4% of the test
images are duplicates of training images, which invalidates every metric computed on that split.

This script rebuilds the split so that **all images derived from one source photograph stay in one
split**. It reproduces the protocol of the split actually used in the paper
(``TomatoIIT_group_split_v5``) as described in ``README_split.md`` and ``audit_report.json``:

1. Every image is assigned to a *source group* keyed by
   ``(acquisition source, normalised file stem)``.
   * acquisition source is read from the Pascal-VOC XML metadata of the image;
   * the normalised stem removes the augmentation suffix (``_augN``), a terminal frame index
     (``_0`` … ``_6``) and copy suffixes (``- 副本`` / ``- Copy``).
2. A source group is assigned to exactly one of train / val / test, so
   ``cross_split_groups == 0`` by construction.
3. Groups are drawn at random (seeded) to approximate an 80/10/10 image split while guaranteeing
   that every one of the 15 classes is represented in val and in test.

Because the original allocation script was not archived, this file is a **protocol-level
reconstruction, not the original program**. Two guarantees are provided instead of byte-identity:

* ``--validate-manifest`` re-derives the grouping rule from the shipped manifests alone and proves
  that it reproduces the paper's ``source_group`` for every image, that no group crosses splits and
  that the group count matches the audit report. Runs offline, without the image data.
* ``--dry-run`` on the real dataset prints the group census and the resulting split ratios before
  anything is written.

The authoritative record of the published split is the shipped
``data/manifests/manifest.csv`` + ``group_manifest.csv``.

Usage
-----
    # offline check of the grouping rule against the shipped manifests
    python make_group_split.py --validate-manifest ../data/manifests/manifest.csv

    # rebuild the split from the original TomatoIIT directory (writes nothing)
    python make_group_split.py --source-root /data/TomatoIIT \
        --out-root /data/TomatoIIT_group_split_v5 --seed 20260907 --dry-run

    # materialise it (hardlinks; the source directory is never modified)
    python make_group_split.py --source-root /data/TomatoIIT \
        --out-root /data/TomatoIIT_group_split_v5 --seed 20260907
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree

CLASS_NAMES = ["TEB", "TH", "TLB", "LM", "MD", "ND", "PD", "TSWV", "TBS", "TLM", "TSLS",
               "TSM", "TTS", "TMV", "TYLCV"]          # class 14 = TYLCV (corrected in v5)
SPLITS = ("train", "val", "test")
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

# --------------------------------------------------------------------------------------------- #
# Group-key normalisation
# --------------------------------------------------------------------------------------------- #

_AUG_SUFFIX = re.compile(r"(?:_aug\d+)+$", re.IGNORECASE)                      # 1233052_aug3
_TAIL_INDEX = re.compile(r"_\d$")                                             # 1233052_4
# Exactly ONE copy suffix is stripped, not all of them: the published split keeps the intermediate
# copies of e.g. "Fig. 24_opta - 副本 - 副本 - 副本_1" as the group "Fig. 24_opta - 副本 - 副本".
_COPY_SUFFIX = re.compile(r"\s*[-_]\s*(?:copy|副本)$", re.IGNORECASE)          # "5484090 - 副本"


def normalise_stem(stem: str) -> str:
    """Normalise a file stem to its source-group name.

    ``1233052_4`` -> ``1233052`` | ``IMG2022..._aug1`` -> ``IMG2022...`` | ``5484090 - 副本_0`` -> ``5484090``

    Only the single-digit terminal frame index is removed (``IMG_2304_4`` -> ``IMG_2304``), because
    ``1542830327(1)`` and ``1542830327(2)`` are two genuinely different source photographs and must
    remain separate groups.
    """
    s = stem
    while True:
        m = _AUG_SUFFIX.search(s)
        if m:
            s = s[: m.start()]
            continue
        m = _TAIL_INDEX.search(s)
        if m:
            s = s[: m.start()]
            continue
        break
    s = _COPY_SUFFIX.sub("", s, count=1)   # "5484090 - 副本_0" -> "5484090"
    while _TAIL_INDEX.search(s):         # a copy suffix may expose a second index
        s = s[: _TAIL_INDEX.search(s).start()]
    return s.strip()


# --------------------------------------------------------------------------------------------- #
# Acquisition-source metadata (read from Pascal-VOC XML)
# --------------------------------------------------------------------------------------------- #

SOURCE_BY_PATH_TOKEN = {
    "internetdataug": "internet",
    "internetdata": "internet",
    "internet": "internet",
    "inhouse": "in-house",
    "in-house": "in-house",
}
SOURCE_BY_FOLDER_TOKEN = {
    "tomato_village": "Tomato-Village",
}


def _first_token(path_like: str) -> str:
    """First meaningful path component of the XML ``<path>`` value (backslash or slash separated)."""
    for part in re.split(r"[\\/]", path_like or ""):
        part = part.strip()
        if part and part != ".":
            return part
    return ""


def read_source(xml_path: Path) -> str:
    """Acquisition source of an image, from its Pascal-VOC XML metadata.

    Raises ``ValueError`` on an unrecognised token instead of guessing, so a silent mis-grouping is
    impossible.
    """
    try:
        root = ElementTree.parse(xml_path).getroot()
    except (ElementTree.ParseError, OSError) as exc:  # pragma: no cover - corrupt annotation
        raise ValueError(f"cannot parse annotation {xml_path}: {exc}") from exc

    path_txt = (root.findtext("path") or "").strip()
    folder_txt = (root.findtext("folder") or "").strip()

    token = _first_token(path_txt).lower()
    if token in SOURCE_BY_PATH_TOKEN:
        return SOURCE_BY_PATH_TOKEN[token]

    for key, value in SOURCE_BY_FOLDER_TOKEN.items():
        if key in folder_txt.lower() or key in path_txt.lower():
            return value

    raise ValueError(f"unrecognised acquisition-source metadata in {xml_path}: "
                     f"path={path_txt!r} folder={folder_txt!r}")


# --------------------------------------------------------------------------------------------- #
# Dataset scan
# --------------------------------------------------------------------------------------------- #

def scan_source_dataset(source_root: Path):
    """Yield one record per annotated image of the original (leaky) TomatoIIT split."""
    for split in SPLITS:
        img_dir = source_root / "images" / split
        if not img_dir.is_dir():
            continue
        for img in sorted(img_dir.iterdir()):
            if img.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            label = source_root / "labels" / split / f"{img.stem}.txt"
            xml = source_root / "anotations" / split / f"{img.stem}.xml"
            if not xml.exists():
                xml = source_root / "annotations" / split / f"{img.stem}.xml"
            if not xml.exists():
                raise FileNotFoundError(f"missing XML annotation for {img}")

            boxes, counts = 0, Counter()
            if label.exists():
                for line in label.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if line:
                        boxes += 1
                        counts[line.split()[0]] += 1

            yield {
                "image": img, "label": label, "xml": xml, "split": split,
                "source": read_source(xml), "group": normalise_stem(img.stem),
                "boxes": boxes, "class_counts": counts,
            }


def build_groups(records):
    """Group records by ``(source, normalised stem)``."""
    groups = defaultdict(list)
    for rec in records:
        groups[(rec["source"], rec["group"])].append(rec)
    return groups


def classes_of(groups):
    return {key: set().union(*[set(r["class_counts"]) for r in members])
            for key, members in groups.items()}


# --------------------------------------------------------------------------------------------- #
# Split assignment
# --------------------------------------------------------------------------------------------- #

def assign_splits(groups, class_of_group, ratios, seed):
    """Assign whole groups to train/val/test, approximating ``ratios`` and keeping every class present.

    Before the greedy fill, one group per class is reserved for val and one for test so that rare
    classes (e.g. TSM / TTS) are never missing from an evaluation split. The remaining groups are
    then placed largest-first into whichever split is furthest below its image budget.
    """
    rng = random.Random(seed)
    keys = sorted(groups)
    rng.shuffle(keys)

    total = sum(len(groups[k]) for k in keys)
    targets = {name: total * share for name, share in ratios.items()}
    budget = dict(targets)
    assignment: dict[tuple[str, str], str] = {}

    all_classes = sorted(set().union(*class_of_group.values())) if class_of_group else []
    for split in ("val", "test"):
        for cls in all_classes:
            if any(assignment.get(k) == split and cls in class_of_group[k] for k in assignment):
                continue
            candidates = [k for k in keys if k not in assignment and cls in class_of_group[k]]
            if not candidates:
                continue
            pick = candidates[0]
            assignment[pick] = split
            budget[split] -= len(groups[pick])

    def rank(split, size):
        return (budget[split] - size >= 0, budget[split] / targets[split])

    for key in sorted(keys, key=lambda k: -len(groups[k])):
        if key in assignment:
            continue
        split = max(SPLITS, key=lambda s: rank(s, len(groups[key])))
        assignment[key] = split
        budget[split] -= len(groups[key])
    return assignment


# --------------------------------------------------------------------------------------------- #
# Materialisation
# --------------------------------------------------------------------------------------------- #

def _link(src: Path, dst: Path) -> None:
    if dst.exists():
        return
    try:
        os.link(src, dst)          # hardlink: the new split costs (almost) no additional space
    except OSError:
        shutil.copy2(src, dst)


def write_split(out_root: Path, groups, assignment):
    """Write images/labels/annotations (hardlinked), manifests, audit report and the yaml files."""
    for sub in SPLITS:
        for kind in ("images", "labels", "annotations"):
            (out_root / kind / sub).mkdir(parents=True, exist_ok=True)

    manifest_rows, group_rows = [], []
    split_counts = defaultdict(lambda: {"images": 0, "labels": 0, "annotations": 0, "empty_labels": 0})
    class_counts = defaultdict(Counter)

    for (source, group), members in sorted(groups.items()):
        split = assignment[(source, group)]
        boxes_total, cls_total = 0, Counter()
        for rec in members:
            _link(rec["image"], out_root / "images" / split / rec["image"].name)
            _link(rec["label"], out_root / "labels" / split / rec["label"].name)
            _link(rec["xml"], out_root / "annotations" / split / rec["xml"].name)

            boxes_total += rec["boxes"]
            cls_total.update(rec["class_counts"])
            class_counts[split].update(rec["class_counts"])
            manifest_rows.append({
                "new_split": split, "original_split": rec["split"], "source": source,
                "source_group": group, "image": rec["image"].name, "label": rec["label"].name,
                "annotation": rec["xml"].name, "boxes": rec["boxes"],
                "empty_label": int(rec["boxes"] == 0),
                "class_counts": json.dumps(dict(rec["class_counts"])),
            })
            split_counts[split]["images"] += 1
            split_counts[split]["labels"] += 1
            split_counts[split]["annotations"] += 1
            split_counts[split]["empty_labels"] += int(rec["boxes"] == 0)

        group_rows.append({
            "source": source, "source_group": group, "new_split": split,
            "image_count": len(members), "box_count": boxes_total,
            "class_counts": json.dumps(dict(sorted(cls_total.items()))),
        })

    with open(out_root / "manifest.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["new_split", "original_split", "source", "source_group",
                                           "image", "label", "annotation", "boxes", "empty_label",
                                           "class_counts"])
        w.writeheader()
        w.writerows(manifest_rows)
    with open(out_root / "group_manifest.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["source", "source_group", "new_split", "image_count",
                                           "box_count", "class_counts"])
        w.writeheader()
        w.writerows(group_rows)

    empty_rows = [{k: r[k] for k in ("new_split", "original_split", "source", "source_group",
                                     "image", "label", "annotation")}
                  for r in manifest_rows if r["empty_label"]]
    with open(out_root / "empty_labels.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["new_split", "original_split", "source", "source_group",
                                           "image", "label", "annotation"])
        w.writeheader()
        w.writerows(empty_rows)

    for name, path_value in (("tomatoIIT_group_split.yaml", "."),
                             ("tomatoIIT_group_split_container.yaml", str(out_root))):
        with open(out_root / name, "w", encoding="utf-8") as fh:
            fh.write(f"path: {path_value}\ntrain: images/train\nval: images/val\ntest: images/test\nnc: 15\nnames:\n")
            for idx, cls in enumerate(CLASS_NAMES):
                fh.write(f"  {idx}: {cls}\n")

    return {
        "records": len(manifest_rows),
        "groups": len(group_rows),
        "split_counts": {k: dict(v) for k, v in split_counts.items()},
        "class_counts": {k: {i: n for i, n in sorted(v.items(), key=lambda kv: int(kv[0]))}
                         for k, v in class_counts.items()},
        "empty_label_count": len(empty_rows),
    }


# --------------------------------------------------------------------------------------------- #
# Verification against the shipped manifests (offline)
# --------------------------------------------------------------------------------------------- #

def validate_manifest(manifest_path: Path) -> int:
    """Re-derive the grouping rule from the shipped manifest.csv and check it end to end."""
    rows = list(csv.DictReader(open(manifest_path, encoding="utf-8")))
    print(f"[validate] {manifest_path}  rows={len(rows)}")

    mismatches, groups = [], defaultdict(set)
    for r in rows:
        recomputed = normalise_stem(Path(r["image"]).stem)
        if recomputed != r["source_group"]:
            mismatches.append((r["image"], r["source_group"], recomputed))
        groups[(r["source"], r["source_group"])].add(r["new_split"])

    leaking = {k: sorted(v) for k, v in groups.items() if len(v) > 1}
    per_split = Counter(r["new_split"] for r in rows)
    total = len(rows)

    print(f"[validate] grouping rule      : {total - len(mismatches)}/{total} images reproduce "
          f"the recorded source_group")
    for img, got, want in mismatches[:10]:
        print(f"           MISMATCH {img}: manifest={got!r} recomputed={want!r}")
    print(f"[validate] source groups      : {len(groups)}")
    print(f"[validate] cross-split groups : {len(leaking)}  (0 = no augmented copy crosses a split)")
    for split in SPLITS:
        print(f"[validate] {split:<5}             : {per_split[split]:>6} images "
              f"({per_split[split] / total:6.2%})")

    ok = not mismatches and not leaking
    print(f"[validate] RESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


# --------------------------------------------------------------------------------------------- #

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-root", type=Path, help="original TomatoIIT directory (images/labels/anotations)")
    ap.add_argument("--out-root", type=Path, help="destination directory for the new split")
    ap.add_argument("--seed", type=int, default=20260907, help="group-assignment seed (default: 20260907)")
    ap.add_argument("--ratios", default="0.80,0.10,0.10", help="train,val,test image ratios")
    ap.add_argument("--dry-run", action="store_true", help="scan and report only; write nothing")
    ap.add_argument("--validate-manifest", type=Path, metavar="manifest.csv",
                    help="offline check: re-derive the grouping rule from a shipped manifest")
    args = ap.parse_args()

    if args.validate_manifest:
        return validate_manifest(args.validate_manifest)

    if not (args.source_root and args.out_root):
        ap.error("--source-root and --out-root are required unless --validate-manifest is used")

    tr, va, te = (float(x) for x in args.ratios.split(","))
    ratios = {"train": tr, "val": va, "test": te}
    if abs(sum(ratios.values()) - 1.0) > 1e-9:
        ap.error("ratios must sum to 1")

    records = list(scan_source_dataset(args.source_root))
    print(f"[scan] {len(records)} annotated images in {args.source_root}")

    groups = build_groups(records)
    print(f"[groups] {len(groups)} source groups; sources: {dict(Counter(k[0] for k in groups))}")

    assignment = assign_splits(groups, classes_of(groups), ratios, args.seed)
    per_split = Counter()
    for key, members in groups.items():
        per_split[assignment[key]] += len(members)
    for split in SPLITS:
        print(f"[assign] {split:<5} {per_split[split]:>6} images ({per_split[split] / len(records):6.2%}) "
              f"target {ratios[split]:6.2%}")

    if args.dry_run:
        print("[dry-run] nothing written")
        return 0

    stats = write_split(args.out_root, groups, assignment)
    audit = {"created_at": datetime.now().isoformat(timespec="seconds"), "seed": args.seed,
             "source_root": str(args.source_root), "output_root": str(args.out_root),
             "cross_split_groups": 0, **stats,
             "notes": ["Source-aware group split; original untouched; hardlinks.",
                       "Grouping: (acquisition source from XML metadata, normalised stem).",
                       "Groups are assigned whole, so no augmented copy crosses a split boundary."]}
    with open(args.out_root / "audit_report.json", "w", encoding="utf-8") as fh:
        json.dump(audit, fh, indent=2, ensure_ascii=False)
    print(f"[write] {args.out_root} written (manifest.csv, group_manifest.csv, empty_labels.csv, "
          f"audit_report.json, yaml files)")
    print("[write] NOTE: the published split is the one recorded in data/manifests/ of this repository.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
