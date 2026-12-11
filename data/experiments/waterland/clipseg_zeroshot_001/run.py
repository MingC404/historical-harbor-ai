"""Frozen text-prompt experiment on the original R04 test tiles."""
import os
import platform
import sys
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from PIL import Image, ImageDraw
from huggingface_hub import HfApi
from transformers import CLIPSegForImageSegmentation, CLIPSegProcessor

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from waterland_data import (LABELS, colorize, confusion_matrix, iou_from_confusion,
                            load_rows, read_json, sha256, write_csv, write_json)

OUT = Path(__file__).resolve().parent
PACKAGE = ROOT / "data/annotations/narrows_v1"
MODEL = "CIDAS/clipseg-rd64-refined"
PROMPT = "water on a historical nautical chart"
THRESHOLD = 0.5
REGION = "R04_test"
TILE = 256
SIZE = 768
CACHE = ROOT / ".cache/clipseg-hub"


def counts(matrix):
    return {label: {"tp": int(matrix[i, i]), "fp": int(matrix[1-i, i]),
                    "fn": int(matrix[i, 1-i])}
            for i, label in enumerate(("water", "land"))}


def infer(rows, processor, model):
    scores = np.full((SIZE, SIZE), np.nan, dtype=np.float32)
    seconds = 0.0
    with torch.inference_mode():
        for row in rows:
            path = PACKAGE / row["image"]
            if sha256(path) != row["image_sha256"]:
                raise ValueError(f"Tile hash differs: {path}")
            with Image.open(path) as source:
                image = source.convert("RGB")
            if image.size != (TILE, TILE):
                raise ValueError(f"Unexpected tile size: {path}")
            x, y = int(row["region_x"]), int(row["region_y"])
            block = scores[y:y+TILE, x:x+TILE]
            if block.shape != (TILE, TILE) or np.isfinite(block).any():
                raise ValueError(f"Invalid placement: {path}")
            start = perf_counter()
            inputs = processor(text=[PROMPT], images=[image], padding=True, return_tensors="pt")
            logits = model(**inputs).logits
            logits = logits.reshape(1, 1, *logits.shape[-2:])
            resized = torch.nn.functional.interpolate(logits, (TILE, TILE), mode="bilinear",
                                                      align_corners=False)
            block[:] = resized.sigmoid()[0, 0].numpy()
            seconds += perf_counter() - start
    if not np.isfinite(scores).all():
        raise ValueError("Missing tiles or nonfinite scores")
    return scores, seconds


def main():
    manifest = read_json(PACKAGE / "manifest.json")
    region, = [r for r in manifest["regions"] if r["split"] == "test"]
    rows = [r for r in load_rows(PACKAGE) if r["split"] == "test"]
    if (manifest["labels"] != LABELS or manifest["tile_size"] != TILE
            or (region["id"], region["height"], region["width"]) != (REGION, SIZE, SIZE)
            or len(rows) != 9 or any(row["region_id"] != REGION for row in rows)):
        raise ValueError("Unexpected test split")
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.set_num_interop_threads(1)
    start = perf_counter()
    config_path = OUT / "config.json"
    revision = (read_json(config_path)["model_revision"] if config_path.exists()
                else HfApi().model_info(MODEL).sha)
    print(f"Loading {MODEL} at {revision}", flush=True)
    processor = CLIPSegProcessor.from_pretrained(MODEL, revision=revision, cache_dir=CACHE,
                                                 use_fast=False)
    model = CLIPSegForImageSegmentation.from_pretrained(
        MODEL, revision=revision, cache_dir=CACHE).to("cpu").eval()
    setup_seconds = perf_counter() - start
    config = dict(model=MODEL, model_revision=revision, prompt=PROMPT, threshold=THRESHOLD,
                  rule="score >= 0.5 is water (0); otherwise land (1)",
                  package="narrows_v1", split={"train": ["R01", "R02"], "validation": ["R03"],
                  "test": ["R04"]}, labels=LABELS, tile_size=TILE, batch_size=1,
                  device="cpu", processor=processor.image_processor.to_dict(),
                  interpolation={"input": "logits", "mode": "bilinear",
                                 "align_corners": False, "output_size": [TILE, TILE]},
                  cpu_threads=torch.get_num_threads(),
                  cpu=os.environ.get("PROCESSOR_IDENTIFIER", platform.machine()),
                  python=platform.python_version(),
                  dependencies={name: version(name) for name in (
                      "torch", "transformers", "huggingface-hub", "numpy", "pillow", "tokenizers",
                      "safetensors")})
    write_json(config_path, config)
    scores, seconds = infer(rows, processor, model)
    prediction = (scores < THRESHOLD).astype(np.uint8)
    chart = Image.open(PACKAGE / region["image"]).convert("RGB")
    target = np.asarray(Image.open(PACKAGE / region["mask"]))
    if chart.size != (SIZE, SIZE) or target.shape != prediction.shape:
        raise ValueError("Region dimensions differ")
    tile_total = np.zeros((2, 2), dtype=np.int64)
    for row in rows:
        x, y = int(row["region_x"]), int(row["region_y"])
        area = np.s_[y:y+TILE, x:x+TILE]
        mask_path = PACKAGE / row["mask"]
        tile_target = np.asarray(Image.open(mask_path))
        tile_chart = Image.open(PACKAGE / row["image"]).convert("RGB")
        if (not np.array_equal(tile_target, target[area])
                or not np.array_equal(tile_chart, np.asarray(chart)[area])):
            raise ValueError(f"Tile-to-region alignment differs: {row['tile_id']}")
        tile_total += confusion_matrix(tile_target, prediction[area])
    matrix = confusion_matrix(target, prediction)
    np.testing.assert_array_equal(tile_total, matrix)
    existing = read_json(ROOT / "docs/assets/waterland_run/test_metrics.json")
    for item in existing["regions"]:
        np.testing.assert_array_equal(matrix.sum(axis=1),
                                      np.asarray(item["confusion_matrix"]).sum(axis=1))
        if item["region_id"] != REGION:
            raise ValueError("Existing evaluation region differs")
    metrics = {**iou_from_confusion(matrix), "counts": counts(matrix), "region": REGION,
               "matrix_order": ["water", "land"], "matrix_axes": ["label", "prediction"],
               "ignore_pixels": int(np.count_nonzero(target == 255)),
               "predicted_pixels": dict(water=int((prediction == 0).sum()),
                                        land=int((prediction == 1).sum())),
               "timing": {"inference_seconds": seconds, "setup_seconds": setup_seconds,
                          "inference_scope": "processor, forward, resize, sigmoid and score copy"}}
    comparison = []
    for name, values in [("RGB baseline", existing["metrics"]["baseline"]),
                         ("U-Net", existing["metrics"]["unet"]), ("CLIPSeg", metrics)]:
        comparison.append({"method": name, **{k: values[k] for k in (
            "water", "land", "mean", "valid_pixels")}})
    write_csv(OUT / "comparison.csv", comparison)
    np.save(OUT / "water_score.npy", scores)
    Image.fromarray(np.rint(scores * 65535).astype(np.uint16)).save(OUT / "water_score.png")
    Image.fromarray(prediction).save(OUT / "prediction_ids.png")
    painted = colorize(prediction)
    painted.save(OUT / "prediction.png")
    Image.blend(chart, painted, 0.45).save(OUT / "overlay.png")
    errors = np.where(target == 255, 255, (prediction != target).astype(np.uint8))
    palette = np.full((256, 3), 170, dtype=np.uint8)
    palette[0], palette[1] = (221, 228, 219), (202, 60, 50)
    Image.fromarray(palette[errors]).save(OUT / "errors.png")
    panel = Image.new("RGB", (2 * SIZE, SIZE + 52), (245, 241, 229))
    draw = ImageDraw.Draw(panel)
    for i, (name, image) in enumerate([("R04 / Manual labels", colorize(target)),
                                      ("R04 / CLIPSeg prediction", painted)]):
        draw.text((i * SIZE + 14, 17), name + "   |   Blue: water   Ochre: land",
                  fill=(21, 44, 54), font_size=19)
        panel.paste(image, (i * SIZE, 52))
    panel.save(OUT / "labels_vs_clipseg.png")
    write_json(OUT / "metrics.json", metrics)
    print(metrics, flush=True)


if __name__ == "__main__":
    main()

