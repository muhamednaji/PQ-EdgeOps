"""Sanity tests for the ONNX models committed in ai/models."""
import json
import pathlib

import pytest

np = pytest.importorskip("numpy")
ort = pytest.importorskip("onnxruntime")

MODELS = pathlib.Path(__file__).resolve().parents[1] / "ai" / "models"
FP32 = MODELS / "neu_mobilenetv2.onnx"
INT8 = MODELS / "neu_mobilenetv2_int8.onnx"
CLASSES = MODELS / "classes.json"


def test_classes_file():
    meta = json.loads(CLASSES.read_text(encoding="utf-8"))
    assert len(meta["classes"]) == 6
    assert "scratches" in meta["classes"]
    assert meta["img_size"] == 200


@pytest.mark.parametrize("path", [FP32, INT8], ids=["fp32", "int8"])
def test_model_runs_and_outputs_six_logits(path):
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0]
    assert inp.shape[1:] == [3, 200, 200]
    x = np.random.RandomState(0).rand(1, 3, 200, 200).astype(np.float32)
    out = sess.run(None, {inp.name: x})[0]
    assert out.shape == (1, 6)
    assert np.isfinite(out).all()


def test_int8_is_much_smaller_than_fp32():
    assert INT8.stat().st_size < FP32.stat().st_size / 2
