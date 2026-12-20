"""Measure the accuracy of an ONNX model on a folder of labelled images.

Usage (from the ai folder):
  python eval_onnx.py <images_folder> [model.onnx] [classes.json]

The label of each image comes from its sub-folder name (crazing/xxx.jpg) or, for a flat
folder, from the file name (patches_185.jpg -> patches, rolled-in_scale_12.jpg -> rolled-in_scale).
Use TEST images only (never images used for training or for int8 calibration).
"""
import glob
import json
import os
import sys

import numpy as np
import onnxruntime as ort
from PIL import Image

from preprocess import to_tensor

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".bmp")


def label_of(path, classes):
    """Return the class name of an image path, or None if it is not one of `classes`."""
    parent = os.path.basename(os.path.dirname(path))
    if parent in classes:
        return parent
    name = os.path.splitext(os.path.basename(path))[0]
    prefix = name.rsplit("_", 1)[0]
    return prefix if prefix in classes else None


def evaluate(model_path, classes, paths):
    """Return (accuracy, per_class) where per_class maps name -> (correct, total)."""
    sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0]
    size = inp.shape[2] if isinstance(inp.shape[2], int) else 224
    per_class = {c: [0, 0] for c in classes}
    for p in paths:
        truth = label_of(p, classes)
        if truth is None:
            continue
        x = to_tensor(Image.open(p), size)
        pred = classes[int(np.argmax(sess.run(None, {inp.name: x})[0][0]))]
        per_class[truth][1] += 1
        per_class[truth][0] += int(pred == truth)
    total = sum(t for _, t in per_class.values())
    correct = sum(c for c, _ in per_class.values())
    acc = correct / total if total else 0.0
    return acc, {k: tuple(v) for k, v in per_class.items()}


def main():
    folder = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "models/neu_mobilenetv2.onnx"
    classes_path = sys.argv[3] if len(sys.argv) > 3 else "models/classes.json"
    with open(classes_path, encoding="utf-8") as f:
        meta = json.load(f)
    classes = meta["classes"] if isinstance(meta, dict) else meta
    paths = sorted(p for p in glob.glob(os.path.join(folder, "**", "*.*"), recursive=True)
                   if p.lower().endswith(IMAGE_EXTS))
    acc, per_class = evaluate(model, classes, paths)
    n = sum(t for _, t in per_class.values())
    print(f"model: {model} | images: {n}")
    for name, (c, t) in per_class.items():
        print(f"  {name:16s} {c}/{t}")
    print(f"accuracy: {acc * 100:.2f}%")


if __name__ == "__main__":
    main()
