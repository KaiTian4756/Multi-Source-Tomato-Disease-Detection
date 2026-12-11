# TomatoIIT group split v5

This directory is a new, non-destructive split generated from the original TomatoIIT dataset. The original directory was not modified. Image, label, and XML files are hardlinks to the original files.

- Source groups are keyed by source metadata plus a normalized stem. Normalization removes `_augN`, terminal `_0`–`_6`, and one copy marker. Chained copy markers leave a small residual near-duplicate rate (0.94 % of test images); see `data/manifests/residual_duplicate_audit.csv` and `docs/LIMITATIONS.md`.
- A source group is assigned to exactly one of train, val, or test.
- Target ratio is 80/10/10; actual counts are recorded in `audit_report.json`.
- `manifest.csv` records every image and its original/new split.
- `group_manifest.csv` records group-level assignments.
- `empty_labels.csv` lists 109 XML/TXT pairs with no objects; these are retained and must be reviewed before training.
- `tomatoIIT_group_split.yaml` uses the corrected class name `TYLCV` for class 14 and relative paths.

User confirmation: all 109 empty-label images are legitimate background images and are intentionally retained in all splits.
