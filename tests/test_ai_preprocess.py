"""Tests for ai/preprocess.py (no model needed)."""
import pathlib
import sys

import pytest

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "ai"))
import preprocess  # noqa: E402


def test_shape_and_dtype():
    x = preprocess.to_tensor(Image.new("RGB", (200, 200), (10, 20, 30)), size=200)
    assert x.shape == (1, 3, 200, 200)
    assert x.dtype == np.float32


def test_resizes_to_requested_size():
    x = preprocess.to_tensor(Image.new("RGB", (64, 48)), size=224)
    assert x.shape == (1, 3, 224, 224)


def test_grayscale_is_converted_to_rgb():
    x = preprocess.to_tensor(Image.new("L", (100, 100), 128), size=100)
    assert x.shape == (1, 3, 100, 100)


def test_white_image_is_normalized_with_imagenet_stats():
    x = preprocess.to_tensor(Image.new("RGB", (32, 32), (255, 255, 255)), size=32)
    expected = (1.0 - preprocess.MEAN) / preprocess.STD
    assert np.allclose(x[0, :, 0, 0], expected[:, 0, 0], atol=1e-5)


def test_deterministic():
    img = Image.new("RGB", (50, 50), (1, 2, 3))
    assert np.array_equal(preprocess.to_tensor(img, 50), preprocess.to_tensor(img, 50))
