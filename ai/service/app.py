"""Inference service. Run from the ai folder:  py -m uvicorn service.app:app --port 8000
Test: open http://localhost:8000/docs and upload an image to /predict."""
import io
import json
import os
import sys
import time

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, UploadFile
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from preprocess import to_tensor  # noqa: E402

MODEL_PATH = os.environ.get("MODEL_PATH", "models/neu_mobilenetv2.onnx")
CLASSES_PATH = os.environ.get("CLASSES_PATH", "models/classes.json")

with open(CLASSES_PATH, encoding="utf-8") as f:
    _data = json.load(f)
if isinstance(_data, dict) and "classes" in _data:
    CLASSES = _data["classes"]
elif isinstance(_data, dict):
    CLASSES = [_data[k] for k in sorted(_data, key=int)]
else:
    CLASSES = _data

session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name
app = FastAPI(title="PQ-EdgeOps inference")


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_PATH, "classes": len(CLASSES)}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img = Image.open(io.BytesIO(await file.read()))
    x = to_tensor(img)
    t0 = time.perf_counter()
    logits = session.run(None, {input_name: x})[0][0]
    ms = (time.perf_counter() - t0) * 1000
    p = np.exp(logits - logits.max())
    p /= p.sum()
    i = int(p.argmax())
    return {"defect": CLASSES[i], "confidence": round(float(p[i]), 4), "latency_ms": round(ms, 2)}
