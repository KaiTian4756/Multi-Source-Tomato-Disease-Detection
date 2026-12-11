# Dataset — `TomatoIIT_group_split_v5`

## 1. Summary

| Property | Value |
|---|---|
| Processed images | 22,536 (18,036 train / 2,258 val / 2,242 test) |
| Source-image groups | 2,949 (871 in-house, 282 Internet, 1,796 Tomato-Village); no identified group crosses a split |
| Annotated bounding boxes | 206,840 (28,128 before offline augmentation) |
| Categories | 15 (`nc=15`; class 14 = TYLCV) |
| Empty-label background images | 109, retained on purpose |
| Payload | 15,002,880,000 B |
| Grouping seed | 20260907 |

The split is derived from three sources: an in-house collection, Internet plant-disease repositories and the Tomato-Village detection dataset. Images and labels are grouped by acquisition source and normalized filename stem before whole groups are allocated to train/val/test. The original TomatoIIT directory was not modified.

Layout of the published payload:

```
TomatoIIT_group_split_v5/
├── images/{train,val,test}/        *.jpg, *.JPG
├── labels/{train,val,test}/        YOLO *.txt
├── annotations/{train,val,test}/   Pascal-VOC *.xml
├── manifests/
│   ├── manifest.csv                per-image assignment (22,536 rows)
│   ├── group_manifest.csv          per-group assignment (2,949 rows)
│   ├── audit_report.json           split and class census
│   └── empty_labels.csv            the 109 background images
├── tomatoIIT_group_split.yaml      relative paths
├── tomatoIIT_group_split_container.yaml   absolute container path (used for training)
└── tomatoIIT_group_split_host.yaml         absolute host path
```

Training and evaluation use `tomatoIIT_group_split_container.yaml`; verify the absolute path before training. The per-image and per-group assignments are also shipped in this repository (`data/manifests/`), so the split can be verified without downloading the images.

## 2. Distribution

The images are published as assets in the [`v1.0.0-dataset` Release](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset):

| Asset | Size / content |
|---|---|
| `tomatoIIT_group_split_v5.tar.part-00 … part-07` | 7 × 2,097,152,000 B + 322,816,000 B = 15,002,880,000 B |
| `SHA256SUMS.images.txt` | 67,608 SHA-256 entries (images + labels + annotations) |
| `FILELIST.txt` | 67,608 relative paths with byte sizes |
| `METADATA.txt` | split census from `manifests/audit_report.json` |

One-step download, reassembly and verification:

```bash
git clone https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection.git
cd Multi-Source-Tomato-Disease-Detection
bash scripts/fetch_dataset.sh /path/to/datasets
```

`fetch_dataset.sh` derives the repository from `origin`; pass `--repo OWNER/NAME --tag TAG` when running outside a clone. To regenerate the archive from a local copy:

```bash
bash scripts/pack_dataset.sh /path/to/TomatoIIT_group_split_v5 ./dataset_upload 2000
```

## 3. Disk caches are not published

Training with `cache='disk'` writes one regenerable `.npy` file beside each image. In the reference copy these were 18,036 train and 2,258 val caches (≈137 GB, 90 % of the directory); the test split had none. They are excluded from the archive and are regenerated automatically on the next training run. `scripts/pack_dataset.sh` enforces this exclusion.

## 4. Verification and known data issues

```bash
python data/make_group_split.py --validate-manifest data/manifests/manifest.csv
python data/check_residual_duplicates.py data/manifests/manifest.csv
bash scripts/verify_dataset.sh /path/to/datasets/TomatoIIT_group_split_v5 SHA256SUMS.images.txt
```

The grouping rule is reproduced for 22,536/22,536 images with zero cross-split groups. Two caveats remain:

* **Chained copy markers.** Only one `- 副本` marker is removed per filename. A perceptual-hash audit identified 21 of 2,242 test images (0.94 %) with near-duplicate copies in training; details are in `data/manifests/residual_duplicate_audit.csv`. Full visual deduplication is future work.
* **Class–source confounding.** Several categories originate mostly from one source. The acquisition source is recorded per image, but no leave-one-source-out evaluation was performed.

The 109 empty-label images are legitimate background scenes and were retained in all splits after manual review.
