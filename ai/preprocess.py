"""Image preprocessing. MUST match what the model saw during training.
Assumption: RGB (size is passed in, normally read from the model input shape), scaled to 0-1, ImageNet mean/std normalization.
If the Colab training cell used different transforms, change them HERE (single source of truth)."""
import numpy as np
from PIL import Image

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)


def to_tensor(img: Image.Image, size: int = 224) -> np.ndarray:
    img = img.convert("RGB").resize((size, size))
    x = np.asarray(img, dtype=np.float32) / 255.0   # HWC, 0-1
    x = np.transpose(x, (2, 0, 1))                  # CHW
    x = (x - MEAN) / STD
    return x[np.newaxis].astype(np.float32)         # 1x3xHxW


def load_image(path: str, size: int = 224) -> np.ndarray:
    return to_tensor(Image.open(path), size)
