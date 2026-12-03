"""Inference service (self-contained: no imports from other project files).
Run from the ai folder:  uvicorn service.app:app --port 8000
Test: open http://localhost:8000/docs and upload an image to /predict.

Image size is read from the ONNX model input shape, so it always matches the model.
classes.json may be a list, a dict {"0": "name"}, or {"classes": [...], "img_size": 200}."""
import io
import json
import os
import time

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, UploadFile
from PIL import Image

MODEL_PATH = os.environ.get("MODEL_PATH", "models/neu_mobilenetv2.onnx")
CLASSES_PATH = os.environ.get("CLASSES_PATH", "models/classes.json")

# ImageNet normalization (assumption: same as training; change here if the Colab cell differs)
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)


def load_classes(path):
    with open(path, encoding="utf-8") as f:
        meta = json.load(f)
    if isinstance(meta, dict) and "classes" in meta:
        meta = meta["classes"]
    if isinstance(meta, dict):                      # {"0": "crazing", ...}
        meta = [meta[k] for k in sorted(meta, key=int)]
    return list(meta)


CLASSES = load_classes(CLASSES_PATH)
session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
_inp = session.get_inputs()[0]
input_name = _inp.name
IMG_SIZE = _inp.shape[2] if isinstance(_inp.shape[2], int) else 224
app = FastAPI(title="PQ-EdgeOps inference")


def prep(img: Image.Image) -> np.ndarray:
    img = img.convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    x = np.transpose(np.asarray(img, dtype=np.float32) / 255.0, (2, 0, 1))
    return ((x - MEAN) / STD)[np.newaxis].astype(np.float32)


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_PATH, "classes": len(CLASSES), "img_size": IMG_SIZE}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    x = prep(Image.open(io.BytesIO(await file.read())))
    t0 = time.perf_counter()
    logits = session.run(None, {input_name: x})[0][0]
    ms = (time.perf_counter() - t0) * 1000
    p = np.exp(logits - logits.max())
    p /= p.sum()
    i = int(p.argmax())
    return {"defect": CLASSES[i], "confidence": round(float(p[i]), 4), "latency_ms": round(ms, 2)}
