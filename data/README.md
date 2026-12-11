# `data/` — split manifests and the split-generation protocol

## What is here

| File | Content |
|---|---|
| `manifests/manifest.csv` | one row per image (22,536): `new_split, original_split, source, source_group, image, label, annotation, boxes, empty_label, class_counts` |
| `manifests/group_manifest.csv` | one row per source group (2,949): `source, source_group, new_split, image_count, box_count, class_counts` |
| `manifests/audit_report.json` | split/class census, seed, `cross_split_groups`, creation timestamp — the machine-readable audit trail |
| `manifests/empty_labels.csv` | the 109 XML/TXT pairs that contain no objects (confirmed legitimate background images, retained on purpose) |
| `residual_duplicate_audit.csv` | chained `- 副本` copies that still cross splits after filename-based grouping |
| `make_group_split.py` | protocol reconstruction of the split, with an offline self-verification mode |

The dataset itself contains 22,536 images and 206,840 annotated boxes; the image payload and its `SHA256SUMS.images.txt` are published in the [`v1.0.0-dataset` Release](../docs/DATASET.md).

The image files themselves are distributed separately — see `../docs/DATASET.md`.

## Verify the split without downloading any image

```bash
python make_group_split.py --validate-manifest manifests/manifest.csv
```

This re-derives the grouping rule from the manifest alone and asserts that

* every image maps to the recorded `source_group` (**22,536 / 22,536**),
* no group spans two splits (**0** cross-split groups),
* the group count matches the audit report (**2,949**),
* the split ratios are 80.03 / 10.02 / 9.95 %.

## The rule in one paragraph

A source group is keyed by `(acquisition source, normalised file stem)`. The acquisition source is
read from the Pascal-VOC XML metadata of each image (`internetdataug\…` → `internet`,
`inhouse\…` → `in-house`, folder `Tomato_Village_resized 640x640/…` → `Tomato-Village`). The
normalised stem removes the augmentation marker (`_augN`), a single-digit terminal frame index
(`_0`…`_6`) and **one** copy marker (`- 副本` / `- Copy`); note that only one copy marker is removed,
which is why the published split contains groups such as `Fig. 24_opta - 副本 - 副本`. Groups are
assigned whole to train / val / test, so no identified augmented copy of a source photograph crosses a split
boundary. Chained copy markers are handled only one level deep; a perceptual-hash audit found 21 test images
(0.94 %) with near-duplicates in training — see `residual_duplicate_audit.csv` and `docs/LIMITATIONS.md` §3.

`make_group_split.py` is a **protocol-level reconstruction**, not the original allocation program
(that script was not archived). The published assignment is authoritative and is what
`manifests/group_manifest.csv` records; replaying the reconstruction reproduces the published
assignment for 66.3 % of groups and, more importantly, satisfies the same invariants
(ratios 80.00 / 10.00 / 10.00, all 15 classes present in both val and test).
