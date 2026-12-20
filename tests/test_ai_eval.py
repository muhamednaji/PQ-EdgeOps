"""Tests for ai/eval_onnx.py (uses the committed model and synthetic images)."""
import pathlib
import sys

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("onnxruntime")
Image = pytest.importorskip("PIL.Image")

AI = pathlib.Path(__file__).resolve().parents[1] / "ai"
sys.path.insert(0, str(AI))
import eval_onnx  # noqa: E402

CLASSES = ["crazing", "inclusion", "patches", "pitted_surface", "rolled-in_scale", "scratches"]


def test_label_from_file_name():
    assert eval_onnx.label_of("x/patches_185.jpg", CLASSES) == "patches"
    assert eval_onnx.label_of("x/rolled-in_scale_12.jpg", CLASSES) == "rolled-in_scale"
    assert eval_onnx.label_of("x/pitted_surface_5.bmp", CLASSES) == "pitted_surface"


def test_label_from_folder_name():
    assert eval_onnx.label_of("data/scratches/img001.jpg", CLASSES) == "scratches"


def test_unknown_label_is_none():
    assert eval_onnx.label_of("x/cat_1.jpg", CLASSES) is None


def test_evaluate_counts_only_labelled_images(tmp_path):
    for name in ("crazing_1.png", "scratches_2.png", "unknown_3.png"):
        Image.new("RGB", (200, 200), (120, 120, 120)).save(tmp_path / name)
    paths = sorted(str(p) for p in tmp_path.iterdir())
    acc, per_class = eval_onnx.evaluate(str(AI / "models" / "neu_mobilenetv2.onnx"), CLASSES, paths)
    assert 0.0 <= acc <= 1.0
    assert sum(t for _, t in per_class.values()) == 2      # the "unknown" image is skipped
    assert per_class["crazing"][1] == 1 and per_class["scratches"][1] == 1
