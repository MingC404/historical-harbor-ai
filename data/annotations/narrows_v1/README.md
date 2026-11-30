# Original-pixel annotation pilot

See [the Chinese annotation guide](../../../notes/annotation_guide_zh.md).

- Source: LOC item 2004629241, 1845; original JP2 10583 x 7546.
- Four manually selected, complete 768 x 768 shoreline regions; **no georeferencing** or modern shoreline label transfer.
- Fixed train/validation/test assignment in `regions.json`, before non-overlapping 256-pixel tiling.
- 2 / 1 / 1 spatial regions; 18 / 9 / 9 tiles. Minimum cross-split edge gap 332 original pixels, required 256.
- Coordinates are original raster edges `[left, top, right, bottom)`, x right, y down. No resampling of region PNGs.
- `annotations/*.json`: editable Labelme polygon sources, initially empty and not reviewed.
- `masks/*.png`: uint8 water=0, land=1, ignore/unlabelled=255. Initially ALL 255.
- `manifest.json`, `tiles.csv`: provenance, dimensions, source ranges, split, hashes and tile lineage.
- `region_overview.png`, `region_contact_sheet.png`: region context only; not labels.
- `tiles/`: regenerable, ignored by Git. Run `python scripts/convert_labelme_masks.py` from the repository root.
- `readiness.json`: preflight status, NOT model evaluation. Training has not run.

Never random-split tiles or interpret 36 tiles as 36 independent spatial samples. No human labels, loss curves, model weights or IoU results are claimed by this checkpoint.
