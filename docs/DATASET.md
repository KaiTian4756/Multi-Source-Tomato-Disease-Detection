# Dataset — `TomatoIIT_group_split_v5`

## 1. Summary

| Property | Value |
|---|---|
| Images | **22,536** (18,036 train / 2,258 val / 2,242 test) |
| Source groups | **2,949** (a group = one source photograph and all its augmented/copied variants) |
| Groups crossing splits | **0** |
| Classes | 15 (`nc=15`), class 14 = `TYLCV` |
| Instances | 21,124 in the test split |
| Empty-label (background) images | 109, retained on purpose |
| Image size on disk | ≈ 14.8 GB (jpg/JPG) |
| Labels | 99 MB (YOLO `*.txt`) | 
| Annotations | 102 MB (Pascal-VOC `*.xml`) |
| Manifests | 3 MB |
| Total payload | ≈ 15.0 GB |
| Grouping seed | 20260907 |
| Derived from | `TomatoIIT` (original, untouched; all files are hardlinks) |

The split was created because the original `TomatoIIT` release leaks: augmented copies of one source
photograph are spread over its `train`, `val` and `test` folders (for example
`IMG20220323081448.xml` sits in `…/train/pascal_voc` while `IMG20220323081448_aug1.xml` sits in
`…/val/pascal_voc`). Grouping by source and assigning whole groups fixes this by construction.

Layout:

```
TomatoIIT_group_split_v5/
├── images/{train,val,test}/            *.jpg, *.JPG
├── labels/{train,val,test}/            *.txt   (YOLO format)
├── annotations/{train,val,test}/       *.xml   (Pascal VOC, provenance)
├── manifest.csv                        per-image record (22,536 rows)
├── group_manifest.csv                  per-group record (2,949 rows)
├── audit_report.json                   census + invariants
├── empty_labels.csv                    the 109 background images
├── tomatoIIT_group_split.yaml          relative paths   (run from inside the directory)
├── tomatoIIT_group_split_container.yaml absolute container path
└── tomatoIIT_group_split_host.yaml      absolute host path
```

Training and evaluation always pointed at `tomatoIIT_group_split_container.yaml`; the other two are
convenience variants — **use the one that matches your filesystem and verify the absolute paths in it
before training**.

## 2. Distribution

**Adopted distribution — GitHub Release assets (Option B).** The full payload is published at
[`v1.0.0-dataset`](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection/releases/tag/v1.0.0-dataset)
in the repository
[`KaiTian4756/Multi-Source-Tomato-Disease-Detection`](https://github.com/KaiTian4756/Multi-Source-Tomato-Disease-Detection):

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

`fetch_dataset.sh` auto-detects the repository from `origin`; pass `--repo OWNER/NAME --tag TAG` if needed. The
regenerable `*.npy` disk caches are excluded (§3), and the chained-copy residue disclosed in `LIMITATIONS.md` §1 is
unchanged by this packaging.

The payload is ≈ 15 GB, which exceeds what a plain `git push` can carry (GitHub blocks files
> 100 MB and discourages repositories > 1 GB; the free Git LFS quota is 1 GB of storage plus 1 GB of
monthly bandwidth). Images are therefore **not** committed to this repository. Three workable
options, in the order recommended for a journal revision:

### Option A — Zenodo (recommended for the paper)

Zenodo accepts a single ≈ 15 GB archive, mints a **DOI** (citable in the Data Availability
statement and in the reviewer response), and does not require reviewers to install anything.

```bash
# on the machine that holds the data
bash scripts/pack_dataset.sh /path/to/TomatoIIT_group_split_v5 ./dataset_upload
# -> dataset_upload/tomatoIIT_group_split_v5.tar   (uncompressed: the images are already JPEG)
#    dataset_upload/SHA256SUMS.images.txt          (ship this with the data)
#    dataset_upload/FILELIST.txt, METADATA.txt
# upload the .tar through the Zenodo web interface, then record the DOI in CITATION.cff and DATASET.md
```

### Option B — GitHub Release assets (ADOPTED; keeps everything on GitHub)

Release assets allow 2 GB per file, so the archive is split into fixed-size volumes. The release linked above already
exists; the command below documents how it was produced and is not needed by consumers. The repository
stays small; the data lives under *Releases → v1.0.0-dataset*.

```bash
bash scripts/pack_dataset.sh /path/to/TomatoIIT_group_split_v5 ./dataset_upload 2000   # 2000 MB volumes
gh release create v1.0.0-dataset ./dataset_upload/tomatoIIT_group_split_v5.tar.part-* \
   ./dataset_upload/SHA256SUMS.images.txt ./dataset_upload/FILELIST.txt \
   ./dataset_upload/METADATA.txt \
   -t "TomatoIIT_group_split_v5 (group-split dataset)"
```

Consumers then run:

```bash
bash scripts/fetch_dataset.sh /path/to/datasets            # downloads the release, joins and verifies
bash scripts/verify_dataset.sh /path/to/datasets/TomatoIIT_group_split_v5
```

### Option C — Git LFS / Hugging Face Datasets

*Git LFS* is convenient for developers but 15 GB requires a paid data pack (free tier: 1 GB).
*Hugging Face Datasets* hosts image datasets of this size on the free tier and gives a simple
`load_dataset` path; it is the practical choice if the data is also meant to be reused by other
researchers rather than only audited for this paper.

```bash
# Hugging Face
pip install huggingface_hub
huggingface-cli upload <user>/tomatoiit-group-split-v5 ./TomatoIIT_group_split_v5 --repo-type dataset
```

Whichever option is used, **quote the DOI or release URL in the paper's Data Availability
statement**, and ship `SHA256SUMS.images.txt` alongside the data so a reviewer can verify that the
copy they downloaded is the copy that produced the reported numbers
(`sha256sum -c SHA256SUMS.images.txt`).

## 3. ⚠️ Do not package the `*.npy` files

Any directory that has been trained on with `cache='disk'` contains one regenerable
`*.npy` cache file per image, written **next to the image** by
`ultralytics/data/dataset.py` (`Path(image).with_suffix(".npy")`):

* in the reference working copy these were `18,036` `.npy` files in `images/train/` and `2,258` in
  `images/val/`, totalling **≈ 137 GB** — i.e. 90 % of the dataset directory;
* `images/test/` had none, because the test split is only ever evaluated, never trained on;
* they are a copy of the decoded image and are **not used** by the model when they are absent;
  ultralytics regenerates them on the next training run (which costs a few minutes).

`scripts/pack_dataset.sh` excludes `*.npy` and any other cache artefact. If you need the space back on
the training machine, they can be deleted with
`find <dataset_root> -name '*.npy' -delete` **after** the training queue has finished — deleting them
while a run with `cache='disk'` is pending only forces a regeneration.

## 4. Known limitations of the data

* **Class ↔ acquisition-domain confounding is reduced but not eliminated.** Acquisition source is
  recorded per image in `manifest.csv`, so a reviewer can now condition on it, but several classes
  still originate mostly from one source.
* **Rare classes.** `TSM` and `TTS` have only 7 instances each in the test split, so their per-class AP
  is unstable and should not be used for ranking (see `LIMITATIONS.md`).
* **Background images.** The 109 images without objects were confirmed as legitimate background
  scenes and intentionally kept in all splits; they are listed in `empty_labels.csv`.
