"""Tests for the FastAPI inference service (ai/service/app.py)."""
import importlib.util
import io
import os
import pathlib

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
pytest.importorskip("onnxruntime")
pytest.importorskip("multipart")
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

AI = pathlib.Path(__file__).resolve().parents[1] / "ai"


@pytest.fixture(scope="module")
def client():
    os.environ["MODEL_PATH"] = str(AI / "models" / "neu_mobilenetv2_int8.onnx")
    os.environ["CLASSES_PATH"] = str(AI / "models" / "classes.json")
    spec = importlib.util.spec_from_file_location("pq_service_app", AI / "service" / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return TestClient(module.app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["classes"] == 6
    assert body["img_size"] == 200


def test_predict_returns_a_known_class(client):
    buf = io.BytesIO()
    Image.new("RGB", (200, 200), (120, 120, 120)).save(buf, format="PNG")
    r = client.post("/predict", files={"file": ("x.png", buf.getvalue(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["defect"] in ["crazing", "inclusion", "patches",
                              "pitted_surface", "rolled-in_scale", "scratches"]
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["latency_ms"] >= 0
