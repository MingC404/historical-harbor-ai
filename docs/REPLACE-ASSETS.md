# Results to connect later

The presentation site is a dependency-free static directory. Edit `content.js` for narrative, image paths, result states and U-Net metric cards. `site-data.js` is generated from existing project artifacts by `npm run build`.

| Slot in `content.js` | Current state | Replace with |
| --- | --- | --- |
| `results.nova` | Pending / xxxxx | A reviewed Nova suggestion summary; no live API integration |
| `results.registered` | Pending | A reviewed, shared-extent comparison image; do not add swipe until both layers are genuinely aligned |
| `results.labels` | Pending | A manually reviewed land–water label image |
| `results.prediction` | Pending | A real exported U-Net prediction image |
| `modelMetrics` | Pending / xxxxx | Water, land and mean IoU from the held-out spatial regions |
| `results.colab` | Pending | An exported training/run summary image and a description of its run |
| `results.fortPosition` | Pending | A modern-reference position display with uncertainty |
| `results.boundaries` | Pending | Reviewed historical and modern boundary comparison |
| `results.measurements` | Pending | Shoreline difference measurements with definitions and units |
| `results.uncertainty` | Pending | A registration uncertainty assessment, distinct from model sensitivity |

For image results: put the file in `docs/assets/`, set `src` to `assets/your-file.jpg`, write meaningful `alt` text, and set `status` to `available`. Unavailable or missing images show a complete placeholder. Do not label planned or simulated values as completed results.

`npm run build` copies only the explicitly listed current research assets; it does not clear `docs/assets/`. New result files therefore remain in place. If experiment source filenames change, update the asset map in `scripts/build-site.mjs`.

The four point panels use the existing CSV and historical/modern context windows. Marker positions are derived only for display. No coordinates, image registration or model fitting are recomputed by the site build.

The full historical chart and local modern harbor overview are available. The latter is a bounded Esri World Imagery export; its source, unknown acquisition dates, attribution and exact bounds are in `assets/modern-harbor-overview.json`. The cycling comparison remains approximate, not registered. The actual registered-view slot remains Pending.

## U-Net analysis interfaces

Edit `HARBOR_CONTENT.unetResults` in `content.js`. Keep status `pending` until a real export is available. Set status to `available` after supplying the matching data:

- `loss`: `src`, `alt`, `caption` for an exported training/validation loss figure. Do not draw illustrative curves.
- `iou`: `rows` with `{method, water, land, mean}` for the baseline and U-Net evaluated on the same held-out test regions. Scores must be actual IoU values with their reported convention explained in `caption`.
- `test`: `manual`, `prediction`, `errorMap`, each an asset object `{src, alt}`, using the identical held-out region, crop and pixel geometry. Describe the error-map color key in the asset/caption.

The result-group buttons and sticky analysis frame are already implemented; replacing data does not require restructuring the page. Pending states contain no fake curves, tables or scores.

Segmentation masks must match the fixed Narrows window, crop and pixel geometry. Do not resize masks independently to force agreement. Fold charts continue to use existing CSV rows without refitting. Complete missing Chiang bibliography fields only from verified material in `sourceGroups`, which is rendered in the final story section.
