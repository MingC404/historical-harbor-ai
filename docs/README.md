# Finding a Lost Fort — presentation site

Dependency-free HTML, CSS and JavaScript. Open `index.html` directly, or use the local HTTP preview from the repository root:

```powershell
npm run build
npm run check
npm run preview
```

The default preview address is `http://127.0.0.1:5173/`. If that port is already occupied, set another port:

```powershell
$env:PORT = '5177'
npm run preview
```

The build only copies a small, explicit set of existing display assets and reads existing point/diagnostic outputs. It does not access `data/raw`, execute registration, recompute LOOCV or train a model. There are no npm dependencies to install, external fonts, remote map tiles, live Nova requests or API keys.

## GitHub Pages

This directory is ready for a project site under a repository URL. When you decide to publish, configure GitHub Pages to use the desired branch and `/docs` folder. The site uses relative paths and includes `.nojekyll`. This task does not commit, push or change hosting settings.

## Editing and connecting results

- `content.js`: English narrative, chapter names, display assets and result states.
- `site-data.js`: generated existing-point and diagnostic values; regenerate with `npm run build` after an intentional source update.
- `styles.css`: layout, typography, responsive behavior and reduced-motion rules.
- `app.js`: rendering, point tabs, crossfade playback, scroll states and CSV-based SVG charts.
- [REPLACE-ASSETS.md](REPLACE-ASSETS.md): short checklist for the remaining result slots.
- `asset-provenance.json`: local-source paths for the packaged current artifacts.

The point viewer retains the existing recorded display markers. The full-chart comparison crossfades to a locally saved Esri World Imagery harbor export; the display is explicitly approximate and does not establish accurate harbor-wide registration. Its provenance, exact export extent and attribution are in `assets/modern-harbor-overview.json`. NYC OTI 2024 imagery remains the point-view analysis reference. The Esri mosaic acquisition years are unknown.

How alignment works and How stable is the alignment are separate consecutive sections. The six-stage teaching animation uses invented non-collinear points and pre-authored transforms, ending with an illustrative all-four least-squares fit with remaining residuals. SVG diagnostics display all existing CSV rows without refitting or averaging parameters. The original diagnostic remains in collapsed Methods. The final four-point fit has no extra independent check point.

The final story scene contains grouped Sources and methods, configured in `content.js` as `sourceGroups`; there is no separate HTML reader page. Missing citation details remain pending. Three U-Net handoff slots in `unetResults` accept real loss plots, baseline/U-Net test IoU rows, and paired test-region labels/prediction/error maps.

## Validation

The layout takes inspiration from the user-provided [MUSA final-project reference](https://cyber-hbliu.github.io/musa650-finalproject/): a visual-first desktop split, pinned imagery and scroll-led graphic changes. No text, imagery or datasets from that reference are included here.

Design reference: the user-provided [MUSA650 final-project page](https://cyber-hbliu.github.io/musa650-finalproject/) informed the roughly 60/40 visual/narrative balance and scroll-driven visual changes. Its text, data, images and code were not copied.

`npm run check` verifies JavaScript syntax, chapters, point fields, display assets, marker bounds, metric states and project-site entry paths. The optional `node scripts/browser-check.mjs` (run from the repository root, with the preview serving) uses installed Windows Edge to check desktop/mobile layouts and interactions; it does not download a browser. Its QA output lives in the ignored `.cache/site-qa/` directory. The browser check currently targets the default preview port.

Browser checks include the downloaded overview, the final illustrative fit, slender diagnostic bars and bounded tooltips, all result placeholders, reduced motion, mobile layout and continuous down/up scrolling. QA artifacts live in ignored `.cache/site-qa/`.

The later affine result view uses `harbor-common-historical.png` and `harbor-common-modern.jpg`, with identical geographic bounds and pixel grids. `scripts/render-harbor-comparison.py` renders the historical display from the saved all-four affine coefficients, without fitting, averaging folds, moving points or shoreline adjustments. `assets/harbor-common-frame.json` records the exact frame and sampling convention. Original images and experiment outputs remain unchanged. `node scripts/check-harbor-comparison.mjs` observes a full natural animation cycle and saves historical/half/modern frames for visual inspection.

The desktop story now uses one persistent `#visual-stage` beside `#story-flow`, with reserved title, controls, media and caption areas. Chapters toggle existing panes inside it. The harbor pair is drawn into one shared SVG viewport: scroll progress changes only a bottom-up clip mask, and reverse scroll restores the historical view. There is no timed map loop or Pause control. Four GCP paragraphs drive point selection; buttons remain available. Mobile reparents the same panes inline with no sticky scenes. `node scripts/browser-check.mjs` checks stage/frame bounds across sections, continuous down/up scrolling, reversible masks, point buttons and responsive reparenting.

The before-alignment scene now uses an unwarped original-chart crop with presentation-only uniform scale and translation (`historical-unwarped-display.json`). It does not reuse the affine there. The saved affine historical/modern assets are retained and shown later with an opacity control and the existing all-four symbol estimate. `pointLabels` maps dataset IDs to P1-P4 without changing source records. The method scene has a formula step with linked pair/equation selection, followed by the existing illustrative LOOCV animation. `node scripts/check-story-revision.mjs` checks this distinction and result reuse.
