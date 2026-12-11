# Finding a Lost Fort

Ming Cao · MUSA 6950 — AI for Urban Sustainability

[Live scrollytelling site](https://mingc404.github.io/historical-harbor-ai/) · [Final report PDF](deliverables/report.pdf) · [Editable report DOCX](deliverables/report.docx) · [Presentation PDF](deliverables/finding_a_lost_fort_presentation.pdf)

This project examines where the Fort Lafayette symbol on an 1845 New York Harbor chart would fall in modern coordinates and how well three methods separate water from land on that chart. It completed an exploratory affine fit, tests of reference-point sensitivity, a local CPU segmentation experiment and a supplementary zero-shot CLIPSeg comparison. Quantitative shoreline change and a Nova experiment were outside the completed analysis.

## Data and sources

- The historical raster comes from the [Library of Congress 1845 chart](https://www.loc.gov/item/2004629241/), item 2004629241. The original local scan is expected at `data/raw/loc_2004629241_ct001258.jp2` and is excluded from Git.
- The modern point references use [NYC OTI’s NYC Orthos 2024](https://www.arcgis.com/home/item.html?id=423f15185bd04f8dad8d99fba736772f). [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e9a9f6a7f08febac2a9) provides regional context on the website. Exact asset provenance is recorded in [data/reference](data/reference) and [the web asset manifest](docs/asset-provenance.json).
- [narrows_v1](data/annotations/narrows_v1/README.md) contains four reviewed 768 × 768 polygon-labelled regions in original chart coordinates. Class IDs are 0 for water, 1 for land and 255 for ignore.

## Registration and fort estimate

Four approximate historical-to-modern correspondences define a first-order affine model in WGS 84 / UTM zone 18N. Each leave-one-out fold fits three pairs and checks the omitted pair. A separate ordinary least-squares (OLS) fit uses all four. Each transform projects the same historical symbol pixel, (3515, 2485).

- All-four OLS estimate: **40.61015° N, 74.03886° W**.
- LOOCV geodesic errors: **595.5, 1,141.2, 515.2 and 878.8 m**, in P1–P4 order.
- The four LOOCV fort projections span about **660 m**. This is sensitivity to the choice of reference points. The all-four fit residuals describe agreement at the points used to fit it.

See the [point table](data/narrows_trial_points.csv) and [saved affine diagnostics](data/diagnostics/affine_loocv).

## Water–land segmentation

R01/R02 are training, R03 is validation and R04 is test. The fixed spatial split yields 18/9/9 native 256 × 256 tiles. The 36 tiles share four spatial regions. An RGB logistic regression baseline uses train-fitted weights and validation-selected settings. The compact U-Net trained locally on CPU for 25 epochs using cross-entropy. Validation Mean IoU selected epoch 22. The frozen pretrained CLIPSeg model processed R04 with the single prompt “water on a historical nautical chart.” It used a water score threshold of 0.5, with lower scores assigned to land by the water-vs-rest rule.

| Method | Water IoU | Land IoU | Mean IoU |
| --- | ---: | ---: | ---: |
| RGB baseline | 42.37% | 75.08% | 58.72% |
| U-Net | 52.77% | 72.89% | 62.83% |
| CLIPSeg | 1.47% | 56.73% | 29.10% |

IoU pools 589,824 valid R04 pixels. Relative to the RGB baseline, U-Net improved Water IoU and Mean IoU, while Land IoU decreased slightly. CLIPSeg recovered 3,779 of 176,844 labelled water pixels. It used no project training labels and took 7.57 s for nine tiles on CPU, separate from model setup. Its comparison uses R04 after earlier project analysis.

See the [saved CPU run](data/experiments/waterland/run_cpu_001) and [CLIPSeg run](data/experiments/waterland/clipseg_zeroshot_001/README.md), including their configuration, timing, figures and metrics.

## Preview and reproduce

**Preview the existing results** from the repository root with Node.js:

```powershell
npm run check
npm run preview
```

Open [http://127.0.0.1:5173/](http://127.0.0.1:5173/). The site reads saved results from `docs/` and requires no Python, training or model download.

**Reproduction** uses local input files and separate environments. Install the dependencies in your selected environment before running these commands. The analysis scripts are independent of the web preview.

- **Affine and LOOCV.** In a separate checkout, place the original LOC JP2 at the path above, install `numpy`, `pyproj` and `matplotlib`, and run `python scripts/narrows_affine_loocv.py`. This script writes to its fixed diagnostics directory.
- **Native tiles and CPU training.** If the ignored `tiles/` directory is absent, run `python scripts/convert_labelme_masks.py` in a separate checkout with the reviewed annotation package present. It regenerates derived masks, manifests and tiles. Install the training dependencies in [requirements-colab.txt](requirements-colab.txt) with a CPU PyTorch build. From the repository root, use a fresh output directory:

  ```powershell
  python -c "import sys; sys.path.insert(0, 'scripts'); import torch; torch.set_num_threads(4); torch.set_num_interop_threads(1); from waterland_training import train_run; train_run('data/annotations/narrows_v1', 'data/experiments/waterland/reproduction_cpu', epochs=25, batch_size=4, lr=0.001, seed=42, device_name='cpu', epoch_budget_seconds=1800)"
  ```

- **CLIPSeg.** Use a separate environment with the versions in [config.json](data/experiments/waterland/clipseg_zeroshot_001/config.json). On Windows, PyTorch also needs the Visual C++ runtime. Use a separate checkout because the script writes into its own result directory. With the original tiles present, run `python -B data/experiments/waterland/clipseg_zeroshot_001/run.py` from the root. The model revision is pinned by the saved config. Initial use requires the Hugging Face weights, cached locally under `.cache/`.

The [Colab notebook](notebooks/waterland_pilot_colab.ipynb) is a reproducibility option. The recorded U-Net results were produced locally on CPU. Environments, credentials, generated tiles, model weights and the original scan stay outside Git.

## Key directories

| Directory | Contents |
| --- | --- |
| [docs/](docs) | Static scrollytelling, saved web assets and provenance |
| [data/annotations/narrows_v1/](data/annotations/narrows_v1) | Reviewed source polygons, masks, region geometry and manifests |
| [data/diagnostics/affine_loocv/](data/diagnostics/affine_loocv) | Affine coefficients, reference errors and fort locations |
| [data/experiments/waterland/](data/experiments/waterland) | Training logs, configurations, metrics and predictions |
| [scripts/](scripts) | Analysis, annotation and local website tooling |
| [deliverables/](deliverables) | Report and presentation screenshot PDF |

## Limitations

The four correspondences are approximate and geographically limited. Historical map generalization constrains alignment and shoreline interpretation. Segmentation was evaluated on one region of one chart, with errors along boundaries and at tile seams. The Fort Lafayette example in R01 comes from training data. IoU measures class overlap. It does not quantify shoreline distance or registration accuracy. Further work requires independently checked correspondences, more labelled charts, cross-map testing and a separate shoreline-distance evaluation.
