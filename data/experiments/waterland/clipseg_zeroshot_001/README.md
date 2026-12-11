# CLIPSeg zero-shot R04 evaluation

Run from the repository root with Python 3.12 and the versions in [config.json](config.json). Install the CPU PyTorch wheel from the PyTorch CPU index and the remaining dependencies from PyPI in an independent environment. Windows requires the Visual C++ runtime accessible to PyTorch. This run used a project-local Conda Forge runtime via PATH. The environment and model cache are under the existing ignored `.cache` directory.

```powershell
.cache/clipseg-env/Scripts/python.exe -B data/experiments/waterland/clipseg_zeroshot_001/run.py
```

The Hugging Face revision is pinned by the saved config. The frozen CPU model processed one RGB tile at a time. The fixed prompt was “water on a historical nautical chart”. The official processor resized inputs to 352 × 352. The script bilinearly resized the logits back to 256 × 256, then applied sigmoid. Scores of 0.5 and above became water. The water-vs-rest rule assigns lower scores to land by definition. Manual masks were read after prediction, and tile placement used the original narrows_v1 manifest. Outputs preserve seams and errors.

The original R01/R02 training, R03 validation and R04 test split was preserved. R03 was skipped for this supplemental run. No prompts, thresholds or postprocessing were selected on R04. Masks use 0 for water, 1 for land and 255 for ignore. The original evaluator excludes 255. IoU uses the pooled confusion matrix. The matrix computed from the assembled region matched the sum of the nine tile matrices.

CLIPSeg used no project training labels. U-Net was trained on the project's training labels. This exploratory comparison pairs a task-trained U-Net with an off-the-shelf pretrained text-prompted model. R04 was previously used in project analysis. IoU measures overlap. Shoreline distance and registration accuracy require separate evaluation.

[Metrics](metrics.json) include pixel counts and timing. The nine-tile inference took 7.57 seconds on CPU, plus 16.38 seconds for model lookup and loading, including download as needed. Water IoU was 1.47% and Mean IoU was 29.10%, below both existing methods. CLIPSeg recovered 3,779 of 176,844 labelled water pixels and marked 80,500 land pixels as water.

`water_score.npy` preserves float32 scores. The 16-bit PNG encodes the same scores rounded to the nearest multiple of 1/65535. `prediction_ids.png` stores the binary labels. The error map uses red for disagreement, pale green for agreement and grey for ignore. The overlay blends the chart and the class colors. [Manual labels and prediction](labels_vs_clipseg.png) show the same R04 extent.

[Official CLIPSeg documentation](https://huggingface.co/docs/transformers/model_doc/clipseg) · [Lüddecke and Ecker, CVPR 2022](https://arxiv.org/abs/2112.10003)
